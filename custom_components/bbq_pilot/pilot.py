"""A grill: its settings, the cook that is going on and the ones before."""

from __future__ import annotations

import asyncio
from collections.abc import Callable
from datetime import datetime, timedelta
import logging
from typing import Any

from homeassistant.components.sensor import SensorDeviceClass
from homeassistant.components.weather import ATTR_WEATHER_TEMPERATURE, ATTR_WEATHER_TEMPERATURE_UNIT
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    ATTR_DEVICE_CLASS,
    ATTR_TEMPERATURE,
    ATTR_UNIT_OF_MEASUREMENT,
    UnitOfTemperature,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util
from homeassistant.util.unit_conversion import TemperatureConverter

from .const import (
    CONF_BAND,
    CONF_BURNERS,
    CONF_GRILL,
    CONF_NOTIFY,
    CONF_OUTSIDE,
    CONF_PROBES,
    CONF_SETPOINT,
    DEFAULT_BAND,
    DEFAULT_TARGET,
    DOMAIN,
    NONE,
    USUAL_OUTSIDE,
)
from .engine.controls import LEAST, MOST, TURNS
from .engine.cuts import CUTS, Cut
from .engine.meat import Pace
from .engine.pit import (
    BURNERS,
    CHARCOAL,
    GRILLS,
    NOTHING,
    PILE,
    STRATEGIES,
    THERMOSTAT,
    USUAL,
    VENTS,
    Advice,
    Setting,
    carry_on,
)
from .engine.session import OFF, PIT, Event, Joint, Session
from .engine.story import Story, story
from .notifications import async_notify
from .own_cuts import name_error, own_cuts, save_cut

_LOGGER = logging.getLogger(__name__)

TICK = timedelta(seconds=30)
# Some integrations keep the last temperature when the thermometer goes away. These
# are the seconds without any change after which it isn't taken as a new reading:
# more of them when the thermometer only tells whole degrees
STILL = 300
STILL_WHOLE = 900
SAVE_EVERY = 300  # Seconds between the times the readings are saved
KEEP = 200  # Cooks in the diary
KEEP_LOGS = 40  # Cooks of which every reading is kept
VERSION = 1
COOLEST_OVEN, USUAL_OVEN, HOTTEST_OVEN = 60, 125, 300

type PilotEntry = ConfigEntry[Pilot]
type Listener = Callable[[Event], None]


def _store(hass: HomeAssistant, entry_id: str, name: str) -> Store[dict[str, Any]]:
    return Store(hass, VERSION, f"{DOMAIN}.{entry_id}.{name}")


def _whole(value: str) -> bool:
    """Whether a state is a number without decimals."""
    try:
        return float(value).is_integer()
    except ValueError:
        return True


class Pilot:
    """Everything about one grill."""

    def __init__(self, hass: HomeAssistant, entry: PilotEntry) -> None:
        """Begin with the usual settings."""
        self.hass = hass
        self.entry = entry
        self.options, self.title = dict(entry.options), entry.title
        self.grill = GRILLS[entry.data[CONF_GRILL]]
        self.probes: list[str] = entry.options[CONF_PROBES]
        # Every probe could be in a different piece of meat
        self.places = [f"meat_{index + 1}" for index in range(max(1, len(self.probes)))]
        self.session: Session | None = None
        self.device_id = ""  # Of the grill, for the places of the meat
        self.target = DEFAULT_TARGET
        # What can be set, and where it is now. Vents are the usual case
        self.controls: tuple[str, ...] = {
            VENTS: ("bottom", "top"),
            BURNERS: tuple(f"burner_{index + 1}" for index in range(entry.data.get(CONF_BURNERS, 3))),
            THERMOSTAT: ("setpoint",),
            NOTHING: (),
        }[self.grill.control]
        self.vents: tuple[float, ...] = (
            (DEFAULT_TARGET,) if self.grill.control == THERMOSTAT else tuple(1.0 for _ in self.controls)
        )
        self.strategy = USUAL
        self.charcoal = PILE
        self.jobs: dict[str, str] = {}
        self.meats: dict[str, dict[str, Any]] = {}
        self.learnt: tuple[float, float] | None = None
        self.diary: list[dict[str, Any]] = []
        self._store = _store(hass, entry.entry_id, "now")
        self._diary = _store(hass, entry.entry_id, "diary")
        self._lock = asyncio.Lock()
        self._listeners: set[Callable[[], None]] = set()
        self._alerts: set[Listener] = set()
        self._saved = 0.0
        self.said: dict[str, float] = {}  # When each alert was last sent

    # Keeping things

    async def async_load(self) -> None:
        """Go back to where it was, even in the middle of a cook."""
        self.diary = ((await self._diary.async_load()) or {}).get("cooks", [])
        data = await self._store.async_load() or {}
        self.target = data.get("target", DEFAULT_TARGET)
        if len(vents := data.get("vents", ())) == len(self.controls):
            self.vents = tuple(vents)
        self.strategy = data["strategy"] if data.get("strategy") in STRATEGIES else USUAL
        self.charcoal = data["charcoal"] if data.get("charcoal") in CHARCOAL else PILE
        self.learnt = tuple(data["learnt"]) if data.get("learnt") else None
        self.meats = {key: meat for key, meat in data.get("meats", {}).items() if key in self.places}
        # At first: one for the grill, and the others each in its own meat
        usual = dict(zip(self.probes, [PIT, *self.places], strict=False))
        jobs = data.get("jobs", {})
        self.jobs = {probe: jobs.get(probe, usual[probe]) for probe in self.probes}
        self.jobs = {
            probe: job if job in (PIT, OFF, *self.places) else OFF for probe, job in self.jobs.items()
        }
        if log := data.get("log"):
            try:
                self.session = await self.hass.async_add_executor_job(Session.replay, log)
            except AttributeError, IndexError, KeyError, TypeError, ValueError:
                _LOGGER.exception("The cook that was going on can't be read again")
                await _store(self.hass, self.entry.entry_id, "unreadable").async_save({"log": log})
            else:
                now = self._now()
                self.session.band = self.entry.options.get(CONF_BAND, DEFAULT_BAND)
                for probe in list(self.session.jobs):
                    if probe not in self.probes:
                        self.session.assign(now, probe, OFF)
                for place in list(self.session.joints):
                    if place not in self.places:
                        self.session.drop(now, place)
                self._share_jobs(now)

    @callback
    def _data(self) -> dict[str, Any]:
        return {
            "target": self.target,
            "vents": list(self.vents),
            "strategy": self.strategy,
            "charcoal": self.charcoal,
            "jobs": dict(self.jobs),
            "meats": {key: dict(meat) for key, meat in self.meats.items()},
            "learnt": list(self.learnt) if self.learnt else None,
            "log": list(self.session.log) if self.session else None,
        }

    async def async_save(self) -> None:
        """Save everything now."""
        self._saved = self._now()
        await self._store.async_save(self._data())

    # What can be set

    def positions(self, control: str) -> tuple[float, ...]:
        """Where a vent or a knob can be. A thermostat can be anywhere."""
        if self.grill.control == BURNERS:
            return TURNS
        return getattr(self.grill, control) if self.grill.control == VENTS else ()

    def shown(self, setting: Setting) -> dict[str, int]:
        """A setting as people see it: percentages, or degrees."""
        times = 1 if self.grill.control == THERMOSTAT else 100
        return {
            control: round(value * times)
            for control, value in zip(self.controls, setting.values, strict=True)
        }

    async def async_show(self, values: dict[str, float]) -> None:
        """Take a setting as people see it."""
        times = 1 if self.grill.control == THERMOSTAT else 100
        await self.async_move(**{control: value / times for control, value in values.items()})

    @property
    def tells(self) -> bool:
        """Whether the grill itself says what it is set to: then nobody has to."""
        return self.grill.control == THERMOSTAT and bool(self.entry.options.get(CONF_SETPOINT))

    def _setpoint(self) -> float | None:
        """What the grill is set to, when it says so itself."""
        return self.measure(self.entry.options[CONF_SETPOINT]) if self.tells else None

    # Telling the entities

    @callback
    def async_listen(self, listener: Callable[[], None]) -> Callable[[], None]:
        """Call when something changes."""
        self._listeners.add(listener)
        return lambda: self._listeners.discard(listener)

    @callback
    def async_listen_alerts(self, listener: Listener) -> Callable[[], None]:
        """Call when there is something to tell."""
        self._alerts.add(listener)
        return lambda: self._alerts.discard(listener)

    @callback
    def tell(self) -> None:
        """Something changed."""
        for listener in list(self._listeners):
            listener()

    # Measuring

    @staticmethod
    def _now() -> float:
        return dt_util.utcnow().timestamp()

    def measure(self, entity_id: str) -> float | None:
        """The temperature of an entity now, in Celsius."""
        if (state := self.hass.states.get(entity_id)) is None:
            return None
        if state.domain == "weather":
            value = state.attributes.get(ATTR_WEATHER_TEMPERATURE)
            unit = state.attributes.get(ATTR_WEATHER_TEMPERATURE_UNIT)
        elif state.domain in ("climate", "water_heater"):
            # Home Assistant already gives them in the unit of the user
            value, unit = state.attributes.get(ATTR_TEMPERATURE), self.hass.config.units.temperature_unit
        else:
            value, unit = state.state, state.attributes.get(ATTR_UNIT_OF_MEASUREMENT)
        try:
            number = float(value)
        except TypeError, ValueError:
            return None
        if unit == UnitOfTemperature.FAHRENHEIT:
            number = TemperatureConverter.convert(number, unit, UnitOfTemperature.CELSIUS)
        return number if -60 < number < 400 else None

    def still(self, probe: str) -> bool:
        """Whether the thermometer of a probe has stopped telling anything new."""
        if (state := self.hass.states.get(probe)) is None:
            return False
        registry = er.async_get(self.hass)
        entry = registry.async_get(probe)
        around = [state]
        if entry and entry.device_id:
            # An unchanged temperature may be true: the other probes tell if it's alive
            around += [
                other
                for item in er.async_entries_for_device(registry, entry.device_id)
                if item.platform == entry.platform
                and item.entity_id != probe
                and (other := self.hass.states.get(item.entity_id))
            ]
        warm = [
            item for item in around if item.attributes.get(ATTR_DEVICE_CLASS) == SensorDeviceClass.TEMPERATURE
        ]
        whole = all(_whole(item.state) for item in warm or [state])
        # The signal can go on when the temperatures don't, so it only counts
        # when whole degrees change too seldom to tell
        last = max(item.last_reported for item in (around if whole else [state, *warm]))
        usual = STILL_WHOLE if whole else STILL
        if self.session:
            usual = self.session.quiet(probe, usual, 1.0 if whole else 0.1)
        return self._now() - last.timestamp() > usual

    @property
    def fahrenheit(self) -> bool:
        """What the user reads temperatures in."""
        return self.hass.config.units.temperature_unit == UnitOfTemperature.FAHRENHEIT

    def pace(self, place: str) -> Pace | None:
        """How fast a piece of meat is going up."""
        joint = self.joint(place)
        return joint.pace(self._now()) if joint else None

    def temperature(self, job: str) -> float | None:
        """What the probes with this job measure now."""
        values = {
            probe: value
            for probe, its in self.jobs.items()
            if its == job
            and (value := self.measure(probe)) is not None
            and self.trouble(probe) != "lost_probe"
        }
        if not values:
            return None
        if self.session and (known := self.session.temperature(self._now(), job, values)) is not None:
            return known  # Without the jumps of a bad probe
        return sum(values.values()) / len(values) if job == PIT else min(values.values())

    def trouble(self, probe: str) -> str | None:
        """What is wrong with a probe, while cooking."""
        return self.session.trouble(self._now(), probe) if self.session else None

    def probe_name(self, probe: str) -> str:
        """How people call it."""
        if state := self.hass.states.get(probe):
            return state.name
        # While Home Assistant starts, its thermometer can still be missing
        entry = er.async_get(self.hass).async_get(probe)
        return (er.async_get_full_entity_name(self.hass, entry) if entry else "") or probe

    @callback
    def async_start(self) -> None:
        """Begin to follow the probes."""
        self.entry.async_on_unload(async_track_time_interval(self.hass, self._tick, TICK))

    async def _tick(self, _: datetime | None = None) -> None:
        async with self._lock:
            if (degrees := self._setpoint()) is not None and degrees != self.vents[0]:
                self.vents = (degrees,)
                if self.session:
                    self.session.vents(self._now(), degrees)
            await self._look()
        self.tell()

    async def _look(self) -> None:
        """Read the probes and think again."""
        if (session := self.session) is None:
            return
        now = self._now()
        for probe in self.probes:
            if (value := self.measure(probe)) is not None and not self.still(probe):
                session.read(now, probe, value)
        if (entity_id := self.entry.options.get(CONF_OUTSIDE)) and (
            outside := self.measure(entity_id)
        ) is not None:
            session.outside(now, outside)
        await self.hass.async_add_executor_job(session.update, now)
        await self._announce()
        if now - self._saved >= SAVE_EVERY:
            await self.async_save()

    async def _announce(self) -> None:
        events, self.session.events = self.session.events, []
        for event in events:
            for listener in list(self._alerts):
                listener(event)
            await async_notify(self, event, self.entry.options.get(CONF_NOTIFY, []))

    # What the cook says

    @property
    def advice(self) -> Advice | None:
        """What to do with the vents."""
        return self.session.advice if self.session else None

    def joint(self, place: str) -> Joint | None:
        """The meat in this place, while cooking."""
        return self.session.joints.get(place) if self.session else None

    def cut(self, place: str) -> Cut | None:
        """The cut chosen for this place."""
        if not (meat := self.meats.get(place)):
            return None
        return CUTS.get(meat["cut"]) or Cut.own(self._own(meat))

    def _own(self, meat: dict[str, Any]) -> dict[str, Any]:
        """A cut added by who cooks. It still works after it is deleted."""
        return own_cuts(self.hass).get(meat["cut"]) or meat["own"]

    # What the cook does

    async def _done(self) -> None:
        """Something was changed: think again, save, and show it."""
        await self._look()
        await self.async_save()
        self.tell()

    async def async_begin(self) -> None:
        """Start a cook."""
        async with self._lock:
            if self.session:
                return
            now = self._now()
            if (degrees := self._setpoint()) is not None:
                self.vents = (degrees,)
            outside = self.entry.options.get(CONF_OUTSIDE)
            measured = self.measure(outside) if outside else None
            self.session = Session.start(
                now,
                self.grill.key,
                self.target,
                USUAL_OUTSIDE if measured is None else measured,
                self.vents,
                self.learnt,
                self.entry.options.get(CONF_BAND, DEFAULT_BAND),
                self.strategy,
            )
            if self.charcoal != PILE:
                self.session.charcoal(now, self.charcoal)
            for place in self.meats:
                self._put(now, place)
            self._share_jobs(now)
            await self._done()

    async def async_end(self) -> None:
        """Finish the cook, and write it in the diary."""
        async with self._lock:
            if (session := self.session) is None:
                return
            now = self._now()
            begun = session.log[0][0]
            page = self._page(session, begun, now)
            self.session = None
            if session.pit.time is not None and now - begun > 3600 and self.controls:
                self.learnt = carry_on(session.pit, *(self.learnt or self.grill.known))
            await _store(self.hass, self.entry.entry_id, page["id"]).async_save({"log": session.log})
            self.diary = [page, *self.diary][:KEEP]
            for old in self.diary[KEEP_LOGS:]:
                if old.pop("log", None):
                    await _store(self.hass, self.entry.entry_id, old["id"]).async_remove()
            await self._diary.async_save({"cooks": self.diary})
            await self._done()

    @staticmethod
    def _strategies(session: Session, now: float, reached: float | None) -> list[dict[str, Any]]:
        """How each way to use the vents went, to compare them."""
        changes = [(session.log[0][0], session.log[0][8] if len(session.log[0]) > 8 else USUAL)]
        changes += [(entry[0], entry[2]) for entry in session.log if entry[1] == "strategy"]
        result = []
        for (since, name), (until, _) in zip(changes, [*changes[1:], (now, "")], strict=True):
            if until - since < 600:
                continue  # Only passing by
            air = [
                value
                for time, value in session.air
                if reached is not None and max(since, reached) <= time < until
            ]
            near = sum(abs(value - session.target) <= session.band for value in air)
            result.append(
                {
                    "strategy": name,
                    "minutes": round((until - since) / 60),
                    "in_range": round(100 * near / len(air)) if air else None,
                    "moves": sum(entry[1] == "vents" and since <= entry[0] < until for entry in session.log),
                }
            )
        return result

    def _page(self, session: Session, begun: float, now: float) -> dict[str, Any]:
        """What is worth remembering of a cook."""

        def when(time: float) -> str:
            return dt_util.utc_from_timestamp(time).isoformat(timespec="seconds")

        reached = next((time for time, air in session.air if air >= session.target - session.band), None)
        steady = [air for time, air in session.air if reached is not None and time >= reached]
        moves = [entry for entry in session.log if entry[1] == "vents"]
        return {
            "id": dt_util.utc_from_timestamp(begun).strftime("%Y%m%d%H%M%S"),
            "begun": when(begun),
            "ended": when(now),
            "target": session.target,
            "average": round(sum(steady) / len(steady), 1) if steady else None,
            "in_range": round(
                100 * sum(abs(air - session.target) <= session.band for air in steady) / len(steady)
            )
            if steady
            else None,
            "moves": len(moves),
            "strategies": self._strategies(session, now, reached) if self.grill.control == VENTS else [],
            "charcoal": session.pit.charcoal if self.grill.control == VENTS else None,
            "outside": session.pit.outside,
            "meats": [
                {
                    "cut": joint.cut.key,
                    "target": joint.target,
                    "highest": max(value for _, value in joint.core),
                    "minutes": round(((joint.removed or joint.core[-1][0]) - joint.core[0][0]) / 60),
                    "removed": joint.removed is not None,
                }
                for joint in session.joints.values()
                if joint.core
            ],
            "log": True,
        }

    async def async_resume(self) -> None:
        """Go on with the last cook, ended by mistake."""
        async with self._lock:
            if self.session or not self.diary or not self.diary[0].get("log"):
                raise ServiceValidationError(translation_domain=DOMAIN, translation_key="nothing_to_resume")
            store = _store(self.hass, self.entry.entry_id, self.diary[0]["id"])
            if not (data := await store.async_load()):
                raise ServiceValidationError(translation_domain=DOMAIN, translation_key="nothing_to_resume")
            self.session = await self.hass.async_add_executor_job(Session.replay, data["log"])
            self.diary = self.diary[1:]
            await self._diary.async_save({"cooks": self.diary})
            await self._done()
            await store.async_remove()

    async def async_log(self, cook: str) -> list[list[Any]] | None:
        """Everything that happened in a cook of the diary."""
        if not any(page["id"] == cook and page.get("log") for page in self.diary):
            return None
        data = await _store(self.hass, self.entry.entry_id, cook).async_load()
        return data["log"] if data else None

    async def async_aim(self, target: float) -> None:
        """Change the temperature of the grill to aim for."""
        async with self._lock:
            self.target = target
            if self.session:
                self.session.aim(self._now(), target)
            await self._done()

    async def async_story(self, cook: str) -> Story | None:
        """What happened in a cook of the diary, to show it again."""
        if not (log := await self.async_log(cook)):
            return None
        return await self.hass.async_add_executor_job(story, log)

    async def async_note(self, cook: str, note: str, stars: int) -> bool:
        """Write down how a cook of the diary turned out."""
        async with self._lock:
            if not (page := next((page for page in self.diary if page["id"] == cook), None)):
                return False
            page |= {"note": note.strip(), "stars": stars}
            await self._diary.async_save({"cooks": self.diary})
        self.tell()
        return True

    async def async_erase(self, cook: str) -> bool:
        """Take a cook out of the diary, with all its readings."""
        async with self._lock:
            if not any(page["id"] == cook for page in self.diary):
                return False
            self.diary = [page for page in self.diary if page["id"] != cook]
            await self._diary.async_save({"cooks": self.diary})
            await _store(self.hass, self.entry.entry_id, cook).async_remove()
        self.tell()
        return True

    async def async_move(self, *, already: bool = False, **moved: float) -> None:
        """Vents, knobs or thermostat were moved by who cooks.

        `already` is when they were there before: only the note of it was wrong.
        """
        async with self._lock:
            # Only positions that the grill knows
            def known(control: str, now: float) -> float:
                if (new := moved.get(control)) is None:
                    return now
                if self.grill.control == THERMOSTAT:
                    return max(float(LEAST), min(float(MOST), float(new)))
                return min(self.positions(control), key=lambda value: abs(value - new))

            self.vents = tuple(
                known(control, now) for control, now in zip(self.controls, self.vents, strict=True)
            )
            if self.session:
                (self.session.correct if already else self.session.vents)(self._now(), *self.vents)
            await self._done()

    async def async_strategy(self, strategy: str) -> None:
        """Use the vents in another way, also in the middle of a cook."""
        async with self._lock:
            if strategy != self.strategy:
                self.strategy = strategy
                if self.session:
                    self.session.strategy(self._now(), strategy)
            await self._done()

    async def async_lay(self, charcoal: str) -> None:
        """Say how the charcoal is laid, also in the middle of a cook."""
        async with self._lock:
            if charcoal != self.charcoal:
                self.charcoal = charcoal
                if self.session:
                    self.session.charcoal(self._now(), charcoal)
            await self._done()

    async def async_follow(self) -> None:
        """The advice on the vents was followed."""
        if self.advice:
            await self.async_move(**dict(zip(self.controls, self.advice.vents.values, strict=True)))

    def _put(self, now: float, place: str) -> None:
        meat = self.meats[place]
        cut = meat["cut"] if meat["cut"] in CUTS else self._own(meat)
        self.session.put(now, place, cut, meat["target"], "", meat["size"])

    def _share_jobs(self, now: float) -> None:
        """Tell the cook what each probe measures."""
        for probe, job in self.jobs.items():
            # A place with no meat has nothing to measure
            job = job if job == PIT or job in self.session.joints else OFF
            if self.session.jobs.get(probe, OFF) != job:
                self.session.assign(now, probe, job)

    async def async_assign(self, probe: str, job: str) -> None:
        """Change what a probe measures."""
        async with self._lock:
            self.jobs[probe] = job
            if self.session:
                self._share_jobs(self._now())
            await self._done()

    async def async_choose(self, place: str, cut: str) -> None:
        """Choose the meat in a place, or none."""
        async with self._lock:
            now = self._now()
            if cut == NONE:
                self.meats.pop(place, None)
                if self.joint(place):
                    self.session.drop(now, place)
            else:
                own = own_cuts(self.hass).get(cut)
                if not (kind := CUTS.get(cut) or (Cut.own(own) if own else None)):
                    raise ServiceValidationError(translation_domain=DOMAIN, translation_key="no_cut")
                self.meats[place] = {
                    "cut": cut,
                    "target": next(iter(kind.doneness.values())),
                    "size": kind.size,
                } | ({"own": own} if own else {})
                if self.session:
                    self._put(now, place)
            if self.session:
                self._share_jobs(now)
            await self._done()

    async def async_adjust(self, place: str, **changes: float) -> None:
        """Change the target or the size of a piece of meat."""
        async with self._lock:
            if place not in self.meats:
                raise ServiceValidationError(translation_domain=DOMAIN, translation_key="no_meat")
            self.meats[place] |= changes
            if self.session:
                self._put(self._now(), place)
            await self._done()

    async def async_keep(self, place: str, name: str) -> None:
        """Keep this cut with these numbers, to choose it again."""
        async with self._lock:
            if not (cut := self.cut(place)):
                raise ServiceValidationError(translation_domain=DOMAIN, translation_key="no_meat")
            name = name.strip()
            # With the name of the cut that is being changed, it is the same one
            if error := name_error(self.hass, name, cut.key):
                raise ServiceValidationError(translation_domain=DOMAIN, translation_key=error)
            meat = self.meats[place]
            if self.target <= meat["target"]:
                raise ServiceValidationError(translation_domain=DOMAIN, translation_key="cold_grill")
            own = cut.saved(name, meat["target"], meat["size"], self.target)
            save_cut(self.hass, self.entry, own)
            self.meats[place] = {**meat, "cut": name, "own": own}
            if self.session:
                self._put(self._now(), place)
            await self._done()

    async def async_mark(self, place: str, what: str, value: bool = True) -> None:
        """The meat was wrapped or removed, or the other way round."""
        async with self._lock:
            if not self.joint(place):
                raise ServiceValidationError(translation_domain=DOMAIN, translation_key="no_meat")
            getattr(self.session, what)(self._now(), place, value)
            await self._done()

    def oven(self, place: str) -> float | None:
        """How hot the oven is, or would be, for this meat."""
        if not (cut := self.cut(place)):
            return None
        return self.meats[place].get("oven", max(USUAL_OVEN, min(200, cut.grill)))

    async def async_oven(
        self,
        place: str,
        degrees: float | None = None,
        inside: bool | None = None,
        wrapped: bool | None = None,
    ) -> None:
        """The meat goes on in an oven, or back on the grill; or the oven was set again."""
        async with self._lock:
            joint = self.joint(place)
            if place not in self.meats or (inside is not None and not joint):
                raise ServiceValidationError(translation_domain=DOMAIN, translation_key="no_meat")
            if degrees is not None:
                self.meats[place]["oven"] = degrees
            now, degrees = self._now(), self.oven(place)
            if joint and inside is not False and (inside or joint.oven is not None):
                if wrapped is not None and wrapped != (joint.wrapped is not None):
                    self.session.wrap(now, place, wrapped)
                if joint.oven != degrees or (inside and joint.removed is not None):
                    self.session.oven(now, place, degrees)
            elif joint and joint.oven is not None:
                self.session.oven(now, place, None)
            await self._done()

    async def async_note_meat(self, place: str, what: str) -> None:
        """The meat was put on just now (`place`), or its probe was moved (`move`, `behind`)."""
        async with self._lock:
            if not self.joint(place):
                raise ServiceValidationError(translation_domain=DOMAIN, translation_key="no_meat")
            getattr(self.session, what)(self._now(), place)
            await self._done()


async def async_forget(hass: HomeAssistant, entry_id: str) -> None:
    """Delete everything that was kept of a grill."""
    diary = ((await _store(hass, entry_id, "diary").async_load()) or {}).get("cooks", [])
    for name in ("now", "diary", "unreadable", *(page["id"] for page in diary)):
        await _store(hass, entry_id, name).async_remove()
