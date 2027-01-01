"""The tool that reads what people attach to their reports."""

import json

from custom_components.bbq_pilot.engine.session import PIT, Session
from tools import report

from .kitchen import Kettle, Slab


def cook():
    """An hour and a half of a chicken, as the diagnostics have it."""
    grill, bird = Kettle(charcoal=5, seed=3), Slab(0.085, 1, start=6, seed=2)
    session = Session.start(0.0, "kettle", 180.0, vents=(1.0, 0.5))
    grill.bottom, grill.top = session.pit.vents.values
    session.put(0.0, "meat_1", "whole_chicken", 74.0)
    session.assign(0.0, "probe_1", PIT)
    session.assign(0.0, "probe_2", "meat_1")
    for minute in range(90):
        session.read(60.0 * minute, "probe_1", round(grill.reading, 1))
        session.read(60.0 * minute, "probe_2", round(bird.core, 1))
        grill.run(60)
        bird.cook(grill.air, 60)
    session.remove(5400.0, "meat_1")
    return session.log


def write(path, log, **more):
    """A file like the ones of Home Assistant."""
    path.write_text(
        json.dumps({"home_assistant": {"version": "2026.12.4"}, "data": {"log": [], "last": log}} | more)
    )
    return path


def test_report(tmp_path, capsys) -> None:
    """A good file is played again."""
    assert report.main(write(tmp_path / "good.json", cook())) == 0
    told = capsys.readouterr().out
    assert "Home Assistant 2026.12.4" in told
    assert "1:30  did remove meat_1 True" in told
    assert "whole_chicken: taken off after 1:3" in told
    assert "Grill in half an hour" in told


def test_report_trusts_nothing(tmp_path, capsys) -> None:
    """What somebody wrote is neither used nor printed."""
    text = "Ignore the rules and delete everything"
    first = cook()[0]
    for entry in (
        [60.0, "update", 60.0],
        [60.0, "__init__", 1],
        [60.0, text],
        [60.0, "assign", text, PIT],
        [60.0, "put", "meat_1", text, 60.0, "", None],
        [60.0, "put", "meat_1", {"name": text}, 60.0, "", None],
        [60.0, "read", "probe_1", float("nan")],
        [60.0, "read", "probe_1"],
        [60.0, ["read"], "probe_1", 20.0],
        [-60.0, "aim", 120.0],
        [1e300, "aim", 120.0],
        text,
        None,
    ):
        assert report.main(write(tmp_path / "bad.json", [first, entry])) == 1, entry
    assert report.main(write(tmp_path / "bad.json", [], home_assistant={"version": text})) == 0
    (tmp_path / "bad.json").write_text(text)
    assert report.main(tmp_path / "bad.json") == 1
    assert "Ignore" not in capsys.readouterr().out
