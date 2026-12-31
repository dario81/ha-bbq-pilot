"""The cuts of meat that come ready to use.

`safe` is the core temperature that food agencies ask for (USDA). Some cuts are
usually served below it: the card says so, the choice is of who cooks.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .meat import Usual

# Core temperatures to serve at. The first one of each is the default.
_BEEF = {
    "medium_rare": 54.0,
    "rare": 50.0,
    "medium": 60.0,
    "medium_well": 65.0,
    "well_done": 71.0,
}
_VEAL = {"medium": 60.0, "medium_rare": 55.0, "well_done": 70.0}
_PORK = {"medium": 63.0, "medium_well": 66.0, "well_done": 71.0}
_LAMB = {"medium_rare": 55.0, "medium": 60.0, "well_done": 71.0}
_GAME = {"medium_rare": 54.0, "medium": 60.0, "well_done": 71.0}
_GROUND = {"done": 71.0}
_POULTRY = {"done": 74.0}
_LEGS = {"tender": 80.0, "done": 74.0}
_FISH = {"medium": 52.0, "done": 63.0}


def _tender(temperature: float, sliced: float | None = None) -> dict[str, float]:
    return {"tender": temperature} | ({"sliced": sliced} if sliced else {})


LOW = "low_and_slow"
HOT = "hot_and_fast"
ROAST = "roast"
GRILL = "grill"
STYLES = (LOW, HOT, ROAST, GRILL)
ANIMALS = ("beef", "veal", "pork", "lamb", "poultry", "game", "fish", "other")
LONG = (LOW, HOT)  # Cooked until tender


@dataclass(frozen=True, slots=True)
class Cut:
    """How a cut is cooked, and what to expect from it."""

    key: str
    animal: str
    style: str
    doneness: dict[str, float]
    # Usual temperature of the grill
    grill: float
    # Usual size in millimetres: the thickness of a flat cut, 0.65 times the
    # diameter of a round one. Cuts with the same size take about the same time.
    size: float
    # Minutes of rest, at least and at most
    rest: tuple[int, int]
    safe: float = 63.0
    # For the cuts that people add: their shape, and whether they are minced, or
    # have to be safe all the way through for another reason
    form: int | None = None
    through: bool = False

    @classmethod
    def own(cls, data: dict[str, Any]) -> Cut:
        """A cut added by who cooks. Its key is its name."""
        animal, through = data["animal"], data.get("through", False)
        safe = 74.0 if animal == "poultry" else 71.0 if animal == "game" or through else 63.0
        return cls(
            data["name"],
            animal,
            data["style"],
            {"custom": float(data["target"])},
            float(data["grill"]),
            float(data["size"]),
            (int(data["rest_least"]), int(data["rest_most"])),
            safe,
            data["form"],
            through,
        )

    def saved(self, name: str, target: float, size: float, grill: float) -> dict[str, Any]:
        """This cut with other numbers, to keep it with a name."""
        return {
            "name": name,
            "animal": self.animal,
            "style": self.style,
            "form": self.shape,
            "target": target,
            "grill": grill,
            "size": size,
            "rest_least": self.rest[0],
            "rest_most": self.rest[1],
            "through": self.through or self.doneness in (_GROUND, _LEGS),
        }

    @property
    def carryover(self) -> float:
        """How many degrees before the target it can be taken off, at most.

        Not at all when it is cooked until tender, or when it has to be safe
        all the way through: then the target is reached on the grill.
        """
        if self.style in LONG or self.through or self.doneness in (_GROUND, _LEGS) or self.animal == "fish":
            return 0.0
        return 3.0 if self.animal == "poultry" else 8.0

    @property
    def wrap_rest(self) -> bool:
        """Whether it rests wrapped, somewhere warm."""
        return self.style in LONG and self.rest[1] >= 60

    @property
    def thin(self) -> bool:
        """Whether it cooks too fast for a time that can be trusted."""
        return self.size < 28 and self.style == GRILL

    @property
    def shape(self) -> int:
        """0 for a flat cut, 1 for a roll, 2 for a ball."""
        if self.form is not None:
            return self.form
        key = self.key.removeprefix("hot_")
        if key in _BALLS:
            return 2
        return 0 if (self.style == GRILL) != (key in _SWAPPED) else 1

    @property
    def kind(self) -> Usual:
        """How meat like this usually heats up and dries."""
        key = self.key.removeprefix("hot_")
        if key in _KINDS:
            return _KINDS[key]
        minced = self.through or self.doneness is _GROUND
        if self.style == GRILL:
            return _SLOW_GRILLED if minced or self.animal == "poultry" else _GRILLED
        if self.style in LONG:
            return _MOIST if minced or self.animal == "poultry" else _TENDER
        return _BIRD if self.animal == "poultry" else _ROAST

    @property
    def radius(self) -> float:
        """How far the core is from the surface, in metres."""
        return self.size / 1000 * (0.5, 0.77, 1.0)[self.shape]


# Set so that the times of the model match the published ones: docs/en/times.md
_TENDER = Usual(20, 1.5, 165)  # Shoulder, brisket, beef ribs: they dry for hours
_THIN_TENDER = Usual(20, 1.5, 200)  # Pork ribs, cheeks, cubes: a lot of surface
_FAT = Usual(20, 1.5, 150)  # Belly: less water to lose
_MOIST = Usual(20, 1.5, 100)  # Done before the long stall
_ROAST = Usual(18, 1.5, 100)
_ROLLED = Usual(25, 1.2, 80)
_BIRD = Usual(30, 1.2, 80)  # Hollow, under a skin
_GRILLED = Usual(55, 0.8, 80)  # Hot metal and coals right below
_SLOW_GRILLED = Usual(35, 1.0, 80)  # Away from the strongest heat
_KINDS = {
    "spare_ribs": _THIN_TENDER,
    "baby_back_ribs": _THIN_TENDER,
    "beef_cheeks": _THIN_TENDER,
    "pork_cheeks": _THIN_TENDER,
    "pork_belly": _FAT,
    "pork_belly_burnt_ends": _THIN_TENDER,
    "porchetta": _ROLLED,
    "turkey": _MOIST,
}

_BALLS = {"burnt_ends", "pork_belly_burnt_ends"}
# Flat cuts that aren't grilled, and round ones that are
_SWAPPED = {
    *(
        "brisket",
        "brisket_flat",
        "brisket_point",
        "beef_plate_ribs",
        "beef_back_ribs",
        "short_ribs",
    ),
    *(
        "pastrami",
        "spare_ribs",
        "baby_back_ribs",
        "pork_belly",
        "picanha",
        "tri_tip",
        "tomahawk",
    ),
    *(
        "beef_skewers",
        "lamb_skewers",
        "chicken_skewers",
        "sausage",
        "chicken_drumsticks",
        "quail",
    ),
    "whole_fish",
}


_CUTS = (
    # American low and slow
    Cut("brisket", "beef", LOW, _tender(95), 115, 75, (60, 240)),
    Cut("brisket_flat", "beef", LOW, _tender(94), 115, 55, (45, 180)),
    Cut("brisket_point", "beef", LOW, _tender(96), 115, 70, (45, 180)),
    Cut("burnt_ends", "beef", LOW, _tender(96), 125, 40, (10, 30)),
    Cut("beef_plate_ribs", "beef", LOW, _tender(95), 125, 65, (30, 120)),
    Cut("beef_back_ribs", "beef", LOW, _tender(94), 120, 35, (15, 45)),
    Cut("short_ribs", "beef", LOW, _tender(95), 125, 50, (20, 60)),
    Cut("chuck_roast", "beef", LOW, _tender(95, 88), 120, 65, (30, 120)),
    Cut("beef_cheeks", "beef", LOW, _tender(97), 125, 50, (20, 90)),
    Cut("pastrami", "beef", LOW, _tender(95), 115, 60, (45, 180)),
    Cut("pulled_pork", "pork", LOW, _tender(95, 88), 115, 85, (45, 240)),
    Cut("spare_ribs", "pork", LOW, _tender(93), 115, 32, (10, 30)),
    Cut("baby_back_ribs", "pork", LOW, _tender(92), 120, 28, (10, 30)),
    Cut("pork_belly", "pork", LOW, _tender(93, 85), 120, 48, (20, 60)),
    Cut("pork_belly_burnt_ends", "pork", LOW, _tender(95), 125, 38, (10, 30)),
    Cut("pork_cheeks", "pork", LOW, _tender(94), 120, 35, (10, 45)),
    Cut("pork_shank", "pork", LOW, _tender(93), 130, 60, (20, 60)),
    Cut("porchetta", "pork", LOW, {"sliced": 80.0, "tender": 90.0}, 140, 80, (20, 60)),
    Cut("lamb_shoulder", "lamb", LOW, _tender(93, 85), 120, 65, (30, 90)),
    Cut("lamb_shank", "lamb", LOW, _tender(93), 125, 45, (15, 60)),
    Cut("smoked_turkey", "poultry", LOW, _POULTRY, 135, 80, (20, 45), 74),
    Cut("smoked_turkey_breast", "poultry", LOW, _POULTRY, 130, 60, (15, 30), 74),
    Cut("smoked_chicken", "poultry", LOW, _POULTRY, 135, 55, (10, 20), 74),
    Cut("smoked_sausage", "pork", LOW, _GROUND, 115, 28, (5, 10), 71),
    Cut("meatloaf", "beef", LOW, _GROUND, 125, 60, (10, 20), 71),
    # Hot and fast: the same cuts at about 150 degrees. The meat gets tender a bit
    # later, because it spends less time at the temperatures that make it so
    Cut("hot_brisket", "beef", HOT, _tender(97), 150, 75, (60, 240)),
    Cut("hot_brisket_flat", "beef", HOT, _tender(96), 145, 55, (45, 180)),
    Cut("hot_beef_plate_ribs", "beef", HOT, _tender(97), 150, 65, (30, 120)),
    Cut("hot_short_ribs", "beef", HOT, _tender(96), 150, 50, (20, 60)),
    Cut("hot_chuck_roast", "beef", HOT, _tender(97, 90), 150, 65, (30, 120)),
    Cut("hot_pulled_pork", "pork", HOT, _tender(96, 90), 150, 85, (45, 240)),
    Cut("hot_spare_ribs", "pork", HOT, _tender(94), 150, 32, (10, 30)),
    Cut("hot_baby_back_ribs", "pork", HOT, _tender(93), 150, 28, (10, 30)),
    Cut("hot_pork_belly_burnt_ends", "pork", HOT, _tender(96), 150, 38, (10, 30)),
    Cut("hot_lamb_shoulder", "lamb", HOT, _tender(94, 87), 150, 65, (30, 90)),
    # Roasts, on indirect heat
    Cut("roast_beef", "beef", ROAST, _BEEF, 130, 65, (15, 30)),
    Cut("prime_rib", "beef", ROAST, _BEEF, 125, 85, (20, 45)),
    Cut("beef_tenderloin", "beef", ROAST, _BEEF, 130, 50, (10, 20)),
    Cut("picanha", "beef", ROAST, _BEEF, 130, 52, (10, 20)),
    Cut("tri_tip", "beef", ROAST, _BEEF, 125, 50, (10, 20)),
    Cut("tomahawk", "beef", ROAST, _BEEF, 120, 55, (10, 15)),
    Cut("veal_roast", "veal", ROAST, _VEAL, 140, 60, (15, 25)),
    Cut("pork_loin", "pork", ROAST, _PORK, 140, 58, (10, 20)),
    Cut("pork_tenderloin", "pork", ROAST, _PORK, 150, 38, (5, 10)),
    Cut("pork_collar", "pork", ROAST, _PORK, 140, 60, (10, 20)),
    Cut("leg_of_lamb", "lamb", ROAST, _LAMB, 140, 70, (15, 30)),
    Cut("rack_of_lamb", "lamb", ROAST, _LAMB, 160, 40, (8, 15)),
    Cut("whole_chicken", "poultry", ROAST, _POULTRY, 180, 55, (10, 20), 74),
    Cut("beer_can_chicken", "poultry", ROAST, _POULTRY, 180, 58, (10, 20), 74),
    Cut("turkey", "poultry", ROAST, _POULTRY, 165, 80, (20, 40), 74),
    Cut("whole_duck", "poultry", ROAST, _LEGS, 160, 58, (15, 25), 74),
    Cut("guinea_fowl", "poultry", ROAST, _POULTRY, 170, 48, (10, 15), 74),
    Cut("rabbit", "game", ROAST, _LEGS, 160, 38, (5, 10), 71),
    Cut("venison_roast", "game", ROAST, _GAME, 130, 55, (10, 20), 71),
    Cut("wild_boar_roast", "game", ROAST, _GROUND, 140, 60, (10, 20), 71),
    # Grill
    Cut("ribeye", "beef", GRILL, _BEEF, 220, 35, (5, 10)),
    Cut("sirloin", "beef", GRILL, _BEEF, 220, 32, (5, 10)),
    Cut("fillet", "beef", GRILL, _BEEF, 220, 40, (5, 10)),
    Cut("t_bone", "beef", GRILL, _BEEF, 220, 38, (5, 10)),
    Cut(
        "fiorentina",
        "beef",
        GRILL,
        {"rare": 50.0, "medium_rare": 54.0},
        220,
        52,
        (8, 12),
    ),
    Cut("flank_steak", "beef", GRILL, _BEEF, 230, 22, (5, 10)),
    Cut("skirt_steak", "beef", GRILL, _BEEF, 230, 16, (3, 5)),
    Cut("flat_iron", "beef", GRILL, _BEEF, 220, 26, (5, 8)),
    Cut("hanger_steak", "beef", GRILL, _BEEF, 220, 32, (5, 8)),
    Cut("burger", "beef", GRILL, _GROUND, 220, 24, (2, 4), 71),
    Cut("beef_skewers", "beef", GRILL, _BEEF, 220, 22, (2, 4)),
    Cut("veal_chop", "veal", GRILL, _VEAL, 210, 32, (5, 10)),
    Cut("pork_chop", "pork", GRILL, _PORK, 200, 30, (5, 8)),
    Cut("pork_steak", "pork", GRILL, _PORK, 200, 28, (5, 8)),
    Cut("iberico_secreto", "pork", GRILL, _PORK, 220, 18, (3, 5)),
    Cut("pork_belly_slices", "pork", GRILL, _GROUND, 200, 14, (2, 3)),
    Cut("sausage", "pork", GRILL, _GROUND, 180, 24, (2, 5), 71),
    Cut("lamb_chops", "lamb", GRILL, _LAMB, 220, 24, (3, 5)),
    Cut("lamb_skewers", "lamb", GRILL, _LAMB, 220, 14, (1, 3)),
    Cut("chicken_breast", "poultry", GRILL, _POULTRY, 190, 32, (5, 8), 74),
    Cut("chicken_thighs", "poultry", GRILL, _LEGS, 190, 28, (3, 6), 74),
    Cut("chicken_drumsticks", "poultry", GRILL, _LEGS, 190, 28, (3, 6), 74),
    Cut("chicken_wings", "poultry", GRILL, _LEGS, 200, 20, (2, 4), 74),
    Cut("spatchcock_chicken", "poultry", GRILL, _POULTRY, 190, 40, (8, 15), 74),
    Cut("chicken_skewers", "poultry", GRILL, _POULTRY, 200, 20, (2, 4), 74),
    Cut("turkey_breast_slices", "poultry", GRILL, _POULTRY, 200, 14, (2, 3), 74),
    Cut(
        "duck_breast",
        "poultry",
        GRILL,
        {"medium_rare": 56.0, "medium": 62.0, "done": 74.0},
        190,
        28,
        (5, 8),
        74,
    ),
    Cut("quail", "poultry", GRILL, _POULTRY, 200, 24, (3, 5), 74),
    Cut("venison_steak", "game", GRILL, _GAME, 220, 30, (5, 8), 71),
    Cut("salmon", "fish", GRILL, _FISH, 170, 28, (2, 5)),
    Cut(
        "tuna",
        "fish",
        GRILL,
        {"rare": 45.0, "medium": 52.0, "done": 63.0},
        230,
        28,
        (2, 4),
    ),
    Cut("swordfish", "fish", GRILL, _FISH, 210, 25, (2, 4)),
    Cut("whole_fish", "fish", GRILL, _FISH, 190, 32, (3, 5)),
    # Anything else
    Cut("custom", "other", ROAST, {"custom": 60.0}, 120, 50, (5, 15)),
)

CUTS: dict[str, Cut] = {cut.key: cut for cut in _CUTS}
