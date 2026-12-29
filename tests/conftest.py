"""Pretend thermometers and phones."""

from unittest.mock import patch

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.bbq_pilot.const import DOMAIN

PROBES = ["sensor.ink_1", "sensor.ink_2", "sensor.other_1"]


@pytest.fixture(autouse=True)
def custom_integrations(request):
    """Let Home Assistant find this one, without its web interface."""
    if "hass" not in request.fixturenames:
        yield
        return
    request.getfixturevalue("enable_custom_integrations")
    request.getfixturevalue("hass").config.components.add("frontend")
    with patch("custom_components.bbq_pilot.card.add_extra_js_url") as loaded:
        yield loaded


def show(hass, probe, value, unit="°C"):
    """Set what a thermometer shows."""
    hass.states.async_set(probe, str(value), {"unit_of_measurement": unit, "device_class": "temperature"})


@pytest.fixture
async def grill(hass):
    """A grill with three probes and a phone."""
    hass.config.language = "it"
    for probe in PROBES:
        show(hass, probe, 20)
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="BBQ",
        data={"grill": "weber_master_touch"},
        options={"probes": PROBES, "notify": ["notify.mobile_app_phone"], "band": 8},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry
