"""Whole cooks, with any number of probes."""

from __future__ import annotations

import json
from unittest.mock import patch

import pytest

from custom_components.bbq_pilot.engine.session import (
    MARKS,
    OFF,
    PIT,
    READY,
    REMOVE,
    RESTING,
    Session,
)
from custom_components.bbq_pilot.engine.story import story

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


def fire(probes: dict, minutes: int, cook: Session | None = None):
    """Cook with some probes on the grill, that show what their functions say."""
    kettle = Kettle(charcoal=6)
    kettle.run(900)
    cook = cook or Session.start(0, target=115)
    for probe in probes:
        cook.assign(0, probe, PIT)
    told, off = [], []
    for step in range(minutes * 2):
        now = step * 30.0
        for probe, shows in probes.items():
            if (value := shows(now / 60, kettle.reading)) is not None:
                cook.read(now, probe, value)
        cook.update(now)
        told += [(round(now / 60), event.kind, event.probe) for event in cook.events]
        cook.events.clear()
        advice = cook.advice
        if advice and advice.action in ("open", "close", "change") and advice.vents != cook.pit.vents:
            kettle.bottom, kettle.top = advice.vents.bottom, advice.vents.top
            cook.vents(now, kettle.bottom, kettle.top)
        if now > 7200:
            off.append(cook.temperature(now) - kettle.air)
        kettle.run(30)
    return cook, told, off, kettle


def kinds(told):
    """Only what is said about the probes."""
    return [(kind, probe) for _, kind, probe in told if kind in ("jumpy", "lost_probe", "apart", "lost_pit")]


def test_one_of_two_probes_of_the_grill_is_lost() -> None:
    """The other one is enough: no step, and the grill stays where it was."""
    cook, told, off, _ = fire(
        {
            "a": lambda minute, air: air - 9 if not 240 <= minute < 330 else None,
            "b": lambda minute, air: air + 9,
        },
        420,
    )
    assert kinds(told) == [("lost_probe", "a")]
    assert next(minute for minute, kind, _ in told if kind == "lost_probe") in (245, 246)
    assert max(abs(value) for value in off) < 5
    again = Session.replay(json.loads(json.dumps(cook.log)))
    assert again.temperature(419.5 * 60) == pytest.approx(cook.temperature(419.5 * 60))
    assert again.pit.temperature == pytest.approx(cook.pit.temperature)


@pytest.mark.parametrize("size", [-45, -20, 20, 45])
@pytest.mark.parametrize("alone", [True, False])
def test_a_probe_of_the_grill_that_jumps(size, alone) -> None:
    """It is told, and what it says in those moments isn't used."""
    probes = {"bad": lambda minute, air: air + (size if minute > 200 and minute % 17 == 0 else 0)}
    if not alone:
        probes["good"] = lambda _, air: air
    _, told, off, _ = fire(probes, 360)
    assert kinds(told) == [("jumpy", "bad")]
    assert max(abs(value) for value in off) < 6
    assert not any(kind == "lid" for _, kind, _ in told)


def test_long_jumps_next_to_a_good_probe() -> None:
    """They look real, but the probe next to it saw nothing."""
    _, told, off, _ = fire(
        {
            "bad": lambda minute, air: air - (30 if minute > 200 and minute % 25 < 4 else 0),
            "good": lambda _, air: air,
        },
        360,
    )
    assert kinds(told) == [("jumpy", "bad")]
    assert max(abs(value) for value in off[-200:]) < 5


def test_probes_too_far_from_each_other() -> None:
    """Told once, and not when they only differ a bit."""
    _, told, _, _ = fire({"a": lambda _, air: air - 15, "b": lambda _, air: air + 15}, 90)
    assert kinds(told) == [("apart", None)]
    _, told, _, _ = fire({"a": lambda _, air: air - 8, "b": lambda _, air: air + 8}, 90)
    assert kinds(told) == []


def test_good_probes_are_left_alone() -> None:
    """Opening the lid now and then isn't a fault of the probe."""
    kettle = Kettle(charcoal=6)
    kettle.run(900)
    cook = Session.start(0, target=115)
    cook.assign(0, "a", PIT)
    told = []
    for step in range(960):
        now = step * 30.0
        if step in (240, 300, 360, 420, 480, 700):
            kettle.lid = 40 if step % 120 else 180
        cook.read(now, "a", kettle.reading)
        cook.update(now)
        told += [event.kind for event in cook.events]
        cook.events.clear()
        kettle.run(30)
    assert "jumpy" not in told


def test_a_probe_replaced_on_the_grill() -> None:
    """The new one is in another spot: that isn't the grill getting hotter."""
    cook, _, _, kettle = fire({"a": lambda _, air: air}, 200)
    now, before = 200 * 60.0, cook.pit.temperature
    cook.assign(now, "a", OFF)
    cook.assign(now, "b", PIT)
    cook.read(now, "b", kettle.reading + 15)
    assert cook.pit.temperature == pytest.approx(before + 15, abs=4)
    assert cook.pit.lid is None


@pytest.mark.parametrize("size", [-15, 8, 40])
def test_a_meat_probe_that_jumps(size) -> None:
    """The core never moves like that."""
    cook = Session.start(0, target=115)
    cook.put(0, "a", "pulled_pork")
    cook.assign(0, "x", "a")
    meat, told = Slab(0.10, 1), []
    for step in range(480):
        now = step * 30.0
        real = meat.core
        cook.read(now, "x", real + (size if step > 200 and step % 37 == 0 else 0))
        cook.update(now) if step % 4 == 0 else None
        told += [event.kind for event in cook.events]
        cook.events.clear()
        assert cook.temperature(now, "a") == pytest.approx(real, abs=1.5)
        meat.cook(115, 30)
    assert told.count("jumpy") == 1
    assert "remove" not in told


def test_meat_probe_put_in_again() -> None:
    """Wrapping the meat moves the probe, and that is not a fault."""
    cook = Session.start(0, target=115)
    cook.put(0, "a", "pulled_pork")
    cook.assign(0, "x", "a")
    meat = Slab(0.10, 1)
    for step in range(480):
        now = step * 30.0
        out = {300: 45, 301: 34, 302: 29, 303: 27, 304: 38}.get(step)
        cook.read(now, "x", out or meat.core - (4 if step > 304 else 0))
        cook.update(now) if step % 4 == 0 else None
        meat.cook(115, 30)
    assert "jumpy" not in [event.kind for event in cook.events]
    assert cook.temperature(479 * 30.0, "a") == pytest.approx(meat.core - 4, abs=1)


def test_story() -> None:
    """A cook of the past tells when each thing was done."""
    session = Session.start(0, "kettle", 110, 15, (0.5, 0.25))
    session.charcoal(0, "snake")
    session.put(0, "meat_1", "pulled_pork", 95, "", 85)
    session.assign(0, "air", PIT)
    session.assign(0, "core", "meat_1")
    for minute in range(240):
        now = minute * 60.0
        session.read(now, "air", 60 if 100 <= minute < 104 else 110)
        session.read(now + 1, "core", 10 + minute * 0.3)
        if minute == 50:
            session.vents(now, 0.25, 0.25)
        if minute == 60:
            session.correct(now, 0.1875, 0.25)
        if minute == 70:
            session.aim(now, 120)
        if minute == 200:
            session.wrap(now, "meat_1")
        if minute == 230:
            session.remove(now, "meat_1")
    told = story(session.log)
    assert told.aims == [(0, 110), (4200.0, 120)]
    assert told.vents == [
        (0, (0.5, 0.25), False),
        (3000.0, (0.25, 0.25), False),
        (3600.0, (0.1875, 0.25), True),
    ]
    assert [(kind, place) for _, kind, place in told.marks] == [
        ("lid", None),
        ("wrap", "meat_1"),
        ("remove", "meat_1"),
    ]
    assert told.air == session.air
    assert told.joints["meat_1"].core == session.joints["meat_1"].core
    again = Session.replay(session.log)
    assert again.pit.charcoal == "snake"
    assert again.pit.values == session.pit.values


def _cook(until: int, moved: int):
    """A long cook with a probe out of the middle until it is moved to the core."""
    cook = Session.start(0, target=115)
    cook.put(0, "a", "pulled_pork", size=85)
    cook.assign(0, "x", "a")
    cook.assign(0, "p", PIT)
    meat, said = Slab(0.10, 1), []
    for step in range(until):
        now = step * 30.0
        deep = step >= moved
        cook.read(now, "p", 115)
        cook.read(now, "x", meat.core if deep else meat.core + min(12, step * 0.05))
        if step == moved + 6:
            cook.move(now, "a")
        if step % 4 == 0:
            cook.update(now)
        said += [event.kind for event in cook.events]
        cook.events.clear()
        meat.cook(115, 30)
    return cook, meat, said


def test_probe_moved_by_who_cooks() -> None:
    """What it measured before stays as it was, and it isn't a fault."""
    cook, meat, said = _cook(500, moved=300)
    joint = cook.joints["a"]
    assert joint.moved == pytest.approx(300 * 30, abs=200)
    before = [value for time, value in joint.core if time < joint.moved - 60]
    assert before[-1] > next(value for time, value in joint.core if time > joint.moved + 200) + 5
    assert cook.temperature(499 * 30.0, "a") == pytest.approx(meat.core, abs=1)
    assert not {"jumpy", "lost"} & set(said)
    assert joint.plan is not None and joint.plan.remove_in > 0
    assert joint.found.error < 4
    # Played again, it is the same
    again = Session.replay(cook.log).joints["a"]
    assert again.core == joint.core
    # And moved once more
    cook.move(500 * 30.0, "a")
    values = [value for _, value in cook.joints["a"].core]
    assert max(abs(b - a) for a, b in zip(values, values[1:], strict=False)) < 3


def test_pace_of_the_meat() -> None:
    """How fast it goes up is known while it cooks, but not across a probe that was moved."""
    cook = Session.start(0)
    cook.put(0, "a", "pulled_pork", 95)
    cook.assign(0, "p", "a")
    meat, seen = cook.joints["a"], {}
    for minute in range(121):
        if minute == 60:
            cook.move(minute * 60.0, "a")
        cook.read(minute * 60.0, "p", round(30 + minute * 0.1 + (4 if minute >= 60 else 0), 1))
        seen[minute] = meat.pace(minute * 60.0)
    assert seen[10] is None
    assert seen[59].rate == pytest.approx(6, abs=0.3)
    assert seen[70] is None
    assert seen[120].rate == pytest.approx(6, abs=0.3)
    line = meat.paces(200)
    assert all(rate == pytest.approx(6, abs=0.3) for _, rate in line)
    assert not [time for time, _ in line if 3600 <= time < 4500]
    assert meat.pace(120 * 60.0 + 600) is None  # The probe went quiet
    cook.remove(7200, "a")
    assert meat.pace(7200) is None
    assert meat.paces(200) == line


def test_oven() -> None:
    """The meat is wrapped and goes on in an oven, while the grill goes out."""
    cook = Session.start(0, target=110)
    cook.put(0, "a", "pulled_pork", 90, size=85)
    cook.assign(0, "x", "a")
    cook.assign(0, "p", PIT)
    meat, joint, said, left = Slab(0.085, 1), cook.joints["a"], {}, {}
    inside, now = 0.0, 0.0
    while meat.core < 90:
        if not inside and meat.core >= 66:
            inside = now
            meat.wrapped = True
            cook.wrap(now, "a")
            cook.oven(now, "a", 140)
            assert cook.idle
        air = 140 if inside else 110
        cook.read(now, "p", max(15, 110 - (now - inside) / 60) if inside else 110)
        cook.read(now, "x", round(meat.core, 1))
        if now % 300 == 0:
            cook.update(now)
            for event in cook.events:
                said.setdefault(event.kind, event.time)
            cook.events.clear()
            if joint.plan and joint.plan.remove_in is not None:
                left[now] = joint.plan.remove_in
        meat.cook(air, 30)
        now += 30.0
        assert now < 20 * 3600
    assert joint.oven == 140
    assert joint.found.air == 140
    assert cook.advice is None
    # The grill going out isn't a fault any more, nor is it measured
    assert not {"out", "low", "open", "fuel", "lost_pit", "lost", "stalled"} & {
        kind for kind, time in said.items() if time >= inside
    }
    assert cook.air[-1][0] <= inside
    assert cook.trouble(now + 3600, "p") is None
    # Half an hour later the time left is known
    soon = min(time for time in left if time >= inside + 1800)
    assert left[soon] == pytest.approx(now - soon, rel=0.25, abs=900)
    assert "nearly" in said
    # The same after a restart, and in the diary
    again = Session.replay(cook.log)
    assert again.idle
    assert again.joints["a"].found.air == 140
    cook.remove(now, "a")
    assert cook.idle
    # Some more in the oven, and then back on the grill
    cook.oven(now + 60, "a", 150)
    assert (joint.removed, joint.phase, joint.oven) == (None, "cooking", 150)
    cook.oven(now + 120, "a", None)
    assert not cook.idle
    for wait in (150, 180, 210, 240):
        cook.read(now + wait, "p", 100)
    assert cook.air[-1] == (now + 240, 100)
    marks = story(cook.log).marks
    assert [mark[1:] for mark in marks if mark[1] in ("oven", "grill")] == [
        ("oven", "a", 140),
        ("oven", "a", 150),
        ("grill", "a", None),
    ]


def test_oven_and_another_cook() -> None:
    """The meat in the oven goes on as if nothing else was cooked on the grill."""
    alone, apart = Session.start(0, target=110), Session.start(0, target=110)
    meat = Slab(0.085, 1)
    for cook in (alone, apart):
        cook.put(0, "a", "pulled_pork", 90, size=85)
        cook.assign(0, "x", "a")
        cook.assign(0, "p", PIT)
    grill, steak, now, inside, begun, done = None, None, 0.0, None, None, {}
    while len(done) < 2:
        if inside is None and meat.core >= 66:
            inside, meat.wrapped = now, True
            for cook in (alone, apart):
                cook.wrap(now, "a")
                cook.oven(now, "a", 140)
        if inside and begun is None and now - inside >= 1800:
            # The grill, its probe and a free one are for something else
            begun, steak = now, Slab(0.052)
            apart.assign(now, "p", OFF)
            grill = Session.start(now, target=125)
            grill.put(now, "b", "picanha", 60)
            grill.assign(now, "p", PIT)
            grill.assign(now, "y", "b")
        air = 125 if begun else 110
        core, other = round(meat.core, 1), steak and round(steak.core, 1)
        for cook in (alone, apart, *([grill] if grill else [])):
            cook.read(now, "p", air)
            cook.read(now, "x", core)
            if steak:
                cook.read(now, "y", other)
            if now % 300 == 0:
                cook.update(now)
        if now % 300 == 0:
            assert apart.joints["a"].plan == alone.joints["a"].plan
            assert apart.advice is None or begun is None
        if "a" not in done and core >= 90:
            done["a"] = now
            for cook in (alone, apart):
                cook.remove(now, "a")
        if steak and "b" not in done and other >= 60:
            done["b"] = now
            grill.remove(now, "b")
        meat.cook(25 if "a" in done else 140 if inside else 110, 30)
        if steak:
            steak.cook(air, 30)
        now += 30.0
        assert now < 20 * 3600
    assert begun < done["a"] - 1200 < done["b"]
    mine = [(event.kind, event.time) for event in apart.events if event.joint]
    assert mine == [(event.kind, event.time) for event in alone.events if event.joint]
    assert {"nearly", "ready"} <= {kind for kind, _ in mine}
    assert not [event for event in apart.events if event.joint is None and event.time >= begun]
    # Nothing of one is in the other
    assert apart.air[-1][0] <= inside
    assert grill.air[0][0] == grill.joints["b"].core[0][0] == begun
    assert (list(grill.joints), list(apart.joints)) == (["b"], ["a"])
    for cook, key in ((apart, "a"), (grill, "b")):
        again = Session.replay(cook.log)
        assert (again.jobs, again.air, again.idle) == (cook.jobs, cook.air, cook.idle)
        core = cook.joints[key].core  # Until it is ready
        assert again.joints[key].core[: len(core)] == core
        assert again.joints[key].rest.peak == pytest.approx(cook.joints[key].rest.peak, abs=0.1)
    told = story(apart.log)
    assert told.air[0][0] == 0
    assert [mark[1] for mark in told.marks] == ["wrap", "oven", "remove"]


def test_one_of_two_meats_is_over() -> None:
    """It stays in the story, without being followed any more."""
    cook = Session.start(0, target=110)
    for key, probe in (("a", "x"), ("b", "y")):
        cook.put(0, key, "pulled_pork")
        cook.assign(0, probe, key)
    for step in range(60):
        cook.read(step * 30.0, "x", 20 + step * 0.2)
        cook.read(step * 30.0, "y", 20 + step * 0.2)
    for key in ("a", "b"):
        cook.oven(1800, key, 120)
    cook.close(1900, "a")
    cook.read(1900, "x", 50)
    for now in (1900, 2400, 3000):
        cook.read(now, "y", 33)
        cook.update(now)
    again = Session.replay(cook.log)
    for one in (cook, again):
        assert (one.holds("a"), one.holds("b"), one.idle) == (False, True, True)
        assert one.jobs == {"x": OFF, "y": "b"}
        assert len(one.joints["a"].core) == 60
    assert not [event for event in cook.events if event.joint == "a" or event.probe == "x"]
    # Something else can take its place
    cook.put(3100, "a", "pulled_pork")
    assert cook.holds("a")
    assert cook.joints["a"].core == []


def test_another_spot_is_behind() -> None:
    """It was taken off, but it isn't done everywhere."""
    cook = Session.start(0, target=120)
    cook.put(0, "a", "pulled_pork", 90, size=85)
    cook.assign(0, "x", "a")
    cook.assign(0, "p", PIT)
    meat, joint, now, removed = Slab(0.085, 1), cook.joints["a"], 0.0, None
    while now < 20 * 3600 and joint.phase != "ready":
        # First it is nearer to the surface
        there = meat.core if removed else meat.layers[14]
        if removed is None and there >= 90:
            removed = now
            cook.remove(now, "a")
        if removed and now - removed > 600:
            break
        cook.read(now, "p", 120)
        cook.read(now, "x", there)
        if not removed and now % 600 == 0:
            cook.update(now)
        meat.cook(25 if removed else 120, 30)
        now += 30.0
    assert joint.phase == "resting"
    cook.behind(now, "a")
    assert (joint.removed, joint.rest, joint.phase) == (None, None, "cooking")
    begun = now
    while meat.core < 90:
        cook.read(now, "p", 120)
        cook.read(now, "x", meat.core)
        if (now - begun) % 600 == 0:
            cook.update(now)
            if now == begun:
                assert joint.phase == "estimating"  # Not ready again
            if now - begun == 1200:
                plan = joint.plan
        meat.cook(120, 30)
        now += 30.0
    assert plan.earliest < now - begun - 1200 < plan.latest
    assert plan.remove_in == pytest.approx(now - begun - 1200, abs=900)
    assert cook.joints["a"].found.error < 4
    assert Session.replay(cook.log).joints["a"].core == joint.core
    assert story(cook.log).marks[-1][1:] == ("behind", "a")


def test_meat_put_on_now() -> None:
    """What the probe measured before isn't meat."""
    cook = Session.start(0, target=115)
    cook.put(0, "a", "pulled_pork")
    cook.place(0, "a")
    assert cook.joints["a"].phase == "waiting"
    cook.assign(0, "x", "a")
    for step in range(60):
        cook.read(step * 30.0, "x", 30 + step * 0.3)
        cook.update(step * 30.0)
    cook.place(1800, "a")
    joint = cook.joints["a"]
    assert (joint.placed, len(joint.core), joint.phase) == (1800, 1, "estimating")
    for step in range(60, 120):
        cook.read(step * 30.0 + 1, "x", 5.0)
        cook.update(step * 30.0 + 1)
    assert [value for _, value in joint.core[1:]] == [5.0] * 60
    assert "jumpy" not in [event.kind for event in cook.events]
    assert story(cook.log).marks[-1] == (1800, "placed", "a")


def test_patience_in_the_stall() -> None:
    """There a temperature can stay the same for long, elsewhere it can't."""
    cook = Session.start(0, target=115)
    cook.put(0, "a", "pulled_pork")
    cook.assign(0, "x", "a")
    for step in range(200):
        cook.read(step * 30.0, "x", min(68.0, 20 + step * 0.4) + max(0, step - 120) * 0.002)
    assert cook.quiet("x", 300, 0.1) > 1200
    assert cook.quiet("x", 300, 0.1) <= 2700
    assert cook.quiet("other", 300, 0.1) == 300
    hot = Session.start(0, target=115)
    hot.put(0, "a", "pulled_pork")
    hot.assign(0, "x", "a")
    for step in range(200):
        hot.read(step * 30.0, "x", 20 + step * 0.25)
    assert hot.quiet("x", 300, 0.1) == 300


def test_lid_with_two_probes_on_the_grill() -> None:
    """Both get colder at once: neither is faulty, whichever is read first."""
    cook = Session.start(0, target=115)
    cook.assign(0, "x", PIT)
    cook.assign(0, "y", PIT)
    for step in range(200):
        dip = {60: 35, 61: 48, 62: 55, 63: 45, 64: 35, 65: 25, 66: 15, 67: 8}
        drop = dip.get(step, dip.get(step - 60, 0))
        cook.read(step * 30.0, "x", 115 - drop)
        cook.read(step * 30.0, "y", 116 - drop)
        cook.update(step * 30.0)
    assert not cook.faulty("x") and not cook.faulty("y")
    assert "jumpy" not in [event.kind for event in cook.events]


def _told(cook, *kinds):
    return [event.kind for event in cook.events if event.kind in kinds]


def _short(core, air=110.0, minutes=60, **start):
    """A cook with one probe on the grill and one in a picanha, each as a function of the minute."""
    cook = Session.start(0, **start)
    cook.put(0, "a", "picanha", 55)
    cook.assign(0, "grill", "pit")
    cook.assign(0, "meat", "a")
    for half in range(minutes * 2):
        cook.read(half * 30, "grill", air(half / 2) if callable(air) else air)
        cook.read(half * 30, "meat", core(half / 2))
        cook.update(half * 30)
    return cook


def _works(cook):
    """Nothing failed, now and when the log is played again."""
    again = Session.replay(json.loads(json.dumps(cook.log)))
    assert not any("failed" in joint.said for joint in (*cook.joints.values(), *again.joints.values()))
    return again


def test_probe_that_cools_down() -> None:
    """A warm probe put in cold meat goes down for a while: there is nothing to work out yet."""
    _works(_short(lambda minute: 30 - minute if minute < 20 else 10 + (minute - 20) / 2, minutes=12))
    cook = _short(lambda minute: 30 - minute if minute < 20 else 10 + (minute - 20) / 2, minutes=70)
    assert cook.joints["a"].plan
    _works(cook)


def test_freezing_grill() -> None:
    """The fire is out, it is colder than zero, and the meat is done."""
    cook = _short(lambda minute: 56 + minute / 1000, -12.0, 30)
    assert _told(cook, "remove") == ["remove"]
    _works(cook)


def test_meat_that_fails(monkeypatch, caplog) -> None:
    """When the times of one can't be worked out, it still tells when it is done, and the other goes on."""
    look = Session._look

    def broken(self, key, joint):
        if key == "a":
            raise ZeroDivisionError
        look(self, key, joint)

    monkeypatch.setattr(Session, "_look", broken)
    cook = Session.start(0)
    for key in ("a", "b"):
        cook.put(0, key, "picanha", 55)
        cook.assign(0, f"probe_{key}", key)
    for minute in range(70):
        for key in ("a", "b"):
            cook.read(minute * 60, f"probe_{key}", 5 + minute * (0.8 if key == "a" else 0.5))
        cook.update(minute * 60)
    assert [event.joint for event in cook.events if event.kind == "remove"] == ["a"]
    assert cook.joints["b"].plan
    assert caplog.text.count("can't be worked out") == 1


def test_long_silence() -> None:
    """After a month without readings the grill starts again, at once."""
    cook = _short(lambda minute: 5 + minute / 2)
    steps = []
    advance = type(cook.pit)._advance
    with patch.object(type(cook.pit), "_advance", lambda *data: steps.append(1) or advance(*data)):
        cook.read(30 * 86400, "grill", 90)
    assert len(steps) < 100
    assert cook.pit.temperature == pytest.approx(90)


def test_nothing_new_in_the_log() -> None:
    """Saying the same thing again isn't written down, and marks have a limit."""
    cook = _short(lambda minute: 5 + minute / 2)
    long = len(cook.log)
    for _ in range(50):
        cook.aim(3600, cook.target)
        cook.vents(3600, *cook.pit.vents.values)
        cook.correct(3600, *cook.pit.vents.values)
    assert len(cook.log) == long
    for index in range(200):
        cook.behind(3600 + index, "a")
        cook.oven(3600 + index, "a", 120 + index)
    assert (len(cook.joints["a"].behinds), len(cook.joints["a"].ovens)) == (MARKS, MARKS)
