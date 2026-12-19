"""Common offline raster brushes, reflective paving and atmosphere paint."""

import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom


HERE = Path(__file__).resolve().parents[1] / "art" / "sets"
W, H, CENTRE = 811, 384, 405
Y, X = np.mgrid[:H, :W]


def surface():
    return np.zeros((H, W, 3), dtype=float)


def rgb(value):
    if isinstance(value, str):
        return np.frombuffer(bytes.fromhex(value), np.uint8).astype(float)
    return np.asarray(value, dtype=float)


def wash(src, colors):
    values, swatches = zip(*colors)
    return np.stack([np.interp(src, values, col) for col in zip(*map(rgb, swatches))], axis=-1)


def grain(rng, w=1, h=1):
    # Multiscale swatches use seeded low-res noise, not an external texture.
    texture = rng.normal(size=(int(H / h), int(W / w)))
    if texture.shape != (H, W):
        texture = zoom(texture, (H / texture.shape[0], W / texture.shape[1]), order=2)
    return texture


def chip(dst, x, y, w, h, color):
    dst[max(0, y) : max(0, y + h), max(0, x) : max(0, x + w)] = rgb(color)


def bloom(dst, x, y, rx, ry, color):
    left, top = max(0, int(x - 2 * rx)), max(0, int(y - 2 * ry))
    right, bottom = min(W, int(x + 2 * rx + 1)), min(H, int(y + 2 * ry + 1))
    if left >= right or top >= bottom:
        return
    sy, sx = np.ogrid[top:bottom, left:right]
    value = np.exp(-(((sx - x) / rx) ** 2) - ((sy - y) / ry) ** 2)
    dst[top:bottom, left:right] += value[..., None] * rgb(color)


def sparkle(dst, x, y, color, size=1):
    bloom(dst, x, y, 3 * size, 3 * size, rgb(color) * 0.44)
    bloom(dst, x, y, 7 * size, 0.61, rgb(color) * 0.62)
    bloom(dst, x, y, 0.65, 4 * size, rgb(color) * 0.51)
    chip(dst, x, y, 1, 1, "fffbe9")


def mist(dst, color, amount):
    alpha = np.clip(amount, 0, 1)[..., None]
    dst[:] = dst * (1 - alpha) + rgb(color) * alpha


def visible(plane):
    return (plane.max(axis=2) > 0)[..., None]


def composite(back, front):
    return np.where(visible(front), front, back)


def pixels(data):
    return np.clip(np.rint(data), 0, 255).astype("uint8")


def source(ground, sky, nav, trim):
    return composite(np.vstack((composite(sky, nav)[: H - len(ground)], ground)), trim)


def finish(name, far, middle, deck, apron, preview=None):
    folder = HERE / name
    folder.mkdir(parents=True, exist_ok=True)
    records = []
    for key, paint, speed in [
        ("distance", far, 14),
        ("middle", middle, 57),
        ("deck", deck, 100),
        ("apron", apron, 158),
    ]:
        mask = visible(paint)
        rows = np.flatnonzero(mask.any(axis=(1, 2)))
        data = pixels(paint)
        if key in ("middle", "apron"):
            data = np.concatenate((data, (255 * mask).astype("uint8")), axis=2)
        Image.fromarray(data[rows[0] : rows[-1] + 1]).save(folder / (key + ".png"), optimize=True)
        records.append(dict(image=key, x=-64, y=int(H - len(paint) + rows[0]), speed=speed))
    (folder / "depth.json").write_text(json.dumps(records, indent=2) + "\n", encoding="utf8")
    if preview:
        Image.fromarray(pixels(source(deck, far, middle, apron))).save(preview)


def floor(rng, backdrop, hall, start=264):
    # Samples of the inverted painting, interrupted by the stone joints and
    # broken up horizontally with increasing distance from the water line.
    dx = X - CENTRE
    d = (Y - start).clip(0)
    depth = d / 120
    soft = gaussian_filter(backdrop, (0.9, 1.6, 0))
    rough = grain(rng, 6, 2) * 0.6 + grain(rng, 18, 3) * 0.4 + grain(rng) * 0.18
    broad = grain(rng, 70, 12) * 0.7 + grain(rng, 100, 34) * 0.5
    ripple = grain(rng, 11, 1) * 0.78 + grain(rng, 3, 1) * 0.38
    gloss = np.clip(0.55 + broad * 0.27 + rough * 0.16, 0.13, 0.98)
    distortion = (0.18 if hall else 1) * (0.5 + depth) * (1.2 - gloss * 0.71)
    yy = np.clip(
        start - 1 - d * 1.33 + distortion * (ripple * 7 + broad * 4 + rough * 3), 0, start - 1
    ).astype(int)
    xx = np.clip(X + (ripple * 3 + rough * 1.5) * distortion, 0, W - 1).astype(int)
    reflected = soft[yy, xx].clip(0, 215)
    intensity = reflected.max(axis=2) / 180
    base = wash(depth, [(0, "181722"), (0.22, "242738"), (0.72, "111328"), (1, "0c101a")])
    base += ((rough * 4 + broad * 3 + ripple * 1.6) * (0.6 + depth * 0.6))[..., None]
    if hall:
        base += rgb("080608") + 4 * np.sin((dx * 0.15 + broad * 15 + rough) * 0.31)[..., None]
        gloss *= 0.46
    dst = base + reflected * (gloss * (0.57 + intensity * 0.5))[..., None]
    # Perspective paving: the seams narrow and darken toward the horizon.
    t = (dx / (d + 42) * 92 + 0.55 * rough) % 81
    seam = (t < 1.5) | (t > 80.8)
    dst[seam] *= 0.45
    dst[(t > 1.6) & (t < 2.35)] *= 1.34
    for y in [6, 16, 32, 58, 101]:
        dst[start + y] *= 0.49
        dst[start + y + 1] *= 1.2
    for offset, glow in (
        [(-265, "ea761d"), (265, "ea761d"), (0, "ff9b36")]
        if hall
        else [(-245, "40a1ee"), (260, "ef3057"), (-72, "e95244"), (93, "595dde")]
    ):
        beam = np.exp(-(((dx - offset + rough * 6) / (9 + depth * 24)) ** 2) - (depth / 0.81) ** 2)
        dst += (beam * np.clip(gloss * 0.49 + ripple * 0.24 + rough * 0.10, 0, 0.9))[..., None] * rgb(glow)
    # Per-pixel inlay: four interleaved bands, moons and angular teeth.
    ry = (Y - 324) * 5.55
    rho = np.hypot(dx, ry)
    theta = np.arctan2(ry, dx)
    r = rho + rough * (0.3 if hall else 0.7)
    lines = np.minimum.reduce([abs(r - v) for v in (49, 53, 90, 131, 139, 177, 180, 193)])
    lines = np.minimum(lines, abs(r - (90 + 41 * np.cos(theta * 6))))
    lines = np.minimum(lines, abs(r - (90 - 41 * np.cos(theta * 6))))
    lines = np.minimum(lines, abs(r - (153 + 18 * np.abs(np.sin(12 * theta)))))
    lights = np.exp(-((lines / 1.48) ** 2))
    teeth = (abs(r - 164) < 14) & (abs(np.cos(48 * theta)) < 0.14)
    lights[teeth] += 0.7
    lozenge = abs(np.sin(6 * theta)) * 0.58 + abs(r - 158) / 15 < 0.57
    lights[lozenge] += 0.35
    gold = rgb("efa753" if hall else "ef4469")
    if hall:
        dst[(r >= 138) & (r < 177)] *= rgb("91acff") / 255
    dst += (lights * np.clip(0.45 + 0.18 * np.cos(theta * 7) + 0.13 * rough, 0.12, 0.89))[..., None] * gold
    dst += gaussian_filter(lights, (2, 5))[..., None] * gold * 0.4
    bloom(dst, CENTRE, 323, 149, 26, "211000" if hall else "3a0818")
    dst *= np.clip(1.08 - 0.41 * (dx / 390) ** 2 - depth * 0.24, 0.45, 1)[..., None]
    return dst[start:].clip(4, 255)


def effects():
    HERE.mkdir(exist_ok=True, parents=True)
    for name, w, h, alpha in [("heel", 42, 9, 206), ("penumbra", 202, 31, 151)]:
        y, x = np.mgrid[:h, :w]
        r = (x - w // 2) ** 2 / (w * 0.46) ** 2 + (y - h // 2) ** 2 / (h * 0.5) ** 2
        cut = np.zeros((h, w, 4))
        cut[:, :, :3] = (5, 3, 15)
        cut[:, :, 3] = alpha * np.maximum(0, 1 - r) ** 1.8
        Image.fromarray(pixels(cut)).save(HERE / f"{name}.png")
    for name, color in [("rain", "a2d9fe"), ("drop", "ccf5ff"), ("ember", "ffe189"), ("wisp", "ff8a38")]:
        chip = np.zeros((17, 19, 4))
        y, x = np.mgrid[-8:9, -9:10]
        chip[:, :, :3] = rgb(color)
        if name == "rain":
            chip[:, :, 3] = np.maximum(0, 1 - abs(x + y * 0.19)) * (y + 8) * 7
        elif name == "drop":
            chip[:, :, 3] = 155 * np.exp(-(((np.hypot(x, 5 * y) - 6) * 0.9) ** 2))
            chip[6, 7, 3] = 130
        else:
            chip[:, :, 3] = 91 * np.exp(-(x * x + y * y) * 0.27)
            chip[8, 9, 3] = 255
            if name == "wisp":
                chip[6:9, 8, 3] = (129, 244, 235)
                chip[7:10, 9, 3] = (113, 234, 170)
        Image.fromarray(pixels(chip)).save(HERE / f"{name}.png")


if __name__ == "__main__":
    effects()
