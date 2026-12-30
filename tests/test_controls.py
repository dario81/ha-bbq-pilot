"""The advice for gas, pellets and everything else, on pretend grills."""

from __future__ import annotations

import pytest

from custom_components.bbq_pilot.engine.controls import advise, make_pit
from custom_components.bbq_pilot.engine.pit import GRILLS, carry_on, setting

from .kitchen import GasGrill, PelletGrill


def cook(kind, grill, values, target=110.0, hours=6, learnt=None, events=None):
    """Cook doing what is advised. Return everything that happened, by minute."""
    pit = make_pit(GRILLS[kind], setting(GRILLS[kind], values), grill.outside, learnt=learnt)
    if isinstance(grill, GasGrill):
        grill.knobs = list(values)
    story = []
    for minute in range(hours * 60):
        if events and minute in events:
            events[minute](grill)
        pit.read(minute * 60.0, grill.reading)
        advice = advise(pit, target)
        moved = advice.vents != pit.vents
        story.append((minute, grill.air, advice, moved))
        if moved:
            pit.move(minute * 60.0, advice.vents)
            if isinstance(grill, GasGrill):
                grill.knobs = list(advice.vents.values)
            else:
                grill.set = advice.vents.degrees
        grill.run(60)
    return story, pit


def inside(story, target, start=60) -> float:
    """Part of the time spent close to the target."""
    near = [abs(air - target) <= 10 for minute, air, *_ in story if minute >= start]
    return sum(near) / len(near)


def moves(story) -> int:
    """How many times something was moved."""
    return sum(moved for *_, moved in story)


@pytest.mark.parametrize("target", [110, 150, 180, 220])
@pytest.mark.parametrize("burners", [2, 3, 4])
@pytest.mark.parametrize(
    "options",
    [{"outside": 0, "wind": 0.3}, {"outside": 25, "power": 0.8}, {"power": 1.3}],
    ids=["winter", "weak", "strong"],
)
def test_gas(target, burners, options) -> None:
    """It stays there with few turns, and nothing seems wrong."""
    story, _ = cook("gas", GasGrill(burners, **options), (1.0,) * burners, target)
    assert inside(story, target) > 0.9
    assert moves(story) <= 7
    assert not any(advice.action in ("out", "lid") for _, _, advice, _ in story)


def test_gas_runs_out() -> None:
    """An empty bottle is told within a quarter of an hour, and it isn't forgotten."""
    story, _ = cook("gas", GasGrill(), (1.0,) * 3, hours=5, events={200: lambda g: setattr(g, "gas", False)})
    first = next(minute for minute, _, advice, _ in story if advice.action == "out")
    assert 200 < first <= 215
    assert all(advice.action == "out" for minute, _, advice, _ in story if minute > first)


@pytest.mark.parametrize(("off", "most"), [(0, 0), (15, 2), (-14, 2)])
def test_pellet(off, most) -> None:
    """What its own probe gets wrong is corrected, and nothing else."""
    story, pit = cook("pellet", PelletGrill(off=off), (110.0,))
    assert inside(story, 110, 90) > 0.95
    assert moves(story) <= most
    assert abs(pit.strength[0] + off) < 5
    # The next time it is right from the beginning
    learnt = carry_on(pit, *GRILLS["pellet"].known)
    story, _ = cook("pellet", PelletGrill(off=off), (110.0,), learnt=learnt)
    assert inside(story, 110, 45) > 0.95


def test_pellets_run_out() -> None:
    """The grill can't correct that by itself."""
    over = {200: lambda g: setattr(g, "pellets", False)}
    story, _ = cook("pellet", PelletGrill(), (110.0,), hours=5, events=over)
    first = next(minute for minute, _, advice, _ in story if advice.action == "out")
    assert 200 < first <= 225
    story, _ = cook("other", PelletGrill(), (), hours=5, events=over)
    assert story[-1][2].action == "low"


@pytest.mark.parametrize(
    ("kind", "grill", "values"),
    [("gas", GasGrill, (1.0,) * 3), ("pellet", PelletGrill, (110.0,)), ("other", PelletGrill, ())],
)
def test_lid(kind, grill, values) -> None:
    """Opening it for a moment changes nothing."""
    story, _ = cook(kind, grill(), values, events={200: lambda g: setattr(g, "lid", 90)})
    after = [item for item in story if 200 <= item[0] <= 240]
    assert any(advice.action == "lid" for _, _, advice, _ in after)
    assert not any(advice.action == "out" for _, _, advice, _ in story)
    assert moves(after) == 0
