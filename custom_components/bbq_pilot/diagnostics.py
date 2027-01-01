"""Data to attach to an issue."""

from __future__ import annotations

from typing import Any

from homeassistant.core import HomeAssistant

from .const import CONF_BAND, CONF_PROBES
from .pilot import PilotEntry


async def async_get_config_entry_diagnostics(hass: HomeAssistant, entry: PilotEntry) -> dict[str, Any]:
    """Return the cook that is going on, without the names of probes and phones, and the notes."""
    pilot = entry.runtime_data
    names = {probe: f"probe_{index + 1}" for index, probe in enumerate(pilot.probes)}

    def clean(log: list[list[Any]]) -> list[list[Any]]:
        return [
            [names.get(value, value) if isinstance(value, str) else value for value in item] for item in log
        ]

    return {
        "grill": pilot.grill.key,
        "probes": len(entry.options[CONF_PROBES]),
        "band": entry.options.get(CONF_BAND),
        "learnt": pilot.learnt,
        "jobs": {names[probe]: job for probe, job in pilot.jobs.items()},
        "meats": pilot.meats,
        "cooks": [{key: value for key, value in page.items() if key != "note"} for page in pilot.diary[:5]],
        "log": clean(pilot.session.log) if pilot.session else [],
        "away": [clean(session.log) for session in pilot.away],
    }
