"""Alerts on the phones, with buttons to answer."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from homeassistant.core import Event as HassEvent
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.translation import async_get_translations

from .const import DOMAIN
from .engine.pit import Vents
from .engine.session import Event
from .messages import ANSWERS, MESSAGES, POSITIONS

if TYPE_CHECKING:
    from .pilot import Pilot

ANSWERED = "mobile_app_notification_action"
URGENT = {"remove", "nearly", "fuel", "lost", "lost_pit"}
MOVES = {"open", "close", "change", "fuel"}
AGAIN = 600.0  # Seconds before saying the same thing again


def _where(words: dict[str, str], value: float) -> str:
    name = str(round(value * 100))
    return words.get(name, f"{name}%")


def _moves(language: str, now: Vents, to: Vents) -> str:
    """Say which vents to move, and how."""
    words = POSITIONS[language]
    said = []
    for which in ("bottom", "top"):
        before, after = getattr(now, which), getattr(to, which)
        if before != after:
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
        values = {
            "meat": await _cut_name(hass, language, joint.cut.key),
            "core": round(core),
            "target": round(joint.target),
            "minutes": max(1, round((plan.remove_in or 0) / 60)) if plan else 5,
            "peak": round(plan.peak if plan else joint.target),
            "least": joint.cut.rest[0],
            "most": joint.cut.rest[1],
            "how": texts["rest_wrapped" if joint.cut.wrap_rest else "rest_open"],
            "highest": round(joint.highest),
        }
        answer = {"remove": "removed", "wrap": "wrapped"}.get(event.kind)
        if answer:
            actions = [(f"{event.kind}.{event.joint}", ANSWERS[language][answer])]
    elif advice := pilot.advice:
        now = pilot.session.pit.vents
        moves = _moves(language, now, advice.vents)
        values = {
            "now": round(advice.now),
            "soon": round(advice.soon),
            "target": round(pilot.target),
            "moves": f"{moves}. " if moves else "",
        }
        if event.kind in MOVES:
            if not moves and event.kind != "fuel":
                return
            if moves:
                to = f"{round(advice.vents.bottom * 100)}.{round(advice.vents.top * 100)}"
                actions = [(f"vents.{to}", ANSWERS[language]["done"])]
    title, message = texts[event.kind]
    text = message.format(**values)
    # The same words twice in a few minutes don't help
    said = pilot.said.get(event.kind + about)
    if said and event.time - said < AGAIN:
        return
    pilot.said[event.kind + about] = event.time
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
        pilot: Pilot | None = getattr(entry, "runtime_data", None)
        if pilot is None or pilot.session is None:
            return
        what, *values = parts[2:]
        try:
            if what == "vents":
                bottom, top = (int(value) / 100 for value in values)
                await pilot.async_move(bottom, top)
            elif what in ("remove", "wrap"):
                await pilot.async_mark(values[0], what)
        except HomeAssistantError, ValueError:
            return  # An old alert, of something that isn't there any more

    hass.bus.async_listen(ANSWERED, answered)
