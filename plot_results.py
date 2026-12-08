import csv, statistics as stats
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from planner import load_graph,prepare,PROFILES,dijkstra
ROOT=Path(__file__).parent;RESULTS=ROOT/"results"
rows=list(csv.DictReader((RESULTS/"measurements.csv").open()))
colors={"BFS":"#68798b","Dijkstra":"#e38639","A*":"#147d78"}
sizes=[50,100,300,500]
plt.rcParams.update({"font.size":10,"axes.spines.top":False,"axes.spines.right":False,"figure.dpi":160})
for key,label,file in [("median_us","Search time (microseconds)","time.png"),("expanded","Expanded nodes","expanded.png"),("optimal_ratio","Cost / optimal cost","quality.png")]:
    fig,ax=plt.subplots(1,2,figsize=(9,3.7),sharey=True)
    for a,layout in zip(ax,["uniform","clustered"]):
        for alg,c in colors.items():
            ys=[stats.mean(float(r[key]) for r in rows if r["layout"]==layout and int(r["n"])==n and r["algorithm"]==alg) for n in sizes]
            a.plot(sizes,ys,marker="o",label=alg,color=c,linewidth=2)
        a.set_title(layout.capitalize());a.set_xlabel("Number of holds");a.grid(alpha=.2);a.set_xticks(sizes)
    ax[0].set_ylabel(label)
    if key=="median_us":
        for a in ax:a.set_yscale("log")
    if key=="optimal_ratio":ax[0].set_ylim(.95,1.65)
    handles,labels=ax[0].get_legend_handles_labels()
    fig.legend(handles,labels,loc="upper center",ncol=3,frameon=False)
    fig.tight_layout(rect=(0,0,1,.89));fig.savefig(RESULTS/file,bbox_inches="tight");plt.close(fig)
g=load_graph(ROOT/"data/demo.json")
fig,axes=plt.subplots(1,2,figsize=(8,4.6))
for ax,pname in zip(axes,["flexible","power"]):
    p=PROFILES[pname];r=dijkstra(g,prepare(g,p))
    for u,es in enumerate(g.adj):
        for e in es:
            a,b=g.points[u],g.points[e.target]
            ax.plot([a[0],b[0]],[a[1],b[1]],color="#c4cbd1",linewidth=2,linestyle="--")
    for u,v in zip(r.path,r.path[1:]):
        a,b=g.points[u],g.points[v]
        ax.annotate("",xy=b,xytext=a,arrowprops=dict(arrowstyle="->",lw=3,color="#147d78",shrinkA=10,shrinkB=10))
    for i,(x,y) in enumerate(g.points):
        ax.scatter(x,y,s=220,color="#25455b" if i in (0,4) else "#e38639",zorder=3)
        ax.text(x,y,str(i),ha="center",va="center",color="white",weight="bold",zorder=4)
    ax.set_title(f"{pname.capitalize()} | cost {r.cost:.2f} | {r.moves} moves")
    ax.set(xlim=(-.5,1.2),ylim=(-.35,4.2),aspect="equal");ax.set_xticks([]);ax.set_yticks([]);ax.spines[["left","bottom"]].set_visible(False)
fig.suptitle("Identical geometry, different model preferences",weight="bold");fig.tight_layout();fig.savefig(RESULTS/"personalization.png",bbox_inches="tight");plt.close(fig)
print("4 plots generated")
