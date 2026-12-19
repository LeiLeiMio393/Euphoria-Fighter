"""Exercise playback at both cadences and capture the two README examples."""

import os
import sys
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from eufi import Viewer, pg


def review():
    out = ROOT / "print"
    out.mkdir(exist_ok=True)
    app = Viewer()
    reel = app.show
    for stage, pair, tick in [(0, (0, 1), 9), (1, (2, 1), 10)]:
        reel.place = stage
        reel.pair = list(pair)
        reel.tick = tick
        reel.visible = stage == 0
        app.draw()
        pg.image.save(app.view.window, str(out / (reel.sets[stage]["key"] + ".png")))
    reel.visible = True
    for stage in range(2):
        reel.place = stage
        for left in range(3):
            reel.pair = [left, (left + 1) % 3]
            for half in (False, True):
                reel.slow = half
                reel.tick = reel.half_tick = 0
                seen = [set(), set()]
                length = max(len(reel.person(i).timeline) for i in (0, 1))
                for sample in range(length * (1 + half)):
                    if sample % 60 == 0:
                        pg.event.pump()
                    app.draw()
                    for side in (0, 1):
                        index = reel.frame(side)
                        at = sample // (1 + half) + reel.offsets[side]
                        if index != reel.person(side).at(at):
                            raise ValueError("Playback cadence error")
                        seen[side].add(index)
                    reel.advance(1)
                if not all(len(seen[i]) == len(reel.person(i).cells) for i in (0, 1)):
                    raise ValueError("Dropped exposure")
    print("Both facings of every cel displayed on both sets at 1x and 0.5x.")


if __name__ == "__main__":
    try:
        review()
    finally:
        pg.quit()
