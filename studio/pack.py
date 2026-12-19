"""Lossless PNG cel packer. No drawing, motion synthesis or resampling."""

import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
CANVAS = (348, 282)
PIVOT = (176, 272)
WIDTH_LIMIT = 1580


def load(path):
    return json.loads(path.read_text(encoding="utf8"))


def collect(person):
    folder = ROOT / "drawings" / person["key"]
    times = load(folder / "timing.json")
    if not (1 < len(times) <= 32 and all(type(t) is int and t > 0 for t in times)):
        raise ValueError(f"Invalid exposure sheet: {folder.name}")
    files = [folder / f"{i:02d}.png" for i in range(len(times))]
    if sorted(folder.glob("*.png")) != files:
        raise ValueError(f"Drawings and timing do not match: {folder.name}")
    contact = None
    seen = set()
    for path, ticks in zip(files, times):
        with Image.open(path) as source:
            if source.size != CANVAS:
                raise ValueError(f"Changed page dimensions: {path}")
            cel = source.convert("RGBA")
        alpha = cel.getchannel("A")
        if sum(alpha.histogram()[1:255]):
            raise ValueError(f"Soft edge in {path}")
        x, y, end, bottom = alpha.getbbox()
        if x < 1 or end >= CANVAS[0] or y < 1 or bottom != PIVOT[1] + 1:
            raise ValueError(f"Clipped drawing or broken floor in {path}")
        if end - PIVOT[0] > 157 or PIVOT[0] - x > 180:
            raise ValueError(f"Insufficient mirror or pan clearance: {path}")
        sole = alpha.crop((0, bottom - 1, CANVAS[0], bottom)).tobytes()
        if contact is not None and contact != sole:
            raise ValueError(f"Sliding contact pixels: {path}")
        contact = sole
        digest = hashlib.sha256(cel.tobytes()).digest()
        if digest in seen:
            raise ValueError(f"Repeated cel, use a longer hold instead: {path}")
        seen.add(digest)
        yield cel.crop((x, y, end, bottom)), (PIVOT[0] - x, PIVOT[1] - y), ticks


def pack(person, check=False):
    folder = ROOT / "art" / "cast" / person["key"]
    images, records = [], []
    x = y = width = height = 0
    for image, pivot, ticks in collect(person):
        if x + image.width > WIDTH_LIMIT:
            y, x = height, 0
        records.append(dict(rect=[x, y, *image.size], pivot=list(pivot), ticks=ticks))
        images.append((image, (x, y)))
        x += image.width
        width = max(width, x)
        height = max(height, y + image.height)
    atlas = Image.new("RGBA", (width, height))
    for image, pos in images:
        atlas.paste(image, pos)
    target = folder / "loop.png"
    meta = folder / "loop.json"
    if check:
        with Image.open(target) as packed:
            if packed.size != atlas.size or packed.convert("RGBA").tobytes() != atlas.tobytes():
                raise ValueError(f"Stale painted pixels: {target}")
        if load(meta) != records:
            raise ValueError(f"Stale exposures: {meta}")
    else:
        folder.mkdir(exist_ok=True, parents=True)
        atlas.save(target, optimize=True)
        meta.write_text("[\n  " + ",\n  ".join(map(json.dumps, records)) + "\n]\n", encoding="utf8")
    print(
        f"{person['name']}: {len(records)} cels, {sum(r['ticks'] for r in records)} ticks, {width}x{height}"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify existing atlases, without writing")
    options = parser.parse_args()
    for fighter in load(ROOT / "catalog.json")["cast"]:
        pack(fighter, options.check)
