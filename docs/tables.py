"""Write the tables of docs/it/tagli.md and docs/en/cuts.md again: python docs/tables.py"""

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
CODE = ROOT / "custom_components" / "bbq_pilot"
sys.path.insert(0, str(CODE / "engine"))

from cuts import CUTS, GRILL, HOT, LOW, ROAST  # noqa: E402

PAGES = {
    "it": (
        "tagli.md",
        ("Low & slow", "Hot & fast", "Arrosti", "Griglia"),
        "Taglio | Al cuore | BBQ | Misura | Riposo | USDA",
    ),
    "en": (
        "cuts.md",
        ("Low & slow", "Hot & fast", "Roasts", "Grilling"),
        "Cut | Core | Grill | Size | Rest | USDA",
    ),
}
MARK = "<!-- tables -->"

for language, (page, titles, head) in PAGES.items():
    names = json.loads((CODE / "translations" / f"{language}.json").read_text("utf-8"))["entity"]["select"]
    lines = [MARK]
    for style, title in zip((LOW, HOT, ROAST, GRILL), titles, strict=True):
        lines += ["", f"## {title}", "", f"| {head} |", "|---|---|---|---|---|---|"]
        for cut in CUTS.values():
            if cut.style != style or cut.key == "custom":
                continue
            cooked = ", ".join(
                f"{names['doneness']['state'][key].lower()} {value:.0f}°"
                for key, value in cut.doneness.items()
            )
            star = "\\*" if cut.thin else ""
            lines.append(
                f"| {names['cut']['state'][cut.key]}{star} | {cooked} | {cut.grill:.0f}° | {cut.size:.0f} mm "
                f"| {cut.rest[0]}–{cut.rest[1]} min | {cut.safe:.0f}° |"
            )
    path = ROOT / "docs" / language / page
    path.write_text(path.read_text("utf-8").split(MARK)[0] + "\n".join(lines) + "\n", "utf-8", newline="\n")
