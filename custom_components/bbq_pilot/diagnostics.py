"""Data to attach to an issue."""

from __future__ import annotations

from typing import Any

from homeassistant.core import HomeAssistant

from .const import CONF_BAND, CONF_PROBES
from .engine.cuts import CUTS
from .pilot import PilotEntry

type Log = list[list[Any]]


class _Hidden:
    """Names that are for who cooks only, each always with the same one in its place."""

    def __init__(self, probes: list[str]) -> None:
        """Begin with the probes that are there now."""
        self._probes: dict[str, str] = {}
        self._cuts: dict[str, str] = {}
        for probe in probes:
            self.probe(probe)

    def probe(self, probe: str) -> str:
        """A probe, also one that isn't used any more."""
        return self._probes.setdefault(probe, f"probe_{len(self._probes) + 1}")

    def cut(self, cut: Any) -> Any:
        """A cut, or its name."""
        if isinstance(cut, dict):
            return {**cut, "name": self.cut(cut["name"])}
        return cut if cut in CUTS else self._cuts.setdefault(cut, f"own_cut_{len(self._cuts) + 1}")

    def log(self, log: Log) -> Log:
        """Everything that happened in a cook, in seconds from its start."""
        result = []
        for time, action, *values in log:
            if action in ("read", "assign"):
                values[0] = self.probe(values[0])
            elif action == "put":
                values[1] = self.cut(values[1])
                values[3] = ""
            result.append([round(time - log[0][0], 1), action, *values])
        return result

    def page(self, page: dict[str, Any]) -> dict[str, Any]:
        """A cook of the diary, without when it was and the note."""
        kept = {key: value for key, value in page.items() if key not in ("id", "begun", "ended", "note")}
        return {**kept, "meats": [{**meat, "cut": self.cut(meat["cut"])} for meat in page["meats"]]}


async def async_get_config_entry_diagnostics(hass: HomeAssistant, entry: PilotEntry) -> dict[str, Any]:
    """Return the cooks going on and the last one, without names, dates and notes."""
    pilot = entry.runtime_data
    hidden = _Hidden(pilot.probes)
    last = await pilot.async_log(pilot.diary[0]["id"]) if pilot.diary else None
    return {
        "grill": pilot.grill.key,
        "probes": len(entry.options[CONF_PROBES]),
        "band": entry.options.get(CONF_BAND),
        "learnt": pilot.learnt,
        "jobs": {hidden.probe(probe): job for probe, job in pilot.jobs.items()},
        "meats": {
            place: {**meat, "cut": hidden.cut(meat["cut"])}
            | ({"own": hidden.cut(meat["own"])} if "own" in meat else {})
            for place, meat in pilot.meats.items()
        },
        "cooks": [hidden.page(page) for page in pilot.diary[:5]],
        "log": hidden.log(pilot.session.log) if pilot.session else [],
        "away": [hidden.log(session.log) for session in pilot.away],
        "last": hidden.log(last) if last else [],
    }
