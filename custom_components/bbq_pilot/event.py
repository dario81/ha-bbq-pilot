"""The alerts, for whoever wants to use them in automations."""

from __future__ import annotations

from homeassistant.components.event import EventEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .engine.session import Event
from .entity import PilotEntity
from .pilot import PilotEntry

PARALLEL_UPDATES = 0
KINDS = [
    "open",
    "close",
    "change",
    "fuel",
    "raise",
    "lower",
    "out",
    "low",
    "high",
    "lid",
    "lost_pit",
    "stalled",
    "wrap",
    "nearly",
    "remove",
    "ready",
    "short",
    "lost",
    "lost_probe",
    "jumpy",
    "apart",
]


async def async_setup_entry(
    hass: HomeAssistant, entry: PilotEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Add the event."""
    async_add_entities([AlertEvent(entry.runtime_data, "alert")])


class AlertEvent(PilotEntity, EventEntity):
    """The last thing worth telling."""

    _attr_event_types = KINDS

    async def async_added_to_hass(self) -> None:
        """Follow the alerts."""
        await super().async_added_to_hass()
        self.async_on_remove(self.pilot.async_listen_alerts(self._alert))

    @callback
    def _alert(self, event: Event) -> None:
        more = {}
        if event.joint:
            more = {"meat": event.joint, "cut": self.pilot.meats.get(event.joint, {}).get("cut")}
        elif advice := self.pilot.advice:
            more = dict(self.pilot.shown(advice.vents))
        if event.probe:
            more = {"probe": event.probe, "job": self.pilot.jobs.get(event.probe)}
        elif event.kind == "apart":
            more = {"degrees": round(self.pilot.session.far, 1)}
        self._trigger_event(event.kind, more)
        self.async_write_ha_state()
