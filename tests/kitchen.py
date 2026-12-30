"""Pretend meat and a pretend grill, to try the calculations on.

They work in another way than the calculations do: the meat is a slab or a roll
made of fine layers, water leaves it from under the crust, and the grill burns
real charcoal. Agreeing with them is therefore not a given.
"""

from __future__ import annotations

from math import exp, sqrt
from random import Random


def vapour(temperature: float) -> float:
    """Pressure in kPa over a wet surface (Antoine)."""
    return 0.133322 * 10 ** (8.07131 - 1730.63 / (233.426 + temperature))


class Slab:
    """A piece of meat: flat (shape 0), a roll (1) or a ball (2)."""

    LAYERS = 24

    def __init__(
        self,
        thickness: float,
        shape: int = 0,
        start: float = 5.0,
        water: float = 0.13,
        damp: float = 0.12,
        seed: int = 1,
    ) -> None:
        self.half = thickness / 2
        self.shape = shape
        self.layers = [start] * self.LAYERS
        self.water = water  # Part of its weight that can dry
        self.damp = damp  # How much of the surface behaves like open water
        self.lost = 0.0
        self.wrapped = False
        self.random = Random(seed)

    def cook(self, air: float, seconds: float, surface: float = 17.0) -> None:
        """Move forward in time, with short steps."""
        width = self.half / self.LAYERS
        length = min(seconds, 0.25 * width**2 / 1.4e-7)
        count = max(1, round(seconds / length))
        length = seconds / count
        edges = [(index / self.LAYERS) ** self.shape for index in range(self.LAYERS + 1)]
        for _ in range(count):
            old = self.layers
            outside = old[-1]
            # Heat in W/m²: warm air and hot metal around, minus the drying
            heat = surface * (air - outside) + 0.7 * 5.67e-8 * ((air + 273) ** 4 - (outside + 273) ** 4) * 0.5
            left = max(0.0, 1 - self.lost / self.water)
            damp = self.damp * (0.05 if self.wrapped else 1) * min(1.0, left * 2)
            drying = damp * surface * 15.5 * max(0.0, vapour(min(outside, 100)) - 1.6)
            volume = sum((edges[i] + edges[i + 1]) / 2 for i in range(self.LAYERS)) * width
            self.lost += drying * length / 2.3e6 / (1050 * volume)
            new = []
            for index, value in enumerate(old):
                # Conductivity 0.47, heat capacity 3.35 MJ/(m³ K): fat melts around 40°
                capacity = 3.35e6 * (1 + 0.25 * exp(-(((value - 42) / 9) ** 2)))
                inward = 0.47 * (value - old[index - 1]) / width * edges[index] if index else 0.0
                outward = (
                    0.47 * (old[index + 1] - value) / width * edges[index + 1]
                    if index < self.LAYERS - 1
                    else (heat - drying) * edges[-1]
                )
                size = (edges[index] + edges[index + 1]) / 2 * width
                new.append(value + (outward - inward) * length / (capacity * size))
            self.layers = new

    @property
    def core(self) -> float:
        """What a real probe reads, to a tenth of a degree."""
        return round(self.layers[0] + self.random.gauss(0, 0.08), 1)


def cook(meat: Slab, air, minutes: int, every: int = 30, wrap: float | None = None):
    """Cook for some time. `air` gives the temperature at a time in seconds."""
    noise = Random(7)
    core, around = [], []
    for index in range(int(minutes * 60 / every) + 1):
        now = float(index * every)
        warm = air(now)
        core.append((now, meat.core))
        around.append((now, round(warm + noise.gauss(0, 1.0), 1)))
        if wrap is not None and meat.layers[0] >= wrap:
            meat.wrapped = True
        meat.cook(warm, every)
    return core, around


def when(readings, target: float) -> float | None:
    """The time when a temperature was reached."""
    return next((time for time, value in readings if value >= target), None)


def steady(temperature: float, swing: float = 6.0):
    """A grill that goes slowly up and down."""
    return lambda now: (
        temperature
        + swing * exp(-now / 1e9) * (1 if int(now / 1500) % 2 else -1) * min(1.0, sqrt((now % 1500) / 600))
    )


# So that it gets as hot as Weber says for each position of the top vent, and as
# forums say for a bottom vent that is barely open
PULL, CURVE = 10.2, 0.45


class Kettle:
    """A kettle grill with charcoal that burns down."""

    def __init__(
        self,
        outside: float = 12.0,
        strength: float = 1.0,
        wind: float = 0.0,
        charcoal: float = 3.0,
        seed: int = 1,
    ) -> None:
        self.outside = outside
        self.air = outside
        self.steel = outside
        self.burning = 0.25  # kg/h
        self.charcoal = charcoal  # kg
        self.strength = strength
        self.wind = wind
        self.bottom = self.top = 1.0
        self.lid = 0.0  # Seconds that it stays open
        self.gust = 0.0
        self.random = Random(seed)

    def run(self, seconds: float) -> None:
        """Move forward in time, a few seconds at a time."""
        for _ in range(round(seconds / 5)):
            self.gust += -self.gust * 5 / 900 + self.random.gauss(0, 1) * sqrt(10 / 900)
            b, t = 0.0004 + self.bottom * 0.011, (0.0004 + self.top * 0.009) * 0.8
            area = 1 / sqrt(1 / b**2 + 1 / t**2)
            warm = max(1.0, self.air - self.outside)
            draught = sqrt(warm / (self.air + 273)) * (1 + self.wind * (0.4 + 0.3 * self.gust))
            wanted = PULL * area**CURVE * draught * self.strength * (4 if self.lid > 0 else 1) ** 0.5
            wanted = min(wanted, 1.2) * min(1.0, self.charcoal / 0.5)
            pace = 1500 if wanted > self.burning else 1900
            self.burning += (wanted - self.burning) * 5 / pace
            self.charcoal = max(0.0, self.charcoal - self.burning * 5 / 3600)
            heat = self.burning * 29e6 / 3600 * 0.55  # W
            swap = 22 * (self.air - self.steel)
            loss = (90 if self.lid > 0 else 1.6 * (1 + 0.4 * self.wind)) * (self.air - self.outside)
            self.air += (heat * 0.6 - swap - loss) * 5 / 3000
            out = (9.5 * (1 + 0.5 * self.wind)) * (self.steel - self.outside)
            out += 0.9 * 5.67e-8 * 1.1 * ((self.steel + 273) ** 4 - (self.outside + 273) ** 4) * 0.6
            self.steel += (heat * 0.4 + swap - out) * 5 / 6500
            self.lid = max(0.0, self.lid - 5)

    @property
    def reading(self) -> float:
        """What a probe on the grate reads."""
        return round(self.air + self.random.gauss(0, 0.8), 1)


class GasGrill:
    """Burners under a metal box: heat gets lost faster and faster as it warms up."""

    def __init__(
        self, burners: int = 3, outside: float = 15.0, power: float = 1.0, wind: float = 0.0, seed: int = 1
    ) -> None:
        self.knobs = [0.0] * burners
        self.outside = self.air = self.steel = outside
        self.power = 3600.0 * power  # W for each burner on high
        self.wind = wind
        self.lid = 0.0
        self.gas = True
        self.random = Random(seed)

    def run(self, seconds: float) -> None:
        """Move forward in time."""
        for _ in range(round(seconds / 5)):
            heat = sum(self.power * (0.28 + 0.72 * knob**1.2) for knob in self.knobs if knob) * self.gas
            warm = self.air - self.outside
            # Hot gas leaves from the back, more of it as it gets hotter
            lost = warm * (7 + 0.035 * max(0.0, warm)) * (1 + 0.6 * self.wind)
            lost += 60 * warm if self.lid > 0 else 0
            swap = 25 * (self.air - self.steel)
            self.air += (heat * 0.75 - lost - swap) * 5 / 3000
            self.steel += (heat * 0.25 + swap - 6 * (1 + self.wind) * (self.steel - self.outside)) * 5 / 9000
            self.lid = max(0.0, self.lid - 5)

    @property
    def reading(self) -> float:
        """What a probe on the grate reads."""
        return round(self.air + self.random.gauss(0, 0.8), 1)


class PelletGrill:
    """It holds its own probe at the temperature it is set to, more or less."""

    def __init__(self, outside: float = 15.0, off: float = 0.0, gain: float = 1.0, seed: int = 1) -> None:
        self.set = 110.0
        self.outside = self.air = self.fire = outside
        self.off, self.gain = off, gain  # What its own probe gets wrong
        self.sum = 0.0
        self.pellets = True
        self.lid = 0.0
        self.random = Random(seed)

    def run(self, seconds: float) -> None:
        """Move forward in time."""
        for _ in range(round(seconds / 5)):
            own = self.outside + (self.air - self.outside) * self.gain + self.off
            wrong = self.set - own
            self.sum = max(0.0, min(1.0, self.sum + wrong * 5 / 40000))
            feed = max(0.08, min(1.0, wrong / 40 + self.sum)) * self.pellets
            self.fire += ((self.outside + 330 * feed) - self.fire) * 5 / 240
            self.air += (self.fire - self.air) * 5 / 500
            self.air -= (self.air - self.outside) * 5 / 60 if self.lid > 0 else 0
            self.lid = max(0.0, self.lid - 5)

    @property
    def reading(self) -> float:
        """What a probe on the grate reads."""
        return round(self.air + self.random.gauss(0, 0.8), 1)
