"""Scratchpad for painting on a single indexed bitmap in native pixels."""

import math
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "proofs"
ANCHOR = (176, 272)
W, H = 348, 282
ramps = {}
palette = [(0, 0, 0)] * 16


def ramp(name, swatches):
    seq = np.array([list(bytes.fromhex(s)) for s in swatches.split()])
    colors = np.array([np.interp(np.arange(16), np.linspace(0, 15, len(v)), v) for v in seq.T]).T
    ramps[name] = len(palette)
    palette.extend(np.rint(colors).astype(int).tolist())


ramp("k", "080615 12101f 241b33 39324a 615b73 9694ab")
ramp("s", "391828 72313e bc6258 ed9580 ffb793 ffd1ac ffebcc fff7ed")
ramp("p", "401d37 763647 b9666a d88881 f6b19c ffccb3 ffe5ce fff7eb")
ramp("w", "160f22 393150 665e83 9392ae bdc2d2 e7e6eb fff4e5 ffffff")
ramp("b", "0e0b1a 1a1728 292233 44394b 715066 907487 bda5ac")
ramp("m", "0e0f21 30354f 4d526f 777d92 bbbec6 f0e9db ffffff")
ramp("u", "170d21 273149 495a7a 89aed2 b0e4fc fffefa")
ramp("g", "270f21 572536 8b4333 ba733f e69950 ffc96a ffe6a1 fffeeb")
ramp("r", "240b21 520e29 931629 c42b30 f84a3c ff9673 ffdfb3")
ramp("h", "170e1e 341a25 592d2a 804336 ae6240 eb9961 f6c795")
ramp("i", "0d0c1f 18182b 25273c 343857 494e76 777aaa b9bbdf")
ramp("a", "1b1526 32303f 474354 656276 827e90 a7afbf cfd3df")
ramp("v", "130e1e 301931 60244b a53c67 e0657b f78f9a ffd3ac")
ramp("e", "0f1325 102d32 176363 21ac99 8df7bb f9ffe1")
ramp("l", "0a151e 163023 36572b 618932 9dc533 dafd44 f7ffb0")
ramp("j", "150d22 241734 432955 5b4276 8567a6 c598ca f8ebf2")
ramp("y", "23172b 614152 967075 c69c87 e3bd9b ffdfa3 fff9db")


@lru_cache(maxsize=22000)
def strip(vals, n):
    if len(vals) == 1:
        return (int(vals, 16),) * n
    if n == len(vals):
        return tuple(int(v, 16) for v in vals)
    if n == 1:
        return (int(vals[len(vals) // 2], 16),)
    samples = [int(v, 16) for v in vals]
    sc = (len(samples) - 1) / (n - 1)
    result = []
    for i in range(n):
        u = i * sc
        k = min(len(vals) - 2, int(u))
        result.append(samples[k] + (samples[k + 1] - samples[k]) * (u - k))
    return tuple(result)


class Plate:
    def __init__(self):
        self.bmp = np.zeros((H, W), np.uint16)
        self.at()

    def at(self, x=0, y=0):
        self.x, self.y = ANCHOR[0] + round(x), ANCHOR[1] - 240 + round(y)
        return self

    def pix(self, x, y, c):
        self.bmp[self.y + round(y), self.x + round(x)] = ramps[c[0]] + int(c[1], 16) if c != "-" else 0

    def txt(self, x, y, pixels, table=None):
        for yy, row in enumerate(pixels.strip("\n").splitlines()):
            for xx, c in enumerate(row):
                if c not in " .":
                    self.pix(x + xx, y + yy, table[c])

    def h(self, c, *rows):
        self.wash(self.bmp, self.x, self.y, c, rows)

    def v(self, c, *cols):
        self.wash(self.bmp.T, self.y, self.x, c, cols)

    @staticmethod
    def wash(b, x, y, c, rows):
        # A pressure brush: each dab is one opaque horizontal or vertical run.
        base = ramps[c] if c != "-" else 0
        prev = None
        for row in rows:
            yy, l, r, a = row if len(row) == 4 else (*row, "0")
            yy = round(yy)
            if prev is None or yy <= prev[0]:
                prev = (yy - 1, l, r, a)
            py, pl, pr, pa = prev
            for j in range(py + 1, yy + 1):
                f = (j - py) / (yy - py)
                u = round(pl + (l - pl) * f)
                w = round(pr + (r - pr) * f) - u + 1
                if w <= 0:
                    continue
                old = strip(pa, w)
                new = strip(a, w)
                b[y + j, x + u : x + u + w] = [base + round(q + (t - q) * f) for q, t in zip(old, new)]
            prev = (yy, l, r, a)

    def image(self):
        b = self.bmp
        occ = b != 0
        from scipy import ndimage as ndi

        shapes, n = ndi.label(occ, structure=np.ones((3, 3)))
        if n > 1:
            counts = np.bincount(shapes.ravel())
            counts[0] = 0
            occ = shapes == counts.argmax()
            if sorted(counts)[-2] > 5:
                print("detached paint", sorted(counts)[-2])
            b[~occ] = 0
        holes, n = ndi.label(~occ)
        pinholes = np.isin(holes, np.where(np.bincount(holes.ravel()) < 5)[0])
        if pinholes.any():
            rgb_fill = ndi.distance_transform_edt(~occ, return_distances=False, return_indices=True)
            b[pinholes] = b[tuple(rgb_fill)][pinholes]
            occ |= pinholes
        rgb = np.array(palette, np.uint8)[b].astype(float)
        # Leave internal ink untouched. Cut a cool edge light into the silhouette.
        left = occ & ~np.roll(occ, 1, 1)
        top = occ & ~np.roll(occ, 1, 0)
        right = occ & ~np.roll(occ, -1, 1)
        low = occ & ~np.roll(occ, -1, 0)
        rgb[low] = rgb[low] * 0.67 + [5, 2, 12]
        rgb[left] = rgb[left] * 0.75 + [37, 41, 65]
        rgb[right] = rgb[right] * 0.73 + [22, 12, 26]
        rgb[top] = rgb[top] * 0.83 + [32, 32, 42]
        rgba = np.dstack([rgb.clip(0, 255), occ * 255]).astype("uint8")
        return Image.fromarray(rgba)


def proof(name, frames, durations):
    # Replays go to proofs, not over any hand-edited PNG masters.
    folder = OUT / "drawings" / name
    folder.mkdir(parents=True, exist_ok=True)
    crops = []
    for i, s in enumerate(frames):
        if s is None:
            continue
        im = s.image()
        im.save(folder / f"{i:02d}.png")
        box = im.getbbox()
        assert box[3] == 273, (i, box)
        crops.append((i, im.crop((0, 0, W, 276))))
    if len(crops) == len(durations):
        (folder / "timing.json").write_text(str(durations) + "\n")
    w, h = W, 276
    bg = Image.new("RGB", (4 * w, h * math.ceil(len(crops) / 4)), (76, 82, 110))
    for j, (i, p) in enumerate(crops):
        bg.paste(p, (j % 4 * w, j // 4 * h), p)
    bg.save(OUT / f"{name}-all.png")
    zoom = Image.new("RGB", (w * 2, h), (106, 113, 138))
    for j, p in enumerate([crops[0][1], crops[len(crops) // 2][1]]):
        zoom.paste(p, (w * j, 0), p)
    zoom.resize((w * 4, h * 2), 0).save(OUT / f"{name}-key.png")
    p = crops[0][1].crop((114, 24, 248, 161))
    detail = Image.new("RGB", p.size, (82, 88, 113))
    detail.paste(p, (0, 0), p)
    detail.resize((p.width * 5, p.height * 5), 0).save(OUT / f"{name}-detail.png")
