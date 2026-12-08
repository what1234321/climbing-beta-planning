"""Render the illustrative state-space and parameter sensitivity."""
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from posture import *
base=Path(__file__).parent/"results"
g,w,hips,z=make_graph(BODIES[0]);r=ALGORITHMS["Dijkstra"](g,w)
path=[hips[i] for i in r.path[:-1]]
fig,ax=plt.subplots(figsize=(7,4.2))
ax.scatter(*zip(*hips),s=13,c="#b3c8cc",label="Geometric postures")
ax.plot(*zip(*path),"-o",c="#087e81",lw=2.5,label="Minimum model cost")
ax.scatter(*START,s=75,c="#db8644",zorder=5,label="Start hip")
p=path[-1];ax.scatter(*p,s=85,c="#087e81",marker="s",zorder=5,label="Reach hip")
ax.scatter(*zip(LEFT,RIGHT),marker="^",s=100,c="#303f55",label="Fixed feet")
ax.scatter(*TARGET,s=105,marker="*",c="#d4a217",label="Target hold")
for h,col in [(START,"#db8644"),(p,"#087e81")]:
 a=z[h];should=a["shoulder"];ax.plot([h[0],should[0]],[h[1],should[1]],c=col,lw=2)
 ax.plot([should[0],TARGET[0]],[should[1],TARGET[1]],"--",c=col,lw=1.5)
 for knee,foot in zip(a["knees"],(LEFT,RIGHT)):
  ax.plot([h[0],knee[0],foot[0]],[h[1],knee[1],foot[1]],c=col,alpha=.65)
ax.set(xlabel="Normalized x",ylabel="Normalized y",title="Fixed feet: search over hip positions")
ax.set_aspect("equal");ax.grid(alpha=.15);ax.legend(loc="upper left",bbox_to_anchor=(1,1),fontsize=8)
fig.tight_layout();fig.savefig(base/"posture_path.png",dpi=180);plt.close(fig)
rows=list(csv.DictReader(open(base/"posture_sensitivity.csv")));arms=sorted({float(r["arm"]) for r in rows});knees=sorted({int(r["min_knee"]) for r in rows})
a=np.array([[next(r["found"]=="True" for r in rows if float(r["arm"])==arm and int(r["min_knee"])==k) for arm in arms] for k in knees])
from matplotlib.colors import ListedColormap
fig,ax=plt.subplots(figsize=(6,3.5));ax.imshow(a,cmap=ListedColormap(["#e6aa86","#8fc8bd"]),vmin=0,vmax=1,aspect="auto")
ax.set_xticks(range(len(arms)),[f"{i:.2f}" for i in arms]);ax.set_yticks(range(len(knees)),knees)
for i,k in enumerate(knees):
 for j,a0 in enumerate(arms):ax.text(j,i,"YES" if a[i,j] else "NO",ha="center",va="center",fontsize=9)
ax.set(xlabel="Normalized arm length",ylabel="Minimum knee angle (deg)",title="Reachability under model assumptions")
fig.tight_layout();fig.savefig(base/"posture_sensitivity.png",dpi=180);plt.close(fig)
