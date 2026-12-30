"""Grills without vents: with knobs, with a thermostat, or with nothing to set.

- Gas is followed like charcoal, only faster: the knobs are the air.
- A grill with a thermostat looks after itself. What can be wrong is its own
  probe, far from the food: once it is steady, the difference is what to correct.
- For the others there is only the forecast, from how it is going.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from math import exp
from typing import Any

from . import pit as charcoal
from .pit import (
    BURNERS,
    HORIZON,
    LOOK,
    NOTHING,
    STRENGTH,
    THERMOSTAT,
    VENTS,
    Advice,
    Burners,
    Grill,
    Pit,
    Setpoint,
    Setting,
)

# Knobs: off, the lowest flame, then as far as it is turned
TURNS = (0.0, 0.05, 0.125, 0.25, 0.375, 0.5, 0.625, 0.75, 0.875, 1.0)
LEAST, MOST, NOTCH = 60, 320, 5  # Degrees of a thermostat
FAR = 25.0  # Degrees that a thermostat is corrected at most in one go

TRAIL = 1800.0  # Seconds that are remembered
OPEN_LONG = 600.0  # Seconds after which it isn't only an open lid
GONE = 20.0  # Degrees lost, and missing, when the flame may be out
SHUT = 900.0  # Seconds in which the heat comes back after closing the lid
STEADY = 1200.0  # Seconds without changes to trust what a thermostat does
LIGHT, TURN = 45.0, 8.0  # How much better it has to be to light a burner, or to turn it


@dataclass(slots=True)
class _Fuelled(Pit):
    """A grill that goes cold when the flame is out."""

    trail: list[tuple[float, float]] = field(default_factory=list)  # Readings
    out: float | None = None  # The coldest since the flame seems out

    def begin(self, time: float, temperature: float) -> None:
        """Start from the first reading."""
        Pit.begin(self, time, temperature)
        self.trail = []

    def _mind_charcoal(self, time: float) -> None:
        """There is none."""

    def _mind_flame(self, time: float, temperature: float) -> None:
        """Notice when it goes cold by itself."""
        self.trail = [*((when, was) for when, was in self.trail if time - when <= TRAIL), (time, temperature)]
        if self.out is not None:
            self.out = min(self.out, temperature)
            if temperature > self.out + 10 or temperature > self.aim - 10:
                self.out = None
            return
        turned_down = self.moved is not None and not self.opened and time - self.moved < 2400
        if turned_down or not self.aim or temperature > self.aim - GONE:
            return
        lately = [value for when, value in self.trail if time - when <= 240]
        falling = lately[-1] <= min(lately) + 2 and lately[-1] < lately[0] - 1
        lost = max(value for _, value in self.trail) - temperature > GONE
        waited = self.lid is None or time - self.lid > OPEN_LONG
        shut = self.closed is not None and time - self.closed < 300
        if lost and falling and waited and not shut:
            self.out = temperature

    def shift(self, step: float) -> None:
        """Other probes are used from now on, that read higher or lower."""
        Pit.shift(self, step)
        self.trail = [(when, value + step) for when, value in self.trail]


@dataclass(slots=True)
class Gas(_Fuelled):
    """A grill with burners."""

    leap: float = 0.0  # Heat that the last move gave or took

    def move(self, time: float, vents: Setting) -> None:
        """The knobs were turned."""
        if vents != self.vents:
            self.leap = self.heat(vents) - self.heat(self.vents)
        Pit.move(self, time, vents)

    def read(self, time: float, temperature: float) -> None:
        """Take in a reading of the probe."""
        Pit.read(self, time, temperature)
        # The box warms up in two steps, and at first it seems stronger than it is
        usual = self.grill.strength
        self.values[STRENGTH] = max(0.6 * usual, min(1.4 * usual, self.values[STRENGTH]))
        self._mind_flame(time, temperature)

    def ahead(self, minutes: int, vents: Setting | None = None) -> list[float]:
        """The temperature in each of the next minutes. Without fire it gets as cold as outside."""
        return [max(self.outside, value) for value in Pit.ahead(self, minutes, vents)]

    def _floor(self, expected: float) -> float:
        # It cools down fast when it is turned down: that isn't the lid
        if self.moved is not None and not self.opened and self.time - self.moved < 900:
            return -999.0
        return expected


@dataclass(slots=True)
class Follower(_Fuelled):
    """A grill that looks after itself. The strength is how far off its probe is."""

    slope: float = 0.0  # Degrees per second
    sure: float = 12.0
    apart: float = 0.0  # Strength: what the grate has more than the thermostat

    def begin(self, time: float, temperature: float) -> None:
        """Start from the first reading."""
        _Fuelled.begin(self, time, temperature)
        self.apart, self.sure = self.learnt or self.grill.known
        self.slope = 0.0

    @property
    def strength(self) -> tuple[float, float]:
        """How much hotter the grate is, and how far off that can be."""
        return self.apart, self.sure

    def heat(self, vents: Setting) -> float:
        """The temperature that it is set to."""
        return vents.degrees if isinstance(vents, Setpoint) else 0.0

    def shift(self, step: float) -> None:
        """Other probes are used from now on, that read higher or lower."""
        _Fuelled.shift(self, step)
        self.apart += step

    def read(self, time: float, temperature: float) -> None:
        """Take in a reading of the probe."""
        if self.time is None:
            self.begin(time, temperature)
            self._mind_flame(time, temperature)
            return
        seconds = max(1.0, time - self.time)
        self.time = time
        before = [value for when, value in self.trail if time - when <= 240]
        drop = max(12.0, 0.1 * (self.temperature - self.outside))
        # Coming back from too much heat isn't the lid
        if self.lid is None and before and temperature < min(max(before), self.aim or 999.0) - drop:
            self.lid = time
            self.lowest = temperature
        self._mind_flame(time, temperature)
        if self.lid is not None:
            self.lowest = min(self.lowest, temperature)
            back = temperature > self.lowest + 0.6 * max(10.0, self.temperature - self.lowest)
            if not back and time - self.lid < 1500:
                return
            self.lid = None
            self.closed = time
            self.values[0], self.slope = temperature, 0.0
        # The level and its slope, without the noise
        quick, slow = 1 - exp(-seconds / 90), 1 - exp(-seconds / 300)
        level = self.values[0] + self.slope * seconds
        level += quick * (temperature - level)
        self.slope += slow * ((level - self.values[0]) / seconds - self.slope)
        self.values[0] = level
        self._learn(time)

    def _learn(self, time: float) -> None:
        """Once it is steady, see how far it is from what it is set to."""
        if (mean := self.steady(time)) is not None and isinstance(self.vents, Setpoint):
            self.apart = mean - self.vents.degrees
            self.sure = 4.0

    def steady(self, time: float) -> float | None:
        """The mean temperature, if nothing has been happening for a while."""
        since = max(self.begun, self.moved or 0.0, (self.closed or 0.0) - 300)
        if self.lid is not None or self.out is not None or time - since < STEADY + 600:
            return None
        lately = [(when, value) for when, value in self.trail if time - when <= STEADY]
        half = len(lately) // 2
        if half < 5:
            return None
        first = sum(value for _, value in lately[:half]) / half
        last = sum(value for _, value in lately[-half:]) / half
        return (first + last) / 2 if abs(last - first) < 4 else None

    def ahead(self, minutes: int, vents: Setting | None = None) -> list[float]:
        """The temperature in each of the next minutes, with this setting."""
        now, took = self.values[0], self.grill.grill_time
        setting = vents or self.vents
        if self.out is None and isinstance(setting, Setpoint):
            goal = max(self.outside, setting.degrees + self.apart)
            return [goal + (now - goal) * exp(-60 * minute / took) for minute in range(1, minutes + 1)]
        # It goes on like this, less and less
        return [
            max(self.outside, now + self.slope * took * (1 - exp(-60 * minute / took)))
            for minute in range(1, minutes + 1)
        ]

    def settles(self, vents: Setting | None = None) -> float:
        """Where the temperature would stop."""
        return self.ahead(HORIZON * 4, vents)[-1]


def make_pit(grill: Grill, setting: Setting, outside: float, **options: Any) -> Pit:
    """What follows this kind of grill."""
    kind = {VENTS: Pit, BURNERS: Gas}.get(grill.control, Follower)
    return kind(grill, setting, outside, **options)


def _knobs(now: Burners, target: float) -> dict[Setting, float]:
    """Where the knobs can go, and how much of a bother each way is."""
    result: dict[Setting, float] = {}
    lit = sum(1 for turn in now.values if turn)

    def add(values: tuple[float, ...]) -> None:
        if not any(values) or values == now.values:
            return
        same = all(bool(a) == bool(b) for a, b in zip(values, now.values, strict=True))
        moved = sum(a != b for a, b in zip(values, now.values, strict=True))
        # Food cooks slowly next to the flame: the fewer burners the better
        extra = 6.0 * max(0, sum(1 for turn in values if turn) - lit) if target < 160 else 0.0
        effort = (TURN if same else LIGHT) + 3.0 * (moved - 1) + extra
        setting = Burners(values)
        result[setting] = min(effort, result.get(setting, effort))

    for index in range(len(now.values)):
        for turn in TURNS:
            add((*now.values[:index], turn, *now.values[index + 1 :]))
    # Those that stay lit are the ones that are, all alike
    order = sorted(range(len(now.values)), key=lambda index: (not now.values[index], index))
    for count in range(1, len(order) + 1):
        for turn in TURNS[1:]:
            add(tuple(turn if index in order[:count] else 0.0 for index in range(len(order))))
    return result


def _gas(pit: Gas, target: float, band: float, curve: list[float]) -> tuple[str, Setting | None]:
    now = pit.temperature
    # While it warms up it needs all the heat, until just before it gets there
    if now < target - band and target - band < curve[-1] and curve[4] < target:
        return "heating", None

    # What it has been doing counts more than the forecast
    lately = [value for when, value in pit.trail if pit.time - when <= 1200]
    if len(lately) > 10 and max(abs(value - target) for value in lately) <= band + 2:
        half = len(lately) // 2
        if abs(sum(lately[:half]) / half - sum(lately[-half:]) / half) < 3:
            return "hold", None

    def cost(path: list[float]) -> float:
        late = path[9:]
        return sum((value - target) ** 2 for value in late) / len(late)

    # The last move was too much: go back by half of it at most
    back = pit.moved is not None and pit.time - pit.moved < 3600 and abs(now - target) < 4 * band

    def fair(setting: Setting) -> bool:
        change = pit.heat(setting) - pit.heat(pit.vents)
        return not back or change * pit.leap >= 0 or abs(change) <= max(0.04, 0.55 * abs(pit.leap))

    costs = {
        setting: cost(pit.ahead(HORIZON, setting)) + effort
        for setting, effort in _knobs(pit.vents, target).items()
        if fair(setting)
    }
    best = min(costs, key=costs.__getitem__, default=pit.vents)
    if best == pit.vents or costs[best] > 0.85 * cost(curve):
        if min(now, curve[-1]) > target + band:
            return "hot", None
        return ("low" if curve[-1] < target - band and now < target else "hold"), None
    if pit.moved is not None:
        hurry = now > target + 2.5 * band and curve[4] > now
        if pit.time - pit.moved < (300 if hurry else 900):
            return "wait", None
    return ("raise" if pit.heat(best) > pit.heat(pit.vents) else "lower"), best


def _thermostat(pit: Follower, target: float, band: float) -> tuple[str, Setting | None]:
    now, degrees = pit.temperature, pit.vents.degrees
    wanted = target - pit.apart
    known = pit.sure < 12.0  # From this cook, or from those before
    step = max(-FAR, min(FAR, wanted - degrees)) if known and abs(degrees - target) < 60 else wanted - degrees
    best = Setpoint(float(max(LEAST, min(MOST, NOTCH * round((degrees + step) / NOTCH)))))
    if abs(degrees + pit.apart - target) > max(NOTCH * 0.8, band / 2) and best != pit.vents:
        return ("raise" if best.degrees > degrees else "lower"), best
    if abs(now - target) <= band:
        return "hold", None
    resting = pit.moved is None or pit.time - pit.moved > 3600
    if resting and pit.steady(pit.time) is not None:
        return ("low" if now < target else "high"), None  # It is at the end of its scale
    return ("heating" if now < target else "wait"), None


def _nothing(pit: Follower, target: float, band: float, curve: list[float]) -> tuple[str, Setting | None]:
    now, soon = pit.temperature, curve[LOOK - 1]
    if now < target - band and (soon > now + 4 or pit.time - pit.begun < 300):
        return "heating", None
    if soon > target + band:
        return "high", None
    return ("low" if soon < target - band else "hold"), None


def advise(pit: Pit, target: float, band: float = 8.0) -> Advice:
    """What to do so that the temperature stays in the range."""
    control = pit.grill.control
    if control == VENTS:
        return charcoal.advise(pit, target, band)
    if pit.time is None:
        raise ValueError("There are no readings yet")
    pit.aim = target
    curve = pit.ahead(HORIZON)
    now, soon = pit.temperature, curve[LOOK - 1]
    outside = [index + 1 for index, value in enumerate(curve) if abs(value - target) > band]
    leaves = outside[0] if outside and abs(now - target) <= band else None
    setting: Setting | None = None
    if pit.out is not None:
        # Nobody knows what feeds the ones that can't be set
        action = "low" if control == NOTHING else "out"
    elif pit.lid is not None:
        action = "lid"
    elif pit.closed is not None and pit.time - pit.closed < SHUT and now < target - band:
        action = "wait"  # The heat is coming back by itself
    elif control == BURNERS:
        calm = max(abs(value - target) for value in curve[9:]) <= band
        action, setting = ("hold", None) if calm else _gas(pit, target, band, curve)
    elif control == THERMOSTAT:
        action, setting = _thermostat(pit, target, band)
    else:
        action, setting = _nothing(pit, target, band, curve)
    then = pit.ahead(LOOK, setting)[-1] if setting else soon
    return Advice(action, setting or pit.vents, now, soon, then, leaves, tuple(curve), True)
