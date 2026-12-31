"""What happened in a cook of the past, from its log."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Any

from .session import Joint, Session

# What was done to the meat, by the entry in the log
DONE = {"wrap": ("wrap", "unwrap"), "remove": ("remove", "back")}
TOLD = {"place": "placed", "move": "moved", "behind": "behind"}


@dataclass(slots=True)
class Story:
    """A cook, as it is shown afterwards."""

    begun: float
    band: float
    air: list[tuple[float, float]]
    joints: dict[str, Joint]
    aims: list[tuple[float, float]]  # When the target was changed, and to what
    # When the vents were set, where, and whether it was only a correction
    vents: list[tuple[float, tuple[float, ...], bool]]
    marks: list[tuple[Any, ...]] = field(default_factory=list)  # And which meat, and how hot the oven is


def story(log: Sequence[list[Any]]) -> Story:
    """Play the cook again, and take note of what is worth showing."""
    begun, _, _, target, _, vents, _, band, *_ = log[0]
    marks: list[tuple[Any, ...]] = []
    aims, settings = [(begun, target)], [(begun, tuple(vents), False)]
    lid: float | None = None
    entries = iter(log[1:])

    def watch(session: Session, time: float, action: str) -> None:
        nonlocal lid
        _, _, *values = next(entries)
        if session.pit.lid != lid:
            if lid is None:
                marks.append((session.pit.lid, "lid", None))
            lid = session.pit.lid
        if action == "aim":
            aims.append((time, values[0]))
        elif action in ("vents", "correct"):
            settings.append((time, tuple(values), action == "correct"))
        elif action in DONE:
            marks.append((time, DONE[action][not values[1]], values[0]))
        elif action in TOLD:
            marks.append((time, TOLD[action], values[0]))
        elif action == "oven":
            marks.append((time, "grill" if values[1] is None else "oven", *values))

    session = Session.replay(log, watch)
    return Story(begun, band, session.air, session.joints, aims, settings, marks)
