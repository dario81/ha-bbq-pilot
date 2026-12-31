"""Vents, probes and meats."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import NONE
from .engine.cuts import CUTS
from .engine.pit import BURNERS, CHARCOAL, STRATEGIES, VENTS
from .engine.session import OFF, PIT
from .entity import PilotEntity
from .own_cuts import own_cuts
from .pilot import Pilot, PilotEntry

PARALLEL_UPDATES = 0
OTHER = "other"  # A target that is none of the usual ones


async def async_setup_entry(
    hass: HomeAssistant, entry: PilotEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Add the choices."""
    pilot = entry.runtime_data
    async_add_entities(
        [
            *(VentSelect(pilot, which) for which in pilot.controls if pilot.grill.control == VENTS),
            *(
                [StrategySelect(pilot, "strategy"), CharcoalSelect(pilot, "charcoal")]
                if pilot.grill.control == VENTS
                else []
            ),
            *(BurnerSelect(pilot, which) for which in pilot.controls if pilot.grill.control == BURNERS),
            *(ProbeSelect(pilot, probe) for probe in pilot.probes),
            *(CutSelect(pilot, "cut", place) for place in pilot.places),
            *(DonenessSelect(pilot, "doneness", place) for place in pilot.places),
        ]
    )


class VentSelect(PilotEntity, SelectEntity):
    """Where a vent is. Nobody can see it, so who cooks has to say it."""

    def __init__(self, pilot: Pilot, which: str, key: str | None = None) -> None:
        """List its positions, as percentages."""
        super().__init__(pilot, key or f"{which}_vent")
        self.which = which
        self._positions = {str(round(value * 100)): value for value in pilot.positions(which)}
        self._attr_options = list(self._positions)

    @property
    def current_option(self) -> str | None:
        """Where it is now."""
        now = self.pilot.vents[self.pilot.controls.index(self.which)]
        return min(self._positions, key=lambda name: abs(self._positions[name] - now))

    async def async_select_option(self, option: str) -> None:
        """It was moved."""
        await self.pilot.async_move(**{self.which: self._positions[option]})


class BurnerSelect(VentSelect):
    """How far a knob is turned."""

    def __init__(self, pilot: Pilot, which: str) -> None:
        """Give it its number."""
        super().__init__(pilot, which, "burner")
        self._attr_unique_id = f"{pilot.entry.entry_id}_{which}"
        self._attr_translation_placeholders = {"number": which.removeprefix("burner_")}


class StrategySelect(PilotEntity, SelectEntity):
    """Which vent follows the temperature, and where the other one stays."""

    _attr_options = list(STRATEGIES)

    @property
    def current_option(self) -> str | None:
        """The way that is used now."""
        return self.pilot.strategy

    async def async_select_option(self, option: str) -> None:
        """Another way was chosen."""
        await self.pilot.async_strategy(option)


class CharcoalSelect(PilotEntity, SelectEntity):
    """How the charcoal is laid."""

    _attr_options = list(CHARCOAL)

    @property
    def current_option(self) -> str | None:
        """How it is now."""
        return self.pilot.charcoal

    async def async_select_option(self, option: str) -> None:
        """It is laid in another way."""
        await self.pilot.async_lay(option)


class ProbeSelect(PilotEntity, SelectEntity):
    """What a probe measures in this cook."""

    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, pilot: Pilot, probe: str) -> None:
        """List what it can measure."""
        super().__init__(pilot, "probe")
        self.probe = probe
        self._attr_unique_id = f"{pilot.entry.entry_id}_{probe}_job"
        self._attr_translation_placeholders = {"probe": pilot.probe_name(probe)}
        self._attr_options = [OFF, PIT, *pilot.places]

    @property
    def current_option(self) -> str | None:
        """What it measures now."""
        return self.pilot.jobs[self.probe]

    @property
    def extra_state_attributes(self) -> dict[str, str | None]:
        """Which probe it is, and what is wrong with it while cooking."""
        return {"probe": self.probe, "problem": self.pilot.trouble(self.probe)}

    async def async_select_option(self, option: str) -> None:
        """It was put somewhere else."""
        await self.pilot.async_assign(self.probe, option)


class CutSelect(PilotEntity, SelectEntity):
    """What is being cooked."""

    @property
    def options(self) -> list[str]:
        """The ones that come ready, and those added by who cooks."""
        # One that was deleted stays as long as it is being cooked
        return list(dict.fromkeys([NONE, *CUTS, *own_cuts(self.hass), self.current_option]))

    @property
    def current_option(self) -> str | None:
        """The cut."""
        return self.pilot.meats.get(self.place, {}).get("cut", NONE)

    async def async_select_option(self, option: str) -> None:
        """Another cut was chosen."""
        await self.pilot.async_choose(self.place, option)


class DonenessSelect(PilotEntity, SelectEntity):
    """How it has to be done. The number next to it can be changed freely."""

    @property
    def _usual(self) -> dict[str, float]:
        cut = self.pilot.cut(self.place)
        return cut.doneness if cut else {}

    @property
    def available(self) -> bool:
        """There has to be some meat."""
        return self.pilot.cut(self.place) is not None

    @property
    def options(self) -> list[str]:
        """The ways that make sense for this cut."""
        return [*self._usual, OTHER]

    @property
    def current_option(self) -> str | None:
        """The way with this target."""
        if not (meat := self.pilot.meats.get(self.place)):
            return None
        return next((name for name, value in self._usual.items() if value == meat["target"]), OTHER)

    async def async_select_option(self, option: str) -> None:
        """Set its temperature."""
        if option != OTHER:
            await self.pilot.async_adjust(self.place, target=self._usual[option])
