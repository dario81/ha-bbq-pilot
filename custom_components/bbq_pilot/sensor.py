"""What is measured, and what is expected."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import UnitOfTemperature, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from .engine.pit import VENTS
from .engine.session import (
    COOKING,
    ESTIMATING,
    NEARLY,
    PIT,
    READY,
    REMOVE,
    RESTING,
    STALLED,
    WAITING,
    Joint,
)
from .entity import PilotEntity
from .pilot import Pilot, PilotEntry

PARALLEL_UPDATES = 0
ACTIONS = [
    "hold",
    "open",
    "close",
    "wait",
    "lid",
    "heating",
    "fuel",
    "hot",
    "change",
    "raise",
    "lower",
    "out",
    "low",
    "high",
]
PHASES = [WAITING, ESTIMATING, COOKING, STALLED, NEARLY, REMOVE, RESTING, READY]


@dataclass(frozen=True, kw_only=True)
class PilotSensorDescription(SensorEntityDescription):
    """A sensor, and where its value comes from."""

    value: Callable[[Pilot, str | None], Any]
    more: Callable[[Pilot, str | None], dict[str, Any]] | None = None


def _advice(pilot: Pilot, _: str | None) -> dict[str, Any]:
    if not (advice := pilot.advice):
        return {}
    return {
        **pilot.shown(advice.vents),
        "if_followed": round(advice.then, 1),
        "leaves_range_in": advice.leaves_in,
        **({"strategy_fits": advice.fits} if pilot.grill.control == VENTS else {}),
    }


def _clock(joint: Joint, seconds: float | None) -> datetime | None:
    """A time of the day. To the minute, so that it doesn't change all the time."""
    if seconds is None or not joint.core:
        return None
    moment = dt_util.utc_from_timestamp(joint.core[-1][0] + seconds)
    return (moment + timedelta(seconds=30)).replace(second=0, microsecond=0)


def _cooking(joint: Joint | None) -> bool:
    return joint is not None and joint.plan is not None and joint.removed is None


def _remove_at(pilot: Pilot, place: str | None) -> datetime | None:
    joint = pilot.joint(place)
    return _clock(joint, joint.plan.remove_in) if _cooking(joint) else None


def _left(pilot: Pilot, place: str | None) -> int | None:
    joint = pilot.joint(place)
    if not _cooking(joint) or joint.plan.remove_in is None:
        return None
    return round(joint.plan.remove_in / 60)


def _serve_at(pilot: Pilot, place: str | None) -> datetime | None:
    """When it has rested enough."""
    if not (joint := pilot.joint(place)):
        return None
    least = joint.cut.rest[0] * 60
    if joint.removed is not None:
        return _clock(joint, joint.removed + least - joint.core[-1][0]) if joint.core else None
    if not _cooking(joint) or joint.plan.remove_in is None:
        return None
    return _clock(joint, joint.plan.remove_in + least)


def _meat(pilot: Pilot, place: str | None) -> dict[str, Any]:
    """Everything else that is known about a piece of meat."""
    if not (cut := pilot.cut(place)):
        return {}
    more: dict[str, Any] = {
        "grill_temperature": cut.grill,
        "rest_minutes": list(cut.rest),
        "rest_wrapped": cut.wrap_rest,
        "below_safe": pilot.meats[place]["target"] < cut.safe,
        "safe_temperature": cut.safe,
        "indicative": cut.thin,
    }
    if (joint := pilot.joint(place)) and joint.plan:
        plan = joint.plan
        more |= {
            "remove_at_temperature": round(plan.remove_at, 1),
            "earliest": _clock(joint, plan.earliest),
            "latest": _clock(joint, plan.latest),
            "grill_measured": not joint.found.guessed_air,
        }
        if joint.removed is None:
            more["expected_peak"] = round(plan.peak, 1)
    if joint and joint.removed is not None:
        more["highest"] = joint.highest
        if joint.rest:
            more["expected_peak"] = round(joint.rest.peak, 1)
    return more


_TEMPERATURE = {
    "device_class": SensorDeviceClass.TEMPERATURE,
    "native_unit_of_measurement": UnitOfTemperature.CELSIUS,
    "suggested_display_precision": 0,
}


def _pace(pilot: Pilot, place: str | None) -> float | None:
    if not (pace := pilot.pace(place)):
        return None
    return round(pace.rate * (1.8 if pilot.fahrenheit else 1), 1)


def _trend(pilot: Pilot, place: str | None) -> dict[str, Any]:
    return {"trend": pace.trend} if (pace := pilot.pace(place)) else {}


GRILL = (
    PilotSensorDescription(
        key="temperature",
        **_TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        value=lambda pilot, _: pilot.temperature(PIT),
    ),
    PilotSensorDescription(
        key="forecast",
        **_TEMPERATURE,
        value=lambda pilot, _: round(pilot.advice.soon, 1) if pilot.advice else None,
    ),
    PilotSensorDescription(
        key="advice",
        device_class=SensorDeviceClass.ENUM,
        options=ACTIONS,
        value=lambda pilot, _: pilot.advice.action if pilot.advice else None,
        more=_advice,
    ),
)

MEAT = (
    PilotSensorDescription(
        key="core",
        **_TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        value=lambda pilot, place: pilot.temperature(place),
    ),
    PilotSensorDescription(
        key="pace",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value=_pace,
        more=_trend,
    ),
    PilotSensorDescription(
        key="phase",
        device_class=SensorDeviceClass.ENUM,
        options=PHASES,
        value=lambda pilot, place: joint.phase if (joint := pilot.joint(place)) else None,
        more=_meat,
    ),
    PilotSensorDescription(key="remove_at", device_class=SensorDeviceClass.TIMESTAMP, value=_remove_at),
    PilotSensorDescription(
        key="time_left",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.MINUTES,
        value=_left,
    ),
    PilotSensorDescription(key="serve_at", device_class=SensorDeviceClass.TIMESTAMP, value=_serve_at),
)


async def async_setup_entry(
    hass: HomeAssistant, entry: PilotEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Add the sensors."""
    pilot = entry.runtime_data
    async_add_entities(
        [
            *(PilotSensor(pilot, description) for description in GRILL),
            *(PilotSensor(pilot, description, place) for place in pilot.places for description in MEAT),
        ]
    )


class PilotSensor(PilotEntity, SensorEntity):
    """A sensor of the grill or of a piece of meat."""

    entity_description: PilotSensorDescription

    def __init__(self, pilot: Pilot, description: PilotSensorDescription, place: str | None = None) -> None:
        """Remember where the value comes from."""
        super().__init__(pilot, description.key, place)
        self.entity_description = description
        if description.key == "pace":
            # Home Assistant converts degrees, but not degrees an hour
            self._attr_native_unit_of_measurement = "°F/h" if pilot.fahrenheit else "°C/h"

    @property
    def native_value(self) -> Any:
        """The value now."""
        return self.entity_description.value(self.pilot, self.place)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """What helps to understand it."""
        more = self.entity_description.more
        return more(self.pilot, self.place) if more else None
