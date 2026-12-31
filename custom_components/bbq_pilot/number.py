"""Temperatures to aim for, and the size of the meat."""

from __future__ import annotations

from homeassistant.components.number import NumberDeviceClass, NumberEntity, NumberMode
from homeassistant.const import UnitOfLength, UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .engine.controls import LEAST, MOST
from .entity import PilotEntity
from .pilot import COOLEST_OVEN, HOTTEST_OVEN, PilotEntry

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant, entry: PilotEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Add the numbers."""
    pilot = entry.runtime_data
    async_add_entities(
        [
            GrillTarget(pilot, "target"),
            # When the grill says it itself there is nothing to ask
            *([Thermostat(pilot, "setpoint")] if "setpoint" in pilot.controls and not pilot.tells else []),
            *(MeatTarget(pilot, "meat_target", place) for place in pilot.places),
            *(Oven(pilot, "oven", place) for place in pilot.places),
            *(MeatSize(pilot, "size", place) for place in pilot.places),
        ]
    )


class GrillTarget(PilotEntity, NumberEntity):
    """The temperature wanted in the grill."""

    _attr_device_class = NumberDeviceClass.TEMPERATURE
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_native_min_value = 70
    _attr_native_max_value = 300
    _attr_native_step = 1
    _attr_mode = NumberMode.BOX

    @property
    def native_value(self) -> float:
        """The target now."""
        return self.pilot.target

    async def async_set_native_value(self, value: float) -> None:
        """Change the target."""
        await self.pilot.async_aim(value)


class Thermostat(PilotEntity, NumberEntity):
    """What the grill is set to. It only takes note of it."""

    _attr_device_class = NumberDeviceClass.TEMPERATURE
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_native_min_value = LEAST
    _attr_native_max_value = MOST
    _attr_native_step = 1
    _attr_mode = NumberMode.BOX

    @property
    def native_value(self) -> float:
        """What it is set to."""
        return self.pilot.vents[0]

    async def async_set_native_value(self, value: float) -> None:
        """It was set to something else."""
        await self.pilot.async_move(setpoint=value)


class _MeatNumber(PilotEntity, NumberEntity):
    """A number of a piece of meat."""

    _attr_native_step = 1
    _attr_mode = NumberMode.BOX
    _key: str

    @property
    def available(self) -> bool:
        """There has to be some meat."""
        return self.place in self.pilot.meats

    @property
    def native_value(self) -> float | None:
        """The number now."""
        return self.pilot.meats.get(self.place, {}).get(self._key)

    async def async_set_native_value(self, value: float) -> None:
        """Change the number."""
        await self.pilot.async_adjust(self.place, **{self._key: value})


class MeatTarget(_MeatNumber):
    """The core temperature to serve it at."""

    _key = "target"
    _attr_device_class = NumberDeviceClass.TEMPERATURE
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_native_min_value = 35
    _attr_native_max_value = 105


class MeatSize(_MeatNumber):
    """How thick it is. The usual one is good enough to begin."""

    _key = "size"
    _attr_device_class = NumberDeviceClass.DISTANCE
    _attr_native_unit_of_measurement = UnitOfLength.MILLIMETERS
    _attr_native_min_value = 8
    _attr_native_max_value = 200


class Oven(_MeatNumber):
    """How hot the oven is, for meat that goes on there."""

    _attr_device_class = NumberDeviceClass.TEMPERATURE
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_native_min_value = COOLEST_OVEN
    _attr_native_max_value = HOTTEST_OVEN

    @property
    def native_value(self) -> float | None:
        """What it is set to."""
        return self.pilot.oven(self.place)

    async def async_set_native_value(self, value: float) -> None:
        """It was set to something else."""
        await self.pilot.async_oven(self.place, value)
