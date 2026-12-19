"""Hand-set bitmap display type and the enamel UI. No system fonts."""

import json
from pathlib import Path

from PIL import Image
import numpy as np

from plates import pixels, rgb, wash


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "art" / "trim"
INK = "100c1d"
TYPE = {
    "A": (14, 17, 17, 31, 17, 17, 17),
    "B": (30, 17, 17, 30, 17, 17, 30),
    "C": (15, 16, 16, 16, 16, 16, 15),
    "D": (30, 17, 17, 17, 17, 17, 30),
    "E": (31, 16, 16, 30, 16, 16, 31),
    "F": (31, 16, 16, 30, 16, 16, 16),
    "G": (15, 16, 16, 23, 17, 17, 15),
    "H": (17, 17, 17, 31, 17, 17, 17),
    "I": (7, 2, 2, 2, 2, 2, 7),
    "J": (31, 2, 2, 2, 2, 18, 12),
    "K": (17, 18, 20, 24, 20, 18, 17),
    "L": (16, 16, 16, 16, 16, 16, 31),
    "M": (17, 27, 21, 21, 17, 17, 17),
    "N": (17, 25, 25, 21, 19, 19, 17),
    "O": (14, 17, 17, 17, 17, 17, 14),
    "P": (30, 17, 17, 30, 16, 16, 16),
    "Q": (14, 17, 17, 17, 21, 18, 13),
    "R": (30, 17, 17, 30, 20, 18, 17),
    "S": (15, 16, 16, 14, 1, 1, 30),
    "T": (31, 4, 4, 4, 4, 4, 4),
    "U": (17, 17, 17, 17, 17, 17, 14),
    "V": (17, 17, 17, 17, 17, 10, 4),
    "W": (17, 17, 17, 21, 21, 27, 17),
    "X": (17, 17, 10, 4, 10, 17, 17),
    "Y": (17, 17, 10, 4, 4, 4, 4),
    "Z": (31, 1, 2, 4, 8, 16, 31),
    " ": (0,) * 7,
    "-": (0, 0, 0, 7, 0, 0, 0),
    ".": (0, 0, 0, 0, 0, 3, 3),
    "0": (14, 17, 17, 21, 17, 17, 14),
    "1": (2, 6, 2, 2, 2, 2, 7),
    "5": (31, 16, 16, 30, 1, 1, 30),
    "/": (1, 1, 2, 2, 4, 4, 4),
    "<": (0, 4, 8, 31, 8, 4, 0),
    ">": (0, 4, 2, 31, 2, 4, 0),
    ",": (0, 0, 0, 0, 3, 2, 4),
}


def typeset(value, scale=1, space=1, italic=False):
    strips = []
    for ch in value.upper():
        w = 3 if ch in " I-1/," else 2 if ch == "." else 5
        strips.append(np.array([[(n >> (w - 1 - i)) & 1 for i in range(w)] for n in TYPE[ch]]))
        strips.append(np.zeros((7, space)))
    bitmap = np.hstack(strips[:-1]).repeat(scale, 0).repeat(scale, 1).astype(bool)
    if italic:
        bitmap = np.pad(bitmap, ((0, 0), (0, 4)))
        for i, line in enumerate(bitmap):
            line[:] = np.roll(line, (len(bitmap) - i) // 4)
    return bitmap


def label(canvas, text, x, y, color, scale=1, align="left", space=1, italic=False):
    stencil = typeset(text, scale, space, italic)
    h, w = stencil.shape
    x -= w // 2 if align == "center" else w if align == "right" else 0
    for shift in [1, 0]:
        view = canvas[y + shift : y + h + shift, x + shift : x + w + shift]
        view[stencil, :3] = rgb(INK if shift else color)
        view[stencil, 3] = 255
        if scale == 2 and not shift:
            view[stencil, :3] -= np.arange(h).repeat(w).reshape(h, w)[stencil][:, None] * [0.6, 2.7, 4.9]


def metal(n):
    return wash(
        n,
        [
            (-1, "2a1423"),
            (-0.74, "a05234"),
            (-0.41, "ffcf83"),
            (-0.16, "fffbd6"),
            (0.09, "ecb064"),
            (0.28, "743b32"),
            (0.66, "ba7341"),
            (1, "311923"),
        ],
    )


def deposit(dst, where, paint):
    if isinstance(paint, str):
        dst[where, :3] = rgb(paint)
    else:
        dst[where, :3] = paint[where]
    dst[where, 3] = 255


def jewel(dst, x, y, color, size=5):
    dy, dx = np.indices(dst.shape[:2])
    d = abs(dx - x) + abs(dy - y)
    deposit(dst, d <= size, metal((dy - y) / size))
    deposit(
        dst,
        d <= size - 2,
        rgb(color) * np.clip(1.6 - d[..., None] / size - (dx[..., None] - x) * 0.08, 0.3, 1.7),
    )
    dst[y - 1, x - 1] = (255, 251, 180, 255)


def shield(person):
    data = np.zeros((56, 221, 4))
    y, x = np.indices(data.shape[:2])
    cx, cy = 31, 27
    u = x - cx
    v = y - cy
    # Painted facets around the portrait mount and the tapered enamel strip.
    length = 209 - abs(y - 24) * 1.85
    enamel = rgb(person["enamel"])
    depth = np.clip((length - x) / 70, 0.12, 1)
    ribbon = (y >= 9) & (y <= 43) & (x <= length) & (x > 22)
    deposit(data, ribbon, "0d0919")
    col = (np.maximum(0, 1 - (y - 22) ** 2 / 172) * depth)[..., None] * enamel
    deposit(data, ribbon & (y > 10) & (y < 41), rgb("100d21") + col * 0.46)
    for j in (10, 41):
        deposit(data, (abs(y - j) < 2) & (x < length + 4) & (x > 23), metal((y - j) / 1.5))
    deposit(data, (abs(length - x) < 3) & ribbon, metal((length - x) / 3))
    deposit(data, (x > 44) & (x < length - 6) & (y == 29), enamel * np.ones_like(col) * 0.7)
    for i in range(3):
        tip = 178 + i * 9
        feather = abs(y - 9 + (x - tip + 16) * 0.27)
        deposit(data, (x > tip - 18) & (x < tip) & (feather < 1.55), metal((feather - 0.76) / 0.9))
    jewel(data, 195, 24, person["enamel"], 6)
    r = np.hypot(u, v)
    theta = np.arctan2(v, u)
    deposit(data, r < 25, "150e1e")
    deposit(data, r < 21, (rgb("190e29") + enamel * (0.23 + 0.74 * np.exp(-((r / 15) ** 2)))[..., None]))
    ix, iy = {"ha_yul": (189, 61), "seol_a": (187, 62), "na_rae": (181, 58)}[person["key"]]
    with Image.open(ROOT / "drawings" / person["key"] / "00.png") as cel:
        painting = np.asarray(cel.convert("RGBA"))[iy - 26 : iy + 29, ix - 26 : ix + 29]
    piece = data[cy - 26 : cy + 29, cx - 26 : cx + 29]
    region = ((r < 21)[cy - 26 : cy + 29, cx - 26 : cx + 29]) & (painting[:, :, 3] > 0)
    piece[region] = painting[region]
    light = (0.69 + 0.37 * np.cos(theta * 4) + 0.09 * np.sin(theta * 14))[..., None]
    deposit(data, (r >= 20) & (r < 24), metal((r - 22) * 0.48) * light)
    deposit(data, abs(r - 24) < 0.5, metal(np.cos(theta * 16)))
    for i in (-1, 1):
        for j in (0, 1, 2):
            f = abs(x - 19 + (y - 27) * i * 1.6 - j * 4)
            deposit(data, (i * v > 11) & (i * v < 21) & (x < 23) & (x > 4) & (f < 2), metal(f - 0.95))
    jewel(data, 7, 27, person["enamel"])
    jewel(data, 31, 50, person["enamel"], 4)
    for side in ("left", "right"):
        image = data.copy() if side == "left" else data[:, ::-1].copy()
        start = 61 if side == "left" else 160
        label(image, person["name"], start, 14, "fffbed", 2, side, italic=True)
        label(image, person["weapon"], start, 32, person["gleam"], 1, side, space=2)
        Image.fromarray(pixels(image)).save(OUT / f"{person['key']}-{side}.png")
    if person["key"] == "seol_a":
        icon = data[:, 3:59].copy()
        icon[(r > 25)[:, 3:59]] = 0
        Image.fromarray(pixels(icon)).save(OUT / "icon.png")


def stage(record):
    bar = np.zeros((34, 225, 4))
    y, x = np.indices(bar.shape[:2])
    u = abs(x - 112)
    taper = 101 - abs(y - 15) * 1.68
    deposit(bar, (u < taper) & (y > 4) & (y < 26), "100e22")
    deposit(bar, (u <= taper) & (abs(y - 26) < 2), metal((y - 26) * 0.79))
    deposit(bar, (u <= taper + 6) & (y == 5), metal(np.cos(x * 0.27)))
    for xp in (19, 205):
        jewel(bar, xp, 15, record["accent"], 6)
    label(bar, record["name"], 112, 12, "ffefc2", align="center", space=3)
    Image.fromarray(pixels(bar)).save(OUT / f"{record['key']}.png")


def hints(paused, slow):
    bar = np.zeros((38, 683, 4))
    y, x = np.indices(bar.shape[:2])
    mask = np.clip((y - 4) / 13, 0, 1)
    bar[:, :, :3] = rgb("0b0919")
    bar[:, :, 3] = mask * 225
    deposit(bar, (abs(y - 11) < 1) & (x > 30) & (x < 653), metal(np.cos(x * 0.018)) * 0.71)
    groups = [
        ("left", "A/D", "LEFT"),
        ("right", "<>", "RIGHT"),
        ("stage", "S", "STAGE"),
        ("step", ",.", "STEP") if paused else ("pan", "", "DRAG TO PAN"),
        ("pause", "SPACE", "PLAY" if paused else "PAUSE"),
        ("speed", "T", "0.5X" if slow else "1X"),
        ("hide", "H", "HIDE"),
        ("full", "F", "DISPLAY"),
    ]
    widths = [typeset(msg).shape[1] + (typeset(key).shape[1] + 13 if key else 0) for _, key, msg in groups]
    offset = (bar.shape[1] - sum(widths) - 22 * 7) // 2
    rects = {}
    for (action, key, msg), w in zip(groups, widths):
        rects[action] = [offset - 8, 358, w + 16, 25]
        if key:
            span = typeset(key).shape[1] + 8
            border = (x >= offset) & (x < offset + span) & (y >= 17) & (y < 31)
            deposit(bar, border, "846347")
            deposit(bar, border & (y < 30) & (x > offset) & (x < offset + span - 1) & (y > 17), "302535")
            label(bar, key, offset + 4, 20, "ffdd92")
        label(bar, msg, offset + w, 20, "ffce86" if action == "pause" and paused else "e6e2ef", align="right")
        offset += w + 22
    name = "stopped" if paused else "running"
    if slow:
        name += "-slow"
    Image.fromarray(pixels(bar)).save(OUT / (name + ".png"))
    return name, rects


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True, parents=True)
    book = json.loads((ROOT / "catalog.json").read_text(encoding="utf8"))
    for actor in book["cast"]:
        shield(actor)
    for place in book["stages"]:
        stage(place)
    buttons = dict(hints(p, s) for p in (False, True) for s in (False, True))
    (OUT / "hints.json").write_text(json.dumps(buttons, indent=2) + "\n", encoding="utf8")
