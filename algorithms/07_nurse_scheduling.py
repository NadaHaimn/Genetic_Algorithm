"""
Algorithm 7: Nurse Scheduling — Animated schedule heatmap.
Watch the GA optimize shift assignments across nurses and days.
"""

import random, numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.widgets import Button, Slider
import matplotlib.animation as animation
from matplotlib.colors import ListedColormap

plt.rcParams.update({
    "figure.facecolor": "#0d0d0d", "axes.facecolor": "#141414",
    "axes.edgecolor": "#2a2a2a", "axes.labelcolor": "#aaaaaa",
    "xtick.color": "#aaaaaa", "ytick.color": "#aaaaaa",
    "text.color": "#f0f0f0", "grid.color": "#1e1e1e",
    "font.family": "monospace",
})
ACCENT   = "#ff9a3c"
CMAP_CLR = ["#1a1a1a","#4d96ff","#6bcb77","#c77dff"]   # Off, Morning, Evening, Night
SHIFT_LABELS = ["Off","Morning","Evening","Night"]


def run_nurse(num_nurses, days, max_shifts, pop_size, generations, mutation_rate):
    random.seed(42)
    shifts = [0,1,2,3]

    def create():
        return np.random.choice(shifts, size=(num_nurses,days))

    def fitness(ind):
        penalty = 0
        for nurse in ind:
            work = np.count_nonzero(nurse)
            if work > max_shifts: penalty += (work-max_shifts)*2
        for day in range(days):
            ds = ind[:,day]
            if 1 not in ds: penalty+=5
            if 2 not in ds: penalty+=5
            if 3 not in ds: penalty+=5
            if np.all(ds==0): penalty+=10
        return -penalty

    def sel(pop):
        return max(random.sample(pop,3), key=fitness).copy()

    def crossover(p1,p2):
        pt=random.randint(1,days-1)
        return np.hstack((p1[:,:pt],p2[:,pt:]))

    def mutate(ind):
        if random.random()<mutation_rate:
            n=random.randint(0,num_nurses-1); d=random.randint(0,days-1)
            ind[n][d]=random.choice(shifts)
        return ind

    pop=[create() for _ in range(pop_size)]
    history_fit, history_sched = [], []

    for _ in range(generations):
        new_pop=[]
        for _ in range(pop_size):
            new_pop.append(mutate(crossover(sel(pop),sel(pop))))
        pop=new_pop
        best=max(pop,key=fitness)
        history_fit.append(fitness(best))
        history_sched.append(best.copy())

    return history_sched, history_fit


def main():
    fig = plt.figure(figsize=(14,8), facecolor="#0d0d0d")
    fig.canvas.manager.set_window_title("GA — Nurse Scheduling")

    gs = gridspec.GridSpec(1,2,figure=fig,
                           left=0.07,right=0.97,top=0.88,bottom=0.18,wspace=0.4)
    ax_sched = fig.add_subplot(gs[0,0])
    ax_fit   = fig.add_subplot(gs[0,1])

    fig.text(0.5,0.95,"Genetic Algorithm — Nurse Scheduling",
             ha="center",fontsize=14,fontweight="bold",color=ACCENT,fontfamily="monospace")

    sl_axes = {
        "nurses": fig.add_axes([0.06,0.09,0.18,0.025]),
        "days":   fig.add_axes([0.06,0.05,0.18,0.025]),
        "gens":   fig.add_axes([0.32,0.09,0.18,0.025]),
        "mut":    fig.add_axes([0.32,0.05,0.18,0.025]),
    }
    sl_nurses = Slider(sl_axes["nurses"],"Nurses", 3,10,  valinit=4,  valstep=1,  color=ACCENT)
    sl_days   = Slider(sl_axes["days"],  "Days",   3,14,  valinit=5,  valstep=1,  color=ACCENT)
    sl_gens   = Slider(sl_axes["gens"],  "Gens",   20,200,valinit=80, valstep=10, color="#ff6b6b")
    sl_mut    = Slider(sl_axes["mut"],   "Mut",    0,0.9, valinit=0.3,            color="#ffd93d")
    for sl in [sl_nurses,sl_days,sl_gens,sl_mut]:
        sl.label.set_color("#aaaaaa"); sl.valtext.set_color(ACCENT)

    btn_ax = fig.add_axes([0.82,0.05,0.10,0.06])
    btn    = Button(btn_ax,"▶  RUN",color="#1a1a1a",hovercolor=ACCENT)
    btn.label.set_color(ACCENT); btn.label.set_fontfamily("monospace")

    state={"anim":None,"img":None}

    def launch(_):
        if state["anim"]:
            event_src = getattr(state["anim"], "event_source", None)
            if event_src is not None:
                event_src.stop()
        nn   = int(sl_nurses.val); nd=int(sl_days.val)
        gens = int(sl_gens.val);   mut=sl_mut.val

        scheds, fits = run_nurse(nn,nd,nd-1,40,gens,mut)

        for ax in [ax_sched,ax_fit]:
            ax.clear(); ax.tick_params(labelsize=8)

        cmap = ListedColormap(CMAP_CLR)
        img  = ax_sched.imshow(scheds[0],aspect="auto",cmap=cmap,
                               vmin=0,vmax=3,interpolation="nearest")
        state["img"]=img

        ax_sched.set_title("Nurse Schedule Heatmap",fontsize=9,color="#cccccc",pad=6)
        ax_sched.set_xlabel("Day",fontsize=8); ax_sched.set_ylabel("Nurse",fontsize=8)
        ax_sched.set_xticks(range(nd)); ax_sched.set_xticklabels([f"D{i+1}" for i in range(nd)])
        ax_sched.set_yticks(range(nn)); ax_sched.set_yticklabels([f"N{i+1}" for i in range(nn)])

        # Colorbar legend
        import matplotlib.patches as mp
        handles=[mp.Patch(color=CMAP_CLR[i],label=SHIFT_LABELS[i]) for i in range(4)]
        ax_sched.legend(handles=handles,loc="upper right",fontsize=7,
                        facecolor="#1a1a1a",edgecolor="#2a2a2a")

        ax_fit.set_title("Fitness per Generation",fontsize=9,color="#cccccc",pad=6)
        ax_fit.set_xlabel("Generation",fontsize=8); ax_fit.set_ylabel("Fitness (−penalty)",fontsize=8)
        ax_fit.set_xlim(0,gens); ax_fit.set_ylim(min(fits)*1.1,1)
        ax_fit.grid(True,alpha=0.3)
        ax_fit.axhline(0,color="#444444",lw=0.8,linestyle="--")

        fit_line, = ax_fit.plot([],[],color=ACCENT,lw=2)
        gen_text  = ax_fit.text(0.98,0.06,"",transform=ax_fit.transAxes,
                                fontsize=8,color=ACCENT,va="bottom",ha="right")
        cell_texts=[]
        for r in range(nn):
            row_t=[]
            for c in range(nd):
                t=ax_sched.text(c,r,"",ha="center",va="center",fontsize=7,
                                color="#0d0d0d",fontweight="bold")
                row_t.append(t)
            cell_texts.append(row_t)

        def animate(frame):
            sched=scheds[frame]
            img.set_data(sched)
            for r in range(nn):
                for c in range(nd):
                    cell_texts[r][c].set_text(SHIFT_LABELS[sched[r,c]][0])
            fit_line.set_data(range(frame+1),fits[:frame+1])
            gen_text.set_text(f"Gen {frame+1}/{gens}  fit={fits[frame]:.0f}")
            return img, fit_line, gen_text

        anim = animation.FuncAnimation(fig,animate,frames=gens,
                                       interval=80,blit=False,repeat=False)
        state["anim"]=anim
        fig.canvas.draw_idle()

    btn.on_clicked(launch)
    launch(None)
    plt.show()

if __name__ == "__main__":
    main()
