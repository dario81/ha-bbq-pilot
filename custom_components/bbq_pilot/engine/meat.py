"""How a piece of meat heats up, and when it will be ready.

The meat is flat, a roll or a ball, divided into shells. Heat enters from the surface, travels
towards the core, and part of it is spent drying the surface: that is what makes
long cooks stall. Four numbers describe a piece of meat, and are found by
comparing the model with the readings since the start of the cook:

- rate: how fast heat travels through it (it depends mostly on the size)
- biot: how easily heat enters from the outside
- wet: how much the drying surface cools it
- water: how long the drying goes on

Before the readings can tell, the numbers stay close to what is usual for the cut.
"""

from __future__ import annotations

from bisect import bisect_right
from collections.abc import Sequence
from dataclasses import dataclass, replace
from math import exp, isfinite, log, sqrt

SHELLS = 8
DIFFUSIVITY = 1.35e-7  # m²/s, of meat
CONDUCTIVITY = 0.45  # W/(m K), of meat
SURFACE = 20.0  # W/(m² K), from the air of a closed grill to the meat
USUAL_WET = 1.8
USUAL_WATER = 100.0
WRAPPED = 0.08  # What is left of the drying in foil or butcher paper
ROOM = 22.0

_EDGES = [index / SHELLS for index in range(SHELLS + 1)]
# For each shape
_VOLUMES = [
    [
        (outer**size - inner**size) / size
        for inner, outer in zip(_EDGES, _EDGES[1:], strict=False)
    ]
    for size in (1, 2, 3)
]
_LINKS = [[edge**shape * SHELLS for edge in _EDGES[1:-1]] for shape in (0, 1, 2)]
_HALF = 0.5 / SHELLS

type Reading = tuple[float, float]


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

    @classmethod
    def usual(cls, radius: float, shape: int = 1) -> Meat:
        """What to expect from the size alone."""
        return cls(
            DIFFUSIVITY / radius**2,
            SURFACE * radius / CONDUCTIVITY,
            USUAL_WET,
            USUAL_WATER,
            shape,
        )

    @classmethod
    def of(cls, numbers: Sequence[float], shape: int) -> Meat:
        """From the logarithms of the numbers."""
        return cls(*(exp(value) for value in numbers[:4]), shape)

    @property
    def numbers(self) -> list[float]:
        """The logarithms of the numbers."""
        return [log(self.rate), log(self.biot), log(self.wet), log(self.water)]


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


def vapour(temperature: float) -> float:
    """Pressure in kPa of the water vapour on a wet surface."""
    return 0.6108 * exp(17.27 * temperature / (temperature + 237.3))


_AIR = vapour(12)  # Already in the air


def step(
    meat: Meat, state: State, air: float, seconds: float, wrapped: bool = False
) -> None:
    """Move the meat forward in time, in the air at that temperature."""
    # Drying, as a straight line around the last temperature of the surface
    around = min(state.surface, 100.0)
    pressure = vapour(around)
    slope = pressure * 17.27 * 237.3 / (around + 237.3) ** 2
    # It fades out when there is little water left
    fade = 1 / (1 + exp(min(50.0, (state.dried / meat.water - 0.8) * 10)))
    wet = meat.wet * fade * (WRAPPED if wrapped else 1.0)
    if pressure <= _AIR:
        wet = 0.0
    biot = meat.biot * (1 + wet * slope)
    drive = (air - wet * (pressure - slope * around - _AIR)) / (1 + wet * slope)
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
        lost = wet * max(0.0, vapour(min(state.surface, 100.0)) - _AIR)
        state.dried += (meat.shape + 1) * scale * meat.biot * lost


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


def _grid(
    readings: Sequence[Reading], start: float, seconds: float, count: int
) -> list[float]:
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
                rows[row] = [
                    a - factor * b for a, b in zip(rows[row], rows[index], strict=True)
                ]
    return [rows[index][size] / rows[index][index] for index in range(size)]


# How far from the usual each number can be, on a logarithmic scale
_USUAL_SPREAD = (0.35, 0.35, 0.6, 0.4)
_AIR_SPREAD = 0.12
_NOISE = 0.6  # °C that the model can be wrong by, besides the numbers


def fit(
    core: Sequence[Reading],
    air: Sequence[Reading] | None,
    radius: float,
    usual_air: float,
    wrapped: float | None = None,
    guess: Meat | None = None,
    shape: int = 1,
) -> Fit:
    """Find the numbers of the meat from the readings.

    Without readings of the air, a constant one is found as well.
    `wrapped` is the time when the meat was wrapped, if it was.
    `guess` is the previous result, to get there sooner.
    """
    core = core[beginning(core) :]
    start, now = core[0][0], core[-1][0]
    count = max(1, min(180, int((now - start) // 60)))
    seconds = (now - start) / count
    measured = _grid(core, start, seconds, count)
    known = _grid(air, start, seconds, count) if air else None

    centre = Meat.usual(radius, shape).numbers
    spread = list(_USUAL_SPREAD)
    numbers = guess.numbers if guess else centre[:]
    if known is None:
        centre.append(log(usual_air))
        spread.append(_AIR_SPREAD)
        numbers.append(log(usual_air))

    # Readings close to each other say the same thing: up to 45 are compared,
    # and the recent ones count more
    chosen = sorted({round(index * count / 45) for index in range(1, 46)} - {0})
    weights = [
        sqrt(min(1.0, 12 / len(chosen)))
        * (0.4 + 0.6 * exp((index - count) * seconds / 5400))
        / _NOISE
        for index in chosen
    ]

    def run(values: list[float]) -> tuple[list[float], State]:
        meat = Meat.of(values, shape)
        fixed = exp(values[4]) if known is None else 0.0
        state = State.even(measured[0])
        cores = [state.core]
        for index in range(1, count + 1):
            time = start + index * seconds
            step(
                meat,
                state,
                fixed if known is None else known[index],
                seconds,
                wrapped is not None and time > wrapped,
            )
            cores.append(state.core)
        return cores, state

    def cost(values: list[float], cores: list[float]) -> float:
        total = sum(
            (weight * (cores[index] - measured[index])) ** 2
            for index, weight in zip(chosen, weights, strict=True)
        )
        return total + sum(
            ((value - usual) / width) ** 2
            for value, usual, width in zip(values, centre, spread, strict=True)
        )

    size = len(numbers)
    cores, state = run(numbers)
    best = cost(numbers, cores)
    damping = 0.01
    matrix: list[list[float]] = []
    for _ in range(8):
        columns = []
        for index in range(size):
            moved = numbers[:]
            moved[index] += 0.02
            columns.append(
                [(b - a) / 0.02 for a, b in zip(cores, run(moved)[0], strict=True)]
            )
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
                [
                    value * (1 + damping) if row == column else value
                    for column, value in enumerate(line)
                ]
                for row, line in enumerate(matrix)
            ]
            move = [max(-0.6, min(0.6, value)) for value in _solve(damped, wanted)]
            tried = [a + b for a, b in zip(numbers, move, strict=True)]
            tried_cores, tried_state = run(tried)
            tried_cost = cost(tried, tried_cores)
            if isfinite(tried_cost) and tried_cost < best:
                gained = best - tried_cost
                numbers, cores, state, best = (
                    tried,
                    tried_cores,
                    tried_state,
                    tried_cost,
                )
                damping = max(1e-4, damping / 5)
                break
            damping *= 6
        if gained < 0.02:
            break

    inverse = [
        _solve(matrix, [1.0 if row == column else 0.0 for row in range(size)])
        for column in range(size)
    ]
    error = sqrt(
        sum((cores[index] - measured[index]) ** 2 for index in chosen) / len(chosen)
    )
    # What the model still gets wrong is taken from the last readings
    recent = min(count, max(1, round(600 / seconds)))
    shift = (
        sum(measured[-index] - cores[-index] for index in range(1, recent + 1)) / recent
    )
    state.shells = [value + shift for value in state.shells]
    if known is None:
        ahead = exp(numbers[4])
    else:
        latest = known[-max(1, round(1200 / seconds)) :]
        ahead = sum(latest) / len(latest)
    return Fit(
        Meat.of(numbers, shape),
        state,
        ahead,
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
    peak, when = state.core, 0.0
    for index in range(1, 400):
        step(meat, state, room, length)
        if state.core > peak:
            peak, when = state.core, index * length
        elif state.core < peak - 0.05:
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


LONGEST = 30 * 3600


def _until(
    found: Fit, meat: Meat, air: float, target: float, wrapped: bool, carryover: float
) -> tuple[float | None, list[State], float]:
    """Cook on until the core gets there. Return the time, the states, the step."""
    # Longer steps for slow meat
    length = min(300.0, max(15.0, 0.0025 / meat.rate))
    state = found.state.copy()
    states = [state.copy()]
    when: float | None = 0.0 if state.core >= target else None
    if when is None:
        for index in range(1, int(LONGEST / length)):
            before = state.core
            step(meat, state, air, length, wrapped)
            states.append(state.copy())
            if state.core >= target:
                part = (target - before) / max(1e-6, state.core - before)
                when = (index - 1 + min(1.0, max(0.0, part))) * length
                break
            if index > 20 and state.core - before < length * 0.1 / 3600:
                break  # It has stopped heating up
    if not carryover or when == 0:
        return when, states, length

    # The first moment from which the heat already inside does the rest
    local = replace(found, meat=meat)
    low = next(
        (
            index
            for index, state in enumerate(states)
            if state.core >= target - carryover
        ),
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


def forecast(
    found: Fit, target: float, carryover: float = 0.0, wrapped: bool = False
) -> Forecast:
    """When to take the meat off, so that it reaches the target.

    `carryover` is how many degrees early it can be taken off at most.
    """
    remove_in, states, length = _until(
        found, found.meat, found.air, target, wrapped, carryover
    )
    last = (
        states[-1]
        if remove_in is None
        else states[min(len(states) - 1, round(remove_in / length))]
    )
    after = rest(found, last)
    curve = tuple((index * length, state.core) for index, state in enumerate(states))

    # The same, moving one number at a time by as much as it may be wrong
    earliest = latest = None
    if remove_in is not None:
        base = found.meat.numbers
        size = len(found.spread)
        changes = []
        for index in range(size):
            width = sqrt(max(0.0, found.spread[index][index])) or 1e-3
            values = [*base, log(found.air)]
            # The numbers move together: the others follow this one
            for other in range(size):
                values[other] += found.spread[index][other] / width / sqrt(size)
            moved = _until(
                found,
                Meat.of(values, found.meat.shape),
                exp(values[4]),
                target,
                wrapped,
                carryover,
            )[0]
            changes.append((LONGEST if moved is None else moved) - remove_in)
        # The fire doesn't stay the same, and neither does the meat
        changes.append(remove_in * 0.12 + (found.time - found.begun) * 0.04 + 60)
        width = sqrt(sum(value**2 for value in changes))
        earliest = max(0.0, remove_in - 1.3 * width)
        latest = min(float(LONGEST), remove_in + 1.3 * width)
    return Forecast(
        remove_in, last.core, earliest, latest, after.peak, after.seconds, curve
    )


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
