"""The button to press after doing what was advised."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .entity import PilotEntity
from .pilot import PilotEntry

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant, entry: PilotEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Add the button."""
    pilot = entry.runtime_data
    if pilot.controls and not pilot.tells:
        async_add_entities([FollowedButton(pilot, "followed")])


class FollowedButton(PilotEntity, ButtonEntity):
    """The vents, or the knobs, are now where the advice said."""

    @property
    def available(self) -> bool:
        """Only when there is something to do."""
        advice = self.pilot.advice
        return advice is not None and advice.vents != self.pilot.session.pit.vents

    async def async_press(self) -> None:
        """Take note of it."""
        await self.pilot.async_follow()
