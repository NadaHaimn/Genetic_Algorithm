"""
Algorithm 8: Graph Coloring — Animated node coloring with conflict tracking.
"""

import random
import numpy as np
import networkx as nx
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
ACCENT = "#00b4d8"
COLOR_PALETTE = ["#ff6b6b","#6bcb77","#ffd93d","#c77dff","#ff9a3c","#4d96ff","#06d6a0","#ef476f"]


def run_graph_coloring(n_nodes, n_edges, n_colors, pop_size, generations, mutation_rate, seed=42):
    random.seed(seed); np.random.seed(seed)
    G = nx.gnm_random_graph(n_nodes, min(n_edges, n_nodes*(n_nodes-1)//2), seed=seed)
    pos = nx.spring_layout(G, seed=seed)

    def fitness(ind):
        conf = sum(1 for u,v in G.edges() if ind[u]==ind[v])
        return -conf

    def create(): return [random.randint(0,n_colors-1) for _ in range(n_nodes)]

    def sel(pop):
        return max(random.sample(pop,3),key=fitness)[:]

    def crossover(p1,p2):
        pt=random.randint(1,n_nodes-1)
        return p1[:pt]+p2[pt:]

    def mutate(ind):
        if random.random()<mutation_rate:
            i=random.randint(0,n_nodes-1)
            ind[i]=random.randint(0,n_colors-1)
        return ind

    pop=[create() for _ in range(pop_size)]
    history_sol, history_conf=[],[]

    for _ in range(generations):
        new_pop=[]
        for _ in range(pop_size):
            new_pop.append(mutate(crossover(sel(pop),sel(pop))))
        pop=new_pop
        best=max(pop,key=fitness)
        history_sol.append(best[:])
        history_conf.append(-fitness(best))
        if -fitness(best)==0: break

    return G, pos, history_sol, history_conf


def main():
    fig = plt.figure(figsize=(14,8), facecolor="#0d0d0d")
    fig.canvas.manager.set_window_title("GA — Graph Coloring")

    gs = gridspec.GridSpec(1,2,figure=fig,
                           left=0.05,right=0.97,top=0.88,bottom=0.18,wspace=0.35)
    ax_graph = fig.add_subplot(gs[0,0])
    ax_conf  = fig.add_subplot(gs[0,1])

    fig.text(0.5,0.95,"Genetic Algorithm — Graph Coloring Problem",
             ha="center",fontsize=14,fontweight="bold",color=ACCENT,fontfamily="monospace")

    sl_axes={
        "nodes": fig.add_axes([0.05,0.09,0.15,0.025]),
        "edges": fig.add_axes([0.05,0.05,0.15,0.025]),
        "colors":fig.add_axes([0.27,0.09,0.15,0.025]),
        "gens":  fig.add_axes([0.27,0.05,0.15,0.025]),
        "mut":   fig.add_axes([0.49,0.09,0.15,0.025]),
    }
    sl_nodes  = Slider(sl_axes["nodes"], "Nodes",  5,20,  valinit=10, valstep=1,  color=ACCENT)
    sl_edges  = Slider(sl_axes["edges"], "Edges",  5,50,  valinit=15, valstep=1,  color=ACCENT)
    sl_colors = Slider(sl_axes["colors"],"Colors", 2,8,   valinit=3,  valstep=1,  color="#ffd93d")
    sl_gens   = Slider(sl_axes["gens"],  "Gens",   10,200,valinit=80, valstep=10, color="#ff6b6b")
    sl_mut    = Slider(sl_axes["mut"],   "Mut",    0,0.9, valinit=0.3,            color="#c77dff")
    for sl in [sl_nodes,sl_edges,sl_colors,sl_gens,sl_mut]:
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
        nn   = int(sl_nodes.val); ne=int(sl_edges.val)
        nc   = int(sl_colors.val); gens=int(sl_gens.val); mut=sl_mut.val

        G,pos,sols,confs = run_graph_coloring(nn,ne,nc,40,gens,mut)
        actual_gens = len(sols)

        for ax in [ax_graph,ax_conf]:
            ax.clear(); ax.tick_params(labelsize=7)
        ax_graph.set_facecolor("#141414")

        ax_conf.set_title("Conflicts per Generation",fontsize=9,color="#cccccc",pad=6)
        ax_conf.set_xlabel("Generation",fontsize=8); ax_conf.set_ylabel("Conflicts",fontsize=8)
        ax_conf.set_xlim(0,actual_gens); ax_conf.set_ylim(-0.2,max(confs,default=0)+1)
        ax_conf.grid(True,alpha=0.3)
        ax_conf.axhline(0,color="#444444",lw=0.8,linestyle="--")

        # Draw edges (static)
        for u,v in G.edges():
            x=[pos[u][0],pos[v][0]]; y=[pos[u][1],pos[v][1]]
            ax_graph.plot(x,y,color="#2a2a2a",lw=1.5,zorder=1)

        node_positions=np.array([pos[i] for i in range(nn)])
        node_scatter=ax_graph.scatter(node_positions[:,0],node_positions[:,1],
                                      s=300,c=["#333333"]*nn,edgecolors="#555555",
                                      linewidths=2,zorder=5)
        for i in range(nn):
            ax_graph.text(pos[i][0],pos[i][1],str(i),ha="center",va="center",
                         fontsize=7,color="white",fontweight="bold",zorder=6)

        ax_graph.set_title(f"Graph Coloring  ({nn} nodes, {nc} colors)",
                           fontsize=9,color="#cccccc",pad=6)
        ax_graph.axis("off")

        conf_line,=ax_conf.plot([],[],color=ACCENT,lw=2)
        gen_text=ax_conf.text(0.98,0.96,"",transform=ax_conf.transAxes,
                               fontsize=8,color=ACCENT,va="top",ha="right")
        status_text=fig.text(0.5,0.91,"",ha="center",fontsize=9,
                              color="#888888",fontfamily="monospace")

        def animate(frame):
            sol=sols[frame]; conf=confs[frame]
            node_colors=[COLOR_PALETTE[s%len(COLOR_PALETTE)] for s in sol]
            # highlight conflicts in red
            for u,v in G.edges():
                if sol[u]==sol[v]:
                    node_colors[u]="#ff0000"
                    node_colors[v]="#ff0000"
            node_scatter.set_facecolor(node_colors)
            node_scatter.set_edgecolor(
                ["#00ff00" if conf==0 else "#555555"]*nn)
            conf_line.set_data(range(frame+1),confs[:frame+1])
            gen_text.set_text(f"Gen {frame+1}/{actual_gens}  conflicts={conf}")
            status_text.set_text(
                "✓ VALID COLORING FOUND — No conflicts!" if conf==0 else
                f"Minimizing conflicts...  {conf} remaining")
            status_text.set_color("#6bcb77" if conf==0 else "#888888")
            return node_scatter, conf_line, gen_text

        anim=animation.FuncAnimation(fig,animate,frames=actual_gens,
                                     interval=80,blit=False,repeat=False)
        state["anim"]=anim
        fig.canvas.draw_idle()

    btn.on_clicked(launch)
    launch(None)
    plt.show()

if __name__ == "__main__":
    main()
