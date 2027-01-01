"""The times given for the meat, on pretend meat that works in another way."""

from __future__ import annotations

from math import exp, floor

import pytest

from custom_components.bbq_pilot.engine.cuts import CUTS, GRILL, HOT, LONG, LOW, Cut
from custom_components.bbq_pilot.engine.meat import (
    Meat,
    State,
    beginning,
    fit,
    forecast,
    pace,
    rest,
    stalled,
    standard,
    step,
)

from .kitchen import Slab, cook, steady, when


def until(readings, time):
    """What was known at that time."""
    return [reading for reading in readings if reading[0] <= time]


def left(core, air, cut, time, target, grill, wrapped=None):
    """The forecast that would have been given at that time."""
    found = fit(
        until(core, time),
        until(air, time) if air else None,
        cut.radius,
        grill,
        wrapped,
        shape=cut.shape,
        kind=cut.kind,
    )
    return forecast(found, target, wrapped=wrapped is not None)


@pytest.mark.parametrize(
    ("key", "grill", "minutes", "damp", "tolerance"),
    [
        ("ribeye", 210, 90, 0.12, 0.10),
        ("picanha", 130, 240, 0.12, 0.10),
        ("roast_beef", 130, 300, 0.10, 0.12),
        ("whole_chicken", 180, 240, 0.12, 0.12),
        ("pulled_pork", 115, 1500, 0.12, 0.15),
        ("brisket", 115, 1500, 0.10, 0.15),
        ("hot_brisket", 150, 900, 0.10, 0.15),
        ("hot_pulled_pork", 150, 900, 0.12, 0.15),
    ],
)
@pytest.mark.parametrize("measured", [True, False], ids=["grill", "no_grill"])
def test_time_left(key, grill, minutes, damp, tolerance, measured) -> None:
    """From halfway on, the time is right within some part of the whole cook."""
    cut = CUTS[key]
    target = next(iter(cut.doneness.values()))
    # Long cooks lose about a third of their weight, short ones much less
    water = 0.3 if cut.style in LONG else 0.13
    core, air = cook(Slab(cut.radius * 2.1, cut.shape, damp=damp, water=water), steady(grill), minutes)
    end = when(core, target)
    assert end
    for part in (0.5, 0.7, 0.9):
        plan = left(core, air if measured else None, cut, end * part, target, grill)
        assert plan.remove_in is not None
        assert plan.earliest <= plan.remove_in <= plan.latest
        if cut.style in LONG and part == 0.5:
            # In the middle of the stall nothing tells when it will end
            assert plan.earliest <= end * (1 - part) <= plan.latest
        else:
            assert plan.remove_in == pytest.approx(end * (1 - part), abs=end * tolerance + 60)


# Hours, from docs/en/times.md
@pytest.mark.parametrize(
    ("key", "least", "most"),
    [
        ("pulled_pork", 10, 16),
        ("brisket", 10, 18),
        ("beef_plate_ribs", 6, 9),
        ("short_ribs", 5, 8),
        ("spare_ribs", 5, 7),
        ("baby_back_ribs", 3, 5),
        ("lamb_shank", 4, 5.5),
        ("hot_pulled_pork", 5, 8),
        ("hot_brisket", 5.5, 9),
        ("smoked_turkey", 3.5, 5),
        ("smoked_chicken", 2, 3),
        ("whole_chicken", 1, 1.4),
        ("turkey", 3, 4),
        ("pork_loin", 1.3, 2.3),
    ],
)
def test_standard_times(key, least, most) -> None:
    """Before any reading, the times are those that are published."""
    cut = CUTS[key]
    curve = standard(cut.radius, cut.shape, cut.kind, cut.grill, next(iter(cut.doneness.values())))
    assert least <= curve[-1][0] / 3600 <= most


def test_long_cooks_stall() -> None:
    """The core spends hours between 65 and 75 degrees."""
    cut = CUTS["pulled_pork"]
    curve = standard(cut.radius, cut.shape, cut.kind, cut.grill, 95)
    assert 2 < (when(curve, 75) - when(curve, 65)) / 3600 < 5


@pytest.mark.parametrize("layer", [8, 12])
def test_probe_far_from_the_core(layer) -> None:
    """It heats up sooner, but the meat won't be ready much sooner."""
    cut = CUTS["pulled_pork"]
    meat = Slab(cut.radius * 2, cut.shape, start=8, water=0.25)
    core, air = [], []
    for minute in range(1500):
        core.append((minute * 60.0, round(meat.layers[layer], 1)))
        air.append((minute * 60.0, 115.0))
        meat.cook(115, 60)
    end = when(core, 95)
    for time in (1800, 3600, 7200):
        plan = left(core, air, cut, time, 95, 115)
        assert plan.earliest <= end - time <= plan.latest
        assert plan.remove_in == pytest.approx(end - time, rel=0.35)


def test_open_lid_does_not_change_the_time_left() -> None:
    """The grill gets back to its temperature by itself."""
    cut = CUTS["brisket"]
    core, air = cook(Slab(cut.radius * 2, cut.shape, water=0.3), steady(115), 240)
    before = left(core, air, cut, 14400, 95, 115).remove_in
    opened = [(time, value - (45 if time > 14000 else 0)) for time, value in air]
    assert left(core, opened, cut, 14400, 95, 115).remove_in == pytest.approx(before, rel=0.1)


def test_wrapping_shortens_the_cook() -> None:
    """Wrapped meat doesn't dry, and gets out of the stall."""
    cut = CUTS["pulled_pork"]

    def lasts(wrap: float | None) -> float:
        return standard(cut.radius, cut.shape, cut.kind, 115, 95, wrap=wrap)[-1][0]

    # Measured on two shoulders: 10 hours instead of 14 (docs/en/times.md)
    assert 0.65 < lasts(68) / lasts(None) < 0.9


@pytest.mark.parametrize("key", ["ribeye", "roast_beef", "leg_of_lamb"])
def test_carryover(key) -> None:
    """Taken off when told, the core ends up close to the target."""
    cut = CUTS[key]
    target = 55.0
    meat = Slab(cut.radius * 2, cut.shape)
    core, air = [], []
    for index in range(1000):
        now = index * 30.0
        core.append((now, meat.core))
        air.append((now, 150.0))
        meat.cook(150, 30)
        if index > 20 and meat.layers[0] > 40:
            found = fit(core, air, cut.radius, 150, shape=cut.shape, kind=cut.kind)
            plan = forecast(found, target, cut.carryover)
            if plan.remove_in is not None and plan.remove_in <= 60:
                break
    assert meat.layers[0] < target - 1.5
    after = rest(found)
    highest = meat.layers[0]
    for _ in range(90):
        meat.cook(22, 60, 7)
        highest = max(highest, meat.layers[0])
    assert highest == pytest.approx(target, abs=5)
    assert after.peak == pytest.approx(highest, abs=5)


def test_tender_meat_reaches_the_target_on_the_grill() -> None:
    """Long cooks, minced meat and fish aren't taken off earlier."""
    for cut in CUTS.values():
        if cut.style == LOW or cut.animal == "fish" or cut.key in ("burger", "sausage"):
            assert cut.carryover == 0, cut.key
        if cut.animal == "poultry":
            assert cut.carryover <= 3, cut.key


def test_cuts() -> None:
    """The table makes sense."""
    for cut in CUTS.values():
        assert 0.005 < cut.radius < 0.1, cut.key
        assert cut.rest[0] <= cut.rest[1], cut.key
        assert all(40 <= value <= 100 for value in cut.doneness.values()), cut.key
        assert max(cut.doneness.values()) < cut.grill, cut.key
        assert cut.shape in (0, 1, 2)
        if cut.style == LOW:
            assert cut.grill <= 140, cut.key
        if cut.style == HOT:
            # The same piece of meat, cooked hotter
            slow = CUTS[cut.key.removeprefix("hot_")]
            assert (cut.size, cut.shape, cut.rest, cut.carryover) == (slow.size, slow.shape, slow.rest, 0)
            assert 135 <= cut.grill <= 165, cut.key
            assert next(iter(cut.doneness.values())) >= next(iter(slow.doneness.values()))
    assert {cut.animal for cut in CUTS.values()} >= {
        "beef",
        "veal",
        "pork",
        "lamb",
        "poultry",
        "game",
        "fish",
    }
    assert sum(cut.style == LOW for cut in CUTS.values()) >= 20
    assert sum(cut.style == GRILL for cut in CUTS.values()) >= 20
    assert min(CUTS["burger"].doneness.values()) >= CUTS["burger"].safe


def test_probe_that_was_in_the_air() -> None:
    """The cook starts when the probe has settled in the cold meat."""
    readings = [(index * 30.0, 4 + 18 * exp(-index / 5)) for index in range(30)]
    readings += [(900 + index * 30.0, 4 + index * 0.1) for index in range(30)]
    assert 15 <= beginning(readings) <= 30


def test_stall() -> None:
    """It is a stall only when it lasts, and where stalls happen."""
    flat = [(index * 60.0, 68 + index * 0.01) for index in range(60)]
    assert stalled(flat)
    assert not stalled(flat[:20])
    assert not stalled([(time, value - 40) for time, value in flat])
    assert not stalled([(time, 60 + time / 300) for time, _ in flat])


def test_pace() -> None:
    """Degrees an hour, and whether they are more or less than before."""

    def line(*rates, start=60.0, digits=1, minutes=40):
        value, result = start, []
        for rate in rates:
            for _ in range(minutes * 2):
                value += rate / 120
                result.append((len(result) * 30.0, floor(value * 10**digits) / 10**digits))
        return result

    for digits in (0, 1):
        now = pace(line(6, 6, digits=digits))
        assert now.rate == pytest.approx(6, abs=1), digits
        assert now.trend == "steady"
    assert pace(line(1, 8)[:110]).trend == "faster"
    assert pace(line(9, 2)[:110]).trend == "slower"
    # A steak: the last five minutes are enough
    quick = pace(line(150, minutes=6))
    assert quick.rate == pytest.approx(150, abs=8)
    # In the stall, also when nothing changes
    assert pace(line(0)).rate == 0
    # Too early to tell, or the probe has just been moved
    assert pace([]) is None
    assert pace(line(6, minutes=10)) is None
    assert pace(line(6), since=1800) is None
    assert pace(line(6), since=9999) is None


def test_too_cold_a_grill() -> None:
    """Without enough heat there is no time to give."""
    core, air = cook(Slab(0.05), lambda _: 60.0, 240)
    plan = left(core, air, CUTS["picanha"], 14400, 90, 60)
    assert plan.remove_in is None
    assert plan.earliest is None


def test_steps_dont_matter() -> None:
    """Long steps give almost the same result as short ones."""
    meat = Meat.usual(0.05)
    states = []
    for length in (15, 120):
        state = State.even(5)
        for _ in range(7200 // length):
            step(meat, state, 120, length)
        states.append(state.core)
    assert states[0] == pytest.approx(states[1], abs=0.7)


def test_own_cut() -> None:
    """A cut that is saved cooks like the one it comes from."""
    for cut in CUTS.values():
        own = Cut.own(cut.saved("Mine", 60, cut.size, 200))
        assert (own.key, own.doneness, own.grill) == ("Mine", {"custom": 60}, 200)
        assert (own.shape, own.radius, own.rest, own.thin) == (cut.shape, cut.radius, cut.rest, cut.thin)
        assert (own.wrap_rest, own.carryover) == (cut.wrap_rest, cut.carryover), cut.key
        assert own.safe >= cut.safe, cut.key


@pytest.mark.parametrize("temperature", [-236.5, -237.3, -238, -242, -330])
def test_impossible_temperature(temperature) -> None:
    """Readings that were moved below any real temperature don't stop the cook."""
    meat = Meat.usual(0.03)
    step(meat, State.even(temperature), 110, 10)
