"""The cook, and the wrapping."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .entity import PilotEntity
from .pilot import PilotEntry

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant, entry: PilotEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Add the switches."""
    pilot = entry.runtime_data
    async_add_entities(
        [
            CookSwitch(pilot, "cook"),
            *(MarkSwitch(pilot, key, place) for place in pilot.places for key in ("wrapped", "removed")),
            *(OvenSwitch(pilot, "in_oven", place) for place in pilot.places),
        ]
    )


class CookSwitch(PilotEntity, SwitchEntity):
    """On while cooking."""

    @property
    def is_on(self) -> bool:
        """Whether there is a cook."""
        return self.pilot.session is not None

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Start a cook."""
        await self.pilot.async_begin()

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Finish it."""
        await self.pilot.async_end()


class MarkSwitch(PilotEntity, SwitchEntity):
    """Something that was done to the meat."""

    @property
    def available(self) -> bool:
        """Only while cooking it."""
        return self.pilot.joint(self.place) is not None

    @property
    def is_on(self) -> bool | None:
        """Whether it was done."""
        joint = self.pilot.joint(self.place)
        return getattr(joint, self.translation_key) is not None if joint else None

    async def _mark(self, value: bool) -> None:
        what = {"wrapped": "wrap", "removed": "remove"}[self.translation_key]
        await self.pilot.async_mark(self.place, what, value)

    async def async_turn_on(self, **kwargs: Any) -> None:
        """It was done."""
        await self._mark(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """It was undone."""
        await self._mark(False)


class OvenSwitch(MarkSwitch):
    """On while the meat goes on in an oven."""

    @property
    def is_on(self) -> bool | None:
        """Whether it is there."""
        joint = self.pilot.joint(self.place)
        return joint.oven is not None and joint.removed is None if joint else None

    async def _mark(self, value: bool) -> None:
        await self.pilot.async_oven(self.place, inside=value)
