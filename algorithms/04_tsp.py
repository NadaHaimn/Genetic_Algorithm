"""
Algorithm 4: TSP — Travelling Salesman Problem
Animated tour evolution with convergence chart.
Input: number of cities (random coords generated).
"""

import numpy as np
import random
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
ACCENT = "#6bcb77"
RED    = "#ff6b6b"
GOLD   = "#ffd93d"


def run_tsp(n_cities, pop_size, generations, mutation_rate, seed=42):
    np.random.seed(seed); random.seed(seed)
    coords = np.random.rand(n_cities, 2) * 10
    labels = [chr(65+i) if i < 26 else str(i) for i in range(n_cities)]
    dist   = np.linalg.norm(coords[:,None,:] - coords[None,:,:], axis=2)

    def cost(chrom):
        return sum(dist[chrom[i], chrom[(i+1)%n_cities]] for i in range(n_cities))

    def fitness(costs):
        mx = max(costs)
        return [mx - c + 1e-6 for c in costs]

    def create():
        c = list(range(n_cities)); random.shuffle(c)
        return c

    def crossover(p1, p2):
        s, e = sorted(random.sample(range(n_cities),2))
        child = [None]*n_cities; child[s:e] = p1[s:e]
        idx = e % n_cities
        for g in p2:
            if g not in child:
                while child[idx] is not None: idx=(idx+1)%n_cities
                child[idx]=g; idx=(idx+1)%n_cities
        return child

    def mutate(c):
        if random.random()<mutation_rate:
            i,j=random.sample(range(n_cities),2); c[i],c[j]=c[j],c[i]
        return c

    pop = [create() for _ in range(pop_size)]
    best_overall = None; best_cost = float('inf')
    history_cost, history_tours = [], []

    for _ in range(generations):
        costs = [cost(c) for c in pop]
        fits  = fitness(costs)
        bi    = int(np.argmin(costs))
        if costs[bi] < best_cost:
            best_cost = costs[bi]; best_overall = pop[bi][:]
        history_cost.append(best_cost)
        history_tours.append(best_overall[:])

        def sel(k=3):
            idx = random.sample(range(len(pop)),k)
            return pop[max(idx, key=lambda i: fits[i])][:]

        new_pop = [pop[bi][:]]
        while len(new_pop) < pop_size:
            child = mutate(crossover(sel(), sel()))
            new_pop.append(child)
        pop = new_pop

    return coords, labels, history_tours, history_cost


def main():
    fig = plt.figure(figsize=(14, 8), facecolor="#0d0d0d")
    fig.canvas.manager.set_window_title("GA — Travelling Salesman Problem")

    gs = gridspec.GridSpec(1, 2, figure=fig,
                           left=0.06, right=0.97, top=0.88, bottom=0.18,
                           wspace=0.35)
    ax_tour = fig.add_subplot(gs[0,0])
    ax_conv = fig.add_subplot(gs[0,1])

    fig.text(0.5,0.95,"Genetic Algorithm — Travelling Salesman Problem",
             ha="center",fontsize=14,fontweight="bold",color=ACCENT,fontfamily="monospace")

    sl_axes = dict(
        cities = fig.add_axes([0.06,0.09,0.18,0.025]),
        pop    = fig.add_axes([0.06,0.05,0.18,0.025]),
        gens   = fig.add_axes([0.32,0.09,0.18,0.025]),
        mut    = fig.add_axes([0.32,0.05,0.18,0.025]),
    )
    sl_cities = Slider(sl_axes["cities"],"Cities", 5,30, valinit=12, valstep=1,  color=ACCENT)
    sl_pop    = Slider(sl_axes["pop"],   "Pop",   10,80, valinit=30, valstep=5,  color=ACCENT)
    sl_gens   = Slider(sl_axes["gens"],  "Gens",  20,200,valinit=60, valstep=10, color=RED)
    sl_mut    = Slider(sl_axes["mut"],   "Mut",   0,0.5, valinit=0.25,           color=GOLD)

    for sl in [sl_cities,sl_pop,sl_gens,sl_mut]:
        sl.label.set_color("#aaaaaa"); sl.valtext.set_color(ACCENT)

    btn_ax = fig.add_axes([0.82,0.05,0.10,0.06])
    btn    = Button(btn_ax,"▶  RUN",color="#1a1a1a",hovercolor=ACCENT)
    btn.label.set_color(ACCENT); btn.label.set_fontfamily("monospace")

    state = {"anim": None}

    def launch(_):
        if state["anim"]:
            event_src = getattr(state["anim"], "event_source", None)
            if event_src is not None:
                event_src.stop()

        nc  = int(sl_cities.val); pop=int(sl_pop.val)
        gens=int(sl_gens.val);    mut=sl_mut.val
        coords, labels, tours, costs = run_tsp(nc, pop, gens, mut)

        for ax in [ax_tour, ax_conv]:
            ax.clear(); ax.grid(True, alpha=0.3); ax.tick_params(labelsize=7)

        ax_tour.set_title("Best Tour Evolution", fontsize=9, color="#cccccc", pad=6)
        ax_tour.set_xlim(-0.5,10.5); ax_tour.set_ylim(-0.5,10.5)
        ax_tour.scatter(coords[:,0],coords[:,1],s=120,c=ACCENT,
                        edgecolors="#0d0d0d",zorder=5)
        for i,(x,y) in enumerate(coords):
            ax_tour.text(x+0.15,y+0.15,labels[i],fontsize=7,color="#cccccc")

        ax_conv.set_title("Best Tour Cost / Generation",fontsize=9,color="#cccccc",pad=6)
        ax_conv.set_xlabel("Generation",fontsize=8); ax_conv.set_ylabel("Tour Cost",fontsize=8)
        ax_conv.set_xlim(0,gens); ax_conv.set_ylim(min(costs)*0.95, costs[0]*1.05)

        lines_tour = []
        for _ in range(nc):
            ln, = ax_tour.plot([],[],color=ACCENT,lw=1.5,alpha=0.7)
            lines_tour.append(ln)
        conv_line, = ax_conv.plot([],[],color=ACCENT,lw=2)
        gen_text   = ax_conv.text(0.98,0.96,"",transform=ax_conv.transAxes,
                                   fontsize=8,color=ACCENT,va="top",ha="right")

        def animate(frame):
            tour = tours[frame]
            for k in range(nc):
                a,b = tour[k], tour[(k+1)%nc]
                lines_tour[k].set_data([coords[a,0],coords[b,0]],
                                       [coords[a,1],coords[b,1]])
            conv_line.set_data(range(frame+1),costs[:frame+1])
            gen_text.set_text(f"Gen {frame+1}/{gens}  cost={costs[frame]:.2f}")
            return *lines_tour, conv_line, gen_text

        anim = animation.FuncAnimation(fig,animate,frames=gens,
                                       interval=80,blit=False,repeat=False)
        state["anim"] = anim
        fig.canvas.draw_idle()

    btn.on_clicked(launch)
    launch(None)
    plt.show()

if __name__ == "__main__":
    main()
