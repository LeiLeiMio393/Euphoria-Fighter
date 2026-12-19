"""Read-only raster resources and software projection. No studio imports."""
import math
import pygame as pg
from reel import ART, SIZE, FLOOR, ORIGINS, read

TRIM = ART/'trim'
SETS = ART/'sets'


def load(path, alpha=True):
    try:
        sheet = pg.image.load(str(path))
    except (OSError, pg.error) as error:
        raise ValueError(f'Cannot open {path.relative_to(ART)}: {error}') from error
    return sheet.convert_alpha() if alpha else sheet.convert()


class Cut:
    """Each drawing is one pre-painted cell. Pivots are measured at a floor edge."""
    def __init__(self, page, record, mirror):
        frame = page.subsurface(record['rect'])
        ax, ay = record['pivot']
        if mirror:
            frame = pg.transform.flip(frame, True, False)
            # The pivot is on the edge between pixels, not a pixel centre.
            ax = frame.get_width() - ax
        self.paint = frame
        self.x, self.y = -ax, FLOOR-ay
        # Cache just the 54px visible below the floor line, not a full double.
        lower = frame.subsurface((0, ay-(SIZE[1]-FLOOR-1), frame.get_width(), SIZE[1]-FLOOR-1))
        self.echo = pg.transform.flip(lower, False, True)
        self.echo.set_alpha(61)


class Actor:
    def __init__(self, person):
        page = load(ART/'cast'/person.key/'loop.png')
        self.sides = [[Cut(page, cell, right) for cell in person.cells] for right in (False,True)]
        self.shields = [load(TRIM/f'{person.key}-{side}.png') for side in ('left','right')]
        self.feet = person.feet


class Set:
    def __init__(self, record):
        folder = SETS / record['key']
        self.layers = []
        for rec in read(folder/'depth.json'):
            paint = load(folder/(rec['image']+'.png'), rec['image']!='distance')
            self.layers.append((paint, rec['x'], rec['y'], rec['speed'] / 100))
        self.label = load(TRIM/(record['key']+'.png'))
        self.atmosphere = air(record['air'])

    def onto(self, screen, camera, first, last):
        for i in range(first, last):
            paint, x, y, speed = self.layers[i]
            screen.blit(paint, (x+round(camera*speed), y))


def air(kind):
    """A short table of destinations for pre-rendered motifs, not character motion."""
    wet = kind == 'rain'
    first, second = ('rain','drop') if wet else ('ember','wisp')
    marks = []
    for name in (first,second):
        image = load(SETS/(name+'.png'))
        ramp=[]
        for alpha in (33,85,147,218):
            patch=image.copy()
            patch.set_alpha(alpha)
            ramp.append(patch)
        marks.append(ramp)
    loop=[]
    for t in range(240):
        coords=[]
        for i in range(62 if wet else 41):
            a = t/240
            if wet:
                y=(109*i+11*i*i+406*a*(4+i%3))%406
                x=(71*i+17*i*i-y*.19)%704
                coords.append((marks[0][i%4], (round(x)-20, round(y)-20)))
                if i<32 and (t+7*i)%30<8:
                    j=(t+7*i)%30
                    g=t-(t+7*i)%30
                    coords.append((marks[1][3-j//2], ((i*173+g*7)%683-9, 262+(i*11+g)%103)))
            else:
                y=(161*i-406*a*(1+i%2))%406
                x=(37*i*i+31*i+13*math.sin(i+math.tau*a))%703
                intensity=round(1.48+1.47*math.cos(i*9+math.tau*a*2))
                coords.append((marks[int(i%6==1)][intensity], (round(x)-19, round(y)-18)))
        loop.append(coords)
    return loop


class Screen:
    def __init__(self, book):
        self.canvas = pg.Surface(SIZE).convert()
        self.actors = [Actor(person) for person in book.cast]
        self.sets = [Set(place) for place in book.sets]
        self.shade = load(SETS/'penumbra.png')
        self.heel = load(SETS/'heel.png')
        self.targets = read(TRIM/'hints.json')
        self.hints = {key: load(TRIM/(key+'.png')) for key in self.targets}

    def button(self, show, pos):
        if not show.visible or pos is None:
            return None
        x, y = pos
        if y < 54 and x < 218:
            return 'left'
        if y < 54 and x > SIZE[0]-218:
            return 'right'
        if 227 < x < 456 and y < 34:
            return 'stage'
        for key, rect in self.targets[show.strip].items():
            if pg.Rect(rect).collidepoint(pos):
                return key
        return None

    def paint(self, show):
        scene = self.sets[show.place]
        dst = self.canvas
        scene.onto(dst, show.camera, 0, 3)
        dst.blits(scene.atmosphere[show.tick % len(scene.atmosphere)], doreturn=False)
        for i in (0,1):
            anchor = ORIGINS[i] + show.camera
            actor = self.actors[show.pair[i]]
            frame = actor.sides[i][show.frame(i)]
            dst.blit(frame.echo, (anchor+frame.x,FLOOR+1))
            dst.blit(self.shade, (anchor-101,FLOOR-15))
            for foot in actor.feet:
                dst.blit(self.heel, (anchor-21+(-foot if i else foot), FLOOR-4))
            dst.blit(frame.paint, (anchor+frame.x,frame.y))
        scene.onto(dst, show.camera, 3, 4)
        if show.visible:
            dst.blit(self.actors[show.pair[0]].shields[0], (1,0))
            dst.blit(self.actors[show.pair[1]].shields[1], (SIZE[0]-222,0))
            dst.blit(scene.label, (229,0))
            dst.blit(self.hints[show.strip], (0,SIZE[1]-38))
        return dst


class Presentation:
    """Centre the largest integer image. Only go fractional below native size."""
    def __init__(self, window):
        self.reset(window)

    def reset(self, window):
        self.window = window
        w, h = window.get_size()
        scale = min(w/SIZE[0], h/SIZE[1])
        if scale>=1:
            scale = int(scale)
        self.area = pg.Rect(0,0,max(1,int(SIZE[0]*scale)),max(1,int(SIZE[1]*scale)))
        self.area.center = (w//2,h//2)
        window.fill((4,4,10))
        self.target = window.subsurface(self.area)

    def local(self, pos):
        if self.area.collidepoint(pos):
            return ((pos[0]-self.area.x)*SIZE[0]//self.area.w,
                    (pos[1]-self.area.y)*SIZE[1]//self.area.h)
        return None

    def present(self, canvas):
        if self.area.size == SIZE:
            self.target.blit(canvas,(0,0))
        else:
            pg.transform.scale(canvas,self.area.size,self.target)
        pg.display.flip()
