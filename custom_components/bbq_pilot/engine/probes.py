"""Whether a probe can be believed.

A core can't change by many degrees in half a minute, and neither can a grill
with its lid closed. A reading that does so is held until the next ones say the
same. A probe that keeps jumping has a bad cable, a bad plug or water inside.
"""

from __future__ import annotations

from dataclasses import dataclass, field

LONG = 3600.0  # Seconds for which a jump is remembered
TOO_MANY = 4  # A reading that comes and goes counts 2, a step that lasts 1
HELD = 6  # Readings after which anything is believed


@dataclass(frozen=True, slots=True)
class Limits:
    """How fast something can change, and how many readings confirm a jump."""

    slack: float  # Degrees
    pace: float  # Degrees a minute
    needs: int
    air: bool = False


AIR = Limits(6.0, 8.0, 2, True)
# Gas and pellets heat up in a few minutes
FAST_AIR = Limits(9.0, 45.0, 2, True)


def core_limits(radius: float) -> Limits:
    """Thin meat gets hot sooner. The radius is in metres."""
    return Limits(3.0, max(1.0, min(10.0, 1.5 * (0.03 / radius) ** 2)), 3)


@dataclass(slots=True)
class Check:
    """What is known about a probe."""

    since: float  # When it got its job
    heard: float | None = None  # Last reading, believed or not
    past: list[tuple[float, float]] = field(default_factory=list)  # Believed
    held: list[tuple[float, float]] = field(default_factory=list)
    jumps: list[tuple[float, int]] = field(default_factory=list)
    fell: float | None = None  # When it went down all at once
    stepped: bool = False  # The last reading confirmed a jump
    faulty: bool = False

    def believe(self, time: float, value: float) -> None:
        """Take a reading as good."""
        self.heard = time
        self.held = []
        self.stepped = False
        self.past = [*((when, was) for when, was in self.past if time - when <= 300), (time, value)]

    def steady(self, time: float) -> bool:
        """Whether nothing happened around it in the last minutes."""
        if self.held:
            return False  # Something may be happening right now
        near = [value for when, value in self.past if time - when <= 180]
        return len(near) > 2 and max(near) - min(near) < 5

    def take(self, time: float, value: float, limits: Limits, alone: bool = True) -> bool:
        """Say if a reading can be used.

        `alone` is false when another probe next to it saw nothing.
        """
        self.age(time)
        if not self.past:
            self.believe(time, value)
            return True
        when, before = self.past[-1]
        air = limits.air
        if abs(value - before) <= limits.slack + limits.pace * (time - when) / 60:
            if self.held:
                # Opening the lid for a moment can do it too, but only downwards
                dip = air and alone and self.held[-1][1] < before
                self._jump(time, 1 if dip else 2)
            self.believe(time, value)
            return True
        self.heard = time
        self.held.append((time, value))
        last = self.held[-limits.needs :]
        sure = len(last) == limits.needs and len({now > before for _, now in last}) == 1
        if sure and not air:
            sure = all(
                abs(b - a) <= limits.slack + limits.pace * (then - first) / 60
                for (first, a), (then, b) in zip(last, last[1:], strict=False)
            )
        if not sure and len(self.held) < HELD:
            return False
        if not air:
            self._jump(time, 1)  # Perhaps it was moved
        elif not alone:
            self._jump(time, 2)
        elif value < before:
            self.fell = time  # The lid
        elif self.fell is None or time - self.fell > 1200:
            self._jump(time, 1)
        self.believe(time, value)
        self.stepped = True
        return True

    def _jump(self, time: float, weight: int) -> None:
        self.jumps.append((time, weight))
        if sum(count for _, count in self.jumps) >= TOO_MANY:
            self.faulty = True

    def forgive(self, since: float) -> None:
        """Forget the jumps since then: somebody moved the probe."""
        self.jumps = [jump for jump in self.jumps if jump[0] < since]
        self.faulty = self.faulty and sum(count for _, count in self.jumps) >= TOO_MANY

    def age(self, time: float) -> None:
        """Forget old jumps. After an hour without any it is good again."""
        self.jumps = [jump for jump in self.jumps if time - jump[0] <= LONG]
        if not self.jumps:
            self.faulty = False
