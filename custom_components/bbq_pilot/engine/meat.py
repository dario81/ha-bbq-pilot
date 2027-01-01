"""How a piece of meat heats up, and when it will be ready.

The meat is flat, a roll or a ball, divided into shells. Heat enters from the surface, travels
towards the core, and part of it is spent drying the surface: that is what makes
long cooks stall. Five numbers describe a piece of meat, and are found by
comparing the model with the readings since the start of the cook:

- rate: how fast heat travels through it (it depends mostly on the size)
- biot: how easily heat enters from the outside
- wet: how much the drying surface cools it
- water: how long the drying goes on
- depth: how far from the core the probe is. A probe that isn't in the middle
  heats up sooner, but the piece as a whole still takes its time

Before the readings can tell, the numbers stay close to what is usual for the cut.
"""

from __future__ import annotations

from bisect import bisect_left, bisect_right
from collections.abc import Sequence
from dataclasses import dataclass, replace
from itertools import pairwise
from math import exp, isfinite, log, sqrt
from statistics import median

SHELLS = 8
DIFFUSIVITY = 1.35e-7  # m²/s, of meat
CONDUCTIVITY = 0.45  # W/(m K), of meat
WRAPPED = 0.02  # What is left of the drying in foil or butcher paper
ROOM = 22.0
LONGEST = 30 * 3600

_EDGES = [index / SHELLS for index in range(SHELLS + 1)]
# For each shape
_VOLUMES = [
    [(outer**size - inner**size) / size for inner, outer in zip(_EDGES, _EDGES[1:], strict=False)]
    for size in (1, 2, 3)
]
_LINKS = [[edge**shape * SHELLS for edge in _EDGES[1:-1]] for shape in (0, 1, 2)]
_HALF = 0.5 / SHELLS

type Reading = tuple[float, float]


@dataclass(frozen=True, slots=True)
class Usual:
    """What to expect from a kind of meat, whatever its size.

    See docs/en/times.md for where the numbers come from.
    """

    surface: float = 20.0  # W/(m² K), from the grill to the meat
    wet: float = 1.5
    water: float = 100.0


USUAL = Usual()
_DEPTH = 0.1  # Few probes are exactly in the middle
_DEEPEST = 0.7


@dataclass(frozen=True, slots=True)
class Meat:
    """The numbers that describe a piece of meat."""

    rate: float
    biot: float
    wet: float
    # Heat that the drying takes in all, as the number of degrees that it would
    # have heated the whole piece
    water: float
    shape: int = 1
    depth: float = 0.0  # Of the probe: 0 in the core, 1 on the surface

    @classmethod
    def usual(cls, radius: float, shape: int = 1, kind: Usual = USUAL) -> Meat:
        """What to expect from the size and the kind of meat."""
        return cls(
            DIFFUSIVITY / radius**2,
            kind.surface * radius / CONDUCTIVITY,
            kind.wet,
            kind.water,
            shape,
        )

    @classmethod
    def of(cls, numbers: Sequence[float], shape: int) -> Meat:
        """From the numbers to look for."""
        return cls(*(exp(value) for value in numbers[:4]), shape, max(0.0, min(_DEEPEST, numbers[4])))

    @property
    def numbers(self) -> list[float]:
        """The numbers to look for: logarithms, and the depth of the probe."""
        return [log(self.rate), log(self.biot), log(self.wet), log(self.water), self.depth]

    def read(self, state: State) -> float:
        """What the probe says, where it is."""
        place = self.depth * SHELLS - 0.5
        if place <= 0:
            return state.shells[0]
        index = int(place)
        inner, outer = state.shells[index : index + 2]
        return inner + (outer - inner) * (place - index)


@dataclass(slots=True)
class State:
    """The temperature of each shell, from the core out, and the water lost."""

    shells: list[float]
    dried: float = 0.0
    surface: float = 0.0

    @classmethod
    def even(cls, temperature: float) -> State:
        """Meat that has the same temperature everywhere."""
        return cls([temperature] * SHELLS, 0.0, temperature)

    def copy(self) -> State:
        """A state that can be changed without changing this one."""
        return State(self.shells[:], self.dried, self.surface)

    @property
    def core(self) -> float:
        """What a probe in the middle reads."""
        return self.shells[0]


COLDEST = -40.0  # No meat is colder: below it the formula stops working


def vapour(temperature: float) -> float:
    """Pressure in kPa of the water vapour on a wet surface."""
    temperature = max(temperature, COLDEST)
    return 0.6108 * exp(17.27 * temperature / (temperature + 237.3))


_DAMP = vapour(38)  # In the air of a grill: from the fire and the meat itself
_DRY = vapour(12)  # In a room


def step(
    meat: Meat, state: State, air: float, seconds: float, wrapped: bool = False, damp: float = _DAMP
) -> None:
    """Move the meat forward in time, in the air at that temperature.

    On cold meat the damp air leaves water instead of taking it, and warms it up.
    """
    # Drying, as a straight line around the last temperature of the surface
    around = max(COLDEST, min(state.surface, 100.0))
    pressure = vapour(around)
    slope = pressure * 17.27 * 237.3 / (around + 237.3) ** 2
    # It fades out when there is little water left
    fade = 1 / (1 + exp(min(50.0, (state.dried / meat.water - 0.8) * 10)))
    wet = meat.wet * fade * (WRAPPED if wrapped else 1.0)
    biot = meat.biot * (1 + wet * slope)
    drive = (air - wet * (pressure - slope * around - damp)) / (1 + wet * slope)
    enter = 1 / (_HALF + 1 / biot)

    # Heat between the shells: solved all together, so that long steps are safe
    scale = meat.rate * seconds
    volumes, links = _VOLUMES[meat.shape], _LINKS[meat.shape]
    shells = state.shells
    above = [0.0] * SHELLS
    value = [0.0] * SHELLS
    before = 0.0
    for index in range(SHELLS):
        lower = scale * before / volumes[index]
        link = links[index] if index < SHELLS - 1 else enter
        upper = scale * link / volumes[index]
        known = shells[index]
        diagonal = 1 + lower + upper
        if index == SHELLS - 1:
            known += upper * drive
            upper = 0.0
        if index:
            diagonal -= lower * above[index - 1]
            known += lower * value[index - 1]
        above[index] = upper / diagonal
        value[index] = known / diagonal
        before = link
    for index in range(SHELLS - 2, -1, -1):
        value[index] += above[index] * value[index + 1]
    state.shells = value

    # The surface sits between the air and the outer shell
    inside = 1 / _HALF
    state.surface = (inside * value[-1] + biot * drive) / (inside + biot)
    if wet:
        lost = wet * max(0.0, vapour(min(state.surface, 100.0)) - damp)
        state.dried += (meat.shape + 1) * scale * meat.biot * lost


def standard(
    radius: float,
    shape: int,
    kind: Usual,
    air: float,
    target: float,
    start: float = 5.0,
    wrap: float | None = None,
) -> tuple[Reading, ...]:
    """The usual curve of the core, before there are any readings.

    `wrap` is the core temperature at which it is wrapped, if it is.
    """
    meat, state = Meat.usual(radius, shape, kind), State.even(start)
    length = min(300.0, max(5.0, 0.0025 / meat.rate))
    curve = [(0.0, start)]
    while curve[-1][1] < target and curve[-1][0] < LONGEST:
        step(meat, state, air, length, wrap is not None and state.core >= wrap)
        curve.append((curve[-1][0] + length, state.core))
    return tuple(curve)


@dataclass(frozen=True, slots=True)
class Fit:
    """The meat that best explains the readings, and how sure that is."""

    meat: Meat
    state: State  # At the last reading
    air: float  # Expected from now on
    begun: float  # Time of the first reading
    risen: float  # Degrees that the core has gone up since then
    time: float  # Of the last reading
    # How much each number, on a logarithmic scale, may be wrong, and together
    spread: tuple[tuple[float, ...], ...]
    # Average distance from the readings
    error: float
    guessed_air: bool


def _grid(readings: Sequence[Reading], start: float, seconds: float, count: int) -> list[float]:
    """Readings at regular times, each one the average since the one before."""
    times = [time for time, _ in readings]
    result = []
    for index in range(count + 1):
        now = start + index * seconds
        first = bisect_right(times, now - seconds)
        last = bisect_right(times, now)
        if last > first and index:
            values = [value for _, value in readings[first:last]]
            result.append(sum(values) / len(values))
            continue
        # None in this step: on the line between the ones around it
        if last == 0:
            result.append(readings[0][1])
        elif last == len(readings):
            result.append(readings[-1][1])
        else:
            (t0, v0), (t1, v1) = readings[last - 1], readings[last]
            result.append(v0 + (v1 - v0) * (now - t0) / (t1 - t0) if t1 > t0 else v1)
    return result


def beginning(core: Sequence[Reading]) -> int:
    """Index of the first reading with the probe settled in the meat.

    A probe that was in the air first cools down to the temperature of the meat.
    """
    limit = core[0][0] + 1200
    lowest = 0
    for index, (time, value) in enumerate(core):
        if time > limit:
            break
        if value < core[lowest][1] - 0.2:
            lowest = index
    return lowest


def _solve(matrix: list[list[float]], known: list[float]) -> list[float]:
    """Solve a small system of equations."""
    size = len(known)
    rows = [[*row, value] for row, value in zip(matrix, known, strict=True)]
    for index in range(size):
        pivot = max(range(index, size), key=lambda row: abs(rows[row][index]))
        rows[index], rows[pivot] = rows[pivot], rows[index]
        for row in range(size):
            if row != index:
                factor = rows[row][index] / rows[index][index]
                rows[row] = [a - factor * b for a, b in zip(rows[row], rows[index], strict=True)]
    return [rows[index][size] / rows[index][index] for index in range(size)]


def ahead(air: Sequence[float], aim: float) -> float:
    """What the grill will be like from now on.

    An open lid doesn't count, and the grill is on its way to where it is aimed.
    """
    lately = median(air)
    return lately + max(-15.0, min(15.0, aim - lately)) / 2


# How far from the usual each number can be, on a logarithmic scale
_USUAL_SPREAD = (0.35, 0.35, 0.35, 0.5, 0.2)
_AIR_SPREAD = 0.12
SETTLES = 240.0  # Seconds for a probe to warm up in another spot
# How fast the core goes up: seconds that are looked at
USUALLY = 1200.0
WHOLE = 2400.0  # With whole degrees
QUICK = 300.0  # When it goes up by at least FAST degrees an hour
FAST = 60.0
FASTER = "faster"
STEADY = "steady"
SLOWER = "slower"

_NOISE = 1.5  # °C that the model can be wrong by, besides the numbers


def fit(
    core: Sequence[Reading],
    air: Sequence[Reading] | None,
    radius: float,
    usual_air: float,
    wrapped: float | None = None,
    guess: Meat | None = None,
    shape: int = 1,
    kind: Usual = USUAL,
    moved: float | None = None,
) -> Fit:
    """Find the numbers of the meat from the readings.

    Without readings of the air, a constant one is found as well.
    `wrapped` is the time when the meat was wrapped, if it was.
    `guess` is the previous result, to get there sooner.
    `moved` is the time when the probe was put in another spot, if it was.
    """
    core = core[beginning(core) :]
    start, now = core[0][0], core[-1][0]
    count = max(1, min(180, int((now - start) // 60)))
    seconds = (now - start) / count
    measured = _grid(core, start, seconds, count)
    known = _grid(air, start, seconds, count) if air else None

    centre = replace(Meat.usual(radius, shape, kind), depth=_DEPTH).numbers
    spread = list(_USUAL_SPREAD)
    numbers = guess.numbers if guess else centre[:]
    if known is None:
        centre.append(log(usual_air))
        spread.append(_AIR_SPREAD)
        numbers.append(log(usual_air))
    if moved is not None and not start < moved < now:
        moved = None
    if moved is not None:
        # How deep it was before is something else to find, always the last number
        centre.append(_DEPTH)
        spread.append(_USUAL_SPREAD[4])
        numbers.append(numbers[4])

    # Readings close to each other say the same thing: up to 45 are compared,
    # and the recent ones count more
    chosen = sorted({round(index * count / 45) for index in range(1, 46)} - {0})
    if moved is not None:
        # Not while it was being moved
        calm = [
            index for index in chosen if not moved - 60 < start + index * seconds < moved + SETTLES + seconds
        ]
        chosen = calm or [count]
    weights = [
        sqrt(min(1.0, 12 / len(chosen))) * (0.4 + 0.6 * exp((index - count) * seconds / 5400)) / _NOISE
        for index in chosen
    ]

    def run(values: list[float]) -> tuple[list[float], State]:
        meat = Meat.of(values, shape)
        fixed = exp(values[5]) if known is None else 0.0
        state = State.even(measured[0])
        before = meat if moved is None else replace(meat, depth=max(0.0, min(_DEEPEST, values[-1])))
        cores = [before.read(state)]
        for index in range(1, count + 1):
            time = start + index * seconds
            step(
                meat,
                state,
                fixed if known is None else known[index],
                seconds,
                wrapped is not None and time > wrapped,
            )
            cores.append((before if moved is not None and time < moved else meat).read(state))
        return cores, state

    def cost(values: list[float], cores: list[float]) -> float:
        total = sum(
            (weight * (cores[index] - measured[index])) ** 2
            for index, weight in zip(chosen, weights, strict=True)
        )
        return total + sum(
            ((value - usual) / width) ** 2 for value, usual, width in zip(values, centre, spread, strict=True)
        )

    size = len(numbers)

    def search(numbers: list[float]) -> tuple[float, list[float], list[float], State, list[list[float]]]:
        """Go downhill from there to the numbers that explain the readings best."""
        cores, state = run(numbers)
        best = cost(numbers, cores)
        damping = 0.01
        matrix: list[list[float]] = []
        for _ in range(8):
            columns = []
            for index in range(size):
                other = numbers[:]
                other[index] += 0.02
                columns.append([(b - a) / 0.02 for a, b in zip(cores, run(other)[0], strict=True)])
            matrix = [
                [
                    sum(
                        weight**2 * columns[row][index] * columns[column][index]
                        for index, weight in zip(chosen, weights, strict=True)
                    )
                    + (1 / spread[row] ** 2 if row == column else 0.0)
                    for column in range(size)
                ]
                for row in range(size)
            ]
            wanted = [
                sum(
                    weight**2 * columns[row][index] * (measured[index] - cores[index])
                    for index, weight in zip(chosen, weights, strict=True)
                )
                + (centre[row] - numbers[row]) / spread[row] ** 2
                for row in range(size)
            ]
            gained = 0.0
            for _ in range(5):
                damped = [
                    [value * (1 + damping) if row == column else value for column, value in enumerate(line)]
                    for row, line in enumerate(matrix)
                ]
                move = [max(-0.6, min(0.6, value)) for value in _solve(damped, wanted)]
                tried = [a + b for a, b in zip(numbers, move, strict=True)]
                for index in (4,) if moved is None else (4, size - 1):
                    tried[index] = max(0.0, min(_DEEPEST, tried[index]))
                tried_cores, tried_state = run(tried)
                tried_cost = cost(tried, tried_cores)
                if isfinite(tried_cost) and tried_cost < best:
                    gained = best - tried_cost
                    numbers, cores, state, best = tried, tried_cores, tried_state, tried_cost
                    damping = max(1e-4, damping / 5)
                    break
                damping *= 6
            if gained < 0.02:
                break
        return best, numbers, cores, state, matrix

    found = search(numbers)
    if found[3].dried > 0.4 * kind.water:
        # Until the drying ends nothing tells how much water there was, and going
        # downhill doesn't find that it has ended: also start from drier meat
        drier = centre[:]
        drier[3] -= 0.45
        found = min(found, search(drier), key=lambda result: result[0])
    _, numbers, cores, state, matrix = found

    inverse = [
        _solve(matrix, [1.0 if row == column else 0.0 for row in range(size)]) for column in range(size)
    ]
    error = sqrt(sum((cores[index] - measured[index]) ** 2 for index in chosen) / len(chosen))
    # What the model still gets wrong is taken from the last readings
    recent = min(count, max(1, round(600 / seconds)))
    if moved is not None:
        recent = max(1, min(recent, int((now - moved - SETTLES) / seconds)))
        # Where it was before doesn't matter from now on
        inverse = [row[:-1] for row in inverse[:-1]]
    shift = sum(measured[-index] - cores[-index] for index in range(1, recent + 1)) / recent
    state.shells = [value + shift for value in state.shells]
    lately = max(1, round(5400 / seconds))
    coming = exp(numbers[5]) if known is None else ahead(known[-lately:], usual_air)
    return Fit(
        Meat.of(numbers, shape),
        state,
        coming,
        start,
        max(measured) - measured[0],
        now,
        tuple(tuple(row) for row in inverse),
        error,
        known is None,
    )


@dataclass(frozen=True, slots=True)
class Rest:
    """What happens to the meat after it is taken off."""

    peak: float
    seconds: float  # Until the peak


def rest(found: Fit, state: State | None = None, room: float = ROOM) -> Rest:
    """How far the core goes on heating up, away from the fire."""
    state = (state or found.state).copy()
    # Still air gives and takes much less heat than a grill
    meat = replace(found.meat, biot=found.meat.biot * 0.45, wet=found.meat.wet * 0.5)
    length = max(20.0, 0.004 / found.meat.rate)
    peak, when = meat.read(state), 0.0
    for index in range(1, 400):
        step(meat, state, room, length, damp=_DRY)
        now = meat.read(state)
        if now > peak:
            peak, when = now, index * length
        elif now < peak - 0.05:
            break
    return Rest(peak, when)


@dataclass(frozen=True, slots=True)
class Forecast:
    """When the meat will be ready. Times are seconds from the last reading."""

    remove_in: float | None  # None: it doesn't get there at this temperature
    remove_at: float  # Core temperature to take it off at
    earliest: float | None
    latest: float | None
    peak: float
    peak_after: float  # Seconds from when it is taken off
    curve: tuple[Reading, ...]  # Of the core, until it is taken off


def _until(
    found: Fit, meat: Meat, air: float, target: float, wrapped: bool, carryover: float
) -> tuple[float | None, list[State], float]:
    """Cook on until the core gets there. Return the time, the states, the step."""
    # Longer steps for slow meat
    length = min(300.0, max(15.0, 0.0025 / meat.rate))
    state = found.state.copy()
    states = [state.copy()]
    now = meat.read(state)
    when: float | None = 0.0 if now >= target else None
    if when is None:
        for index in range(1, int(LONGEST / length)):
            before = now
            step(meat, state, air, length, wrapped)
            states.append(state.copy())
            now = meat.read(state)
            if now >= target:
                part = (target - before) / max(1e-6, now - before)
                when = (index - 1 + min(1.0, max(0.0, part))) * length
                break
            if index > 20 and now - before < length * 0.1 / 3600:
                break  # It has stopped heating up
    if not carryover or when == 0:
        return when, states, length

    # The first moment from which the heat already inside does the rest
    local = replace(found, meat=meat)
    low = next(
        (index for index, state in enumerate(states) if meat.read(state) >= target - carryover),
        len(states),
    )
    high = len(states) - 1
    if low > high or rest(local, states[high]).peak < target:
        return when, states, length
    while low < high:
        middle = (low + high) // 2
        if rest(local, states[middle]).peak >= target:
            high = middle
        else:
            low = middle + 1
    early = high * length
    if when is not None and when <= early:
        return when, states, length
    return early, states[: high + 1], length


def _root(spread: Sequence[Sequence[float]]) -> list[list[float]]:
    """Moves that don't depend on each other, and that together make that spread."""
    size = len(spread)
    moves = [[0.0] * size for _ in range(size)]
    for column in range(size):
        for row in range(column, size):
            left = spread[row][column] - sum(move[row] * move[column] for move in moves[:column])
            if row == column:
                pivot = sqrt(max(left, 1e-9))
                moves[column][row] = pivot
            else:
                moves[column][row] = left / pivot
    return moves


def forecast(found: Fit, target: float, carryover: float = 0.0, wrapped: bool = False) -> Forecast:
    """When to take the meat off, so that it reaches the target.

    `carryover` is how many degrees early it can be taken off at most.
    """
    remove_in, states, length = _until(found, found.meat, found.air, target, wrapped, carryover)
    last = states[-1] if remove_in is None else states[min(len(states) - 1, round(remove_in / length))]
    after = rest(found, last)
    curve = tuple((index * length, found.meat.read(state)) for index, state in enumerate(states))

    # The same, moving the numbers by as much as they may be wrong
    earliest = latest = None
    if remove_in is not None:
        base = [*found.meat.numbers, log(max(1.0, found.air))]  # It can be freezing
        changes = []
        for column in _root(found.spread):
            values = [a + b for a, b in zip(base, [*column, 0.0], strict=False)]
            moved = _until(
                found,
                Meat.of(values, found.meat.shape),
                exp(values[5]),
                target,
                wrapped,
                carryover,
            )[0]
            # It may even stop heating up: that counts, but not as if it took days
            changes.append((remove_in * 3 if moved is None else moved) - remove_in)
        # The fire doesn't stay the same, and neither does the meat
        changes.append(remove_in * 0.12 + (found.time - found.begun) * 0.04 + 60)
        width = 1.3 * sqrt(sum(value**2 for value in changes))
        # A cook can last much longer than expected, but not end before now
        more = 1 + width / max(remove_in, 1.0)
        earliest = remove_in / more
        latest = min(float(LONGEST), remove_in * more)
    return Forecast(remove_in, found.meat.read(last), earliest, latest, after.peak, after.seconds, curve)


def stalled(core: Sequence[Reading], found: Fit | None = None) -> bool:
    """Whether the core has almost stopped where long cooks usually do."""
    now, value = core[-1]
    if not 55 <= value <= 85:
        return False
    recent = [reading for reading in core if reading[0] >= now - 2400]
    if recent[-1][0] - recent[0][0] < 1800:
        return False
    return slope(recent) * 3600 < 3.0


def slope(readings: Sequence[Reading]) -> float:
    """Degrees per second of the line through the readings."""
    count = len(readings)
    middle = sum(time for time, _ in readings) / count
    mean = sum(value for _, value in readings) / count
    below = sum((time - middle) ** 2 for time, _ in readings)
    if not below:
        return 0.0
    return sum((time - middle) * (value - mean) for time, value in readings) / below


@dataclass(frozen=True, slots=True)
class Pace:
    """How fast the core is going up."""

    rate: float  # Degrees an hour
    trend: str | None  # Compared with a while ago, when that is known


def _line(core: Sequence[Reading], end: float, length: float, since: float) -> float | None:
    """Degrees an hour in this long before `end`, unless too little of it was measured."""
    first = bisect_left(core, max(end - length, since), key=lambda reading: reading[0])
    last = bisect_right(core, end, key=lambda reading: reading[0])
    recent = core[first:last]
    if len(recent) < 5 or recent[-1][0] - recent[0][0] < length * 0.75:
        return None
    return slope(recent) * 3600


def pace(core: Sequence[Reading], since: float = 0.0) -> Pace | None:
    """How fast the core goes up now, and whether that is changing.

    Readings before `since` don't count: the probe was somewhere else.
    """
    if not core:
        return None
    now = core[-1][0]
    first = bisect_left(core, max(now - WHOLE, since), key=lambda reading: reading[0])
    values = sorted({value for _, value in core[first:]})
    if not values:
        return None
    # Thermometers with whole degrees go up in steps: it takes longer to see how fast
    whole = all(b - a > 0.45 for a, b in pairwise(values)) and (len(values) > 1 or values[0] % 1 == 0)
    length = WHOLE if whole else USUALLY
    quick = _line(core, now, QUICK, since)
    if quick is not None and abs(quick) >= FAST:
        length = QUICK
    rate = _line(core, now, length, since)
    if rate is None:
        return None
    before = _line(core, now - length, length, since)
    if before is None:
        return Pace(rate, None)
    change = rate - before
    if abs(change) < max(1.5, 0.25 * max(abs(rate), abs(before))):
        return Pace(rate, STEADY)
    return Pace(rate, FASTER if change > 0 else SLOWER)
