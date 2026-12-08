import unittest, math
from posture import *
class TestPosture(unittest.TestCase):
    def test_equilibrium(self):
        for body in BODIES:
            g,w,hips,states=make_graph(body)
            for p in hips:
                z=states[p];l,r=z["loads"]
                self.assertAlmostEqual(l+r,1)
                self.assertAlmostEqual(l*LEFT[0]+r*RIGHT[0],z["com"][0])
                self.assertGreaterEqual(min(l,r),-1e-9)
                for foot,k in zip((LEFT,RIGHT),z["knees"]):
                    self.assertAlmostEqual(math.dist(foot,k),body.shin)
                    self.assertAlmostEqual(math.dist(p,k),body.thigh)
    def test_models(self):
        for body in BODIES:
            for mode in ("fixed","reach","mechanics"):
                g,w,hips,z=make_graph(body,mode)
                for i,edges in enumerate(w):
                    for j,c in edges:
                        self.assertGreaterEqual(c+1e-9,math.dist(g.points[i],g.points[j]))
                b,d,a=[fn(g,w) for fn in ALGORITHMS.values()]
                self.assertEqual(bool(d.path),bool(a.path))
                if d.path:
                    self.assertAlmostEqual(d.cost,a.cost)
                    self.assertLessEqual(d.cost,b.cost+1e-9)
                    self.assertLessEqual(z[hips[d.path[-2]]]["gap"],body.arm+1e-9)
    def test_case(self):
        for mode,expected in [("fixed",False),("reach",True),("mechanics",True)]:
            g,w,hips,z=make_graph(BODIES[0],mode)
            r=ALGORITHMS["Dijkstra"](g,w)
            self.assertEqual(bool(r.path),expected)
            if r.path:
                p=hips[r.path[-2]]
                self.assertGreater(p[0],START[0])
                self.assertLess(p[1],START[1])
    def test_independent_effect(self):
        for knee,expected in [(65,True),(105,False)]:
            b=Body("test",.65,.43,.43,knee,.23)
            g,w,hips,z=make_graph(b)
            self.assertEqual(bool(ALGORITHMS["Dijkstra"](g,w).path),expected)
