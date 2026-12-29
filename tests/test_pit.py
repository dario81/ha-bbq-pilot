"""The advice on the vents, on a pretend grill that works in another way."""

from __future__ import annotations

import pytest

from custom_components.bbq_pilot.engine.pit import (
    BOTH,
    BOTTOM,
    GRILLS,
    TOP,
    Pit,
    Vents,
    advise,
    airflow,
    carry_on,
)

from .kitchen import Kettle

WEBER = GRILLS["weber_master_touch"]


def cook(
    target=110.0, hours=8, lids=(), follow=True, learnt=None, regulate=BOTTOM, vents=(1, 0.25), **options
):
    """Cook doing what is advised. Return everything that happened, by minute."""
    kettle = Kettle(**options)
    kettle.run(900)
    kettle.bottom, kettle.top = vents
    pit = Pit(WEBER, Vents(*vents), kettle.outside, learnt=learnt, regulate=regulate)
    story = []
    for minute in range(hours * 60):
        now = minute * 60.0
        if minute in lids:
            kettle.lid = 90
        pit.read(now, kettle.reading)
        advice = advise(pit, target)
        moved = advice.action in ("open", "close", "fuel") and advice.vents != pit.vents
        if follow and moved:
            kettle.bottom, kettle.top = advice.vents.bottom, advice.vents.top
            pit.move(now, advice.vents)
        story.append((minute, kettle.air, advice, moved))
        kettle.run(60)
    return story, pit


def inside(story, target=110.0, start=90, width=10.0) -> float:
    """Part of the time spent close to the target."""
    values = [abs(air - target) <= width for minute, air, _, _ in story if minute >= start]
    return sum(values) / len(values)


@pytest.mark.parametrize(
    "options",
    [
        {},
        {"outside": 0.0, "strength": 1.15},
        {"outside": 30.0},
        {"strength": 1.2},
        {"wind": 0.3},
    ],
    ids=["mild", "winter", "summer", "strong", "wind"],
)
@pytest.mark.parametrize(
    ("regulate", "vents"), [(BOTTOM, (1, 0.25)), (BOTTOM, (1, 1)), (TOP, (1, 1)), (BOTH, (1, 1))]
)
def test_low_and_slow(options, regulate, vents) -> None:
    """The temperature stays where it is wanted, with few moves."""
    story, _ = cook(charcoal=5, regulate=regulate, vents=vents, **options)
    assert inside(story) > 0.85
    assert sum(moved for *_, moved in story) <= 16
    assert max(air for minute, air, _, _ in story if minute > 60) < 130
    assert not any(advice.action == "fuel" for _, _, advice, _ in story)


def test_one_vent_stays_still() -> None:
    """The other one follows the temperature, a hair at a time."""
    story, _ = cook(charcoal=5, vents=(0.25, 0.25))
    moves = [(before[2], after[2]) for before, after in zip(story, story[1:], strict=False) if before[3]]
    assert moves
    assert all(advice.vents.top == 0.25 for advice, _ in moves)
    story, _ = cook(charcoal=5, vents=(1, 0.5), regulate=TOP)
    assert all(advice.vents.bottom == 1 for _, _, advice, moved in story if moved)


@pytest.mark.parametrize(
    ("bottom", "top", "least", "most"),
    [
        # What Weber says for the top vent, with the bottom one fully open
        (1, 1, 230, 290),
        (1, 1 / 2, 175, 230),
        (1, 1 / 4, 120, 175),
        (1, 1 / 8, 95, 135),
        # What people say who hardly open the bottom one
        (1 / 8, 1, 107, 130),
        (1 / 8, 1 / 4, 95, 125),
    ],
)
def test_as_hot_as_they_say(bottom, top, least, most) -> None:
    """At first, before learning, it expects what is known about these grills."""
    pit = Pit(WEBER, Vents(bottom, top), 20)
    pit.begin(0, 100)
    assert least <= pit.settles() <= most


def test_advice_is_better_than_nothing() -> None:
    """With the vents left open it burns much hotter."""
    story, _ = cook(charcoal=5, strength=1.2, follow=False)
    assert inside(story) < 0.2


def test_forecast() -> None:
    """What is said about the next half hour comes true, if nothing changes."""
    story, _ = cook(charcoal=5)
    wrong = [
        abs(story[index][2].soon - story[index + 30][1])
        for index in range(60, 440)
        if not any(moved for *_, moved in story[index : index + 30])
    ]
    assert len(wrong) > 100
    assert sum(wrong) / len(wrong) < 4


def test_lid() -> None:
    """Opening the lid isn't a reason to touch the vents."""
    story, _ = cook(charcoal=5, lids=(200,), wind=0.0)
    during = [advice for minute, _, advice, _ in story if 201 <= minute <= 206]
    assert any(advice.action == "lid" for advice in during)
    assert not any(moved for minute, *_, moved in story if 201 <= minute <= 212)
    assert not any(advice.action == "fuel" for minute, _, advice, _ in story if minute < 260)


def test_probe_put_in_later() -> None:
    """It was still on the table when the cook was started."""
    kettle = Kettle(charcoal=5)
    kettle.run(1500)
    pit = Pit(WEBER, Vents(1, 1), 15)
    for index in range(80):
        pit.read(index * 30.0, 20 if index < 10 else kettle.reading)
        kettle.run(30)
        if index > 14:
            assert pit.temperature == pytest.approx(kettle.air, abs=12)
            assert pit.lid is None


def test_charcoal_runs_out() -> None:
    """It says so, around the time when it starts getting cold."""
    story, _ = cook(charcoal=1.5)
    told = next(minute for minute, _, advice, _ in story if advice.action == "fuel")
    cold = next(minute for minute, air, *_ in story if minute > 60 and air < 95)
    assert told < cold + 45


def test_airflow() -> None:
    """Both vents count, and the most closed one decides."""
    assert airflow(WEBER, Vents(1, 1)) == pytest.approx(1)
    assert airflow(WEBER, Vents(0, 1)) < 0.1
    assert airflow(WEBER, Vents(0.12, 1)) < airflow(WEBER, Vents(0.5, 0.5)) < 1


def test_strength_is_learnt() -> None:
    """What a cook teaches makes the next one start better."""
    _, pit = cook(charcoal=5, strength=1.2)
    learnt = carry_on(pit, 230, 57)
    assert learnt[1] < 57
    story, _ = cook(charcoal=5, strength=1.2, learnt=learnt)
    assert inside(story) > 0.85


def test_colder_outside() -> None:
    """When the weather changes, the forecast follows."""
    pit = Pit(WEBER, Vents(1, 0.5), 25)
    for minute in range(120):
        pit.read(minute * 60.0, 110)
    before = pit.ahead(60)[-1]
    pit.outside = 10
    assert pit.ahead(60)[-1] < before - 8


def test_no_readings() -> None:
    """There is nothing to say before the first reading."""
    with pytest.raises(ValueError, match="no readings"):
        advise(Pit(WEBER, Vents(1, 1)), 110)
