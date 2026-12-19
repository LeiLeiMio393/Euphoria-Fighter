"""Midnight Crossing. Native-resolution painting for the four parallax planes."""

import argparse

import numpy as np
from scipy.ndimage import gaussian_filter

from plates import (
    W,
    X,
    Y,
    CENTRE,
    surface,
    chip,
    wash,
    rgb,
    grain,
    bloom,
    sparkle,
    visible,
    composite,
    floor,
    finish,
)


def skyline(rng):
    sky = wash(
        Y, [(0, "121534"), (61, "363d78"), (116, "90588d"), (153, "ef879d"), (174, "fdb58f"), (225, "69567a")]
    )
    dx = X - CENTRE
    sky *= (1 - 0.49 * (dx / CENTRE) ** 2)[..., None]
    clouds = (
        grain(rng, 95, 25) * 0.77
        + grain(rng, 39, 11) * 0.44
        + grain(rng, 15, 5) * 0.31
        + grain(rng, 7, 3) * 0.18
        + grain(rng, 3, 2) * 0.12
    )
    density = np.clip((clouds + 0.24) * 1.2, 0, 1)
    sky *= 1 - 0.54 * density[..., None]
    sky += ((density * (1 - density)) * np.exp(-(((Y - 134) / 80) ** 2)))[..., None] * rgb("af6688")
    for i in range(185):
        x, y = rng.integers([0, 0], [W, 129])
        sky[y, x] += rng.integers(6, 94)
    # Thin eclipsed sun in the rain break
    cy, radius = 82, 35
    r = np.hypot(dx, Y - cy)
    bloom(sky, CENTRE, cy, 74, 53, "631928")
    dim = np.clip(radius - r + 0.44, 0, 1)[..., None]
    sky *= 1 - 0.74 * dim
    corona = np.exp(-abs(radius - r) * 0.4) + 0.36 * np.exp(-abs(radius - r) * 0.13)
    sky += rgb("ff4746") * (corona * (0.7 + dx.clip(-36, 36) / 100 - (Y - cy).clip(-32, 32) / 124))[..., None]
    sky += (np.exp(-(((r - radius) / 0.8) ** 2)) * 1.2)[..., None] * rgb("ffd38e")
    sky += np.clip(clouds * 0.43, 0, 0.72)[..., None] * dim * rgb("753344")
    sparkle(sky, 429, 57, "ff9f65", 2)
    # Distant glass: lit offices, aircraft beacons, cooling plant, antennas
    for level in range(3):
        for i in range(37 - level * 10):
            x = int(i * W / (37 - level * 10) + rng.integers(-11, 9))
            width = int(rng.integers(15, 32) + level * 10)
            far = min(1, abs(x + width // 2 - CENTRE) / 218)
            top = int(rng.integers(130, 208) + level * 6 - far * rng.uniform(26, 133))
            if level == 0 and i in (13, 22, 24, 27):
                top -= 47
            tint = rgb(["68517a", "443862", "242745"][level]) * rng.uniform(0.72, 1.1)
            chip(sky, x + 4, top - 4, width // 2, 4, tint * 0.9)
            if i % 4 == 1 or top < 85:
                for n in [1, 2, 3]:
                    chip(sky, x + 4 * n, top - 7 * n, 1, n * 7, tint)
                chip(sky, x + 12, top - 21, 2, 2, "ff595b")
                bloom(sky, x + 12, top - 21, 3, 2, "a72232")
            chip(sky, x, top, width, 274 - top, tint)
            chip(sky, x, top, max(3, width // 5), 274 - top, tint * 0.77)
            chip(sky, x, top, 1, 274 - top, tint * 1.28)
            for row in range(top + 4, 254, 4 + level * 2):
                chip(sky, x, row - 2, width, 1, tint * 0.89)
                for col in range(x + 3, min(x + width - 1, W), 4 + level):
                    light = rng.random()
                    if light < 0.61:
                        continue
                    add = rgb("93d1ff" if light < 0.93 else "ffbc87") * rng.uniform(0.08, 0.76)
                    if level == 0:
                        add *= 0.57
                    chip(sky, col, row, 1 + level, 1 + level // 2, tint + add)
            if i % 4 == 3:
                for j in (0, 3, 7):
                    chip(sky, x + width - 2 - j, top + 2, 1, 28 + j * 4, tint * 1.42)
    haze = np.exp(-(((Y - 204) / 71) ** 2)) * np.exp(-((dx / 321) ** 2))
    sky += haze[..., None] * rgb("4c2a49")
    return sky


def city(rng, lightmap):
    middle = surface()
    # Receding shop fronts below the viaduct
    for x in range(-4, 810, 28):
        top = int(rng.integers(172, 224))
        chip(middle, x, top, 30, 271 - top, rgb("24213c") * rng.uniform(0.75, 1.16))
        chip(middle, x, top, 28, 2, "554862")
        chip(middle, x, top + 4, 2, 253 - top, "101126")
        light = rgb(rng.choice(["7c6286", "e05177", "956697", "dc8067", "399abb", "7068a0"]))
        for xx in range(x + 5, x + 27, 4):
            for yy in range(top + 6, 229, 7):
                chip(middle, xx, yy, 3, 4, light * rng.random() * 0.49 + rgb("15162d"))
        chip(middle, x + 4, 232, 24, 19, "16162e")
        for i in range(3):
            chip(middle, x + 6 + i * 7, 233, 6, 12, light * rng.random() * 0.86 + rgb("201733"))
        chip(middle, x + 4, 226, 23, 5, "4d3252")
        chip(middle, x + 6, 227, 20, 2, light)
        if rng.random() < 0.46:
            chip(middle, x + 1, 208, 6, 23, light)
            for j in range(5):
                chip(middle, x + 2, 210 + j * 4, 4, 2, light * 1.88)
        bloom(lightmap, x + 15, 240, 17, 18, light * 0.34)
    # Cast-concrete piers and warm maintenance lights
    for x in [48, 212, 342, 527, 625, 724]:
        h = int(138 + (x - 52) * 0.14)
        for j in range(h, 265):
            width = max(9, 53 - (j - h))
            chip(middle, x - width, j, width * 2, 1, "19172c")
            chip(middle, x - width, j, 5, 1, "433453")
            chip(middle, x + width - 3, j, 3, 1, "0d0e23")
        for j in range(h, 264, 16):
            chip(middle, x - 8, j, 14, 1, "0c0d20")
    # Each column is sampled at its perspective height; no scaled train art.
    for x in range(689):
        h = round(121 + x * 0.134)
        u = 1 - x * 0.00077
        t = int((x + 0.00059 * x * x) / 1.22)
        carriage, col = divmod(t, 103)
        bottom = h + int(50 * u)
        chip(middle, x, h, 1, bottom - h, "181930")
        chip(middle, x, h + 1, 1, 3, "51455f")
        chip(middle, x, h + 6, 1, int(20 * u), "342d4a" if t % 26 else "54445c")
        chip(middle, x, h + round(23 * u), 1, 2, "0e0f22")
        chip(middle, x, h + round(28 * u), 1, 2, "675361")
        chip(middle, x, h + round(33 * u), 1, round(14 * u), "121226" if t % 9 else "1f2039")
        chip(middle, x, bottom - 2, 1, 2, "2c2840")
        chip(middle, x, h - 6, 1, 1, "48445a")
        if t % 12 < 1:
            chip(middle, x, h - 7, 1, 9, "151526")
        if x < 166 or x > 572:
            continue
        roof = h - round(34 * u)
        chip(middle, x, roof, 1, h - roof - 2, "454358" if not 1 < col < 101 else "292a44")
        chip(middle, x, roof, 1, 1, "8781a0")
        chip(middle, x, roof + 2, 1, 2, "55526f")
        chip(middle, x, h - round(10 * u), 1, max(1, int(3 * u)), "933a5f")
        if 25 < col < 47 or 68 < col < 87:
            chip(middle, x, roof - 3, 1, 3, "38374f")
            chip(middle, x, roof - 3, 1, 1, "756d84")
        door = 5 < col < 19 or 54 < col < 68
        if door:
            chip(middle, x, roof + 4, 1, h - roof - 6, "4e485e" if col not in [12, 61] else "212038")
        if (col % 49 in range(7, 18) and col not in [12, 61]) or (22 < col % 49 < 47 and col % 49 != 35):
            wy = roof + int(8 * u)
            chip(middle, x, wy, 1, max(3, int(11 * u)), rgb("ffcc86") * (0.62 + 0.12 * np.cos(t * 0.54)))
            chip(middle, x, wy, 1, 1, "ffedbf")
            chip(middle, x, wy + 3, 1, 1, "705366")
        if col in [0, 1, 101, 102]:
            chip(middle, x, roof, 1, h - roof, "171526")
    for x in range(170, 577, 37):
        bloom(lightmap, x, round(102 + x * 0.14), 16, 7, "361f0c")
    # Overhead wires and pylons in silhouette
    for x in [150, 296, 424, 539, 627]:
        y = round(56 + x * 0.167)
        chip(middle, x, y, 2, 66, "14142c")
        chip(middle, x - 16, y + 9, 26, 2, "191731")
        chip(middle, x - 14, y + 6, 2, 6, "1e1b36")
        for i in range(10):
            chip(middle, x + i - 10, y + 11 + i, 1, 2, "1e1930")
    for x in range(145, 656):
        for y in (round(57 + 0.169 * x + 2 * np.sin(x * 0.048)), round(68 + 0.17 * x), round(70 + 0.169 * x)):
            chip(middle, x, y, 1, 1, "202037")
    for x, y in [(158, 181), (319, 202), (452, 216), (624, 238)]:
        chip(middle, x - 4, y, 10, 3, "ca766b")
        chip(middle, x - 2, y, 6, 2, "ffdec2")
        bloom(lightmap, x, y, 14, 8, "db732b")
        bloom(lightmap, x, y + 18, 18, 28, "612d18")
    return middle


def sidings(rng, plane, lightmap):
    # A cool drink machine opposite the scarlet night market entrance
    for x, w in [(0, 183), (635, 176)]:
        right = x > 0
        for i in range(w):
            j = x + i
            e = w - i if right else i
            y = 11 + round(e * 0.58)
            chip(plane, j, y, 1, 271 - y, "17152d")
            chip(plane, j, y, 1, 3, "55354e")
            chip(plane, j, y + 11, 1, 17, "293049" if e % 14 else "131322")
            chip(plane, j, y + 32, 1, 4, "0b0f20")
            chip(plane, j, y + 41, 1, 30, "20203c" if e % 31 else "383856")
            chip(plane, j, 175 + e // 8, 1, 4, "353052")
            if right:
                chip(plane, j, 197, 1, 64, "31182c" if i % 15 < 4 else "783052")
                chip(plane, j, 173, 1, 17, "481e34" if i % 9 else "311633")
                chip(plane, j, 202, 1, 42, "231628" if i % 15 < 4 else "e67167")
            if i % 25 == 2:
                chip(plane, j, y + 29, 1, 140, "110e22")
        for y in [204, 213, 225, 238, 254]:
            chip(plane, x, y, w, 2, "180f22")
    chip(plane, 82, 174, 51, 91, "18162e")
    chip(plane, 80, 173, 47, 91, "324472")
    chip(plane, 83, 177, 41, 39, "b7f8fa")
    for i in range(3):
        for j in range(9):
            c = rng.choice(["1a6592", "fc576c", "965194", "3588be", "38bcbe", "ff948c"])
            chip(plane, 86 + j * 4, 181 + i * 12, 3, 6, c)
            chip(plane, 87 + j * 4, 180 + i * 12, 1, 2, c)
        chip(plane, 83, 188 + i * 12, 41, 2, "5491bf")
    chip(plane, 91, 220, 29, 11, "192341")
    chip(plane, 117, 222, 2, 1, "fb4963")
    chip(plane, 91, 245, 26, 9, "12152a")
    bloom(lightmap, 102, 200, 39, 46, "15396e")
    for x in (146, 652):
        chip(plane, x, 66, 6, 202, "090f22")
        chip(plane, x - 9, 83, 26, 3, "171327")
        for y in range(74, 143, 13):
            chip(plane, x - 5, y, 18, 1, "241932")
            chip(plane, x - 2, y, 1, 3, "766179")
        chip(plane, x + 1, 171, 3, 58, "634157")
    # Vertical rose marquee, hand-set 5x7 lamp cells
    sign = [
        "10001 11011 10101 10101 10001 10001 10001",
        "01110 10001 10001 10001 10001 10001 01110",
        "01110 10001 10001 10001 10001 10001 01110",
        "10001 11001 11001 10101 10011 10011 10001",
    ]
    chip(plane, 679, 85, 26, 87, "130e26")
    chip(plane, 677, 85, 22, 87, "f04068")
    chip(plane, 678, 86, 20, 85, "471238")
    for j, letter in enumerate(sign):
        for y, row in enumerate(letter.split()):
            for x, c in enumerate(row):
                if c == "1":
                    chip(plane, 683 + x * 2, 91 + y * 2 + j * 20, 2, 2, "fff0d5")
    bloom(lightmap, 688, 130, 23, 78, "bb153e")
    for x in (657, 702, 737):
        bloom(lightmap, x, 218, 23, 36, "712622")
    for x in range(148, 656):
        for j in range(2):
            h = round((81 + 128 * j) + (79 - 127 * j) * (x - 186) / 459 + 18 * np.sin((x - 186) * 0.00693))
            if not j or x > 356:
                chip(plane, x, h, 1, 1, "211d36")
                chip(plane, x, h + 5, 1, 1, "302740")
    # Foreground rail with a central break for the crossing
    for left, width in [(0, 309), (516, 295)]:
        chip(plane, left, 255, width, 10, "131328")
        for y in [221, 226, 251, 259]:
            chip(plane, left, y, width, 2, "111224")
            chip(plane, left, y - 1, width, 1, "655574")
        for x in range(left + 5, left + width, 15):
            chip(plane, x, 221, 2, 41, "141126")
            chip(plane, x, 225, 1, 24, "392842")
        for x in range(left + 5, left + width, 75):
            chip(plane, x - 3, 219, 7, 46, "1b1426")
            chip(plane, x - 2, 218, 5, 2, "96697b")
    for x in (170, 309, 516, 632):
        chip(plane, x, 159, 3, 105, "0f1322")
        chip(plane, x - 8, 158, 20, 4, "191327")
        chip(plane, x - 5, 162, 15, 2, "ffdfa6")
        bloom(lightmap, x, 164, 11, 6, "dd8044")
        bloom(lightmap, x, 178, 19, 38, "733221")
    return plane


def canopy(rng):
    top = surface()
    for k in range(9):
        length = int(rng.integers(69, 236))
        base = int(rng.integers(28, 75))
        slope = rng.uniform(-0.75, 0.28)
        for j in range(length):
            x = W - 1 - j
            y = round(base + j * slope + np.sin(j * 0.067) * 6 + np.sin(j * 0.18) * 1.8)
            chip(top, x, y, 1, 1 + int(5 * (1 - j / length)), "0e1023")
            if rng.random() < 0.21:
                for i in range(27):
                    col = rgb(
                        rng.choice(
                            ["161124", "291631", "442141", "79294d", "9f4267", "ff8093"],
                            p=[0.29, 0.27, 0.21, 0.14, 0.08, 0.01],
                        )
                    )
                    chip(
                        top,
                        x + int(rng.normal(0, 9)),
                        y + int(rng.normal(0, 7)),
                        int(rng.integers(1, 5)),
                        2,
                        col,
                    )
    return top


def paint(preview=None):
    rng = np.random.default_rng(68829)
    sky = skyline(rng)
    lightmap = surface()
    mid = sidings(rng, city(rng, lightmap), lightmap)
    rough = grain(rng) * 1.7 + grain(rng, 4, 6) * 2
    # The uncovered fringes of local light dabs tint the skyline instead of
    # acquiring an opaque black backing of their own.
    lit = visible(mid)
    sky += lightmap
    mid += lightmap
    haze = np.exp(-(((X - CENTRE) / 243) ** 2) - ((Y - 236) / 37) ** 2)
    mid += (haze * (0.79 + grain(rng, 50, 15) * 0.2))[..., None] * rgb("482441")
    mid += (rough + 1.9)[..., None]
    mid *= lit
    # Wet halation belongs to the glass it lights, not to a moving fighter.
    both = composite(sky, mid)
    halo = gaussian_filter(np.maximum(0, both - 124), (3.5, 3.5, 0)) * 0.64
    sky = sky + halo + rough[..., None] * 0.46
    mid = (mid + halo) * lit * 0.85
    ground = floor(rng, composite(sky, mid), False)
    for i in range(312):
        x = int(W - 91 + 58 * rng.normal())
        y = int(np.clip(74 + rng.normal() * 31, 0, 119))
        if not 2 < x < W - 3:
            continue
        ground[y, x : x + 2] = rgb("f686a7") * rng.uniform(0.27, 0.86)
    finish("crossing", sky, mid, ground, canopy(rng), preview)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview")
    paint(parser.parse_args().preview)
