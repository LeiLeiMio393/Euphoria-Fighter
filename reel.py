"""Presentation state. No game rules or inputs for controlling a fighter."""
from dataclasses import dataclass, field
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent
ART = ROOT / 'art'
SIZE = (683, 384)
RATE = 60
FLOOR = 329
ORIGINS = (184, SIZE[0] - 184)


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


@dataclass(frozen=True)
class Loop:
    key: str
    cells: list
    feet: tuple
    timeline: tuple
    room: int

    @classmethod
    def from_record(cls, fighter):
        key = fighter['key']
        cells = read(ART / 'cast' / key / 'loop.json')
        if not cells or any(frame['ticks'] < 1 for frame in cells):
            raise ValueError(f'Empty or invalid exposure in {key}')
        order = tuple(i for i, frame in enumerate(cells) for _ in range(frame['ticks']))
        # Maximum outward extent across the *entire* cycle, including a folded wing.
        room = min(32, ORIGINS[0] - max(cell['pivot'][0] for cell in cells) - 4)
        if room < 0:
            raise ValueError(f'{key} exceeds the camera safe area')
        return cls(key, cells, tuple(fighter['feet']), order, room)

    def at(self, tick):
        return self.timeline[tick % len(self.timeline)]


@dataclass
class Reel:
    cast: list
    sets: list
    pair: list = field(default_factory=lambda: [0, 1])
    offsets: list = field(default_factory=lambda: [0, 39])
    place: int = 0
    tick: int = 0
    camera: int = 0
    paused: bool = False
    visible: bool = True
    slow: bool = False
    half_tick: int = 0

    @classmethod
    def load(cls):
        book = read(ROOT / 'catalog.json')
        return cls([Loop.from_record(f) for f in book['cast']], book['stages'])

    def person(self, side):
        return self.cast[self.pair[side]]

    def frame(self, side, delta=0):
        return self.person(side).at(self.tick + self.offsets[side] + delta)

    def select(self, side, direction):
        self.pair[side] = (self.pair[side] + direction) % len(self.cast)
        self.offsets[side] = 39*side - self.tick
        self.pan(self.camera)

    def location(self, direction):
        self.place = (self.place + direction) % len(self.sets)
        self.camera = 0

    def pan(self, amount):
        self.camera = max(-self.person(0).room, min(self.person(1).room, round(amount)))

    def advance(self, count):
        if self.paused:
            return
        if self.slow:
            count, self.half_tick = divmod(count + self.half_tick, 2)
        self.tick += count

    def speed(self):
        self.slow = not self.slow
        self.half_tick = 0

    @property
    def strip(self):
        return ('stopped' if self.paused else 'running') + ('-slow' if self.slow else '')

    def step(self, direction):
        """Stop on the next change to either drawing, crossing held ticks as one."""
        self.paused = True
        self.half_tick = 0
        for delta in range(1, 1 + max(len(person.timeline) for person in self.cast)):
            if any(self.frame(i) != self.frame(i, delta*direction) for i in (0, 1)):
                self.tick += delta*direction
                break


class Clock:
    """Accumulate integer nanoseconds × update rate. Cap catch-up at five updates."""
    def __init__(self):
        self.carry = 0

    def elapsed(self, ns):
        ticks, self.carry = divmod(self.carry + max(0, ns) * RATE, 1_000_000_000)
        return min(5, ticks)
