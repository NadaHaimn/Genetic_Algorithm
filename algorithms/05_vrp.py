"""
Algorithm 5: VRP — Vehicle Routing Problem
Animated routes with color-coded vehicles.
"""

import random, math
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.widgets import Button, Slider
import matplotlib.animation as animation

plt.rcParams.update({
    "figure.facecolor": "#0d0d0d", "axes.facecolor": "#141414",
    "axes.edgecolor": "#2a2a2a", "axes.labelcolor": "#aaaaaa",
    "xtick.color": "#555555", "ytick.color": "#555555",
    "text.color": "#f0f0f0", "grid.color": "#1e1e1e",
    "font.family": "monospace",
})

VEHICLE_COLORS = ["#4d96ff","#ff6b6b","#6bcb77","#ffd93d","#c77dff","#ff9a3c","#00d4aa"]
DEPOT_COLOR    = "#ffffff"
ACCENT         = "#4d96ff"


def run_vrp(n_customers, n_vehicles, pop_size, generations, mutation_rate, seed=42):
    random.seed(seed)
    depot     = (5.0, 5.0)
    customers = {i: (random.uniform(0,10), random.uniform(0,10))
                 for i in range(n_customers)}
    cids      = list(customers.keys())

    def dist(p1,p2): return math.hypot(p1[0]-p2[0],p1[1]-p2[1])

    def decode(chrom):
        routes = [[] for _ in range(n_vehicles)]
        for i,c in enumerate(chrom): routes[i%n_vehicles].append(c)
        return routes

    def fitness(chrom):
        routes = decode(chrom)
        total  = 0
        for r in routes:
            if not r: continue
            prev = depot
            for c in r: total += dist(prev, customers[c]); prev=customers[c]
            total += dist(prev, depot)
        return 1.0/total if total>0 else 0

    def create(): c=cids[:]; random.shuffle(c); return c

    def crossover(p1,p2):
        n=len(p1); s,e=sorted(random.sample(range(n),2))
        child=[None]*n; child[s:e]=p1[s:e]
        fill=[x for x in p2 if x not in child]; j=0
        for i in range(n):
            if child[i] is None: child[i]=fill[j]; j+=1
        return child

    def mutate(ind):
        if random.random()<mutation_rate:
            i,j=random.sample(range(len(ind)),2); ind[i],ind[j]=ind[j],ind[i]
        return ind

    pop = [create() for _ in range(pop_size)]
    best_sol=None; best_dist=float('inf')
    history_dist, history_routes=[],[]

    for _ in range(generations):
        fits=[fitness(c) for c in pop]
        bi=int(np.argmax(fits))
        d=1.0/fits[bi]
        if d<best_dist: best_dist=d; best_sol=pop[bi][:]
        history_dist.append(best_dist)
        history_routes.append(decode(best_sol))

        new_pop=[]
        for _ in range(pop_size):
            p1=random.choice(pop); p2=random.choice(pop)
            new_pop.append(mutate(crossover(p1,p2)))
        pop=new_pop

    return depot, customers, history_routes, history_dist


def main():
    fig = plt.figure(figsize=(14,8), facecolor="#0d0d0d")
    fig.canvas.manager.set_window_title("GA — Vehicle Routing Problem")

    gs = gridspec.GridSpec(1,2,figure=fig,
                           left=0.06,right=0.97,top=0.88,bottom=0.18,wspace=0.35)
    ax_map  = fig.add_subplot(gs[0,0])
    ax_conv = fig.add_subplot(gs[0,1])

    fig.text(0.5,0.95,"Genetic Algorithm — Vehicle Routing Problem",
             ha="center",fontsize=14,fontweight="bold",color=ACCENT,fontfamily="monospace")

    sl_ax = {
        "cust": fig.add_axes([0.06,0.09,0.18,0.025]),
        "veh":  fig.add_axes([0.06,0.05,0.18,0.025]),
        "gens": fig.add_axes([0.32,0.09,0.18,0.025]),
        "mut":  fig.add_axes([0.32,0.05,0.18,0.025]),
    }
    sl_cust = Slider(sl_ax["cust"],"Customers", 5,20, valinit=10,valstep=1,  color=ACCENT)
    sl_veh  = Slider(sl_ax["veh"], "Vehicles",  2,7,  valinit=3, valstep=1,  color=ACCENT)
    sl_gens = Slider(sl_ax["gens"],"Gens",      20,200,valinit=80,valstep=10,color="#ff6b6b")
    sl_mut  = Slider(sl_ax["mut"], "Mut",        0,0.5,valinit=0.1,          color="#ffd93d")
    for sl in [sl_cust,sl_veh,sl_gens,sl_mut]:
        sl.label.set_color("#aaaaaa"); sl.valtext.set_color(ACCENT)

    btn_ax = fig.add_axes([0.82,0.05,0.10,0.06])
    btn    = Button(btn_ax,"▶  RUN",color="#1a1a1a",hovercolor=ACCENT)
    btn.label.set_color(ACCENT); btn.label.set_fontfamily("monospace")

    state={"anim":None}

    def launch(_):
        if state["anim"]:
            event_src = getattr(state["anim"], "event_source", None)
            if event_src is not None:
                event_src.stop()
        nc   = int(sl_cust.val); nv=int(sl_veh.val)
        gens = int(sl_gens.val); mut=sl_mut.val

        depot,customers,all_routes,costs = run_vrp(nc,nv,40,gens,mut)

        for ax in [ax_map,ax_conv]:
            ax.clear(); ax.grid(True,alpha=0.3); ax.tick_params(labelsize=7)

        ax_map.set_title("Vehicle Routes Evolution",fontsize=9,color="#cccccc",pad=6)
        ax_map.set_xlim(-0.5,10.5); ax_map.set_ylim(-0.5,10.5)
        ax_map.scatter(*depot,s=200,c=DEPOT_COLOR,marker="*",zorder=6,label="Depot")
        for cid,(x,y) in customers.items():
            ax_map.scatter(x,y,s=60,c="#888888",edgecolors="#0d0d0d",zorder=5)
            ax_map.text(x+0.1,y+0.1,str(cid),fontsize=6,color="#aaaaaa")
        ax_map.legend(fontsize=7,facecolor="#1a1a1a",edgecolor="#2a2a2a")

        ax_conv.set_title("Best Total Distance / Generation",fontsize=9,color="#cccccc",pad=6)
        ax_conv.set_xlabel("Generation",fontsize=8)
        ax_conv.set_ylabel("Total Distance",fontsize=8)
        ax_conv.set_xlim(0,gens)
        ax_conv.set_ylim(min(costs)*0.95,costs[0]*1.05)

        route_lines = []
        for v in range(nv):
            c = VEHICLE_COLORS[v % len(VEHICLE_COLORS)]
            ln, = ax_map.plot([],[],color=c,lw=1.8,alpha=0.8,label=f"V{v+1}")
            route_lines.append(ln)

        conv_line, = ax_conv.plot([],[],color=ACCENT,lw=2)
        gen_text   = ax_conv.text(0.98,0.96,"",transform=ax_conv.transAxes,
                                   fontsize=8,color=ACCENT,va="top",ha="right")
        ax_map.legend(fontsize=7,facecolor="#1a1a1a",edgecolor="#2a2a2a",loc="upper right")

        def animate(frame):
            routes = all_routes[frame]
            for v,route in enumerate(routes):
                ln = route_lines[v]
                if not route: ln.set_data([],[]); continue
                xs=[depot[0]]+[customers[c][0] for c in route]+[depot[0]]
                ys=[depot[1]]+[customers[c][1] for c in route]+[depot[1]]
                ln.set_data(xs,ys)
            conv_line.set_data(range(frame+1),costs[:frame+1])
            gen_text.set_text(f"Gen {frame+1}/{gens}  dist={costs[frame]:.2f}")
            return *route_lines, conv_line, gen_text

        anim = animation.FuncAnimation(fig,animate,frames=gens,
                                       interval=80,blit=False,repeat=False)
        state["anim"]=anim
        fig.canvas.draw_idle()

    btn.on_clicked(launch)
    launch(None)
    plt.show()

if __name__ == "__main__":
    main()
