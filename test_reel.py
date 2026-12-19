import unittest
from reel import Reel, Clock, ORIGINS


class Playback(unittest.TestCase):
    def setUp(self):
        self.reel = Reel.load()

    def test_whole_loops(self):
        self.assertEqual(3,len(self.reel.cast))
        self.assertEqual(2,len(self.reel.sets))
        for person in self.reel.cast:
            self.assertTrue(1 < len(person.cells) <= 32)
            start=0
            for i,frame in enumerate(person.cells):
                self.assertEqual(i,person.at(start))
                start += frame['ticks']
                self.assertEqual(i,person.at(start-1))
            self.assertEqual(0,person.at(start))
            self.assertEqual(len(person.cells)-1,person.at(-1))

    def test_clamp_all_poses(self):
        for i, a in enumerate(self.reel.cast):
            for j, b in enumerate(self.reel.cast):
                self.reel.pair=[i,j]
                self.reel.pan(-100)
                self.assertEqual(-a.room,self.reel.camera)
                self.reel.pan(100)
                self.assertEqual(b.room,self.reel.camera)
                reaches = [max(c['rect'][2]-c['pivot'][0] for c in who.cells) for who in (a,b)]
                self.assertLess(sum(reaches),ORIGINS[1]-ORIGINS[0])

    def test_timebase_and_stall(self):
        clock=Clock()
        for fps in (24,30,50,60,72,120):
            spans=[(i+1)*10**9//fps-i*10**9//fps for i in range(fps)]
            self.assertEqual(60,sum(clock.elapsed(ns) for ns in spans))
        self.assertEqual(5, clock.elapsed(4*10**9))
        self.assertEqual(0, clock.elapsed(0))

    def test_half_speed_review(self):
        r = self.reel
        r.speed()
        r.advance(1)
        self.assertEqual(r.tick, 0)
        r.paused = True
        r.advance(59)
        self.assertEqual(r.tick, 0)
        r.paused = False
        r.advance(59)
        self.assertEqual(r.tick, 30)
        r.speed()
        r.advance(60)
        self.assertEqual(r.tick, 90)

    def test_editor_only_transitions(self):
        r=self.reel
        r.pan(70)
        r.select(0,1)
        self.assertEqual([1,1],r.pair)
        r.location(-1)
        self.assertEqual((0,1),(r.camera,r.place))
        before=(r.frame(0),r.frame(1))
        r.step(-1)
        self.assertNotEqual(before,(r.frame(0),r.frame(1)))
        r.step(1)
        self.assertEqual(before,(r.frame(0),r.frame(1)))
        frozen=r.tick
        r.advance(60)
        self.assertEqual(frozen,r.tick)
        r.paused=False
        r.advance(60)
        self.assertEqual(frozen+60,r.tick)


if __name__=='__main__':
    unittest.main()
