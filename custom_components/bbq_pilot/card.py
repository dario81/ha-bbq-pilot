"""The card for the dashboards, and what it shows."""

from __future__ import annotations

from collections.abc import Callable, Sequence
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
from .engine.pit import CHARCOAL, STRATEGIES, VENTS
from .engine.session import PIT, Joint
from .engine.story import Story
from .own_cuts import LONGEST, own_cuts
from .pilot import COOLEST_OVEN, HOTTEST_OVEN, Pilot

FILE = "bbq-pilot-card.js"
URL = f"/{DOMAIN}/{FILE}"
POINTS = 160  # Of every line: more can't be seen
PAGES = 40  # Of the diary
NOTE = 1000  # Letters in a note
MOVES = 500  # Things done in a cook
WATCHING = 30  # Cards of the same browser


async def async_register_card(hass: HomeAssistant) -> None:
    """Serve the card and load it. The version avoids an old copy in the browsers."""
    path = Path(__file__).parent / "frontend" / FILE
    await hass.http.async_register_static_paths([StaticPathConfig(URL, str(path), True)])
    version = (await async_get_integration(hass, DOMAIN)).version
    add_extra_js_url(hass, f"{URL}?v={version}")
    websocket_api.async_register_command(hass, _subscribe)
    for command in (_keep, _correct, _oven, _cook, _note, _erase):
        websocket_api.async_register_command(hass, command)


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
        "oven": pilot.oven(place),
        "core": pilot.temperature(place),
        "phase": None,
    }
    if before := pilot.detached(place):
        result["since"] = before.log[0][0]  # It goes on by itself, from a cook begun then
    if pace := pilot.pace(place):
        result |= {"pace": round(pace.rate, 1), "trend": pace.trend}
    return result | _progress(joint) if joint else result


def _progress(joint: Joint) -> dict[str, Any]:
    """How it is going."""
    last = joint.core[-1][0] if joint.core else 0
    result: dict[str, Any] = {
        "phase": joint.phase,
        "placed": joint.placed,
        "wrapped": joint.wrapped,
        "removed": joint.removed,
        "in_oven": joint.oven is not None,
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
        "charcoal": pilot.charcoal,
        "layouts": list(CHARCOAL) if pilot.grill.control == VENTS else [],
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
            "idle": session.idle,
            "air": thin(session.air),
            "moves": [entry[0] for entry in session.log if entry[1] == "vents"][-MOVES:],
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
            await pilot.async_keep(msg["place"], msg["name"], connection.user.is_admin)
        except ServiceValidationError as error:
            connection.send_error(msg["id"], error.translation_key or "failed", str(error))
        else:
            connection.send_result(msg["id"])


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/correct",
        vol.Optional("entry_id"): str,
        vol.Required("control"): str,
        vol.Required("value"): vol.All(vol.Coerce(float), vol.Range(0, 1)),
    }
)
@websocket_api.async_response
async def _correct(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """A vent or a knob already was in this position."""
    if pilot := _pilot(hass, connection, msg):
        await pilot.async_move(already=True, **{msg["control"]: msg["value"]})
        connection.send_result(msg["id"])


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/oven",
        vol.Optional("entry_id"): str,
        vol.Required("place"): str,
        vol.Required("degrees"): vol.All(vol.Coerce(float), vol.Range(COOLEST_OVEN, HOTTEST_OVEN)),
        vol.Required("wrapped"): bool,
    }
)
@websocket_api.async_response
async def _oven(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """The meat goes on in an oven."""
    if pilot := _pilot(hass, connection, msg):
        try:
            await pilot.async_oven(msg["place"], msg["degrees"], True, msg["wrapped"])
        except ServiceValidationError as error:
            connection.send_error(msg["id"], error.translation_key or "failed", str(error))
        else:
            connection.send_result(msg["id"])


def _done(connection: websocket_api.ActiveConnection, msg: dict[str, Any], result: Any) -> None:
    """Answer about a cook of the diary, if it is there."""
    if result:
        connection.send_result(msg["id"], None if result is True else result)
    else:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "There is no such cook")


def _told(told: Story) -> dict[str, Any]:
    """A cook of the diary, as the card draws it."""
    return {
        "begun": told.begun,
        "band": told.band,
        "air": thin(told.air, POINTS * 2),
        "aims": told.aims[-MOVES:],
        "vents": told.vents[-MOVES:],
        "marks": told.marks[-MOVES:],
        "meats": [
            {
                "place": place,
                "cut": joint.cut.key,
                "target": joint.target,
                "size": joint.size or joint.cut.size,
                "wrapped": joint.wrapped,
                "removed": joint.removed,
                "highest": max(value for _, value in joint.core),
                "history": thin(joint.core, POINTS * 2),
                "paces": thin(joint.paces(POINTS)),
            }
            for place, joint in told.joints.items()
            if joint.core
        ],
    }


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/cook",
        vol.Optional("entry_id"): str,
        vol.Required("cook"): str,
    }
)
@websocket_api.async_response
async def _cook(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Send a cook of the diary, to look at it again."""
    if not (pilot := _pilot(hass, connection, msg)):
        return
    _done(connection, msg, await pilot.async_story(msg["cook"], _told))


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/note",
        vol.Optional("entry_id"): str,
        vol.Required("cook"): str,
        vol.Required("note"): vol.All(str, vol.Length(max=NOTE)),
        vol.Required("stars"): vol.All(int, vol.Range(0, 5)),
    }
)
@websocket_api.async_response
async def _note(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Write down how a cook turned out."""
    if pilot := _pilot(hass, connection, msg):
        _done(connection, msg, await pilot.async_note(msg["cook"], msg["note"], msg["stars"]))


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/erase",
        vol.Optional("entry_id"): str,
        vol.Required("cook"): str,
    }
)
@websocket_api.async_response
async def _erase(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Delete a cook of the diary."""
    if pilot := _pilot(hass, connection, msg):
        _done(connection, msg, await pilot.async_erase(msg["cook"]))


class _Watch:
    """A card that is open. Calling it ends it."""

    def __init__(self, stop: Callable[[], None]) -> None:
        """Remember how to end it."""
        self._stop = stop

    def __call__(self) -> None:
        """The card was closed."""
        self._stop()


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/subscribe", vol.Optional("entry_id"): str})
@callback
def _subscribe(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Send everything now, and again when it changes."""
    if not (pilot := _pilot(hass, connection, msg)):
        return

    if sum(isinstance(stop, _Watch) for stop in connection.subscriptions.values()) >= WATCHING:
        connection.send_error(msg["id"], "too_many", "Too many cards are open")
        return

    @callback
    def send() -> None:
        if pilot.shown_at != pilot.told:  # The same for all the cards
            pilot.shown_at, pilot.shown_now = pilot.told, snapshot(pilot)
        connection.send_event(msg["id"], pilot.shown_now)

    connection.subscriptions[msg["id"]] = _Watch(pilot.async_listen(send))
    connection.send_result(msg["id"])
    connection.send_event(msg["id"], snapshot(pilot))
