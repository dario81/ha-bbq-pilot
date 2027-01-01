"""The cuts added by who cooks. Every grill can use them all."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry, ConfigSubentry, ConfigSubentryFlow, SubentryFlowResult
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.selector import (
    BooleanSelector,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectSelector,
    SelectSelectorConfig,
    TextSelector,
)

from .const import DOMAIN, NONE, SUBENTRY_CUT
from .engine.cuts import ANIMALS, CUTS, LOW, STYLES

LONGEST = 60  # Letters of a name
MOST_CUTS = 100  # Of those added from the card
SHAPES = ("flat", "round", "cubes")
USUAL = {
    "style": LOW,
    "animal": "beef",
    "form": "flat",
    "target": 95,
    "grill": 115,
    "size": 60,
    "rest_least": 20,
    "rest_most": 60,
    "through": False,
}


@callback
def _all(hass: HomeAssistant) -> list[tuple[ConfigEntry, ConfigSubentry]]:
    return [
        (entry, subentry)
        for entry in hass.config_entries.async_entries(DOMAIN)
        for subentry in entry.subentries.values()
        if subentry.subentry_type == SUBENTRY_CUT
    ]


@callback
def own_cuts(hass: HomeAssistant) -> dict[str, dict[str, Any]]:
    """The cuts added by who cooks, by name."""
    cuts = {subentry.title: {"name": subentry.title, **subentry.data} for _, subentry in _all(hass)}
    return dict(sorted(cuts.items(), key=lambda item: item[0].casefold()))


def name_error(hass: HomeAssistant, name: str, but: str | None = None) -> str | None:
    """Why a cut can't be called like this."""
    if not name or len(name) > LONGEST or name in CUTS or name in (NONE, "unknown", "unavailable"):
        return "bad_name"
    taken = {other.casefold() for other in own_cuts(hass) if other != but}
    return "taken" if name.casefold() in taken else None


@callback
def save_cut(hass: HomeAssistant, entry: ConfigEntry, data: dict[str, Any]) -> None:
    """Add a cut, or change the one with this name."""
    kept = {key: value for key, value in data.items() if key != "name"}
    for owner, subentry in _all(hass):
        if subentry.title == data["name"]:
            hass.config_entries.async_update_subentry(owner, subentry, data=kept)
            return
    hass.config_entries.async_add_subentry(
        entry,
        ConfigSubentry(data=kept, subentry_type=SUBENTRY_CUT, title=data["name"], unique_id=None),
    )


def _number(least: float, most: float, unit: str) -> NumberSelector:
    return NumberSelector(
        NumberSelectorConfig(
            min=least, max=most, step=1, unit_of_measurement=unit, mode=NumberSelectorMode.BOX
        )
    )


def _choice(options: tuple[str, ...], key: str) -> SelectSelector:
    return SelectSelector(SelectSelectorConfig(options=list(options), translation_key=key))


FORM = vol.Schema(
    {
        vol.Required("name"): TextSelector(),
        vol.Required("style"): _choice(STYLES, "style"),
        vol.Required("animal"): _choice(ANIMALS, "animal"),
        vol.Required("target"): _number(35, 105, "°C"),
        vol.Required("grill"): _number(70, 300, "°C"),
        vol.Required("form"): _choice(SHAPES, "form"),
        vol.Required("size"): _number(8, 200, "mm"),
        vol.Required("rest_least"): _number(0, 480, "min"),
        vol.Required("rest_most"): _number(0, 480, "min"),
        vol.Required("through"): BooleanSelector(),
    }
)


class CutFlow(ConfigSubentryFlow):
    """Add a cut, or change it."""

    def _read(self, data: dict[str, Any], but: str | None = None) -> tuple[dict[str, Any], dict[str, str]]:
        """What was written, and what is wrong with it."""
        cut = {**data, "name": data["name"].strip(), "form": SHAPES.index(data["form"])}
        errors = {}
        if error := name_error(self.hass, cut["name"], but):
            errors["name"] = error
        if cut["grill"] <= cut["target"]:
            errors["grill"] = "cold_grill"
        if cut["rest_most"] < cut["rest_least"]:
            errors["rest_most"] = "short_rest"
        return cut, errors

    def _ask(self, step: str, shown: dict[str, Any], errors: dict[str, str]) -> SubentryFlowResult:
        return self.async_show_form(
            step_id=step, data_schema=self.add_suggested_values_to_schema(FORM, shown), errors=errors
        )

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> SubentryFlowResult:
        """Add one."""
        errors: dict[str, str] = {}
        if user_input is not None:
            cut, errors = self._read(user_input)
            if not errors:
                return self.async_create_entry(title=cut.pop("name"), data=cut)
        return self._ask("user", user_input or USUAL, errors)

    async def async_step_reconfigure(self, user_input: dict[str, Any] | None = None) -> SubentryFlowResult:
        """Change one."""
        subentry = self._get_reconfigure_subentry()
        errors: dict[str, str] = {}
        if user_input is not None:
            cut, errors = self._read(user_input, subentry.title)
            if not errors:
                return self.async_update_and_abort(
                    self._get_entry(), subentry, title=cut.pop("name"), data=cut
                )
        now = {**subentry.data, "name": subentry.title, "form": SHAPES[subentry.data["form"]]}
        return self._ask("reconfigure", user_input or now, errors)
