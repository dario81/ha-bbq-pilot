"""Alerts on the phones, with buttons to answer."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import Event as HassEvent
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.translation import async_get_translations

from .const import DOMAIN
from .engine.pit import THERMOSTAT
from .engine.session import PIT, Event, Session
from .messages import ANSWERS, KNOBS, MESSAGES, POSITIONS

if TYPE_CHECKING:
    from .pilot import Pilot

ANSWERED = "mobile_app_notification_action"
URGENT = {"remove", "nearly", "fuel", "out", "lost", "lost_pit"}
MOVES = {"open", "close", "change", "fuel", "raise", "lower"}
AGAIN = 600.0  # Seconds before saying the same thing again


def _mark(time: float) -> str:
    """A time in the name of a button."""
    return str(round(time * 1000))


def _unmoved(session: Session, time: str) -> bool:
    """Whether nobody said anything about the vents after an alert."""
    moves = (entry[0] for entry in reversed(session.log) if entry[1] in ("vents", "correct"))
    return round(next(moves, 0.0) * 1000) <= int(time)


def _where(words: dict[str, str], value: int) -> str:
    return words.get(str(value), f"{value}%")


def _moves(language: str, now: dict[str, int], to: dict[str, int]) -> str:
    """Say what to move, and how."""
    words = POSITIONS[language]
    said = []
    for which, before in now.items():
        after = to[which]
        if before == after:
            continue
        if which == "setpoint":
            said.append(words["set"].format(before=before, after=after))
        elif which.startswith("burner_"):
            knobs = KNOBS[language]
            said.append(
                words["turn"].format(
                    number=which.removeprefix("burner_"),
                    before=_where(knobs, before),
                    after=_where(knobs, after),
                )
            )
        else:
            verb = words["open"] if after > before else words["close"]
            said.append(
                words["move"].format(
                    verb=verb, vent=words[which], before=_where(words, before), after=_where(words, after)
                )
            )
    return words["and"].join(said)


async def _cut_name(hass: HomeAssistant, language: str, cut: str) -> str:
    names = await async_get_translations(hass, language, "entity", [DOMAIN])
    return names.get(f"component.{DOMAIN}.entity.select.cut.state.{cut}", cut)


async def async_notify(pilot: Pilot, event: Event, targets: list[str]) -> None:
    """Send an alert to the phones."""
    if not targets:
        return
    hass = pilot.hass
    language = hass.config.language.split("-")[0]
    if language not in MESSAGES:
        language = "en"
    if event.kind not in (texts := MESSAGES[language]):
        return
    entry_id = pilot.entry.entry_id
    values: dict[str, Any] = {}
    actions: list[tuple[str, str]] = []
    about = event.probe or event.joint or ("probes" if event.kind == "apart" else "vents")
    if event.probe:
        values = {"probe": pilot.probe_name(event.probe)}
    elif event.kind == "apart":
        values = {"far": round(pilot.session.far)}
    elif event.joint:
        joint = pilot.joint(event.joint)
        if joint is None:
            return
        plan, core = joint.plan, joint.core[-1][1] if joint.core else 0
        name = await _cut_name(hass, language, joint.cut.key)
        others = (pilot.joint(place) for place in pilot.places if place != event.joint)
        if any(other and other.cut.key == joint.cut.key for other in others):
            number = event.joint.removeprefix("meat_")
            name = POSITIONS[language]["numbered"].format(meat=name, number=number)
        values = {
            "meat": name,
            "core": round(core),
            "target": round(joint.target),
            "minutes": max(1, round((plan.remove_in or 0) / 60)) if plan else 5,
            "peak": round(plan.peak if plan else joint.target),
            "least": joint.cut.rest[0],
            "most": joint.cut.rest[1],
            "check": "" if joint.cut.thin else texts["check"],
            "how": texts["rest_wrapped" if joint.cut.wrap_rest else "rest_open"],
            "highest": round(joint.highest),
        }
        answer = {"remove": "removed", "wrap": "wrapped"}.get(event.kind)
        if answer:
            actions = [(f"{event.kind}.{event.joint}.{_mark(joint.since)}", ANSWERS[language][answer])]
    elif advice := pilot.advice:
        wanted = pilot.shown(advice.vents)
        moves = _moves(language, pilot.shown(pilot.session.pit.vents), wanted)
        values = {
            "now": round(advice.now),
            "soon": round(advice.soon),
            "target": round(pilot.target),
            "moves": f"{moves}. " if moves else "",
        }
        if event.kind in MOVES:
            if not moves and event.kind != "fuel":
                return
            if moves and not pilot.tells:
                to = ".".join(str(value) for value in wanted.values())
                about_it = f"{_mark(pilot.session.log[0][0])}.{_mark(event.time)}"
                actions = [(f"vents.{about_it}.{to}", ANSWERS[language]["done"])]
        if event.kind == "out":
            key = "out" if pilot.grill.control == THERMOSTAT else "out_gas"
            texts = {**texts, "out": texts[key]}
    title, message = texts[event.kind]
    text = message.format(**values)
    # The same words twice in a few minutes don't help
    its = pilot.cook(event.joint or pilot.jobs.get(event.probe or "", PIT))
    joint = pilot.joint(event.joint) if event.joint else None
    since = joint.since if joint else its.log[0][0] if its else 0.0
    pilot.said = {what: time for what, time in pilot.said.items() if event.time - time < AGAIN}
    if (what := (event.kind, about, _mark(since))) in pilot.said:
        return
    pilot.said[what] = event.time
    for target in targets:
        await _async_send(
            hass,
            target,
            title.format(**values),
            text,
            {
                "tag": f"{DOMAIN}_{entry_id}_{about}",
                "channel": "BBQ Pilot",
                "importance": "high",
                "ttl": 0,
                "priority": "high",
                "push": {
                    "interruption-level": "time-sensitive" if event.kind in URGENT else "active",
                },
                "actions": [
                    {"action": f"{DOMAIN}.{entry_id}.{action}", "title": label} for action, label in actions
                ],
            },
        )


async def _async_send(
    hass: HomeAssistant, target: str, title: str, message: str, data: dict[str, Any]
) -> None:
    """Send to a notify entity, or with a notify action like the ones of the phones."""
    if hass.states.get(target):
        await hass.services.async_call(
            "notify",
            "send_message",
            {"title": title, "message": message},
            target={"entity_id": target},
            blocking=False,
        )
        return
    service = target.removeprefix("notify.")
    if hass.services.has_service("notify", service):
        content: dict[str, Any] = {"title": title, "message": message}
        if service.startswith("mobile_app_"):
            content["data"] = data
        await hass.services.async_call("notify", service, content, blocking=False)


@callback
def async_listen_answers(hass: HomeAssistant) -> None:
    """Act when a button of an alert is pressed on a phone."""

    async def answered(event: HassEvent) -> None:
        parts = str(event.data.get("action", "")).split(".")
        if len(parts) < 4 or parts[0] != DOMAIN:
            return
        entry = hass.config_entries.async_get_entry(parts[1])
        if entry is None or entry.domain != DOMAIN or entry.state is not ConfigEntryState.LOADED:
            return
        pilot: Pilot = entry.runtime_data
        what, *values = parts[2:]
        try:
            # Only while it is still about the same thing, and once
            if what == "vents" and (session := pilot.session):
                begun, asked, *numbers = (int(value) for value in values)
                if _mark(session.log[0][0]) != str(begun) or not _unmoved(session, str(asked)):
                    return
                await pilot.async_show(dict(zip(pilot.controls, numbers, strict=True)))
            elif what in ("remove", "wrap"):
                place, since = values
                joint = pilot.joint(place)
                if joint is None or _mark(joint.since) != since:
                    return
                if (joint.removed if what == "remove" else joint.wrapped) is None:
                    await pilot.async_mark(place, what)
        except HomeAssistantError, ArithmeticError, LookupError, ValueError:
            return  # An old alert, of something that isn't there any more

    hass.bus.async_listen(ANSWERED, answered)
