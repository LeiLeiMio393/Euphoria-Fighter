import os
import unittest

os.environ.setdefault('SDL_VIDEODRIVER','dummy')
from eufi import Viewer, pg
from reel import ORIGINS, FLOOR, SIZE
from projection import Presentation


class Display(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app=Viewer()

    @classmethod
    def tearDownClass(cls):
        pg.quit()

    def setUp(self):
        self.app.running=True
        self.app.drag=None
        self.app.show=type(self.app.show).load()
        self.r=self.app.show

    def event(self, what, **attrs):
        self.app.event(pg.event.Event(what,**attrs))

    def key(self,k):
        self.event(pg.KEYDOWN,key=k)

    def test_atlases_match_catalog(self):
        for person,actor in zip(self.r.cast, self.app.screen.actors):
            unique=set()
            for i,frame in enumerate(actor.sides[0]):
                mirror=actor.sides[1][i]
                w,h=frame.paint.get_size()
                self.assertEqual((w,h),tuple(person.cells[i]['rect'][2:]))
                self.assertEqual(FLOOR,frame.y+h-1)
                self.assertGreaterEqual(frame.y,54)
                self.assertEqual(frame.y,mirror.y)
                self.assertEqual(-w,frame.x+mirror.x)
                self.assertGreaterEqual(ORIGINS[0]+frame.x-person.room,4)
                self.assertEqual(pg.mask.from_surface(frame.paint,0).count(),
                                 pg.mask.from_surface(frame.paint,254).count())
                unique.add(hash(pg.image.tobytes(frame.paint,'RGBA')))
            self.assertEqual(len(unique),len(person.cells))

    def test_all_pairs_stages_and_edges(self):
        for stage in range(len(self.r.sets)):
            self.r.place=stage
            for i in range(len(self.r.cast)):
                for j in range(len(self.r.cast)):
                    self.r.pair=[i,j]
                    for x in [-100,0,100]:
                        self.r.pan(x)
                        self.r.advance(37)
                        self.app.draw()
                        self.assertEqual(SIZE,self.app.screen.canvas.get_size())
                        for plate,offset,y,speed in self.app.screen.sets[stage].layers:
                            left=offset+round(self.r.camera*speed)
                            self.assertLessEqual(left,0)
                            self.assertGreaterEqual(left+plate.get_width(),SIZE[0])

    def test_controls_and_exit(self):
        self.key(pg.K_a)
        self.key(pg.K_RIGHT)
        self.assertEqual([2,2],self.r.pair)
        self.key(pg.K_s)
        self.assertEqual(1,self.r.place)
        self.key(pg.K_PERIOD)
        self.assertTrue(self.r.paused)
        self.key(pg.K_SPACE)
        self.assertFalse(self.r.paused)
        self.key(pg.K_h)
        self.assertFalse(self.r.visible)
        self.assertIsNone(self.app.screen.button(self.r,(24,30)))
        self.key(pg.K_h)
        self.event(pg.WINDOWFOCUSLOST)
        self.assertTrue(self.r.paused)
        self.key(pg.K_ESCAPE)
        self.assertFalse(self.app.running)
        self.app.running=True
        self.event(pg.QUIT)
        self.assertFalse(self.app.running)

    def test_mouse(self):
        self.event(pg.MOUSEBUTTONDOWN,button=1,pos=(66,50))
        self.assertEqual([1,1],self.r.pair)
        self.event(pg.MOUSEBUTTONDOWN,button=3,pos=(1216,51))
        self.assertEqual([1,0],self.r.pair)
        self.event(pg.MOUSEBUTTONDOWN,button=1,pos=(681,41))
        self.assertEqual(1,self.r.place)
        self.event(pg.MOUSEBUTTONDOWN,button=1,pos=(60,201))
        self.event(pg.MOUSEMOTION,pos=(250,201))
        self.assertEqual(self.r.camera,32)
        self.event(pg.WINDOWFOCUSLOST)
        self.assertIsNone(self.app.drag)
        self.key(pg.K_HOME)
        self.assertEqual(self.r.camera,0)
        self.event(pg.MOUSEBUTTONDOWN,button=1,pos=(826,737))
        self.assertFalse(self.r.paused)

    def test_speed_and_targets(self):
        self.key(pg.K_t)
        self.assertTrue(self.r.slow)
        for slow in (True,False):
            for paused in (True,False):
                self.r.slow, self.r.paused = slow, paused
                self.app.draw()
                targets = self.app.screen.targets[self.r.strip]
                for action,area in targets.items():
                    got = self.app.screen.button(self.r,pg.Rect(area).center)
                    self.assertEqual(got,action)
                self.assertIn('step' if paused else 'pan',targets)
        self.event(pg.MOUSEBUTTONDOWN,button=1,pos=(930,731))
        self.assertTrue(self.r.slow)

    def test_masters_are_whole_cels(self):
        from reel import ROOT
        for person,actor in zip(self.r.cast,self.app.screen.actors):
            files=sorted((ROOT/'drawings'/person.key).glob('*.png'))
            self.assertEqual(len(files),len(person.cells))
            soles=set()
            for path,frame in zip(files,actor.sides[0]):
                cel=pg.image.load(str(path))
                self.assertEqual(cel.get_size(),(348,282))
                mask=pg.mask.from_surface(cel)
                self.assertEqual(mask.connected_component().count(),mask.count())
                soles.add(pg.image.tobytes(cel.subsurface((0,272,348,1)),'RGBA'))
                cut=cel.subsurface((176+frame.x,272-FLOOR+frame.y,*frame.paint.get_size()))
                self.assertEqual(pg.image.tobytes(cut,'RGBA'),pg.image.tobytes(frame.paint,'RGBA'))
            self.assertEqual(len(soles),1)

    def test_fullscreen_round_trip(self):
        size=self.app.view.window.get_size()
        self.key(pg.K_F11)
        self.assertTrue(self.app.full)
        self.app.draw()
        self.key(pg.K_f)
        self.assertFalse(self.app.full)
        self.app.draw()
        self.assertEqual(self.app.view.window.get_size(),size)

    def test_output_scaling(self):
        self.app.draw()
        snap=self.app.view.window
        self.assertEqual((1366,768),snap.get_size())
        for x,y in [(0,0),(156,241),(567,290),(682,383)]:
            for a in (0,1):
                for b in (0,1):
                    self.assertEqual(snap.get_at((x*2+a,y*2+b)), self.app.screen.canvas.get_at((x,y)))
        box=Presentation(pg.Surface((1024,768)))
        self.assertEqual(SIZE,box.area.size)
        self.assertIsNone(box.local((100,20)))
        self.assertEqual((0,0),box.local(box.area.topleft))
        self.assertEqual((682,383),box.local((box.area.right-1,box.area.bottom-1)))
        self.assertEqual((320,179),Presentation(pg.Surface((320,240))).area.size)


if __name__=='__main__':
    unittest.main()
