"""How the temperature of a grill moves, and how to set the vents of a charcoal one.

Air makes the fire. The fire follows the air slowly, and the temperature follows
the fire. A Kalman filter keeps track of four things that can't be measured:

- the temperature without the noise of the probe
- the fire: how many degrees above the outside it would take the grill to
- the strength: how many degrees fully open vents are worth on this grill
- the drift: what the vents don't explain (wind, charcoal burning out)

The strength is learnt when the vents are moved, and is kept for the next cook.

Grills with knobs, or with a thermostat, only differ in what their setting is
worth, and in how fast they are. The advice for them is in `controls`.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from math import exp, sqrt

STEP = 60.0
SILENCE = 4 * 3600.0  # Seconds without readings after which the fire is another one
HORIZON = 60  # Minutes to look ahead
LOOK = 30  # Minutes ahead that are told

# Which vent follows the temperature, while the other one stays where it is
BOTTOM, TOP, BOTH = "bottom", "top", "both"


@dataclass(frozen=True, slots=True)
class Strategy:
    """A way to use the two vents."""

    regulate: str
    still: float | None = None  # Where the other vent stays


STRATEGIES = {
    # The bottom vent moves by a hair, the top one is a quarter open
    "bottom": Strategy(BOTTOM, 0.25),
    # The same with the top one open: smoke never stagnates
    "bottom_open": Strategy(BOTTOM, 1.0),
    # What Weber suggests
    "weber": Strategy(TOP, 1.0),
    # Whichever helps most
    "both": Strategy(BOTH),
}
USUAL = "bottom"

# Half the opening gives much more than half the heat. With this curve a kettle
# gets as hot as Weber says with the top vent fully open, half, a quarter and an
# eighth open, and as those who cook on it say with the bottom one barely open.
CURVE = 0.55


# What can be done about the temperature
VENTS, BURNERS, THERMOSTAT, NOTHING = "vents", "burners", "thermostat", "nothing"


@dataclass(frozen=True, slots=True)
class Grill:
    """A grill, and how it answers."""

    key: str
    # Positions that are easy to set by hand, from closed (0) to open (1)
    bottom: tuple[float, ...]
    top: tuple[float, ...]
    # How much air passes by the open bottom vent, compared to the top one
    bottom_size: float
    # Air that gets in with everything closed, compared to everything open
    leak: float
    # Degrees above the outside with everything open, in a low and slow setup
    strength: float
    # Seconds that the fire takes to follow the air, and the grill the fire
    fire_time: float
    grill_time: float
    control: str = VENTS

    @property
    def known(self) -> tuple[float, float]:
        """The strength before any cook, and how far off it can be."""
        return self.strength, max(12.0, self.strength * 0.25)


# Below a quarter a hair is worth ten degrees, above it hardly anything
_BOTTOM = (0.0, 1 / 16, 3 / 32, 1 / 8, 5 / 32, 3 / 16, 7 / 32, 1 / 4, 5 / 16, 3 / 8, 1 / 2, 3 / 4, 1.0)
_TOP = (0.0, 1 / 8, 3 / 16, 1 / 4, 3 / 8, 1 / 2, 5 / 8, 3 / 4, 7 / 8, 1.0)

GRILLS: dict[str, Grill] = {
    grill.key: grill
    for grill in (
        Grill("weber_master_touch", _BOTTOM, _TOP, 1.3, 0.05, 230, 1500, 420),
        Grill("kettle", _BOTTOM, _TOP, 1.2, 0.06, 230, 1500, 420),
        Grill("smoker", _BOTTOM, _TOP[3:], 1.0, 0.04, 185, 1800, 900),
        Grill(
            "kamado",
            (0.0, 0.05, 0.1, 0.15, 0.2, 0.35, 0.5, 1.0),
            (0.0, 0.05, 0.1, 0.15, 0.2, 0.35, 0.5, 1.0),
            1.2,
            0.02,
            340,
            1500,
            1500,
        ),
        # All the burners on high, with the lid closed
        Grill("gas", (), (), 1, 0, 290, 120, 360, BURNERS),
        # They look after themselves: the strength is how much hotter the grate
        # is than what they are set to
        Grill("pellet", (), (), 1, 0, 0, 0, 900, THERMOSTAT),
        Grill("electric", (), (), 1, 0, 0, 0, 700, THERMOSTAT),
        Grill("fan", (), (), 1, 0, 0, 0, 1200, THERMOSTAT),
        # Offset smokers and everything else: only followed
        Grill("other", (), (), 1, 0, 0, 0, 1200, NOTHING),
    )
}


@dataclass(frozen=True, slots=True)
class Vents:
    """How open the two vents are, from 0 to 1."""

    bottom: float
    top: float

    @property
    def values(self) -> tuple[float, ...]:
        """The positions, in order."""
        return (self.bottom, self.top)


@dataclass(frozen=True, slots=True)
class Burners:
    """How far each knob is turned, from the lowest flame to 1. Off is 0."""

    values: tuple[float, ...]


@dataclass(frozen=True, slots=True)
class Setpoint:
    """The temperature that a grill with a thermostat is set to."""

    degrees: float

    @property
    def values(self) -> tuple[float, ...]:
        """It alone."""
        return (self.degrees,)


@dataclass(frozen=True, slots=True)
class Untouched:
    """Nothing that can be told."""

    values: tuple[float, ...] = ()


type Setting = Vents | Burners | Setpoint | Untouched

LOWEST = 0.33  # Heat of the lowest flame, compared to the highest one
LOSSES = 0.6  # Twice the gas isn't twice as hot: more heat gets lost


def setting(grill: Grill, values: Sequence[float]) -> Setting:
    """The setting of this grill, from its numbers."""
    if grill.control == VENTS:
        return Vents(*values)
    if grill.control == BURNERS:
        return Burners(tuple(values))
    return Setpoint(*values) if grill.control == THERMOSTAT else Untouched()


def flames(burners: Burners) -> float:
    """Heat of the burners, compared to all of them on high."""
    heat = [LOWEST + (1 - LOWEST) * turn if turn else 0.0 for turn in burners.values]
    return (sum(heat) / len(heat)) ** LOSSES if heat else 0.0


def airflow(grill: Grill, vents: Vents) -> float:
    """Heat that the air through the grill makes, compared to everything open.

    It has to pass both vents, so the most closed one decides.
    """
    bottom = max(1e-3, vents.bottom * grill.bottom_size)
    top = max(1e-3, vents.top)
    through = 1 / sqrt(1 / bottom**2 + 1 / top**2)
    most = 1 / sqrt(1 / grill.bottom_size**2 + 1)
    return grill.leak + (1 - grill.leak) * (through / most) ** CURVE


type _Matrix = list[list[float]]


def _times(a: _Matrix, b: _Matrix) -> _Matrix:
    return [
        [sum(x * y for x, y in zip(row, column, strict=True)) for column in zip(*b, strict=True)] for row in a
    ]


# How the charcoal is laid: all together, or in a line that burns from one end
PILE, SNAKE = "pile", "snake"
CHARCOAL = (PILE, SNAKE)

TEMPERATURE, FIRE, STRENGTH, DRIFT = range(4)


@dataclass(slots=True)
class Pit:
    """What is known about the grill at this moment."""

    grill: Grill
    vents: Setting
    outside: float = 15.0
    # Strength found in the cooks before, and how far off it can be
    learnt: tuple[float, float] | None = None
    strategy: str = USUAL
    charcoal: str = PILE  # How it is laid
    time: float | None = None
    begun: float = 0.0
    aim: float = 0.0  # The temperature that is wanted
    values: list[float] = field(default_factory=list)
    spread: _Matrix = field(default_factory=list)
    lid: float | None = None  # Since when the lid seems open
    moved: float | None = None  # When the vents were last moved
    opened: bool = False  # Whether that let in more air
    warmth: float = 0.0  # Temperature at that moment
    # What the grill could reach with everything open, every five minutes
    best: list[tuple[float, float]] = field(default_factory=list)
    path: list[tuple[float, float]] = field(default_factory=list)  # The temperature, as often
    lowest: float = 0.0  # Temperature reached with the lid open
    recent: list[tuple[float, float]] = field(default_factory=list)  # Readings
    closed: float | None = None  # When it was closed again
    starving: float | None = None  # Since when the charcoal seems not enough

    def begin(self, time: float, temperature: float) -> None:
        """Start from the first reading."""
        if self.time is not None and self.time - self.begun > 3600:
            strength, sure = self.strength
        else:
            strength, sure = self.learnt or self.grill.known
        start = temperature - self.outside
        self.time = self.begun = time
        self.lid = self.starving = None
        self.best, self.path = [], []
        self.recent = [(time, temperature)]
        self.values = [temperature, max(start, 0.0), strength, 0.0]
        widths = (3.0, 40.0, sure, 20.0)
        self.spread = [
            [width**2 if row == column else 0.0 for column in range(4)] for row, width in enumerate(widths)
        ]

    @property
    def temperature(self) -> float:
        """Temperature without the noise of the probe."""
        return self.values[TEMPERATURE]

    @property
    def strength(self) -> tuple[float, float]:
        """What fully open vents are worth, and how far that can be off."""
        return self.values[STRENGTH], sqrt(self.spread[STRENGTH][STRENGTH])

    def heat(self, vents: Setting) -> float:
        """What this setting is worth, compared to the strength."""
        return flames(vents) if isinstance(vents, Burners) else airflow(self.grill, vents)

    def _transition(self, vents: Setting, seconds: float) -> _Matrix:
        """How the four values follow from the ones before."""
        fire = 1 - exp(-seconds / self.grill.fire_time)
        body = 1 - exp(-seconds / self.grill.grill_time)
        return [
            [1 - body, body, 0.0, 0.0],
            [0.0, 1 - fire, fire * self.heat(vents), fire],
            [0.0, 0.0, 1.0, 0.0],
            [0.0, 0.0, 0.0, 1.0],
        ]

    def _advance(self, values: list[float], vents: Setting, seconds: float) -> list[float]:
        moved = [
            sum(a * b for a, b in zip(row, values, strict=True)) for row in self._transition(vents, seconds)
        ]
        # The transition is for degrees above the outside
        body = 1 - exp(-seconds / self.grill.grill_time)
        moved[TEMPERATURE] += body * self.outside
        return moved

    def move(self, time: float, vents: Setting) -> None:
        """The vents, or the knobs, were moved."""
        if vents != self.vents:
            self.opened = self.heat(vents) > self.heat(self.vents)
            self.vents = vents
            self.moved = time
            self.warmth = self.values[TEMPERATURE] if self.values else 0.0

    def correct(self, vents: Setting) -> None:
        """The vents weren't where they were thought to be: nothing was moved.

        The fire doesn't change. What does is how much of it is due to the vents.
        """
        if vents == self.vents:
            return
        before, self.vents = self.vents, vents
        if self.time is None:
            return
        level = self.values[STRENGTH] * self.heat(before) + self.values[DRIFT]
        # How well this explains the same fire, and which value is the least sure
        weights = (self.heat(vents), 1.0)
        wrong = level - self.values[STRENGTH] * weights[0] - self.values[DRIFT]
        column = [
            sum(
                self.spread[row][index] * weight
                for index, weight in zip((STRENGTH, DRIFT), weights, strict=True)
            )
            for row in (STRENGTH, DRIFT)
        ]
        total = sum(value * weight for value, weight in zip(column, weights, strict=True))
        for index, value in zip((STRENGTH, DRIFT), column, strict=True):
            self.values[index] += value / total * wrong
        # What was learnt with the wrong position is worth less
        self.spread[DRIFT][DRIFT] += 100.0
        self.best, self.starving = [], None

    def shift(self, step: float) -> None:
        """Other probes are used from now on, that read higher or lower."""
        if self.time is None:
            return
        for index in (TEMPERATURE, FIRE, DRIFT):  # The fire is seen through the probe too
            self.values[index] += step
        self.warmth += step
        self.lowest += step
        self.best = [(when, value + step) for when, value in self.best]
        self.path = [(when, value + step) for when, value in self.path]
        self.recent = [(when, value + step) for when, value in self.recent]

    def read(self, time: float, temperature: float) -> None:
        """Take in a reading of the probe."""
        if self.time is None or time - self.time > SILENCE:
            self.begin(time, temperature)  # After so long nothing is left of that fire
            return
        while self.time < time - 1:
            seconds = min(STEP, time - self.time)
            matrix = self._transition(self.vents, seconds)
            self.values = self._advance(self.values, self.vents, seconds)
            self.spread = _times(
                _times(matrix, self.spread),
                [list(row) for row in zip(*matrix, strict=True)],
            )
            part = seconds / 60
            for index, noise in enumerate((0.15, 1.2, 0.05, 1.1)):
                self.spread[index][index] += noise**2 * part
            self.time += seconds

        expected = self.values[TEMPERATURE]
        self.recent = [
            *((when, value) for when, value in self.recent if time - when <= 240),
            (time, temperature),
        ]
        if self.lid is None and temperature > expected + 30:
            # No fire is that fast: the probe was somewhere else until now
            self.begin(time, temperature)
            return
        # Being wrong isn't enough: with an open lid the readings do fall
        drop = max(12.0, 0.1 * (expected - self.outside))
        falls = temperature < max(value for _, value in self.recent) - 0.7 * drop
        if self.lid is None and falls and temperature < self._floor(expected) - drop:
            self.lid = time
            self.lowest = temperature
        if self.lid is not None:
            # Cold air tells nothing about the fire. Wait until it warms up again.
            self.lowest = min(self.lowest, temperature)
            back = temperature > self.lowest + 0.6 * max(10.0, expected - self.lowest)
            if not back and time - self.lid < 1500:
                return
            self.lid = None
            self.closed = time
            # What the grill can reach isn't known for a while
            self.best = []
            self.spread[TEMPERATURE][TEMPERATURE] += 100.0

        # Compare with the reading, and correct everything that goes with it
        noise = 1.5**2
        column = [row[TEMPERATURE] for row in self.spread]
        total = column[TEMPERATURE] + noise
        wrong = max(-15.0, min(15.0, temperature - expected))
        gain = [value / total for value in column]
        self.values = [value + part * wrong for value, part in zip(self.values, gain, strict=True)]
        top = self.spread[TEMPERATURE][:]
        self.spread = [
            [value - gain[row] * top[index] for index, value in enumerate(line)]
            for row, line in enumerate(self.spread)
        ]
        self.values[STRENGTH] = max(0.4 * self.grill.strength, self.values[STRENGTH])
        self._mind_charcoal(time)

    def _mind_charcoal(self, time: float) -> None:
        """Notice when the charcoal is not enough."""
        starving = self._starves()
        if not starving:
            self.starving = None
        elif self.starving is None:
            self.starving = time
        if not self.best or time - self.best[-1][0] >= 300:
            self.best = [*self.best[-11:], (time, self.settles(Vents(1.0, 1.0)))]
            self.path = [*self.path[-3:], (time, self.values[TEMPERATURE])]

    @property
    def regulate(self) -> str:
        """Which vent follows the temperature."""
        return STRATEGIES[self.strategy].regulate

    @property
    def still(self) -> float | None:
        """Where the other vent has to stay."""
        if (place := STRATEGIES[self.strategy].still) is None:
            return None
        steps = self.grill.top if self.regulate == BOTTOM else self.grill.bottom
        return min(steps, key=lambda step: abs(step - place))

    @property
    def widest(self) -> Vents:
        """As open as they get, without touching the vent that stays still."""
        return Vents(1.0, max(self.vents.top, 0.25) if self.regulate == BOTTOM else 1.0)

    def _floor(self, expected: float) -> float:
        """The lowest that it can be with the lid closed."""
        return expected

    def _starves(self) -> bool:
        """Whether it cools down although it gets air."""
        now = self.values[TEMPERATURE]
        known = self.time is not None and self.time - self.begun > 3600
        recent = self.closed is not None and self.time is not None and self.time - self.closed < 2400
        if not known or recent or not self.aim:
            return False
        if len(self.path) > 2 and now > self.path[-3][1] + 1.5:
            return False  # A fire that is dying doesn't warm it up
        snake = self.charcoal == SNAKE
        # A snake that gets cold needs air first, from both vents
        most = Vents(1.0, 1.0) if snake else self.widest
        air = airflow(self.grill, self.vents) / airflow(self.grill, most)
        ahead = self.ahead(HORIZON)[-1]
        # Almost everything is open, and it isn't enough
        stuck = air > 0.85 and max(now, ahead) < self.aim - 4 and ahead < now + 3
        weakens = self.weakens()
        if snake:
            return stuck  # It burns a little at a time, for hours: slow changes tell nothing
        # More air was given, and it goes on cooling down
        useless = (
            self.opened
            and self.moved is not None
            and self.time is not None
            and self.time - self.moved > 600
            and now < min(self.warmth - 3, self.aim - 4)
            and weakens > 30
        )
        # In an hour not even everything open would be enough
        fading = weakens > 25 and self.settles(most) - weakens < self.aim and now < self.aim + 4
        # In the first hours the grill is still being learnt, and seems to change
        sure = self.time is not None and self.time - self.begun > 7200
        return stuck or (sure and (useless or fading))

    def weakens(self) -> float:
        """How many degrees per hour the grill is losing for good."""
        if len(self.best) < 9:
            return 0.0
        half = len(self.best) // 2
        first, last = self.best[:half], self.best[-half:]
        hours = (last[0][0] - first[0][0]) / 3600
        return (sum(v for _, v in first) - sum(v for _, v in last)) / half / hours

    def ahead(self, minutes: int, vents: Setting | None = None) -> list[float]:
        """The temperature in each of the next minutes, with these vents."""
        now, fire, strength, drift = self.values
        (cools, warms, *_), (_, keeps, *_), *_ = self._transition(vents or self.vents, STEP)
        level = strength * self.heat(vents or self.vents) + drift
        result = []
        for _ in range(minutes):
            now = cools * now + warms * (fire + self.outside)
            fire = keeps * fire + (1 - keeps) * level
            result.append(now)
        return result

    def settles(self, vents: Setting | None = None) -> float:
        """Where the temperature would stop with these vents."""
        level = self.values[STRENGTH] * self.heat(vents or self.vents) + self.values[DRIFT]
        return self.outside + max(0.0, level)


@dataclass(frozen=True, slots=True)
class Advice:
    """What to do now, and why."""

    # hold, close, open, wait, lid, heating, fuel (it needs charcoal),
    # hot (it has too much, and the vents can't help),
    # change (put both vents as the strategy wants).
    # Without vents: raise, lower, out (the flame or the fuel is over), and
    # low, high when nothing can be set
    action: str
    vents: Setting  # Where to put them: the present ones when there's nothing to do
    now: float
    soon: float  # In half an hour, touching nothing
    then: float  # In half an hour, following the advice
    leaves_in: int | None  # Minutes until it leaves the range, touching nothing
    curve: tuple[float, ...]  # The next minutes, touching nothing
    fits: bool  # Whether the strategy can keep this target with one vent


SETTLE = 600.0  # Seconds of readings before the first advice, while still cold
HURRY = 180.0  # The same, when it is almost there
BACK = 3600.0  # Seconds in which moving the vents back is a sign of nerves
PATIENCE = 900.0  # Seconds to wait after moving the vents


# How much better the next hour has to be to move the bottom vent, and the top one
EFFORT = {BOTTOM: (6.0, 60.0), TOP: (60.0, 6.0), BOTH: (20.0, 6.0)}


def _positions(grill: Grill, now: Vents, wide: bool) -> Sequence[Vents]:
    """The positions that can be advised: one vent at a time, not too far.

    What counts isn't how far the lever goes, but how much the heat changes.
    """
    air = airflow(grill, now)

    def near(moves: list[Vents], which: str) -> list[Vents]:
        value = getattr(now, which)
        below = [move for move in moves if getattr(move, which) < value - 0.02]
        above = [move for move in moves if getattr(move, which) > value + 0.02]
        return [
            move
            for move in moves
            if move in below[-1:] + above[:1] or abs(airflow(grill, move) - air) <= (0.35 if wide else 0.12)
            if move != now
        ]

    # A fire without air dies, and a closed top vent makes bitter smoke
    least_top = 0.0 if wide else 0.125
    return near([Vents(now.bottom, top) for top in grill.top if top >= least_top], "top") + near(
        [Vents(bottom, now.top) for bottom in grill.bottom if bottom > 0], "bottom"
    )


def _range(pit: Pit, still: float) -> list[Vents]:
    """All the positions of the vent that is regulated, with the other one there."""
    if pit.regulate == BOTTOM:
        return [Vents(step, still) for step in pit.grill.bottom if step > 0]
    return [Vents(still, step) for step in pit.grill.top if step >= 0.125]


def _enough(pit: Pit, target: float, slack: float, still: float) -> bool:
    """Whether the vent that is regulated can do it alone, with the other one there."""
    least, *_, most = _range(pit, still)
    return pit.settles(least) <= target + slack and pit.settles(most) >= target - slack


def _change(pit: Pit, target: float, band: float, curve: Sequence[float]) -> Vents | None:
    """Where to put both vents, when the still one isn't where the strategy wants it."""
    still = pit.still
    known = pit.time - pit.begun
    place = pit.vents.top if pit.regulate == BOTTOM else pit.vents.bottom
    if still is None or abs(place - still) < 0.02 or known < HURRY:
        return None
    # While it heats up it needs all the air, and for hot cooks one vent isn't enough
    if max(pit.temperature, *curve) < target - band or not _enough(pit, target, band / 2, still):
        return None

    def away(vents: Vents) -> float:
        late = pit.ahead(HORIZON, vents)[9:]
        return sum((value - target) ** 2 for value in late) / len(late)

    return min(_range(pit, still), key=away)


def advise(pit: Pit, target: float, band: float = 8.0) -> Advice:
    """How to set the vents so that the temperature stays in the range."""
    if pit.time is None:
        raise ValueError("There are no readings yet")
    pit.aim = target
    curve = pit.ahead(HORIZON)
    now = pit.temperature
    soon = curve[LOOK - 1]

    def cost(path: Sequence[float], moved: Vents) -> float:
        """How far from the target the next hour is."""
        late = path[9:]
        away = sum((value - target) ** 2 * (1.4 if value > target else 1.0) for value in late) / len(late)
        # One vent follows the temperature. The other one only when that isn't enough
        bottom, top = EFFORT[pit.regulate]
        effort = bottom * (moved.bottom != pit.vents.bottom) + top * (moved.top != pit.vents.top)
        if effort and pit.moved is not None and pit.time - pit.moved < BACK:
            more = airflow(pit.grill, moved) > airflow(pit.grill, pit.vents)
            effort += 35.0 if more != pit.opened else 0.0
        return away + effort

    outside = [index + 1 for index, value in enumerate(curve) if abs(value - target) > band]
    leaves = outside[0] if outside and abs(now - target) <= band else None

    fits = pit.still is None or _enough(pit, target, band / 2, pit.still)

    def answer(action: str, vents: Vents | None = None) -> Advice:
        then = pit.ahead(LOOK, vents)[-1] if vents else soon
        return Advice(action, vents or pit.vents, now, soon, then, leaves, tuple(curve), fits)

    if pit.lid is not None:
        return answer("lid")

    far = max(abs(value - target) for value in curve[9:])
    urgent = far > 3 * band or max(curve[:20]) > target + 2.5 * band
    options = _positions(pit.grill, pit.vents, urgent and max(curve) > target + 2.5 * band)
    place = pit.vents.top if pit.regulate == BOTTOM else pit.vents.bottom
    alone = pit.regulate != BOTH and _enough(pit, target, band * 0.75, place)
    if alone:
        still = "top" if pit.regulate == BOTTOM else "bottom"
        options = [move for move in options if getattr(move, still) == place]
    paths = {vents: pit.ahead(HORIZON, vents) for vents in options}
    best = min(options, key=lambda vents: cost(paths[vents], vents))
    holding = cost(curve, pit.vents)

    starves = pit.starving is not None and pit.time - pit.starving >= 600 and now < target + band
    if not starves and (change := _change(pit, target, band, curve)):
        return answer("change", change)
    if far <= band:
        return answer("hold")
    # The first minutes don't tell enough
    known = pit.time - pit.begun
    if now < target + band and known < (SETTLE if now < target - 25 else HURRY):
        return answer("heating" if now < target - band else "hold")
    # Not enough lit charcoal: more air isn't going to help, or not for long
    if starves:
        more = Vents(max(pit.vents.bottom, 0.5), pit.widest.top)
        meager = airflow(pit.grill, pit.vents) < 0.85 * airflow(pit.grill, more)
        return answer("fuel", more if meager else None)
    settled = abs(curve[-1] - target) > band and abs(curve[-1] - now) < band
    if cost(paths[best], best) > holding * 0.85 and settled and not alone:
        # One vent isn't enough: look for a new position of both
        both = [
            Vents(bottom, top)
            for bottom in pit.grill.bottom
            for top in pit.grill.top
            if bottom > 0 and top >= 0.125
        ]
        paths |= {vents: pit.ahead(HORIZON, vents) for vents in both}
        best = min(both, key=lambda vents: cost(paths[vents], vents))
        if cost(paths[best], best) > holding * 0.85 and curve[-1] > target + band:
            return answer("hot")
    if cost(paths[best], best) > holding * 0.85:
        # On its way already
        return answer("heating" if now < target - band and curve[-1] > now + 4 else "hold")
    if pit.closed is not None and pit.time - pit.closed < PATIENCE and now < target + band:
        # The heat is coming back by itself
        return answer("wait")
    if pit.moved is not None and pit.time - pit.moved < PATIENCE and not urgent:
        return answer("wait")
    opens = airflow(pit.grill, best) > airflow(pit.grill, pit.vents)
    return answer("open" if opens else "close", best)


def carry_on(pit: Pit, strength: float, sure: float) -> tuple[float, float]:
    """What to remember of this cook for the next one."""
    value, width = pit.strength
    weight = 1 / width**2
    before = 1 / sure**2
    mean = (value * weight + strength * before) / (weight + before)
    # Every cook is a bit different: it is never completely sure
    return mean, max(6.0 if pit.grill.control == THERMOSTAT else 12.0, sqrt(1 / (weight + before)) * 1.2)


__all__ = [
    "BURNERS",
    "GRILLS",
    "NOTHING",
    "STRATEGIES",
    "THERMOSTAT",
    "USUAL",
    "VENTS",
    "Advice",
    "Burners",
    "Grill",
    "Pit",
    "Setpoint",
    "Setting",
    "Vents",
    "advise",
    "airflow",
    "carry_on",
    "setting",
]
