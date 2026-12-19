"""Euphoria Fighter • PC art and animation edition."""
import argparse
import os
import sys
import time
from pathlib import Path

os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT', '1')
try:
    import pygame as pg
except ImportError:
    raise SystemExit('Pygame is required. Run python -m pip install -r requirements.txt first.')

from reel import ART, SIZE, RATE, Reel, Clock
from projection import Screen, Presentation


KEYS = {
    pg.K_a: ('left', -1), pg.K_d: ('left', 1),
    pg.K_LEFT: ('right', -1), pg.K_RIGHT: ('right', 1),
    pg.K_s: ('stage', 1), pg.K_DOWN: ('stage', 1), pg.K_UP: ('stage', -1),
    pg.K_SPACE: ('pause', 1), pg.K_p: ('pause', 1),
    pg.K_t: ('speed', 1),
    pg.K_PERIOD: ('step', 1), pg.K_COMMA: ('step', -1),
    pg.K_h: ('hide', 1), pg.K_f: ('full', 1), pg.K_F11: ('full', 1),
    pg.K_HOME: ('center', 1), pg.K_ESCAPE: ('exit', 1),
}


class Viewer:
    def __init__(self):
        pg.display.init()
        pg.display.set_caption('Euphoria Fighter')
        pg.display.set_icon(pg.image.load(str(ART/'trim'/'icon.png')))
        self.window_size = (SIZE[0]*2,SIZE[1]*2)
        self.full = False
        self.running = True
        self.drag = None
        self.view = Presentation(pg.display.set_mode(self.window_size,pg.RESIZABLE))
        self.show = Reel.load()
        self.screen = Screen(self.show)
        self.timing = Clock()

    def action(self, key, direction=1):
        show = self.show
        self.drag = None
        if key == 'left':
            show.select(0,direction)
        elif key == 'right':
            show.select(1,direction)
        elif key == 'stage':
            show.location(direction)
        elif key == 'pause':
            show.paused = not show.paused
        elif key == 'step':
            show.step(direction)
        elif key == 'speed':
            show.speed()
        elif key == 'center':
            show.pan(0)
        elif key == 'hide':
            show.visible = not show.visible
            pg.mouse.set_visible(show.visible)
        elif key == 'exit':
            self.running = False
        elif key == 'full':
            if not self.full:
                self.window_size = pg.display.get_window_size()
            self.full = not self.full
            size, flags = ((0,0), pg.FULLSCREEN) if self.full else (self.window_size, pg.RESIZABLE)
            window = pg.display.set_mode(size,flags)
            # Some SDL backends change only the fullscreen flag on the first call.
            # Ask for the saved logical size once the surface is windowed again.
            if not self.full and window.get_size() != size:
                window = pg.display.set_mode(size,flags)
            self.view.reset(window)

    def event(self, event):
        if event.type in (pg.QUIT, pg.WINDOWCLOSE):
            self.running = False
        elif event.type in (pg.WINDOWFOCUSLOST, pg.WINDOWMINIMIZED):
            self.show.paused = True
            self.drag = None
        elif event.type in (pg.VIDEORESIZE, pg.WINDOWSIZECHANGED, pg.WINDOWRESIZED):
            self.view.reset(pg.display.get_surface())
            self.drag = None
        elif event.type == pg.KEYDOWN and event.key in KEYS:
            self.action(*KEYS[event.key])
        elif event.type == pg.MOUSEBUTTONDOWN and event.button in (1,3):
            point = self.view.local(event.pos)
            key = self.screen.button(self.show,point)
            if key is None or key == 'pan':
                if point is not None:
                    if event.button == 1:
                        self.drag = (event.pos[0],self.show.camera)
                    else:
                        self.action('center')
            else:
                self.action(key, 1 if event.button == 1 else -1)
        elif event.type == pg.MOUSEMOTION and self.drag is not None:
            start, pan = self.drag
            self.show.pan(pan+(event.pos[0]-start)*SIZE[0]/self.view.area.width)
        elif event.type == pg.MOUSEBUTTONUP:
            self.drag = None

    def draw(self):
        self.view.present(self.screen.paint(self.show))

    def run(self, frames=None):
        pace = pg.time.Clock()
        last = time.perf_counter_ns()
        while self.running:
            for event in pg.event.get():
                self.event(event)
            if not self.running:
                break
            now = time.perf_counter_ns()
            self.show.advance(self.timing.elapsed(now-last))
            last = now
            self.draw()
            if frames is not None:
                frames -= 1
                if frames <= 0:
                    break
            pace.tick(RATE)


def main():
    args = argparse.ArgumentParser(description='View the animated fighters and stages.')
    args.add_argument('--frames',type=int, help='close after N presentations (diagnostic)')
    args.add_argument('--capture',type=Path, help='write the final displayed frame on exit')
    options = args.parse_args()
    try:
        viewer = Viewer()
        viewer.run(options.frames)
        if options.capture:
            pg.image.save(viewer.view.window, str(options.capture))
    except (pg.error, OSError, KeyError, ValueError) as error:
        print(f'Euphoria Fighter: {error}. Check the display and extract the whole EuFi folder.', file=sys.stderr)
        return 1
    finally:
        pg.quit()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
