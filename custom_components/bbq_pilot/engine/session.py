"""A cook: any number of probes, of any thermometer, each with its own job.

Everything that happens is written in a log, in order. Playing the log again
gives the same cook: after a restart, and later to learn from it.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from contextlib import suppress
from dataclasses import dataclass, field, replace
import logging
from typing import Any

from .controls import advise, make_pit
from .cuts import CUTS, Cut
from .meat import (
    SETTLES,
    Fit,
    Forecast,
    Pace,
    Rest,
    ahead,
    beginning,
    fit,
    forecast,
    pace,
    rest,
    slope,
    stalled,
)
from .pit import GRILLS, USUAL, VENTS, Advice, Pit, setting
from .probes import AIR, FAST_AIR, Check, core_limits

_LOGGER = logging.getLogger(__name__)

PIT = "pit"
OFF = "off"

FRESH = 300.0  # Seconds for which a reading is good
EVERY = 15.0  # Seconds between the readings that are kept
KNOWN = 8.0  # Degrees that the core has to rise before times are given
SOON = 300.0  # Seconds before the meat is to be taken off
APART = 25.0  # Degrees between two probes of the grill that are too many
APART_FOR = 600.0  # Seconds of it before telling
AWAY = 40.0  # Degrees: a probe so far off isn't on the grill yet
MOVING = 900.0  # Seconds around the moment when a probe is said to have been moved
SLOW = (55.0, 85.0)  # Where the core of long cooks can stop for hours
PATIENCE = 2700.0  # Seconds without changes that are always too many
MARKS = 50  # Of the same kind on a piece of meat: each one takes time to work out
WRAP = 68.0  # Core temperature from which long cooks can be wrapped

# Advice that is worth an alert
TOLD = {"open", "close", "change", "fuel", "lid", "raise", "lower", "out", "low", "high"}

# Phases of a piece of meat
WAITING = "waiting"  # No probe in it yet
ESTIMATING = "estimating"
COOKING = "cooking"
STALLED = "stalled"
NEARLY = "nearly"
REMOVE = "remove"
RESTING = "resting"
READY = "ready"


@dataclass(slots=True)
class Joint:
    """A piece of meat on the grill."""

    cut: Cut
    target: float
    name: str = ""
    size: float | None = None  # As the size of a cut, when it is known
    core: list[tuple[float, float]] = field(default_factory=list)
    wrapped: float | None = None
    removed: float | None = None
    phase: str = WAITING
    found: Fit | None = None
    plan: Forecast | None = None
    rest: Rest | None = None
    highest: float = 0.0  # Since it was taken off
    stitch: bool = False
    shifted: tuple[float, float] | None = None  # The last time it was stitched, and by how much
    placed: float | None = None  # When it was put on, if they said so
    moved: float | None = None  # When its probe was put in another spot
    # When it went into an oven, or that was set to something else, and how hot it
    # is. None is for when it went back on the grill
    ovens: list[tuple[float, float | None]] = field(default_factory=list)
    behinds: list[float] = field(default_factory=list)  # When a spot that was less done was found
    closed: bool = False  # It is over for this cook, that goes on with other meat
    sources: frozenset[str] = frozenset()  # Probes that decided the last reading
    said: set[str] = field(default_factory=set)
    born: float = 0.0  # When it was chosen, to tell it from what was in its place before

    @property
    def since(self) -> float:
        """Since when it is this meat, in this spot: what was said before isn't about it."""
        return max(self.born, self.placed or 0.0, *self.behinds[-1:])

    @property
    def radius(self) -> float:
        """How far the core is from the surface."""
        return self.cut.radius * ((self.size or self.cut.size) / self.cut.size)

    @property
    def unsafe(self) -> bool:
        """Whether food agencies ask for more than the target."""
        return self.target < self.cut.safe

    def add(self, time: float, value: float) -> None:
        """Take in a temperature of the core."""
        if self.stitch and self.core:
            # Another probe, or the same one in another spot: what was measured
            # before is moved, to keep how fast it went up
            step = value - self.core[-1][1]
            if abs(step) > 1:
                self.core = [(when, before + step) for when, before in self.core]
                self.shifted = (time, step)
        self.stitch = False
        self.core.append((time, value))

    @property
    def oven(self) -> float | None:
        """How hot the oven is, when it is in one."""
        return self.ovens[-1][1] if self.ovens else None

    def spot(self) -> list[tuple[float, float]]:
        """What its probe would have measured, always in the spot where it is now.

        All the spots go up in the same way, some slower: the readings of the
        one before are brought down to where this one was found.
        """
        core = self.core
        for found in self.behinds:
            old = [reading for reading in core if reading[0] <= found]
            new = [reading for reading in core if reading[0] >= found + SETTLES]
            if old and new and old[-1][1] - old[0][1] > KNOWN:
                least = old[0][1]
                part = (new[0][1] - least) / (old[-1][1] - least)
                if 0 < part < 1:
                    old = [(time, least + (value - least) * part) for time, value in old]
            core = old + new
        return core

    def around(self, air: list[tuple[float, float]]) -> list[tuple[float, float]]:
        """The air around it: of the grill, and then of the oven."""
        if not self.ovens:
            return air
        now = self.core[-1][0]
        result = [reading for reading in air if reading[0] < self.ovens[0][0]]
        for (since, degrees), (until, _) in zip(self.ovens, [*self.ovens[1:], (now + 1, None)], strict=True):
            if degrees is None:
                result += [reading for reading in air if since <= reading[0] < until]
            else:
                result += [(since + 60.0 * index, degrees) for index in range(int((until - since) // 60) + 1)]
        return result

    @property
    def settled(self) -> list[float]:
        """When its probe had warmed up, each time that it was in another spot."""
        times = (self.placed, self.moved, self.shifted[0] if self.shifted else None)
        return [time + SETTLES for time in times if time is not None]

    def pace(self, time: float) -> Pace | None:
        """How fast it is going up, while it is on the grill."""
        if self.removed is not None or not self.core or time - self.core[-1][0] > FRESH:
            return None
        return pace(self.core, max(self.settled, default=0.0))

    def paces(self, points: int) -> list[tuple[float, float]]:
        """The same all along the cook, to draw it."""
        core = [reading for reading in self.core if self.removed is None or reading[0] <= self.removed]
        marks = self.settled
        line = []
        for end in range(len(core), 0, -max(1, -(-len(core) // points))):
            time = core[end - 1][0]
            found = pace(core[:end], max((mark for mark in marks if mark - SETTLES <= time), default=0.0))
            if found:
                line.append((time, found.rate))
        return line[::-1]

    def moving(self, time: float) -> bool:
        """Whether its probe has just been moved."""
        return self.moved is not None and time - self.moved <= MOVING

    def move(self, time: float) -> None:
        """The probe is in another spot: what it measured before was true there."""
        if self.shifted and time - self.shifted[0] <= MOVING:
            # It was noticed before they said it
            time, step = self.shifted
            self.core = [(when, value - step if when < time else value) for when, value in self.core]
        if self.moved is not None and self.moved < time:
            # Only the last spot and the one before are told apart
            old = [value for when, value in self.core if when < self.moved]
            new = [value for when, value in self.core if when >= self.moved]
            if old and new:
                step = new[0] - old[-1]
                self.core = [
                    (when, value + step if when < self.moved else value) for when, value in self.core
                ]
        self.shifted = None
        self.stitch = False
        self.moved = time if self.core else None


@dataclass(frozen=True, slots=True)
class Event:
    """Something worth telling."""

    time: float
    kind: str
    joint: str | None = None
    probe: str | None = None  # When it is about a single one


@dataclass(slots=True, eq=False)
class Session:
    """A cook, from lighting the fire to serving."""

    pit: Pit
    target: float
    band: float = 8.0
    # What each probe measures: the grill, a piece of meat (its key) or nothing
    jobs: dict[str, str] = field(default_factory=dict)
    joints: dict[str, Joint] = field(default_factory=dict)
    advice: Advice | None = None
    events: list[Event] = field(default_factory=list)
    log: list[list[Any]] = field(default_factory=list)
    air: list[tuple[float, float]] = field(default_factory=list)
    latest: dict[str, tuple[float, float]] = field(default_factory=dict)
    checks: dict[str, Check] = field(default_factory=dict)
    # The probes whose mean is the temperature of the grill, and how far each
    # one usually is from it: when one goes quiet, the others don't make a step
    group: set[str] = field(default_factory=set)
    apart: dict[str, float] = field(default_factory=dict)
    level: tuple[float, float] | None = None  # When, and the last mean
    regroup: bool = False  # One of them was given another job
    far: float = 0.0  # Degrees between the hottest and the coldest of them
    split: float | None = None  # Since when they are too far from each other
    said: set[tuple[str, str]] = field(default_factory=set)
    replaying: bool = False
    failed: bool = False  # It couldn't be worked out the last time
    pit_lost: bool = False

    @property
    def idle(self) -> bool:
        """Nothing is left on the grill: the meat went on in an oven."""
        joints = self.joints.values()
        return any(joint.ovens for joint in joints) and all(
            joint.removed is not None or joint.oven is not None for joint in joints
        )

    def holds(self, key: str) -> bool:
        """Whether this piece of meat is still followed here."""
        return key in self.joints and not self.joints[key].closed

    @classmethod
    def start(
        cls,
        time: float,
        grill: str = "weber_master_touch",
        target: float = 110.0,
        outside: float = 15.0,
        vents: tuple[float, ...] = (1.0, 1.0),
        learnt: tuple[float, float] | None = None,
        band: float = 8.0,
        strategy: str = USUAL,
    ) -> Session:
        """Begin a cook. `learnt` is what `carry_on` gave after the last one."""
        kind = GRILLS[grill]
        pit = make_pit(kind, setting(kind, vents), outside, learnt=learnt, strategy=strategy)
        session = cls(pit, target, band)
        session.log.append(
            [
                time,
                "start",
                grill,
                target,
                outside,
                list(vents),
                list(learnt) if learnt else None,
                band,
                strategy,
            ]
        )
        return session

    @classmethod
    def replay(
        cls, log: Iterable[list[Any]], watch: Callable[[Session, float, str], None] | None = None
    ) -> Session:
        """The same cook again, from its log. `watch` is called after each entry."""
        entries = iter(log)
        time, _, grill, target, outside, vents, learnt, band, *strategy = next(entries)
        session = cls.start(
            time,
            grill,
            target,
            outside,
            tuple(vents),
            tuple(learnt) if learnt else None,
            band,
            *strategy,
        )
        session.replaying = True
        last = time
        for when, action, *values in entries:
            getattr(session, action)(when, *values)
            if watch:
                watch(session, when, action)
            last = when
        session.replaying = False
        session.update(last)
        # They were told the first time
        session.events.clear()
        return session

    # What happens

    def put(
        self,
        time: float,
        key: str,
        cut: str | dict[str, Any],
        target: float | None = None,
        name: str = "",
        size: float | None = None,
    ) -> None:
        """Add a piece of meat, or change how it is to be done.

        A cut added by who cooks comes whole: it can be changed or deleted later.
        """
        kind = CUTS[cut] if isinstance(cut, str) else Cut.own(cut)
        goal = target if target is not None else next(iter(kind.doneness.values()))
        joint = self.joints.get(key)
        if joint and (joint.closed or (joint.removed is not None and joint.cut.key != kind.key)):
            joint = None  # Something else is cooked in its place
        if joint:
            joint.cut, joint.target, joint.name, joint.size = kind, goal, name, size
            joint.said -= {NEARLY, REMOVE}
        else:
            self.joints[key] = Joint(kind, goal, name, size, born=time)
        self.log.append([time, "put", key, cut, target, name, size])

    def drop(self, time: float, key: str) -> None:
        """Forget a piece of meat."""
        del self.joints[key]
        for probe, job in self.jobs.items():
            if job == key:
                self.jobs[probe] = OFF
                self._forget(time, probe)
        self.log.append([time, "drop", key])

    def close(self, time: float, key: str) -> None:
        """This piece of meat is over, and stays in the story of the cook."""
        for probe, job in list(self.jobs.items()):
            if job == key:
                self.assign(time, probe, OFF)
        joint = self.joints[key]
        joint.closed, joint.phase = True, READY
        self.log.append([time, "close", key])

    def assign(self, time: float, probe: str, job: str) -> None:
        """Say what a probe measures, from now on."""
        if job not in (PIT, OFF) and job not in self.joints:
            raise ValueError(f"There is no {job} on the grill")
        for changed in {self.jobs.get(probe), job}:
            if changed in self.joints:
                self.joints[changed].stitch = True
        self.jobs[probe] = job
        # What it measured until now was something else
        self._forget(time, probe)
        self.log.append([time, "assign", probe, job])

    def _forget(self, time: float, probe: str) -> None:
        self.latest.pop(probe, None)
        self.checks[probe] = Check(time)
        if probe in self.group:
            self.group.discard(probe)
            self.regroup = True
        self.said = {said for said in self.said if said[1] != probe}

    def read(self, time: float, probe: str, value: float) -> None:
        """Take in a reading. Sockets with no probe give impossible ones."""
        if not -30 < value < 400 or self.jobs.get(probe, OFF) == OFF:
            return
        check = self.checks.setdefault(probe, Check(time))
        if check.heard is not None and time - check.heard < EVERY:
            return
        self.log.append([time, "read", probe, value])
        job = self.jobs[probe]
        if job == PIT:
            limits = AIR if self.pit.grill.control == VENTS else FAST_AIR
            others = [self.checks[other] for other in self._now(time, PIT) if other != probe]
            if not check.take(time, value, limits, not any(other.steady(time) for other in others)):
                return
            self.latest[probe] = (time, value)
            if self.idle:
                return  # It is cooling down, or used for something else
            mean = self._mean(time)
            self.air.append((time, mean))
            self.pit.read(time, mean)
            return
        joint = self.joints[job]
        if joint.removed is not None:
            check.believe(time, value)  # Probes are pulled out while it rests
        elif not check.take(time, value, core_limits(joint.radius)):
            return
        self.latest[probe] = (time, value)
        if joint.phase != READY:
            # With more probes in the same meat, the coldest one decides
            around = self._now(time, job)
            coldest = min(around.values())
            if joint.moving(time):
                check.forgive(joint.moved - MOVING)
            if joint.removed is None and (
                (check.stepped and not joint.moving(time)) or joint.sources != around.keys()
            ):
                joint.stitch = True
            joint.sources = frozenset(around)
            joint.add(time, coldest)
            if joint.removed is not None:
                joint.highest = max(joint.highest, coldest)

    def vents(self, time: float, *values: float) -> None:
        """The vents, the knobs or the thermostat were moved."""
        if (vents := setting(self.pit.grill, values)) == self.pit.vents:
            return
        self.pit.move(time, vents)
        self.log.append([time, "vents", *values])

    def correct(self, time: float, *values: float) -> None:
        """The vents or the knobs already were here: nobody moved them now."""
        if (vents := setting(self.pit.grill, values)) == self.pit.vents:
            return
        self.pit.correct(vents)
        self.log.append([time, "correct", *values])

    def charcoal(self, time: float, charcoal: str) -> None:
        """How the charcoal is laid."""
        self.pit.charcoal = charcoal
        self.log.append([time, "charcoal", charcoal])

    def strategy(self, time: float, strategy: str) -> None:
        """The vents are going to be used in another way."""
        self.pit.strategy = strategy
        self.log.append([time, "strategy", strategy])

    def outside(self, time: float, temperature: float) -> None:
        """The weather changed."""
        if abs(temperature - self.pit.outside) >= 0.5:
            self.pit.outside = temperature
            self.log.append([time, "outside", temperature])

    def aim(self, time: float, target: float) -> None:
        """Change the temperature of the grill to aim for."""
        if target != self.target:
            self.target = target
            self.log.append([time, "aim", target])

    def wrap(self, time: float, key: str, wrapped: bool = True) -> None:
        """The meat was wrapped, or unwrapped."""
        self.joints[key].wrapped = time if wrapped else None
        self.log.append([time, "wrap", key, wrapped])

    def place(self, time: float, key: str) -> None:
        """The meat goes on the grill now: what its probe said before was something else."""
        joint = self.joints[key]
        joint.core = joint.core[-1:]
        joint.placed = time
        joint.moved = joint.shifted = joint.wrapped = joint.removed = None
        joint.found = joint.plan = joint.rest = None
        joint.stitch = False
        joint.behinds.clear()
        joint.ovens.clear()
        joint.said.clear()
        joint.phase = ESTIMATING if joint.core else WAITING
        for probe, job in self.jobs.items():
            if job == key:
                self.checks[probe] = Check(time)
        self.log.append([time, "place", key])

    def move(self, time: float, key: str) -> None:
        """The probe was put in another spot of the same meat."""
        self._shift(time, key)
        self.log.append([time, "move", key])

    def behind(self, time: float, key: str) -> None:
        """Another spot is less done, and the probe is there now: it isn't ready."""
        joint = self.joints[key]
        if joint.removed is not None and joint.core:
            # Since it was taken off the probe has been in and out
            joint.core = [reading for reading in joint.core if reading[0] <= joint.removed]
            joint.core.append((time, joint.core[-1][1]))
            joint.removed = joint.rest = None
        joint.phase = COOKING
        self._shift(time, key)
        joint.behinds = [*joint.behinds, time][-MARKS:]
        self.log.append([time, "behind", key])

    def oven(self, time: float, key: str, degrees: float | None) -> None:
        """The meat goes on in an oven this hot, or back on the grill."""
        joint = self.joints[key]
        joint.ovens = [*joint.ovens, (time, degrees)][-MARKS:]
        joint.removed = joint.rest = None
        joint.said -= {NEARLY, REMOVE}
        joint.phase = COOKING if joint.core else WAITING
        self.log.append([time, "oven", key, degrees])

    def _shift(self, time: float, key: str) -> None:
        joint = self.joints[key]
        joint.move(time)
        for probe, job in self.jobs.items():
            if job == key and probe in self.checks:
                self.checks[probe].forgive(time - MOVING)
        joint.said -= {NEARLY, REMOVE}
        if joint.phase in (NEARLY, REMOVE):
            joint.phase = COOKING

    def remove(self, time: float, key: str, removed: bool = True) -> None:
        """The meat was taken off the grill, or put back."""
        joint = self.joints[key]
        if removed and joint.core:
            if joint.found is None or joint.found.time < joint.core[-1][0] - 60:
                with suppress(ArithmeticError, ValueError):
                    self._look(key, joint)
            joint.rest = rest(joint.found) if joint.found else None
            joint.highest = joint.core[-1][1]
        joint.removed = time if removed else None
        joint.phase = RESTING if removed else COOKING
        self.log.append([time, "remove", key, removed])

    # What to make of it

    def _now(self, time: float, job: str, among: Iterable[str] | None = None) -> dict[str, float]:
        """The latest readings of the probes with this job.

        Those that keep jumping count only when there is nothing better.
        """
        around = {
            probe: value
            for probe, (when, value) in self.latest.items()
            if self.jobs.get(probe) == job and time - when <= FRESH and (among is None or probe in among)
        }
        good = {probe: value for probe, value in around.items() if not self.faulty(probe)}
        return good or around

    def quiet(self, probe: str, usual: float, step: float) -> float:
        """Seconds without any change that are normal for this probe.

        In the stall the core can take many minutes to move by a single `step`,
        the smallest that the thermometer shows.
        """
        joint = self.joints.get(self.jobs.get(probe, OFF))
        if joint is None or joint.removed is not None or not joint.core:
            return usual
        now = joint.core[-1][1]
        if not SLOW[0] <= now <= SLOW[1]:
            return usual
        # How fast it was going until the last change
        last = next((index for index, (_, value) in enumerate(joint.core) if value == now), 0)
        since = max(joint.core[last][0] - 2400, joint.moved or 0)
        recent = [reading for reading in joint.core[: last + 1] if reading[0] >= since]
        if len(recent) < 2 or recent[-1][0] - recent[0][0] < 1200:
            return usual
        return max(usual, min(PATIENCE, 10 * step / max(abs(slope(recent)), 1e-6)))

    def faulty(self, probe: str) -> bool:
        """Whether this probe keeps jumping."""
        return probe in self.checks and self.checks[probe].faulty

    def _level(self, around: dict[str, float]) -> float:
        """The mean of the probes of the grill, also when some are missing."""
        known = [probe for probe in around if probe in self.group] or list(around)
        whole = self.group <= around.keys()
        return sum(around[probe] - (0.0 if whole else self.apart.get(probe, 0.0)) for probe in known) / len(
            known
        )

    def _mean(self, time: float) -> float:
        """The temperature of the grill, after a new reading."""
        around = self._now(time, PIT)
        before = None
        if self.regroup or not self.group & around.keys():
            # Other probes from now on: that isn't the grill getting hotter or colder
            if self.level and time - self.level[0] <= FRESH:
                before = self.level[1]
            self.group = self.group & around.keys() or set(around)
            self.apart = {}
            self.regroup = False
        level = self._level(around)
        new = {
            probe for probe, value in around.items() if probe not in self.group and abs(value - level) <= AWAY
        }
        if new:
            before = level if before is None else before
            if not self.group <= around.keys():
                self.apart |= {probe: around[probe] - level for probe in new}
            self.group |= new
            level = self._level(around)
        if before is not None and abs(level - before) <= AWAY:
            self.pit.shift(level - before)
        if self.group <= around.keys() and self.pit.lid is None:
            for probe in self.group:
                off = around[probe] - level
                self.apart[probe] = self.apart.get(probe, off) * 0.9 + off * 0.1
        self.level = (time, level)
        self.far = max(around.values()) - min(around.values())
        if self.pit.lid is None and self.far > APART:
            self.split = self.split or time
        elif self.far < APART * 0.6:
            self.split = None
            self.said.discard(("apart", PIT))
        return level

    def temperature(self, time: float, job: str = PIT, among: Iterable[str] | None = None) -> float | None:
        """The temperature now of the grill or of a piece of meat."""
        around = self._now(time, job, among)
        if not around:
            return None
        return self._level(around) if job == PIT else min(around.values())

    def _tell(self, time: float, kind: str, key: str | None = None, probe: str | None = None) -> None:
        self.events.append(Event(time, kind, key, probe))

    def trouble(self, time: float, probe: str) -> str | None:
        """What is wrong with a probe that is used."""
        job = self.jobs.get(probe, OFF)
        if job == OFF or (
            self.idle if job == PIT else job in self.joints and self.joints[job].removed is not None
        ):
            return None
        check = self.checks[probe]
        check.age(time)
        if time - (check.since if check.heard is None else check.heard) > FRESH:
            return "lost_probe"
        return "jumpy" if check.faulty else None

    def _mind_probes(self, time: float) -> None:
        """Tell which probes can't be trusted."""
        for probe, job in self.jobs.items():
            trouble = self.trouble(time, probe)
            for kind in ("lost_probe", "jumpy"):
                if kind != trouble:
                    self.said.discard((kind, probe))
            if trouble is None or (trouble, probe) in self.said:
                continue
            if trouble == "lost_probe" and not self._now(time, job):
                continue  # There is an alert for when none is left
            self.said.add((trouble, probe))
            self._tell(time, trouble, job if job != PIT else None, probe)
        if (
            self.split
            and not self.idle
            and time - self.split >= APART_FOR
            and ("apart", PIT) not in self.said
        ):
            self.said.add(("apart", PIT))
            self._tell(time, "apart")

    def _look(self, key: str, joint: Joint) -> None:
        """Compare the model with the readings of a piece of meat."""
        if joint.core[-1][0] - joint.core[0][0] < 300:
            return
        core = joint.spot()
        if core[-1][0] - core[beginning(core)][0] < 60:
            return  # The probe is still cooling down to the temperature of the meat
        begun = joint.core[0][0]
        air = joint.around([reading for reading in self.air if reading[0] >= begun])
        # The grill has to be measured almost all the time
        enough = len(air) > 5 and air[0][0] - begun < 1200 and joint.core[-1][0] - air[-1][0] < 1200
        joint.found = fit(
            core,
            air if enough else None,
            joint.radius,
            self.target if joint.oven is None else joint.oven,
            joint.wrapped,
            joint.found.meat if joint.found else None,
            joint.cut.shape,
            joint.cut.kind,
            None if joint.behinds and joint.moved == joint.behinds[-1] else joint.moved,
        )
        if joint.ovens:
            # What was around it before doesn't tell what comes now
            since = joint.ovens[-1][0]
            lately = [value for time, value in self.air if time >= since]
            air_now = joint.oven or (ahead(lately, self.target) if lately else self.target)
            joint.found = replace(joint.found, air=air_now)

    def _judge(self, time: float, key: str, joint: Joint) -> None:
        """Decide what to say about a piece of meat."""
        if joint.phase == READY:
            return
        if joint.removed is not None:
            passed = time - joint.removed
            least = joint.cut.rest[0] * 60
            falling = bool(joint.core) and joint.core[-1][1] < joint.highest - 0.3
            peaked = joint.rest is None or passed >= joint.rest.seconds
            if passed >= least and (falling or peaked):
                joint.phase = READY
                # It was taken off too early, or cooled down too fast
                short = joint.core and joint.highest < joint.target - 1.5
                self._tell(time, "short" if short else READY, key)
            return
        if not joint.core or time - joint.core[-1][0] > FRESH:
            if joint.core and "lost" not in joint.said:
                joint.said.add("lost")
                self._tell(time, "lost", key)
            return
        joint.said.discard("lost")
        if joint.behinds and time < joint.behinds[-1] + SETTLES + 60:
            # Not known yet how much less done that spot is
            joint.plan = None
            joint.phase = ESTIMATING
            return
        self._look(key, joint)
        now = joint.core[-1][1]
        found = joint.found
        if found is None:
            joint.phase = ESTIMATING
            return
        # Even a guess is enough when it is almost there
        if found.risen >= KNOWN or now > joint.target - 12:
            joint.plan = forecast(found, joint.target, joint.cut.carryover, joint.wrapped is not None)
            left = joint.plan.remove_in
        else:
            joint.plan, left = None, None

        before = joint.phase
        if now >= joint.target or left == 0:
            joint.phase = REMOVE
        elif before == REMOVE and joint.plan and now >= joint.plan.remove_at - 1.5:
            pass  # A reading a bit lower doesn't change it
        elif left is not None and left <= SOON:
            joint.phase = NEARLY
        elif joint.plan is None:
            joint.phase = ESTIMATING
        else:
            here = [reading for reading in joint.core if reading[0] >= (joint.moved or 0)]
            joint.phase = STALLED if stalled(here) else COOKING
        for phase in (NEARLY, REMOVE, STALLED):
            if joint.phase == phase and phase not in joint.said:
                joint.said.add(phase)
                if phase != STALLED or joint.oven is None:
                    self._tell(time, phase, key)
        if (
            joint.cut.wrap_rest
            and joint.wrapped is None
            and WRAP <= now < joint.target - 10
            and "wrap" not in joint.said
        ):
            joint.said.add("wrap")
            self._tell(time, "wrap", key)

    def _do_without(self, time: float, key: str, joint: Joint) -> None:
        """Without times, at least tell when the target is reached. The other meat goes on."""
        if "failed" not in joint.said:
            joint.said.add("failed")
            _LOGGER.exception("The times of %s can't be worked out", key)
        joint.plan = None
        joint.phase = REMOVE if joint.core[-1][1] >= joint.target else ESTIMATING
        if joint.phase == REMOVE and REMOVE not in joint.said:
            joint.said.add(REMOVE)
            self._tell(time, REMOVE, key)

    def update(self, time: float) -> None:
        """Work everything out again. Once a minute is enough."""
        if self.replaying:
            return
        if self.idle:
            self.advice = None
            self.pit_lost = False
        elif self._now(time, PIT):
            self.pit_lost = False
            before = self.advice.action if self.advice else None
            self.advice = advise(self.pit, self.target, self.band)
            if self.advice.action != before and self.advice.action in TOLD:
                self._tell(time, self.advice.action)
        else:
            self.advice = None
            if self.air and PIT in self.jobs.values() and not self.pit_lost:
                self.pit_lost = True
                self._tell(time, "lost_pit")
        self._mind_probes(time)
        for key, joint in self.joints.items():
            try:
                self._judge(time, key, joint)
            except ArithmeticError, ValueError:
                self._do_without(time, key, joint)
