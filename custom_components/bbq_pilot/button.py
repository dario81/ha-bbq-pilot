"""The button to press after moving the vents."""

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
    async_add_entities([FollowedButton(entry.runtime_data, "followed")])


class FollowedButton(PilotEntity, ButtonEntity):
    """The vents are now where the advice said."""

    @property
    def available(self) -> bool:
        """Only when there is something to do."""
        advice = self.pilot.advice
        return advice is not None and advice.vents != self.pilot.session.pit.vents

    async def async_press(self) -> None:
        """Take note of it."""
        await self.pilot.async_follow()
