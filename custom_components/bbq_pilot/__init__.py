"""A co-pilot for the barbecue: advice on the vents, and times for the meat."""

from __future__ import annotations

from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.typing import ConfigType

from .card import async_register_card
from .const import DOMAIN
from .notifications import async_listen_answers
from .pilot import Pilot, PilotEntry, async_forget
from .services import async_register

PLATFORMS = [
    Platform.BUTTON,
    Platform.EVENT,
    Platform.NUMBER,
    Platform.SELECT,
    Platform.SENSOR,
    Platform.SWITCH,
]
# As people call them
MODELS = {"weber_master_touch": "Weber Master-Touch"}
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Register the actions, and wait for answers from the phones."""
    async_register(hass)
    async_listen_answers(hass)
    await async_register_card(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: PilotEntry) -> bool:
    """Set up a grill."""
    pilot = Pilot(hass, entry)
    await pilot.async_load()
    entry.runtime_data = pilot
    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=entry.entry_id,
        identifiers={(DOMAIN, entry.entry_id)},
        name=entry.title,
        entry_type=dr.DeviceEntryType.SERVICE,
        model=MODELS.get(entry.data["grill"], entry.data["grill"].capitalize()),
        manufacturer="BBQ Pilot",
    )
    pilot.device_id = device.id
    # Places that are no longer there, with fewer probes
    known = {(DOMAIN, entry.entry_id)} | {(DOMAIN, f"{entry.entry_id}_{place}") for place in pilot.places}
    for old in dr.async_entries_for_config_entry(dr.async_get(hass), entry.entry_id):
        if old.id != device.id and not old.identifiers & known:
            dr.async_get(hass).async_remove_device(old.id)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    pilot.async_start()
    entry.async_on_unload(entry.add_update_listener(_async_reload))
    return True


async def _async_reload(hass: HomeAssistant, entry: PilotEntry) -> None:
    """Apply the changes."""
    if entry.runtime_data.options == dict(entry.options) and entry.runtime_data.title == entry.title:
        # Only a cut was added or changed: nothing to begin again
        for other in hass.config_entries.async_loaded_entries(DOMAIN):
            other.runtime_data.tell()
        return
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: PilotEntry) -> bool:
    """Unload a grill, without losing the cook."""
    if unloaded := await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        await entry.runtime_data.async_save()
    return unloaded


async def async_remove_entry(hass: HomeAssistant, entry: PilotEntry) -> None:
    """Delete the diary."""
    await async_forget(hass, entry.entry_id)
