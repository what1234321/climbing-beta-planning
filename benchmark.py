"""Fixed-seed benchmark. Search time excludes graph construction and weight setup."""
import csv, math, platform, statistics, sys, time
from pathlib import Path
from planner import ALGORITHMS, PROFILES, generate, prepare, load_graph

ROOT=Path(__file__).parent
SEEDS=[11,22,33,44,55]
SIZES=[50,100,300,500]
LAYOUTS=["uniform","clustered"]
REPEATS=20

def run():
    (ROOT/"results").mkdir(exist_ok=True)
    rows=[]; demo=[]
    for layout in LAYOUTS:
        for n in SIZES:
            for seed in SEEDS:
                graph=generate(n,seed,layout)
                for p in PROFILES.values():
                    weights=prepare(graph,p)
                    outcomes={name:fn(graph,weights) for name,fn in ALGORITHMS.items()}
                    best=outcomes["Dijkstra"].cost
                    assert math.isclose(best,outcomes["A*"].cost,rel_tol=1e-10)
                    assert outcomes["BFS"].cost>=best-1e-9
                    assert outcomes["BFS"].moves<=outcomes["Dijkstra"].moves
                    times={name:[] for name in ALGORITHMS}
                    names=list(ALGORITHMS)
                    for repeat in range(REPEATS):
                        # rotate execution order to reduce order bias
                        for name in names[repeat%3:]+names[:repeat%3]:
                            t=time.perf_counter_ns(); ALGORITHMS[name](graph,weights)
                            times[name].append(time.perf_counter_ns()-t)
                    for name,r in outcomes.items():
                        rows.append(dict(layout=layout,n=n,seed=seed,profile=p.name,algorithm=name,
                            directed_edges=sum(map(len,graph.adj)),moves=r.moves,cost=r.cost,
                            optimal_ratio=r.cost/best,expanded=r.expanded,
                            median_us=statistics.median(times[name])/1000,
                            min_us=min(times[name])/1000,max_us=max(times[name])/1000))
    graph=load_graph(ROOT/"data/demo.json")
    for p in PROFILES.values():
        weights=prepare(graph,p)
        for name,fn in ALGORITHMS.items():
            r=fn(graph,weights);demo.append(dict(profile=p.name,algorithm=name,path="-".join(map(str,r.path)),moves=r.moves,cost=r.cost,expanded=r.expanded))
    for filename, records in [("measurements.csv",rows),("demo.csv",demo)]:
        with (ROOT/"results"/filename).open("w",newline="") as f:
            w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
    (ROOT/"results"/"environment.txt").write_text(f"Python {sys.version}\n{platform.platform()}\nSeeds {SEEDS}; repeats {REPEATS}; sizes {SIZES}; layouts {LAYOUTS}\n")
    print(f"{len(rows)} measured rows; {len(rows)*REPEATS} timed runs. A* vs Dijkstra verified on {len(rows)//3} conditions.")
    for row in demo: print(row)
if __name__=="__main__":run()
