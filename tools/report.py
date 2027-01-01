"""Play the cooks of a diagnostics file again: python tools/report.py file.json

It tells what BBQ Pilot said and how far its forecasts were from what happened.
Whoever sent the file could have put anything in it: only numbers and words that
are known here are used and printed, the rest is refused.
"""

from __future__ import annotations

from collections.abc import Iterator
import json
from math import isfinite
from pathlib import Path
import re
from statistics import median
import sys
from typing import Any

CODE = Path(__file__).resolve().parents[1] / "custom_components" / "bbq_pilot"
sys.path.insert(0, str(CODE))

from engine.cuts import CUTS, Cut  # noqa: E402
from engine.pit import GRILLS  # noqa: E402
from engine.session import Session  # noqa: E402

sys.path.remove(str(CODE))  # Some of its files are called like modules of Python

LARGEST = 50_000_000  # Bytes of a file
MOST = 200_000  # Entries in a log
LONGEST = 30 * 86400.0  # Seconds of a cook
WORD = re.compile(r"[a-z0-9_]{1,40}")
VERSION = re.compile(r"[0-9][0-9a-z.]{0,20}")
HALF = 1800.0

# What can follow each action: w a word, n a number, b yes or no, ? also nothing,
# * any number of them. "put" and "start" are looked at on their own
ACTIONS = {
    "drop": "w",
    "close": "w",
    "assign": "ww",
    "read": "wn",
    "vents": "*",
    "correct": "*",
    "charcoal": "w",
    "strategy": "w",
    "outside": "n",
    "aim": "n",
    "wrap": "wb",
    "place": "w",
    "move": "w",
    "behind": "w",
    "oven": "w?",
    "remove": "wb",
}


def number(value: Any, least: float = -1000.0, most: float = 1000.0) -> float:
    """A number that makes sense."""
    if isinstance(value, bool) or not isinstance(value, int | float):
        raise ValueError("a number was expected")
    if not isfinite(value) or not least <= value <= most:
        raise ValueError("a number is out of range")
    return value


def word(value: Any) -> str:
    """A name of BBQ Pilot, never a text that somebody wrote."""
    if not isinstance(value, str) or not WORD.fullmatch(value):
        raise ValueError("a word isn't a known one")
    return value


def version(value: Any) -> str:
    """A version, or a question mark."""
    return value if isinstance(value, str) and VERSION.fullmatch(value) else "?"


def _values(action: str, values: list[Any]) -> list[Any]:
    """What follows an action, checked."""
    if action == "put":
        key, cut, target, _, size = values
        if isinstance(cut, dict):
            for value in cut.values():
                word(value) if isinstance(value, str) else number(int(value), 0, 500)
            Cut.own(cut)
        elif word(cut) not in CUTS:
            raise ValueError("a cut isn't known")
        return [
            word(key),
            cut,
            None if target is None else number(target, 0, 150),
            "",
            None if size is None else number(size, 1, 500),
        ]
    kinds = ACTIONS[action]
    if kinds == "*":
        return [number(value) for value in values]
    checked = []
    for kind, value in zip(kinds, values, strict=True):
        if kind == "w":
            checked.append(word(value))
        elif kind == "b":
            if not isinstance(value, bool):
                raise ValueError("yes or no was expected")
            checked.append(value)
        else:
            checked.append(None if value is None and kind == "?" else number(value))
    return checked


def clean(log: Any) -> list[list[Any]]:
    """A log that can be played again, or ValueError."""
    if not isinstance(log, list) or len(log) > MOST:
        raise ValueError("it isn't a log, or it is too long")
    time, action, grill, target, outside, vents, learnt, band, *strategy = log[0]
    if action != "start" or word(grill) not in GRILLS or len(vents) > 12 or len(strategy) > 1:
        raise ValueError("it doesn't begin like a cook")
    result = [
        [
            number(time, 0, LONGEST),
            "start",
            grill,
            number(target),
            number(outside),
            [number(value) for value in vents],
            [number(value, -1e6, 1e6) for value in learnt] if learnt else None,
            number(band, 0, 100),
            *map(word, strategy),
        ]
    ]
    for entry in log[1:]:
        when, action, *values = entry
        time = number(when, time, LONGEST)
        if action not in ACTIONS and action != "put":
            raise ValueError("an action isn't known")
        result.append([when, action, *_values(action, values)])
    return result


def clock(seconds: float) -> str:
    """Hours and minutes from the start."""
    return f"{int(seconds // 3600)}:{int(seconds % 3600 // 60):02}"


def _before(line: list[tuple[float, float]], time: float) -> float | None:
    """The last of these values, if it is recent."""
    found = None
    for when, value in line:
        if when > time:
            break
        found = (when, value)
    return found[1] if found and time - found[0] <= 300 else None


def play(log: list[list[Any]]) -> Iterator[str]:
    """What happened in a cook, one line at a time."""
    time, _, grill, target, outside, vents, learnt, band, *strategy = log[0]
    session = Session.start(
        time, grill, target, outside, tuple(vents), tuple(learnt) if learnt else None, band, *strategy
    )
    yield f"{grill}, target {target:.0f}, range {band:g}, {' '.join(strategy)}, set {vents}, outside {outside:g}"
    soon: list[tuple[float, float]] = []  # When, and the grill half an hour later
    times: dict[str, list[tuple[float, float, float | None, float | None]]] = {}
    ends: dict[str, float] = {}
    moved = [time]
    updated = shown = time
    for when, action, *values in log[1:]:
        while when - updated >= 60:
            # A hole in the readings is a restart, or the night: it isn't worked out minute by minute
            updated = when if when - updated > 3600 else updated + 60
            session.update(updated)
            for event in session.events:
                about = " ".join(filter(None, (event.joint, event.probe)))
                advice = session.advice
                to = f" -> {[round(v, 2) for v in advice.vents.values]}" if advice and advice.vents else ""
                yield f"{clock(event.time)}  said {event.kind} {about}{to if not about else ''}".rstrip()
            session.events.clear()
            air = session.temperature(updated)
            if air is not None and session.advice:
                soon.append((updated, session.pit.ahead(30)[-1]))
            for key, joint in session.joints.items():
                plan = joint.plan
                if plan and plan.remove_in is not None and joint.removed is None and joint.core:
                    last = joint.core[-1][0]
                    span = [None if edge is None else last + edge for edge in (plan.earliest, plan.latest)]
                    times.setdefault(key, []).append((updated, last + plan.remove_in, *span))
            if updated - shown >= HALF:
                shown = updated
                meats = ", ".join(
                    f"{key} {joint.core[-1][1]:.1f} {joint.phase}"
                    for key, joint in session.joints.items()
                    if joint.core and not joint.closed
                )
                yield f"{clock(updated)}       grill {'-' if air is None else f'{air:.0f}'}, {meats or 'no meat'}"
        getattr(session, action)(when, *values)
        if action in ("vents", "correct", "aim", "strategy"):
            moved.append(when)
        if action == "remove":
            if values[1]:
                ends[values[0]] = when
            else:
                ends.pop(values[0], None)
        if action != "read":
            told = [round(v, 2) if isinstance(v, float) else v for v in values if v != ""]
            yield f"{clock(when)}  did {action} {' '.join('own' if isinstance(v, dict) else str(v) for v in told)}"

    yield ""
    air = [reading for reading in session.air if reading[0] - time > HALF]
    if air:
        inside = sum(abs(value - session.target) <= session.band for _, value in air) / len(air)
        yield f"After the first half hour: average {sum(v for _, v in air) / len(air):.0f}, in range {inside:.0%}"
    wrong = [
        value - real
        for when, value in soon[::5]
        if not any(when < move <= when + HALF for move in moved)
        and (real := _before(session.air, when + HALF)) is not None
    ]
    if wrong:
        yield (
            f"Grill in half an hour, nothing moved: typical error {median(map(abs, wrong)):.1f},"
            f" usually {median(wrong):+.1f}, {len(wrong)} times"
        )
    for key, end in ends.items():
        joint = session.joints.get(key)
        found = [line for line in times.get(key, []) if line[0] <= end]
        if not joint or not found:
            continue
        begun = joint.placed or joint.core[0][0]
        yield f"{key}, {joint.cut.key if joint.cut.key in CUTS else 'own cut'}: taken off after {clock(end - begun)}"
        for part in (0.25, 0.5, 0.75):
            at = begun + (end - begun) * part
            line = next((line for line in found if line[0] >= at), None)
            if line:
                held = line[2] is not None and line[3] is not None and line[2] <= end <= line[3]
                yield (
                    f"  at {part:.0%} it said {(line[1] - end) / 60:+.0f} minutes from the real end,"
                    f" {'inside' if held else 'outside'} its range"
                )


def main(path: Path) -> int:
    """Read the file and tell about all its cooks."""
    if path.stat().st_size > LARGEST:
        print("The file is too large")
        return 1
    try:
        sent = json.loads(path.read_text("utf-8"))
        data = sent.get("data", sent)
        ours, home = (sent.get(key) or {} for key in ("integration_manifest", "home_assistant"))
        print(f"BBQ Pilot {version(ours.get('version'))}, Home Assistant {version(home.get('version'))}")
        cooks = [("On the grill", data["log"]), *(("In the oven", log) for log in data.get("away", [])[:20])]
        cooks.append(("The last one that ended", data["last"]))
    except ValueError, KeyError, TypeError, AttributeError, RecursionError:
        print("This isn't a diagnostics file of BBQ Pilot")
        return 1
    bad = 0
    for title, log in cooks:
        if not log:
            continue
        print(f"\n== {title}")
        try:
            for line in play(clean(log)):
                print(line)
        except (ValueError, KeyError, TypeError, AttributeError, ArithmeticError, IndexError) as error:
            # Only where it stopped: the message could have something of the file in it
            print(f"This cook can't be played again: {type(error).__name__}")
            bad = 1
    return bad


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(main(Path(sys.argv[1])))
