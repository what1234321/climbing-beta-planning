"""One-variable sweeps on the same synthetic demonstration graph."""
import csv
from pathlib import Path
from planner import Profile,load_graph,prepare,dijkstra,PROFILES
ROOT=Path(__file__).parent
g=load_graph(ROOT/"data/demo.json")
rows=[]
for reach in [1.2,1.35,1.5,1.65,1.8,1.95]:
    for dyn in [0,.2,.4,.6,.8,1.]:
        penalties=dict(PROFILES["flexible"].penalties);penalties["dynamic"]=dyn
        p=Profile("sweep",reach,penalties)
        r=dijkstra(g,prepare(g,p))
        rows.append(dict(reach=reach,dynamic_penalty=dyn,path="-".join(map(str,r.path)),moves=r.moves,cost=r.cost))
with (ROOT/"results/sensitivity.csv").open("w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
for row in rows: print(row)
