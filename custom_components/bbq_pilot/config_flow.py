"""Choose the grill, the thermometers and who to alert."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    ConfigSubentryFlow,
    OptionsFlow,
)
from homeassistant.const import CONF_NAME
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.selector import (
    EntityFilterSelectorConfig,
    EntitySelector,
    EntitySelectorConfig,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
)

from .const import (
    CONF_BAND,
    CONF_BURNERS,
    CONF_GRILL,
    CONF_NOTIFY,
    CONF_OUTSIDE,
    CONF_PROBES,
    CONF_SETPOINT,
    DEFAULT_BAND,
    DOMAIN,
    SUBENTRY_CUT,
)
from .engine.pit import BURNERS, GRILLS, THERMOSTAT
from .own_cuts import CutFlow
from .pilot import PilotEntry

NOT_PHONES = {"notify", "send_message", "persistent_notification"}


def _options(hass: HomeAssistant, grill: str) -> vol.Schema:
    phones = sorted(
        {f"notify.{name}" for name in hass.services.async_services_for_domain("notify")}
        - {f"notify.{name}" for name in NOT_PHONES}
        | set(hass.states.async_entity_ids("notify"))
    )
    own: dict[Any, Any] = {}
    if GRILLS[grill].control == THERMOSTAT:
        # When the grill is in Home Assistant, nobody has to say what it is set to
        own[vol.Optional(CONF_SETPOINT)] = EntitySelector(
            EntitySelectorConfig(
                filter=[
                    EntityFilterSelectorConfig(domain=["climate", "water_heater"]),
                    EntityFilterSelectorConfig(domain=["number", "sensor"], device_class="temperature"),
                ]
            )
        )
    return vol.Schema(
        {
            vol.Required(CONF_PROBES): EntitySelector(
                EntitySelectorConfig(
                    multiple=True,
                    filter=EntityFilterSelectorConfig(domain="sensor", device_class="temperature"),
                )
            ),
            vol.Optional(CONF_OUTSIDE): EntitySelector(
                EntitySelectorConfig(
                    filter=[
                        EntityFilterSelectorConfig(domain="sensor", device_class="temperature"),
                        EntityFilterSelectorConfig(domain="weather"),
                    ]
                )
            ),
            **own,
            vol.Optional(CONF_NOTIFY, default=[]): SelectSelector(
                SelectSelectorConfig(
                    options=phones, multiple=True, custom_value=True, mode=SelectSelectorMode.DROPDOWN
                )
            ),
            vol.Required(CONF_BAND, default=DEFAULT_BAND): NumberSelector(
                NumberSelectorConfig(
                    min=4, max=20, step=1, unit_of_measurement="°C", mode=NumberSelectorMode.SLIDER
                )
            ),
        }
    )


def _errors(hass: HomeAssistant, data: dict[str, Any]) -> dict[str, str]:
    """The probes can't be the ones that this integration makes itself."""
    if not data[CONF_PROBES]:
        return {CONF_PROBES: "no_probes"}
    own = {
        entity_id
        for entry in hass.config_entries.async_loaded_entries(DOMAIN)
        for entity_id in _entities(hass, entry.entry_id)
    }
    if data.get(CONF_SETPOINT) in own:
        return {CONF_SETPOINT: "own_setpoint"}
    return {CONF_PROBES: "own_probes"} if own & set(data[CONF_PROBES]) else {}


def _entities(hass: HomeAssistant, entry_id: str) -> list[str]:
    registry = er.async_get(hass)
    return [entity.entity_id for entity in er.async_entries_for_config_entry(registry, entry_id)]


class PilotConfigFlow(ConfigFlow, domain=DOMAIN):
    """Add a grill."""

    VERSION = 1

    def __init__(self) -> None:
        """Begin."""
        self._grill: dict[str, Any] = {}

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Ask which grill it is."""
        if user_input is not None:
            self._grill = user_input
            if GRILLS[user_input[CONF_GRILL]].control == BURNERS:
                return await self.async_step_burners()
            return await self.async_step_probes()
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_NAME, default="BBQ"): TextSelector(),
                    vol.Required(CONF_GRILL, default="weber_master_touch"): SelectSelector(
                        SelectSelectorConfig(options=list(GRILLS), translation_key="grill")
                    ),
                }
            ),
        )

    async def async_step_burners(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Ask how many knobs there are."""
        if user_input is not None:
            self._grill[CONF_BURNERS] = int(user_input[CONF_BURNERS])
            return await self.async_step_probes()
        return self.async_show_form(
            step_id="burners",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_BURNERS, default=3): NumberSelector(
                        NumberSelectorConfig(min=1, max=6, step=1, mode=NumberSelectorMode.SLIDER)
                    )
                }
            ),
        )

    async def async_step_probes(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Ask for the probes, and for the rest."""
        errors: dict[str, str] = {}
        if user_input is not None and not (errors := _errors(self.hass, user_input)):
            return self.async_create_entry(
                title=self._grill[CONF_NAME],
                data={key: value for key, value in self._grill.items() if key != CONF_NAME},
                options=user_input,
            )
        return self.async_show_form(
            step_id="probes",
            data_schema=self.add_suggested_values_to_schema(
                _options(self.hass, self._grill[CONF_GRILL]), user_input or {}
            ),
            errors=errors,
        )

    @classmethod
    @callback
    def async_get_supported_subentry_types(
        cls, config_entry: ConfigEntry
    ) -> dict[str, type[ConfigSubentryFlow]]:
        """Let people add their own cuts."""
        return {SUBENTRY_CUT: CutFlow}

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: PilotEntry) -> OptionsFlow:
        """Change the probes, and the rest."""
        return PilotOptionsFlow()


class PilotOptionsFlow(OptionsFlow):
    """Change a grill, also while cooking."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Ask again for the probes, and for the rest."""
        errors: dict[str, str] = {}
        if user_input is not None and not (errors := _errors(self.hass, user_input)):
            return self.async_create_entry(data=user_input)
        return self.async_show_form(
            step_id="init",
            data_schema=self.add_suggested_values_to_schema(
                _options(self.hass, self.config_entry.data[CONF_GRILL]),
                user_input or self.config_entry.options,
            ),
            errors=errors,
        )
