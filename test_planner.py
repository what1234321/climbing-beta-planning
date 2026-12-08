import unittest, math
from pathlib import Path
from planner import *
class TestPlanner(unittest.TestCase):
    def test_demo(self):
        g=load_graph(Path(__file__).parent/"data/demo.json")
        for p in PROFILES.values():
            w=prepare(g,p)
            b,d,a=[fn(g,w) for fn in ALGORITHMS.values()]
            self.assertEqual(b.path,[0,1,4])
            self.assertTrue(math.isclose(d.cost,a.cost))
            self.assertLessEqual(d.cost,b.cost+1e-9)
        self.assertEqual(dijkstra(g,prepare(g,PROFILES["flexible"])).path,[0,2,3,4])
        self.assertEqual(dijkstra(g,prepare(g,PROFILES["power"])).path,[0,1,4])
    def test_disconnected(self):
        g=Graph([(0,0),(1,1)],[[],[]],0,1)
        for fn in ALGORITHMS.values():
            r=fn(g,[[],[]]);self.assertIsNone(r.path);self.assertTrue(math.isinf(r.cost))
    def test_same_start_goal(self):
        g=Graph([(0,0)],[[]],0,0)
        for fn in ALGORITHMS.values():
            r=fn(g,[[]]);self.assertEqual(r.path,[0]);self.assertEqual(r.cost,0)
    def test_consistency_and_optimum(self):
        for n in [50,100,300,500]:
            for layout in ["uniform","clustered"]:
                for seed in [11,22]:
                    g=generate(n,seed,layout)
                    for p in PROFILES.values():
                        w=prepare(g,p)
                        for u,edges in enumerate(w):
                            for v,c in edges:
                                self.assertGreaterEqual(c+1e-12,distance(g.points[u],g.points[v]))
                                self.assertLessEqual(distance(g.points[u],g.points[g.goal]),c+distance(g.points[v],g.points[g.goal])+1e-12)
                        b,d,a=[fn(g,w) for fn in ALGORITHMS.values()]
                        self.assertTrue(math.isclose(d.cost,a.cost))
                        self.assertLessEqual(d.cost,b.cost+1e-9)
                        self.assertLessEqual(b.moves,d.moves)
    def test_reproducible(self):
        self.assertEqual(generate(50,11,"uniform"),generate(50,11,"uniform"))
if __name__=="__main__":unittest.main()
