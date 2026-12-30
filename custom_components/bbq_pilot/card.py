"""The card for the dashboards, and what it shows."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path
from typing import Any

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import entity_registry as er
from homeassistant.loader import async_get_integration

from .const import DOMAIN
from .engine.cuts import CUTS
from .engine.pit import STRATEGIES, VENTS
from .engine.session import PIT, Joint
from .own_cuts import LONGEST, own_cuts
from .pilot import Pilot

FILE = "bbq-pilot-card.js"
URL = f"/{DOMAIN}/{FILE}"
POINTS = 160  # Of every line: more can't be seen
PAGES = 20  # Of the diary


async def async_register_card(hass: HomeAssistant) -> None:
    """Serve the card and load it. The version avoids an old copy in the browsers."""
    path = Path(__file__).parent / "frontend" / FILE
    await hass.http.async_register_static_paths([StaticPathConfig(URL, str(path), True)])
    version = (await async_get_integration(hass, DOMAIN)).version
    add_extra_js_url(hass, f"{URL}?v={version}")
    websocket_api.async_register_command(hass, _subscribe)
    websocket_api.async_register_command(hass, _keep)


def thin(line: Sequence[tuple[float, float]], points: int = POINTS) -> list[list[float]]:
    """Fewer points, always with the last one."""
    step = max(1, -(-len(line) // points))
    kept = [*line[:-1:step], line[-1]] if line else []
    return [[round(time), round(value, 1)] for time, value in kept]


def _entities(pilot: Pilot) -> dict[str, str]:
    """The entities to act on, by what they do."""
    entry_id = pilot.entry.entry_id
    return {
        entity.unique_id.removeprefix(f"{entry_id}_"): entity.entity_id
        for entity in er.async_entries_for_config_entry(er.async_get(pilot.hass), entry_id)
    }


def _meat(pilot: Pilot, place: str) -> dict[str, Any]:
    """A piece of meat."""
    meat, cut, joint = pilot.meats[place], pilot.cut(place), pilot.joint(place)
    result: dict[str, Any] = {
        "place": place,
        **{key: value for key, value in meat.items() if key != "own"},
        "usual_size": cut.size,
        "grill": cut.grill,
        "doneness": cut.doneness,
        "safe": cut.safe,
        "rest": list(cut.rest),
        "wrap_rest": cut.wrap_rest,
        "thin": cut.thin,
        "core": pilot.temperature(place),
        "phase": None,
    }
    return result | _progress(joint) if joint else result


def _progress(joint: Joint) -> dict[str, Any]:
    """How it is going."""
    last = joint.core[-1][0] if joint.core else 0
    result: dict[str, Any] = {
        "phase": joint.phase,
        "wrapped": joint.wrapped,
        "removed": joint.removed,
        "history": thin(joint.core),
    }
    if joint.removed is not None:
        result |= {
            "highest": joint.highest,
            "peak": joint.rest.peak if joint.rest else None,
            "serve_at": joint.removed + joint.cut.rest[0] * 60,
        }
    elif plan := joint.plan:

        def clock(seconds: float | None) -> float | None:
            return None if seconds is None else round(last + seconds)

        result |= {
            "remove_at": clock(plan.remove_in),
            "earliest": clock(plan.earliest),
            "latest": clock(plan.latest),
            "remove_temperature": plan.remove_at,
            "peak": plan.peak,
            "serve_at": None if plan.remove_in is None else clock(plan.remove_in + joint.cut.rest[0] * 60),
            "curve": thin([(last + after, value) for after, value in plan.curve], 60),
        }
    return result


@callback
def snapshot(pilot: Pilot) -> dict[str, Any]:
    """Everything that the card shows."""
    session, advice = pilot.session, pilot.advice
    names = {probe: state.name for probe in pilot.probes if (state := pilot.hass.states.get(probe))}
    result: dict[str, Any] = {
        "name": pilot.entry.title,
        "entities": _entities(pilot),
        "running": session is not None,
        "target": pilot.target,
        "band": session.band if session else pilot.entry.options.get("band"),
        "control": pilot.grill.control,
        "controls": list(pilot.controls),
        "vents": list(pilot.vents),
        "strategy": pilot.strategy,
        "strategies": list(STRATEGIES) if pilot.grill.control == VENTS else [],
        "positions": [list(pilot.positions(control)) for control in pilot.controls],
        "temperature": pilot.temperature(PIT),
        "places": pilot.places,
        "probes": [
            {
                "probe": probe,
                "name": names.get(probe, probe),
                "value": None if pilot.trouble(probe) == "lost_probe" else pilot.measure(probe),
                "job": pilot.jobs[probe],
                "problem": pilot.trouble(probe),
            }
            for probe in pilot.probes
        ],
        "meats": [_meat(pilot, place) for place in pilot.places if place in pilot.meats],
        "cuts": {cut.key: [cut.style, cut.animal] for cut in CUTS.values()},
        "own_cuts": list(own_cuts(pilot.hass)),
        "diary": pilot.diary[:PAGES],
    }
    if session:
        result |= {
            "begun": session.log[0][0],
            "outside": session.pit.outside,
            "air": thin(session.air),
            "moves": [entry[0] for entry in session.log if entry[1] == "vents"],
        }
    if advice:
        last = session.pit.time
        result["advice"] = {
            "action": advice.action,
            "vents": list(advice.vents.values),
            "now": advice.now,
            "soon": advice.soon,
            "then": advice.then,
            "leaves_in": advice.leaves_in,
            "fits": advice.fits,
            "curve": [
                [round(last + minute * 60), round(value, 1)]
                for minute, value in enumerate(advice.curve)
                if minute % 3 == 0 and minute <= 60
            ],
        }
    return result


def _pilot(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> Pilot | None:
    """The grill of a card: the first one, if it doesn't say which."""
    for entry in hass.config_entries.async_entries(DOMAIN):
        if entry.state is ConfigEntryState.LOADED and msg.get("entry_id", entry.entry_id) == entry.entry_id:
            return entry.runtime_data
    connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "There is no grill")
    return None


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/keep_cut",
        vol.Optional("entry_id"): str,
        vol.Required("place"): str,
        vol.Required("name"): vol.All(str, vol.Length(max=LONGEST)),
    }
)
@websocket_api.async_response
async def _keep(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Keep a cut as it was changed, to choose it again."""
    if pilot := _pilot(hass, connection, msg):
        try:
            await pilot.async_keep(msg["place"], msg["name"])
        except ServiceValidationError as error:
            connection.send_error(msg["id"], error.translation_key or "failed", str(error))
        else:
            connection.send_result(msg["id"])


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/subscribe", vol.Optional("entry_id"): str})
@callback
def _subscribe(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Send everything now, and again when it changes."""
    if not (pilot := _pilot(hass, connection, msg)):
        return

    @callback
    def send() -> None:
        connection.send_event(msg["id"], snapshot(pilot))

    connection.subscriptions[msg["id"]] = pilot.async_listen(send)
    connection.send_result(msg["id"])
    send()
