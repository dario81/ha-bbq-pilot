"""What all the entities have in common."""

from __future__ import annotations

from homeassistant.core import callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity import Entity

from .const import DOMAIN
from .pilot import Pilot


class PilotEntity(Entity):
    """An entity of the grill, or of a piece of meat."""

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, pilot: Pilot, key: str, place: str | None = None) -> None:
        """Name it."""
        self.pilot = pilot
        self.place = place
        entry_id = pilot.entry.entry_id
        self._attr_translation_key = key
        self._attr_unique_id = f"{entry_id}_{place}_{key}" if place else f"{entry_id}_{key}"
        if place:
            self._attr_device_info = DeviceInfo(
                identifiers={(DOMAIN, f"{entry_id}_{place}")},
                translation_key="meat",
                translation_placeholders={"number": place.removeprefix("meat_")},
                via_device_id=pilot.device_id,
            )
        else:
            self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, entry_id)})

    async def async_added_to_hass(self) -> None:
        """Follow the cook."""
        await super().async_added_to_hass()
        self.async_on_remove(self.pilot.async_listen(self._changed))

    @callback
    def _changed(self) -> None:
        self.async_write_ha_state()
