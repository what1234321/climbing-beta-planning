"""Illustrative 2D quasi-static crux search, not a biomechanics or safety predictor.
All lengths normalized by an arbitrary reference; all profiles synthetic.
"""
from dataclasses import dataclass
from pathlib import Path
import csv, math
from planner import Graph, ALGORITHMS

LEFT=(-.40,0.0); RIGHT=(.40,.20)
ANCHOR=(-.32,1.05); TARGET=(.76,1.26)
START=(-.08,.72)
TORSO=.48
STEP=.04

@dataclass(frozen=True)
class Body:
    name:str
    arm:float
    thigh:float
    shin:float
    min_knee:float # degrees; 180 straight
    leg_capacity:float # normalized assumed joint moment capacity

BODIES=[
    Body("flexible",.65,.43,.43,65,.23),
    Body("long_reach",.96,.46,.46,80,.20),
    Body("limited_flex",.65,.43,.43,105,.18),
]
def geometry(hip, body):
    """Feet fixed, single shoulder point, upright torso; approximate COM."""
    x,y=hip; shoulder=(x,y+TORSO); com=(x,y+.22)
    if math.dist(shoulder,ANCHOR)>body.arm+1e-9: return None
    # Vertical foot reactions only, no tangential/hand forces:
    # sum R=mg, sum horizontal lever*R=mg*x_COM.
    right=(x-LEFT[0])/(RIGHT[0]-LEFT[0]); left=1-right
    if min(left,right)<-1e-9:return None
    knees=[]; moments=[]; angles=[]
    for foot,load,sign in [(LEFT,left,-1),(RIGHT,right,1)]:
        dx=x-foot[0];dy=y-foot[1];d=math.hypot(dx,dy)
        a,b=body.shin,body.thigh
        if not abs(a-b)+1e-9<d<=a+b+1e-9:return None
        angle=math.degrees(math.acos(max(-1,min(1,(a*a+b*b-d*d)/(2*a*b)))))
        if angle<body.min_knee-1e-9:return None
        along=(a*a-b*b+d*d)/(2*d)
        off=math.sqrt(max(0,a*a-along*along))
        kx=foot[0]+along*dx/d+sign*off*dy/d
        ky=foot[1]+along*dy/d-sign*off*dx/d
        # |R_y*(foot_x-knee_x)| / (mg*reference length).
        moments.append(load*abs(kx-foot[0]));knees.append((kx,ky));angles.append(angle)
    demand=max(moments)/body.leg_capacity
    return dict(shoulder=shoulder,com=com,loads=(left,right),knees=knees,angles=angles,demand=demand,gap=math.dist(shoulder,TARGET))

def make_graph(body,mode="mechanics"):
    """Same posture graph for all algorithms; model ablation changes edge cost.
    mode=fixed: starting pose only. reach: geometry only. mechanics: adds demand.
    Demand is a soft proxy, not a measured feasibility threshold.
    """
    if mode not in ("fixed","reach","mechanics"):raise ValueError(mode)
    hips=[(round(START[0]+i*STEP,2),round(START[1]+j*STEP,2)) for i in range(-6,12) for j in range(-10,5)]
    if mode=="fixed":hips=[START]
    states={hip:geometry(hip,body) for hip in hips}
    hips=[hip for hip in hips if states[hip] is not None]
    if START not in hips: raise ValueError("invalid start")
    index={p:i for i,p in enumerate(hips)}
    points=[states[p]["shoulder"] for p in hips]+[TARGET]
    goal=len(hips); adj=[[] for _ in points]
    for p,i in index.items():
        a=states[p]
        for dx,dy in [(STEP,0),(-STEP,0),(0,STEP),(0,-STEP)]:
            q=(round(p[0]+dx,2),round(p[1]+dy,2))
            if q not in index:continue
            b=states[q]; d=math.dist(a["shoulder"],b["shoulder"])
            load=(a["demand"]+b["demand"])/2
            adj[i].append((index[q],d+.02+(d*load if mode=="mechanics" else 0)))
        # hand reaching is a transition from a posture to a goal sentinel.
        if a["gap"]<=body.arm+1e-9:
            adj[i].append((goal,a["gap"]+.02+(.25*a["demand"] if mode=="mechanics" else 0)))
        adj[i].sort()
    # Existing search routines only need points/start/goal, and prepared weights.
    return Graph(points,[[] for _ in points],index[START],goal),adj,hips,states

def run(bodies=BODIES):
    rows=[]
    for body in bodies:
        for mode in ("fixed","reach","mechanics"):
            g,w,hips,states=make_graph(body,mode)
            for name,fn in ALGORITHMS.items():
                r=fn(g,w); p=hips[r.path[-2]] if r.path else None; z=states[p] if p else None
                rows.append(dict(profile=body.name,model=mode,algorithm=name,nodes=len(g.points),edges=sum(map(len,w)),path_found=bool(r.path),cost=round(r.cost,6),steps=r.moves,expanded=r.expanded,hip_x=p[0] if p else "",hip_y=p[1] if p else "",gap=round(z["gap"],5) if z else "",right_load=round(z["loads"][1],5) if z else "",knee_demand=round(z["demand"],5) if z else "",path=";".join(str(hips[i]) for i in r.path[:-1]) if r.path else ""))
    out=Path(__file__).parent/"results/posture.csv"
    with out.open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=rows[0]);writer.writeheader();writer.writerows(rows)
    for x in rows:
        if x["algorithm"]!="BFS":print({k:v for k,v in x.items() if k!="path"})
def sensitivity():
    rows=[]
    for arm in [.60,.65,.70,.75,.80,.85,.90]:
        for knee in [60,70,80,90,100,110]:
            b=Body("sweep",arm,.43,.43,knee,.23)
            g,w,hips,z=make_graph(b)
            r=ALGORITHMS["Dijkstra"](g,w)
            rows.append(dict(arm=arm,min_knee=knee,found=bool(r.path),cost=round(r.cost,6)))
    out=Path(__file__).parent/"results/posture_sensitivity.csv"
    with out.open("w",newline="") as f:
        wr=csv.DictWriter(f,fieldnames=rows[0]);wr.writeheader();wr.writerows(rows)
    return rows

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--arm",type=float)
    p.add_argument("--thigh",type=float,default=.43)
    p.add_argument("--shin",type=float,default=.43)
    p.add_argument("--min-knee",type=float,default=65)
    p.add_argument("--leg-capacity",type=float,default=.23)
    args=p.parse_args()
    if args.arm is not None:
        if min(args.arm,args.thigh,args.shin,args.leg_capacity)<=0 or not 0<args.min_knee<=180:
            p.error("positive lengths/capacity and knee angle in (0,180] required")
        b=Body("custom",args.arm,args.thigh,args.shin,args.min_knee,args.leg_capacity)
        try:g,w,hips,z=make_graph(b)
        except ValueError:p.error("starting stance not feasible under this model")
        for name,fn in ALGORITHMS.items():
            r=fn(g,w)
            print(name, "cost",r.cost,"expanded",r.expanded,"hips",[hips[i] for i in r.path[:-1]] if r.path else None)
    else:
        run();sensitivity()
