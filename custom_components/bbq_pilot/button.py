"""The buttons to press after doing something that no probe can tell."""

from __future__ import annotations

from typing import ClassVar

from homeassistant.components.button import ButtonEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .entity import PilotEntity
from .pilot import PilotEntry

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant, entry: PilotEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Add the buttons."""
    pilot = entry.runtime_data
    if pilot.controls and not pilot.tells:
        async_add_entities([FollowedButton(pilot, "followed")])
    async_add_entities([NextButton(pilot, "next_cook")])
    async_add_entities(MeatButton(pilot, key, place) for place in pilot.places for key in MeatButton.actions)
    async_add_entities(FinishButton(pilot, "finished", place) for place in pilot.places)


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


class NextButton(PilotEntity, ButtonEntity):
    """Another cook begins on the grill, and the meat in the oven goes on by itself."""

    @property
    def available(self) -> bool:
        """Only when the grill is free, with a cook that goes on."""
        return self.pilot.session is not None and self.pilot.session.idle

    async def async_press(self) -> None:
        """Begin it."""
        await self.pilot.async_next()


class FinishButton(PilotEntity, ButtonEntity):
    """The meat that went on by itself is over."""

    @property
    def available(self) -> bool:
        """Only with such meat."""
        return self.pilot.detached(self.place) is not None

    async def async_press(self) -> None:
        """Free its place."""
        await self.pilot.async_finish(self.place)


class MeatButton(PilotEntity, ButtonEntity):
    """The meat was put on now, or its probe was moved."""

    actions: ClassVar = {"placed": "place", "moved": "move", "behind": "behind"}

    @property
    def available(self) -> bool:
        """Only with meat on the grill."""
        joint = self.pilot.joint(self.place)
        return (
            joint is not None
            and (joint.removed is None or self.translation_key == "behind")
            and (self.translation_key == "placed" or bool(joint.core))
        )

    async def async_press(self) -> None:
        """Take note of it."""
        await self.pilot.async_note_meat(self.place, self.actions[self.translation_key])
