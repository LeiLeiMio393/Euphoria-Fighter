"""Solstice Hall. Gilt and lapis armillary in a flooded observatory."""

import argparse

import numpy as np
from scipy.ndimage import gaussian_filter

from plates import (
    X,
    Y,
    W,
    H,
    CENTRE,
    bloom,
    chip,
    composite,
    finish,
    floor,
    grain,
    rgb,
    sparkle,
    surface,
    visible,
    wash,
)


def vault(rng):
    dx = X - CENTRE
    im = wash(
        Y, [(0, "0b0b21"), (68, "161941"), (152, "1c3660"), (191, "3f6387"), (221, "91677e"), (264, "332143")]
    )
    sky = (
        grain(rng, 48, 22) * 0.77
        + grain(rng, 16, 9) * 0.46
        + grain(rng, 5, 4) * 0.24
        + grain(rng, 2, 2) * 0.12
    )
    # A split band of starlight, with warm reflected clouds below
    diagonal = abs((Y - 88) + 0.48 * dx + sky * 14)
    nebula = np.exp(-diagonal / 39) * np.maximum(0.62 + 0.43 * sky, 0)
    im += nebula[..., None] * rgb("335289")
    im += np.exp(-(((Y - 217) / 25) ** 2))[..., None] * sky[..., None] * rgb("38212a")
    for i in range(1800):
        x, y = rng.integers([110, 0], [697, 212])
        v = rng.random() ** 2
        im[y, x] += [105 * v, 118 * v, 175 * v]
        if i % 51 == 0:
            sparkle(im, x, y, "aadbff")
    for j in range(3):
        peaks = grain(rng, 52 - 12 * j, 32)[0] * 9 + grain(rng, 8, 4)[0] * 1.7
        limit = 205 + j * 11 + peaks - np.minimum(abs(dx) * 0.167, 58)
        stone = wash(Y, [(145, "24224a"), (213, "473e61"), (243, "9a6876")])
        im[Y > limit] = (stone * (1 - 0.17 * j))[Y > limit]
    # Observatory arcades close up toward the sides of the hall.
    for depth in (0, 1):
        size = 48 + 24 * depth
        for sign in (-1, 1):
            for n in range(6):
                cx = CENTRE + sign * (60 + 39 * depth + n * size)
                top = 147 - 97 * depth - n * 8
                span = (n + depth + 1) * 0.043
                for i in range(size + 1):
                    u = abs(i / size * 2 - 1)
                    y = int(top + size * (1 - np.sqrt(1 - u * u)) * 0.69)
                    x = cx + sign * i
                    if x < 0 or x >= W:
                        continue
                    color = rgb("332136" if depth else "514062") * (0.71 + span)
                    chip(im, x, 0, 1, y, color)
                    chip(im, x, y - 9, 1, 2, "684456")
                    chip(im, x, y - 5, 1, 1, "281d32")
                    chip(im, x, y - 3, 1, 1, "bd7d56" if i % 4 else "453040")
                    if u > 0.87:
                        chip(im, x, y, 1, 234 - y, color * (1 + 0.23 * np.sin(i * 5)))
                if 0 < cx < W:
                    chip(im, cx - 7, top + 14, 15, 6, "4b3244")
                    chip(im, cx - 6, top + 19, 13, 2, "ae7157")
                    chip(im, cx - 7, 222, 15, 20, "302b42")
                    chip(im, cx - 1, 206, 3, 10, "ffdd94")
                    bloom(im, cx, 209, 7, 18, "ee782e")
    ridge = np.hypot(dx * 0.42, Y + 109)
    band = (ridge < 143) & (abs(dx) > 68)
    im[band] *= rgb("766090") / 255
    for radius in [135, 139, 143]:
        edge = (abs(ridge - radius) < 1) & band
        im[edge] += rgb("885636")
    im += (sky * 2.7)[..., None]
    # Cool aerial separation behind the gold machinery
    im += rgb("101923") * np.exp(-(((Y - 190) / 88) ** 2) - (dx / 229) ** 2)[..., None]
    return im


def orbits(paint, glow):
    dx = X - CENTRE
    dy = Y - 116
    for i in range(-3, 4):
        x = CENTRE + i * 31
        if i:
            y = 80 + 22 * (abs(i) % 3)
            chip(paint, x, 0, 1, y, "564671")
            chip(paint, x, y, 1, 10, "a37258")
            for j in range(13):
                w = (6 - abs(j - 6)) // 3
                chip(paint, x - w, y + 10 + j, 2 * w + 1, 1, "86bbf5" if j > 6 else "baf4ff")
            sparkle(glow, x, y + 16, "63b0ff")
    chip(paint, CENTRE - 2, 0, 5, 60, "412231")
    chip(paint, CENTRE - 1, 0, 1, 60, "da9659")
    for y in (23, 27, 34, 37, 40):
        chip(paint, CENTRE - 5, y, 11, 2, "a15c3d")
    # Pixel samples of a chased, burnished bronze surface. Back rings are
    # deliberately less brilliant and pass behind the central crystal.
    for size, squash, twist, width in [
        (71, 1, 0, 4),
        (64, 0.32, 1.09, 3),
        (41, 0.7, -0.65, 1.2),
        (55, 0.76, 0.61, 2),
        (31, 0.52, -0.24, 1),
        (79, 0.37, 0.32, 4.5),
        (66, 0.41, -1.14, 3),
    ]:
        u = dx * np.cos(twist) + dy * np.sin(twist)
        v = dy * np.cos(twist) - dx * np.sin(twist)
        theta = np.arctan2(v / squash, u)
        s = np.hypot(u, v / squash)
        radial = (s - size) * np.hypot(np.cos(theta), squash * np.sin(theta))
        highlight = (0.42 + 0.58 * np.sin(theta * 5 + twist * 2)) ** 2 + 0.34
        metal = wash(
            radial / width,
            [
                (-1, "200e18"),
                (-0.86, "ad6743"),
                (-0.6, "ffce7b"),
                (-0.18, "ac6439"),
                (0.32, "783a2b"),
                (0.65, "ffdc8e"),
                (0.82, "91432b"),
                (1, "311523"),
            ],
        )
        painted = abs(radial) < width
        strong = (v > 0) | ((size == 71) | (size == 55))
        pigment = metal * (highlight - 0.04)[..., None] + rgb("25131c")
        pigment[~strong] *= 0.67
        studs = (abs(np.sin(theta * 33)) < 0.18) & (abs(radial) < width * 0.43)
        pigment[studs] += rgb("844521")
        paint[painted] = pigment[painted]
    for x, y in [(CENTRE + 55, 71), (CENTRE - 66, 139), (CENTRE + 10, 187), (CENTRE - 30, 51)]:
        sparkle(glow, x, y, "ffc65a", 1.7)
    for x, y, r in [(405, 116, 13), (375, 88, 6), (454, 142, 7), (395, 171, 4), (411, 52, 8)]:
        d = np.hypot(X - x, Y - y)
        sphere = wash(
            np.hypot(X - x + 3, Y - y + 3) / r,
            [(0, "fff6b3"), (0.6, "d59649"), (1, "613043"), (1.42, "ffc777")],
        )
        paint[d < r] = sphere[d < r]
    for x in (-1, 1):
        for j in range(15):
            chip(paint, CENTRE + x * j, 116 - (17 - j) // 2, 1, 18 - j, "ffae55")
    sparkle(glow, CENTRE, 116, "ffb442", 3)
    bloom(glow, CENTRE, 116, 14, 17, "ac4811")


def pillar(im, rng, x, f, radius, overhang):
    # Lit east or west face of the same marble drum, with its capital,
    # interrupted bands, fluted grooves and individual spots of gold leaf.
    left = max(0, x - radius - 22)
    right = min(W, x + radius + 23)
    xx = X[:f, left:right] - x
    yy = Y[:f, left:right]
    dist = abs(xx)
    sign = 1 if x < CENTRE else -1
    u = xx * sign / radius
    falloff = (1.44 - 0.000014 * (yy - f * 0.62) ** 2) * (0.86 + 0.44 * np.sin(u * 2.2))
    stone = wash(
        yy / f,
        [
            (0, "161728"),
            (0.22, "2b2339"),
            (0.46, "51364a"),
            (0.73, "403346"),
            (0.88, "735140"),
            (1, "322936"),
        ],
    )
    flute = 0.9 + 0.15 * np.sin(u * 14) + 0.28 * np.maximum(np.sin(u * 14), 0) ** 4
    image = stone * (falloff * flute)[..., None]
    band = (yy - overhang) % round(radius * 1.65)
    image[band == 0] *= 0.4
    image[band == 1] *= 1.18
    fleck = rng.normal(size=u.shape) * 4
    image += fleck[..., None]
    silhouette = dist < radius
    for y0, direction, scale in [(f - 4, -1, 1), (overhang - 9, 1, 0.88)]:
        y = (yy - y0) * direction / scale
        for start, length, ex in [
            (0, 6, 16),
            (6, 4, 13),
            (10, 5, 7),
            (15, 4, 8),
            (19, 4, 3),
            (23, 3, 5),
            (27, 7, 1),
        ]:
            ink = (y >= start) & (y < start + length) & (dist <= radius + ex)
            tone = (0.71 + 0.44 * np.cos((y - start + 0.7) / length * np.pi * 1.65)) * (1 + 0.53 * np.sin(u))
            image[ink] = tone[ink, None] * rgb("89523c") + rgb("130d24")
            silhouette |= ink
        emboss = abs(y - 30) + (np.cos(u * 9) + 1) * 5 < 10
        image[emboss & silhouette] *= 1.8
    rim = (xx * sign > radius - 3) & (dist < radius) & (yy > overhang)
    image[rim] += rgb("6c5932")
    view = im[:f, left:right]
    view[silhouette] = image[silhouette]


def architecture(rng, glow):
    mid = surface()
    pillar(mid, rng, 203, 248, 19, 72)
    pillar(mid, rng, 607, 248, 19, 72)
    pillar(mid, rng, 112, 264, 33, 32)
    pillar(mid, rng, 698, 264, 33, 32)
    # Ribboned pennants within the aisles
    for x in [159, 264, 546, 651]:
        for i in range(-15, 16):
            y = 132 + abs(x - CENTRE) // 11 - abs(i) * 2
            col = rgb("24284d") * (0.89 + 0.27 * np.cos(i * 0.6))
            if abs(i) in (11, 14):
                col = rgb("c39056") if i > 0 else rgb("704734")
            chip(mid, x + i, 0, 1, y, col)
            chip(mid, x + i, y - 7, 1, 2, "845d3f")
            chip(mid, x + i, y - 3, 1, 2, "d1994e")
            mid[round(y * 0.6), x + i] = rgb("cd9359")
        for j in range(-16, 17):
            if abs(j) < 12:
                u = 7 - abs(j) // 2
                chip(mid, x - u, 76 + j, 1, 1, "e4ae6c")
                chip(mid, x + u, 76 + j, 1, 1, "a6663b")
            chip(mid, x, 76 + j, 1, 1, "f0bf79")
    # Bronze balustrade, processional staircase and instrument support
    for x in range(W):
        d = abs(x - CENTRE)
        edge = 231 - min(9, d // 44)
        chip(mid, x, edge, 1, 4, "342332")
        chip(mid, x, edge, 1, 1, "c07e51")
        chip(mid, x, edge + 6, 1, 2, "705136")
        if x % 12 < 4:
            chip(mid, x, edge + 4, 1, 26, "593243" if x % 12 else "965f46")
        chip(mid, x, 252, 1, 14, "2c2331")
        chip(mid, x, 253, 1, 1, "a87051")
        chip(mid, x, 261, 1, 1, "533846")
    for j in range(12):
        w = 71 + 6 * j
        chip(mid, CENTRE - w, 213 + j * 4, 2 * w, 4, "322637")
        chip(mid, CENTRE - w, 213 + j * 4, 2 * w, 1, "7c5452")
        chip(mid, CENTRE - w, 215 + j * 4, 2 * w, 1, "191a34")
        for x in [CENTRE - w - 8, CENTRE + w - 5]:
            chip(mid, x, 210 + j * 4, 14, 9, "634343")
            chip(mid, x, 210 + j * 4, 14, 2, "9d6d43")
    for y, w in [(183, 9), (188, 13), (191, 9), (194, 7), (198, 14), (203, 20), (209, 27)]:
        chip(mid, CENTRE - w, y, 2 * w, 6, "563341")
        chip(mid, CENTRE - w, y, 2 * w, 1, "f9b965")
        chip(mid, CENTRE - w, y + 3, w, 1, "b77544")
    for x in (134, 291, 344, 466, 519, 676):
        near = abs(x - CENTRE) > 154
        y = 202 if near else 183 if abs(x - CENTRE) < 78 else 213
        scale = 2 if near else 1
        for i in range(45):
            w = int((4 + i * 0.07 + 8 * np.exp(-i / 3) + 6 * np.exp((i - 44) / 2)) * scale)
            chip(mid, x - w, y + i, 2 * w, 1, "362032")
            chip(mid, x - w, y + i, 2, 1, "bc7849")
            chip(mid, x + w - 3, y + i, 1, 1, "754030")
            if i in (0, 3, 9, 11, 36, 39, 42):
                chip(mid, x - w, y + i, 2 * w, 1, "cc8543")
        for j in range(38):
            h = rng.integers(5, 17) * scale
            dx = int(rng.normal(0, 3 * scale))
            for k in range(h):
                u = round(dx * (1 - k * 0.3 / h) + np.sin((k + j) * 0.29) * k * 0.2)
                chip(mid, x + u, y - 1 - k, 2, 1, "ffb53e" if k > h // 2 else "ffefa1")
        sparkle(glow, x, y - 8 * scale, "ffa33f", 2 * scale)
    return mid


def paint(preview=None):
    rng = np.random.default_rng(405323)
    sky = vault(rng)
    glow = surface()
    mid = architecture(rng, glow)
    orbits(mid, glow)
    dx = X - CENTRE
    for x in (134, 291, 344, 466, 519, 676):
        y = 188 if abs(x - CENTRE) > 154 else 175 if abs(x - CENTRE) < 78 else 205
        bloom(glow, x, y, 21, 28, "923e0a")
        bloom(glow, x, y - 7, 46, 78, "2c1007")
    bloom(glow, CENTRE, 116, 67, 70, "281208")
    shafts = np.maximum(0.58 + grain(rng, 18, H) * 0.44, 0)
    light = np.roll(shafts, 50, axis=1)[Y, (X + Y // 3) % W]
    glow += (light * np.exp(-(((Y - 44) / 183) ** 2) - ((dx + Y // 3) / 224) ** 2))[..., None] * rgb("213454")
    dust = grain(rng, 35, 7) * 0.28 + grain(rng, 5, 3) * 0.11 + 1.11
    glow += (dust * np.exp(-(((Y - 227) / 35) ** 2)))[..., None] * rgb("180d25")
    glow += grain(rng)[..., None] * 2
    halo = gaussian_filter(np.maximum(0, composite(sky, mid) + glow - 168), (3, 3, 0)) * 0.36
    mid = (mid + glow + halo) * visible(mid) * 0.88
    sky = (sky + glow + halo) * 0.8
    deck = floor(rng, composite(sky, mid), True)
    apron = surface()
    for x in (21, W - 22):
        pillar(apron, rng, x, 353, 36, 58)
    finish("solstice", sky, mid, deck, apron, preview)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview")
    paint(parser.parse_args().preview)
