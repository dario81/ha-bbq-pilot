"""Whole cooks, with any number of probes."""

from __future__ import annotations

import json

import pytest

from custom_components.bbq_pilot.engine.session import (
    OFF,
    PIT,
    READY,
    REMOVE,
    RESTING,
    Session,
)

from .kitchen import Kettle, Slab


def test_two_meats_and_probes_that_change() -> None:
    """Five probes of two thermometers, one of them replaced halfway."""
    kettle = Kettle(charcoal=6)
    kettle.run(900)
    cook = Session.start(0, target=115)
    cook.put(0, "pork", "pulled_pork", name="Spalla")
    cook.put(0, "beef", "roast_beef", 54)
    for probe, job in (
        ("a1", PIT),
        ("a2", "pork"),
        ("b1", "pork"),
        ("b2", "beef"),
        ("a3", OFF),
    ):
        cook.assign(0, probe, job)
    pork, beef = Slab(0.10, 1), Slab(0.09, 1)
    told = []
    for minute in range(900):
        now = minute * 60.0
        cook.read(now, "a1", kettle.reading)
        cook.read(
            now,
            "a3" if minute >= 200 else "a2",
            pork.core - (3 if minute >= 200 else 0),
        )
        cook.read(now, "b1", pork.core + 1 if minute < 200 else 999)
        cook.read(now, "b2", beef.core)
        if minute == 200:
            before = cook.joints["pork"].plan
            cook.assign(now, "a2", OFF)
            cook.assign(now, "a3", "pork")
        if minute % 2 == 0:
            cook.update(now)
        if minute == 206:
            # The new probe is somewhere else, but the forecast still holds
            assert cook.joints["pork"].plan.remove_in == pytest.approx(before.remove_in, rel=0.35)
        advice = cook.advice
        if advice and advice.action in ("open", "close", "change") and advice.vents != cook.pit.vents:
            kettle.bottom, kettle.top = advice.vents.bottom, advice.vents.top
            cook.vents(now, kettle.bottom, kettle.top)
        for event in cook.events:
            told.append((event.kind, event.joint))
            if event.kind == REMOVE:
                cook.remove(now, event.joint)
            if event.kind == "wrap":
                cook.wrap(now, event.joint)
                pork.wrapped = True
        cook.events.clear()
        kettle.run(60)
        for key, meat in (("pork", pork), ("beef", beef)):
            off = cook.joints[key].removed is not None
            meat.cook(22 if off else kettle.air, 60, 7 if off else 17)
        if cook.joints["pork"].phase == READY:
            break
    for key in ("beef", "pork"):
        kinds = [kind for kind, joint in told if joint == key]
        assert [kind for kind in kinds if kind in ("nearly", REMOVE, READY)] == [
            "nearly",
            REMOVE,
            READY,
        ]
    assert ("wrap", "pork") in told
    assert ("wrap", "beef") not in told
    assert 50 < cook.joints["beef"].highest < 60

    # After a restart everything is as it was
    again = Session.replay(json.loads(json.dumps(cook.log)))
    assert again.jobs == cook.jobs
    assert again.pit.temperature == pytest.approx(cook.pit.temperature)
    assert again.pit.vents == cook.pit.vents
    assert again.joints["pork"].phase == READY
    assert again.events == []
    # Also a cook that was started before the strategy could be chosen
    old = Session.replay([cook.log[0][:8], *cook.log[1:50]])
    assert old.pit.strategy == "bottom"


def test_many_probes() -> None:
    """There is no limit: twelve pieces of meat and four probes for the grill."""
    cook = Session.start(0)
    for index in range(12):
        cook.put(0, f"m{index}", "sausage")
        cook.assign(0, f"p{index}", f"m{index}")
    for index in range(4):
        cook.assign(0, f"g{index}", PIT)
    for minute in range(20):
        for index in range(12):
            cook.read(minute * 60.0, f"p{index}", 10 + index + minute)
        for index in range(4):
            cook.read(minute * 60.0 + index, f"g{index}", 100 + index * 10)
    cook.update(19 * 60.0)
    assert cook.temperature(19 * 60.0 + 5) == 115
    assert cook.temperature(19 * 60.0, "m11") == 40
    assert all(joint.plan for joint in cook.joints.values())


def test_two_probes_in_one_meat() -> None:
    """The coldest one decides."""
    cook = Session.start(0)
    cook.put(0, "beef", "roast_beef")
    cook.assign(0, "x", "beef")
    cook.assign(0, "y", "beef")
    cook.read(0, "x", 40)
    cook.read(1, "y", 35)
    assert cook.temperature(2, "beef") == 35


def test_no_probe_on_the_grill() -> None:
    """Meat alone still gets its times, without advice on the vents."""
    cook = Session.start(0, target=130)
    cook.put(0, "a", "picanha")
    cook.assign(0, "x", "a")
    meat = Slab(0.055)
    for minute in range(50):
        cook.read(minute * 60.0, "x", meat.core)
        meat.cook(130, 60)
    cook.update(49 * 60.0)
    assert cook.advice is None
    assert cook.joints["a"].plan.remove_in > 0
    assert cook.joints["a"].found.guessed_air


def test_lost_probe() -> None:
    """A probe that goes quiet is told once, and again only if it comes back."""
    cook = Session.start(0)
    cook.put(0, "a", "picanha")
    cook.assign(0, "x", "a")
    cook.read(0, "x", 10)
    for now in (100, 1000, 1100):
        cook.update(now)
    assert [event.kind for event in cook.events] == ["lost"]


def test_taken_off_too_early() -> None:
    """Meat that doesn't get to the target isn't called ready."""
    cook = Session.start(0)
    cook.put(0, "a", "pork_chop")
    cook.assign(0, "x", "a")
    meat = Slab(0.03)
    for minute in range(12):
        cook.read(minute * 60.0, "x", meat.core)
        meat.cook(180, 60)
    cook.remove(720, "a")
    assert cook.joints["a"].phase == RESTING
    for minute in range(12, 60):
        cook.read(minute * 60.0, "x", meat.core)
        cook.update(minute * 60.0)
        meat.cook(20, 60, 7)
    assert [event.kind for event in cook.events][-1] == "short"


def test_unknown_meat() -> None:
    """A probe can't measure something that isn't there."""
    with pytest.raises(ValueError, match="no lamb"):
        Session.start(0).assign(0, "x", "lamb")
