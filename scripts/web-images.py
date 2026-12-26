#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow>=11"]
# ///
"""Turn full-size painting photos into the two WebP sizes the site ships.

    ./scripts/web-images.py path/to/30-title-40x30-2027.jpg [more files]

Writes src/assets/paintings/<name>.webp (dialog) and thumbs/<name>.webp (gallery).
The originals stay out of this repository. The colour profile (mostly Display P3)
is kept, otherwise the paintings would look duller.
"""

import sys
from pathlib import Path

from PIL import Image, ImageOps

TARGET = Path(__file__).resolve().parent.parent / "src/assets/paintings"
SIZES = {TARGET: 1600, TARGET / "thumbs": 960}  # longest edge in px

if len(sys.argv) < 2:
    sys.exit(__doc__)

for source in map(Path, sys.argv[1:]):
    with Image.open(source) as opened:
        icc = opened.info.get("icc_profile")
        image = ImageOps.exif_transpose(opened).convert("RGB")
    for folder, edge in SIZES.items():
        folder.mkdir(parents=True, exist_ok=True)
        copy = image.copy()
        copy.thumbnail((edge, edge), Image.Resampling.LANCZOS)
        out = folder / f"{source.stem}.webp"
        copy.save(out, "WEBP", quality=85, method=6, icc_profile=icc)
        print(f"{out.relative_to(TARGET)}  {copy.width}x{copy.height}  {out.stat().st_size // 1024} KB")
