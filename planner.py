"""Personalized climbing graph search. All coordinates and costs are synthetic."""
from __future__ import annotations
from collections import deque
from dataclasses import dataclass
import heapq
import math
import random
import json
from pathlib import Path

@dataclass(frozen=True)
class Profile:
    name: str
    reach: float
    penalties: dict  # nonnegative, dimensionless coefficients by move type

PROFILES = {
    "flexible": Profile("flexible", 1.35, {"static": .20, "high_step": .08, "balance": .12, "dynamic": .95}),
    "power": Profile("power", 1.85, {"static": .20, "high_step": .85, "balance": .55, "dynamic": .08}),
    "balanced": Profile("balanced", 1.60, {"static": .20, "high_step": .40, "balance": .35, "dynamic": .45}),
}
@dataclass(frozen=True)
class Edge:
    target: int
    distance: float
    move: str

@dataclass
class Graph:
    points: list[tuple[float, float]]
    adj: list[list[Edge]]
    start: int
    goal: int

@dataclass
class Result:
    path: list[int] | None
    cost: float
    expanded: int
    @property
    def moves(self):
        return len(self.path)-1 if self.path is not None else None

def distance(a, b):
    return math.dist(a, b)

def cost(edge, profile):
    """Distance-equivalent proxy, not energy or probability."""
    return edge.distance + 2 * max(0., edge.distance - profile.reach) + edge.distance * profile.penalties[edge.move]

def classify(a, b):
    d = distance(a, b)
    if d > 1.35:
        return "dynamic"
    if abs(b[1]-a[1]) > .8*d:
        return "high_step"
    if abs(b[0]-a[0]) > .85*d:
        return "balance"
    return "static"

def generate(n, seed, layout):
    """Fixed-size wall; denser graphs as n grows. No profile-specific topology."""
    if n < 12 or layout not in ("uniform", "clustered"):
        raise ValueError("n >= 12 and known layout required")
    rng = random.Random(seed)
    points = [(3., float(y)) for y in range(11)]  # guaranteed seed chain
    for _ in range(n-11):
        if layout == "uniform":
            p = (rng.uniform(0, 6), rng.uniform(0, 10))
        else:
            center = rng.choice([(1.3, 2.), (4.7, 5.), (1.3, 8.)])
            p = (min(6.,max(0.,rng.gauss(center[0], .7))), min(10.,max(0.,rng.gauss(center[1], .9))))
        points.append(p)
    adj = [[] for _ in points]
    for u, a in enumerate(points):
        for v in range(u+1, n):
            b = points[v]
            d = distance(a,b)
            if 0 < d <= 1.9:
                m = classify(a,b)
                adj[u].append(Edge(v,d,m))
                adj[v].append(Edge(u,d,m))
    for edges in adj:
        edges.sort(key=lambda e:e.target)
    return Graph(points, adj, 0, 10)

def load_graph(path):
    raw = json.loads(Path(path).read_text())
    points = [tuple(p) for p in raw["points"]]
    adj = [[] for _ in points]
    for u,v,m in raw["edges"]:
        d = distance(points[u],points[v])
        adj[u].append(Edge(v,d,m))
    for a in adj: a.sort(key=lambda e:e.target)
    return Graph(points,adj,raw["start"],raw["goal"])

def prepare(graph, profile):
    return [[(e.target,cost(e,profile)) for e in edges] for edges in graph.adj]

def result(goal, parent, weights, expanded):
    if goal not in parent:
        return Result(None,math.inf,expanded)
    path = [goal]
    while parent[path[-1]] is not None:
        path.append(parent[path[-1]])
    path.reverse()
    total = sum(next(w for v,w in weights[u] if v==v2) for u,v2 in zip(path,path[1:]))
    return Result(path,total,expanded)

def bfs(graph, weights):
    q=deque([graph.start]); parent={graph.start:None}; expanded=0
    while q:
        u=q.popleft(); expanded+=1
        if u==graph.goal: break
        for v,_ in weights[u]:
            if v not in parent:
                parent[v]=u; q.append(v)
    # In BFS every discovered node has a shortest-hop path.
    return result(graph.goal,parent,weights,expanded)

def dijkstra(graph, weights):
    source=graph.start; goal=graph.goal
    g={source:0.}; parent={source:None}; pq=[(0.,source)]; expanded=0
    while pq:
        gu,u=heapq.heappop(pq)
        if gu!=g[u]: continue
        expanded+=1
        if u==goal: return result(goal,parent,weights,expanded)
        for v,w in weights[u]:
            cand=gu+w
            if cand<g.get(v,math.inf):
                g[v]=cand;parent[v]=u;heapq.heappush(pq,(cand,v))
    return Result(None,math.inf,expanded)

def astar(graph, weights):
    source=graph.start; goal=graph.goal
    def h(u): return distance(graph.points[u],graph.points[goal])
    g={source:0.};parent={source:None};pq=[(h(source),0.,source)];expanded=0
    while pq:
        _,gu,u=heapq.heappop(pq)
        if gu!=g[u]:continue
        expanded+=1
        if u==goal:return result(goal,parent,weights,expanded)
        for v,w in weights[u]:
            cand=gu+w
            if cand<g.get(v,math.inf):
                g[v]=cand;parent[v]=u;heapq.heappush(pq,(cand+h(v),cand,v))
    return Result(None,math.inf,expanded)

ALGORITHMS={"BFS":bfs,"Dijkstra":dijkstra,"A*":astar}

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--profile",choices=PROFILES,default="flexible")
    p.add_argument("--demo",action="store_true")
    p.add_argument("--size",type=int,default=50)
    p.add_argument("--seed",type=int,default=0)
    p.add_argument("--layout",choices=["uniform","clustered"],default="uniform")
    a=p.parse_args()
    graph=load_graph(Path(__file__).parent/"data/demo.json") if a.demo else generate(a.size,a.seed,a.layout)
    weights=prepare(graph,PROFILES[a.profile])
    for name, fn in ALGORITHMS.items():
        r=fn(graph,weights)
        print(f"{name:8s} path={r.path} moves={r.moves} cost={r.cost:.4f} expanded={r.expanded}")
