#!/usr/bin/env python3
"""Makes the site's fonts from the launcher's: the characters the site uses,
in WOFF2. Needs fonttools and brotli.

    python3 tools/fonts.py ../../Rust/DRH-Launcher/assets/fonts
"""
import shutil
import sys
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

SRC = Path(sys.argv[1])
OUT = Path(__file__).resolve().parent.parent / "static" / "fonts"
TEXT = "".join(map(chr, range(0x20, 0x7F))) + "\u00a0©·×–—‘’“”…→"


def make(source, name, family, chars, weight=None):
    font = TTFont(SRC / source)
    if weight:
        font = instancer.instantiateVariableFont(font, {"wght": weight})
    options = subset.Options(flavor="woff2", layout_features=["kern"])
    options.name_IDs = [0, 1, 2, 4, 6, 13, 14]
    options.hinting = False
    subsetter = subset.Subsetter(options)
    subsetter.populate(text=chars)
    subsetter.subset(font)
    # The license keeps the name "Wendy" for the unmodified font.
    for record in font["name"].names:
        if record.nameID in (1, 4):
            record.string = family
        elif record.nameID == 6:
            record.string = family.replace(" ", "")
    font.flavor = "woff2"
    font.save(OUT / name)
    print(name, (OUT / name).stat().st_size, "bytes")


OUT.mkdir(parents=True, exist_ok=True)
# Two weights, each its own file: together smaller than one variable file.
make("Outfit-Variable.ttf", "text-400.woff2", "DRH Text", TEXT, 400)
make("Outfit-Variable.ttf", "text-600.woff2", "DRH Text", TEXT, 600)
make("WendyOne-Regular.ttf", "title.woff2", "DRH Title", TEXT)
for license in ("LICENSE-Outfit.txt", "LICENSE-WendyOne.txt"):
    shutil.copy(SRC / license, OUT / license)
