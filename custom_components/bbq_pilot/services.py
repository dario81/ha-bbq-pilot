"""Actions about the cooks of the past."""

from __future__ import annotations

import voluptuous as vol

from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import (
    HomeAssistant,
    ServiceCall,
    ServiceResponse,
    SupportsResponse,
    callback,
)
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv

from .const import DOMAIN
from .pilot import Pilot

ENTRY = vol.Schema({vol.Required("config_entry_id"): cv.string})
DIARY = ENTRY.extend({vol.Optional("cook"): cv.string})


def _pilot(call: ServiceCall) -> Pilot:
    entry = call.hass.config_entries.async_get_entry(call.data["config_entry_id"])
    if entry is None or entry.domain != DOMAIN or entry.state is not ConfigEntryState.LOADED:
        raise ServiceValidationError(translation_domain=DOMAIN, translation_key="no_grill")
    return entry.runtime_data


async def _diary(call: ServiceCall) -> ServiceResponse:
    """The cooks of the past, or everything that happened in one."""
    pilot = _pilot(call)
    if not (cook := call.data.get("cook")):
        return {"cooks": pilot.diary}
    if (log := await pilot.async_log(cook)) is None:
        raise ServiceValidationError(translation_domain=DOMAIN, translation_key="no_cook")
    return {"log": log}


async def _resume(call: ServiceCall) -> None:
    """Go on with a cook that was ended by mistake."""
    await _pilot(call).async_resume()


@callback
def async_register(hass: HomeAssistant) -> None:
    """Register the actions."""
    hass.services.async_register(DOMAIN, "get_diary", _diary, DIARY, SupportsResponse.ONLY)
    hass.services.async_register(DOMAIN, "resume_cook", _resume, ENTRY)
