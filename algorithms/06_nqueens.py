"""
Algorithm 6: N-Queens — Animated chessboard visualization.
Watch queens move to a conflict-free solution generation by generation.
"""

import random
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.widgets import Button, Slider, TextBox
import matplotlib.patches as mpatches
import matplotlib.animation as animation

plt.rcParams.update({
    "figure.facecolor": "#0d0d0d", "axes.facecolor": "#141414",
    "axes.edgecolor": "#2a2a2a", "axes.labelcolor": "#aaaaaa",
    "xtick.color": "#555555", "ytick.color": "#555555",
    "text.color": "#f0f0f0", "grid.color": "#1e1e1e",
    "font.family": "monospace",
})
ACCENT = "#c77dff"
RED    = "#ff6b6b"
GREEN  = "#6bcb77"
DARK_RED = "#8b0000"


def run_nqueens(n, pop_size, generations, mutation_rate):
    random.seed(42)

    def fitness(ind):
        conf = 0
        for i in range(n):
            for j in range(i+1,n):
                if abs(ind[i]-ind[j])==abs(i-j): conf+=1
        return -conf

    def create(): ind=list(range(n)); random.shuffle(ind); return ind

    def sel(pop,k=3): return max(random.sample(pop,k),key=fitness)[:]

    def crossover(p1,p2):
        s,e=sorted(random.sample(range(n),2))
        child=[None]*n; child[s:e]=p1[s:e]
        fill=[x for x in p2 if x not in child]; j=0
        for i in range(n):
            if child[i] is None: child[i]=fill[j]; j+=1
        return child

    def mutate(ind):
        if random.random()<mutation_rate:
            i,j=random.sample(range(n),2); ind[i],ind[j]=ind[j],ind[i]
        return ind

    pop=[create() for _ in range(pop_size)]
    history_sol, history_conf=[], []

    for _ in range(generations):
        new_pop=[max(pop,key=fitness)[:]]
        while len(new_pop)<pop_size:
            new_pop.append(mutate(crossover(sel(pop),sel(pop))))
        pop=new_pop
        best=max(pop,key=fitness)
        c=-fitness(best)
        history_sol.append(best[:])
        history_conf.append(c)
        if c==0: break

    return history_sol, history_conf


def main():
    fig = plt.figure(figsize=(13,8), facecolor="#0d0d0d")
    fig.canvas.manager.set_window_title("GA — N-Queens Problem")

    gs = gridspec.GridSpec(1,2,figure=fig,
                           left=0.06,right=0.97,top=0.88,bottom=0.18,wspace=0.4)
    ax_board = fig.add_subplot(gs[0,0])
    ax_conf  = fig.add_subplot(gs[0,1])

    fig.text(0.5,0.95,"Genetic Algorithm — N-Queens Problem",
             ha="center",fontsize=14,fontweight="bold",color=ACCENT,fontfamily="monospace")

    sl_n   = fig.add_axes([0.06,0.09,0.16,0.025])
    sl_pop = fig.add_axes([0.06,0.05,0.16,0.025])
    sl_gen = fig.add_axes([0.33,0.09,0.16,0.025])
    sl_mut = fig.add_axes([0.33,0.05,0.16,0.025])
    tb_n   = fig.add_axes([0.235,0.086,0.065,0.035])
    tb_pop = fig.add_axes([0.235,0.046,0.065,0.035])
    tb_gen = fig.add_axes([0.505,0.086,0.065,0.035])
    tb_mut = fig.add_axes([0.505,0.046,0.065,0.035])

    sln  = Slider(sl_n,  "N Queens", 4,16,  valinit=8,  valstep=1,  color=ACCENT)
    slp  = Slider(sl_pop,"Pop",      20,200, valinit=100,valstep=10, color=ACCENT)
    slg  = Slider(sl_gen,"Gens",     50,500, valinit=200,valstep=50, color=RED)
    slm  = Slider(sl_mut,"Mut",       0,0.2, valinit=0.01,           color="#ffd93d")
    for sl in [sln,slp,slg,slm]:
        sl.label.set_color("#aaaaaa")
        sl.valtext.set_visible(False)
        sl.valtext.set_text("")
        sl.valtext.set_alpha(0.0)

    tbn   = TextBox(tb_n,   "", initial="8")
    tbp   = TextBox(tb_pop, "", initial="100")
    tbg   = TextBox(tb_gen, "", initial="200")
    tbm   = TextBox(tb_mut, "", initial="0.010")
    for tb in [tbn, tbp, tbg, tbm]:
        tb.ax.set_facecolor("#1a1a1a")
        tb.label.set_color("#aaaaaa")
        tb.text_disp.set_color(ACCENT)

    fig.text(0.06,0.125,"Type values in boxes or drag sliders",fontsize=8,color="#888888")

    btn_ax = fig.add_axes([0.82,0.05,0.10,0.06])
    btn    = Button(btn_ax,"▶  RUN",color="#1a1a1a",hovercolor=ACCENT)
    btn.label.set_color(ACCENT); btn.label.set_fontfamily("monospace")

    status_txt = fig.text(0.5,0.91,"",ha="center",fontsize=9,
                          color="#888888",fontfamily="monospace")

    state={"anim":None, "syncing":False, "launching":False}

    def _snap(value, step, lo, hi):
        value = max(lo, min(hi, value))
        return round((value - lo) / step) * step + lo

    def _sync_text(tb, value, formatter):
        txt = formatter(value)
        if tb.text != txt:
            state["syncing"] = True
            tb.set_val(txt)
            state["syncing"] = False

    def _bind_textbox(tb, slider, cast, lo, hi, formatter, step=None):
        def _on_submit(text):
            if state["syncing"]:
                return
            try:
                val = cast(text.strip())
            except Exception:
                val = slider.val
            if step is not None:
                val = _snap(float(val), step, lo, hi)
            val = max(lo, min(hi, val))
            if cast is int:
                val = int(round(val))

            state["syncing"] = True
            slider.set_val(val)
            tb.set_val(formatter(val))
            state["syncing"] = False
            launch(None)

        tb.on_submit(_on_submit)
        slider.on_changed(lambda v: _sync_text(tb, v, formatter))

    _bind_textbox(tbn, sln, int,   4,  16,  lambda v: f"{int(round(v))}", step=1)
    _bind_textbox(tbp, slp, int,  20, 200,  lambda v: f"{int(round(v))}", step=10)
    _bind_textbox(tbg, slg, int,  50, 500,  lambda v: f"{int(round(v))}", step=50)
    _bind_textbox(tbm, slm, float, 0, 0.2,  lambda v: f"{float(v):.3f}")

    def launch(_):
        if state["launching"]:
            return
        state["launching"] = True

        try:
            prev_anim = state.get("anim")
            if prev_anim is not None:
                event_source = getattr(prev_anim, "event_source", None)
                if event_source is not None:
                    event_source.stop()
            state["anim"] = None

            n    = int(sln.val); pop=int(slp.val)
            gens = int(slg.val); mut=slm.val
            sols,confs = run_nqueens(n,pop,gens,mut)
            actual_gens = len(sols)

            for ax in [ax_board,ax_conf]:
                ax.clear(); ax.tick_params(labelsize=7)

            ax_conf.set_title("Conflicts per Generation",fontsize=9,color="#cccccc",pad=6)
            ax_conf.set_xlabel("Generation",fontsize=8); ax_conf.set_ylabel("Conflicts",fontsize=8)
            ax_conf.set_xlim(0,actual_gens); ax_conf.set_ylim(-0.2,max(confs,default=0)+1)
            ax_conf.grid(True,alpha=0.3)

            ax_board.set_title(f"{n}×{n} Chessboard",fontsize=9,color="#cccccc",pad=6)
            ax_board.set_xlim(0,n); ax_board.set_ylim(0,n)
            ax_board.set_xticks([]); ax_board.set_yticks([])
            ax_board.set_aspect("equal")

            # draw static board
            for r in range(n):
                for c in range(n):
                    clr = "#1e1e1e" if (r+c)%2==0 else "#2a2a2a"
                    ax_board.add_patch(mpatches.Rectangle((c,r),1,1,facecolor=clr,edgecolor="#333333",lw=0.5))

            queen_texts = []
            x_marks = []
            queen_size = max(14, int(260 / n))
            for _ in range(n):
                txt = ax_board.text(0.5,0.5,"♛",ha="center",va="center",
                                    fontsize=queen_size,fontweight="bold",
                                    color=ACCENT,fontfamily="DejaVu Sans",zorder=6)
                queen_texts.append(txt)
                x = ax_board.text(0.5,0.5,"",ha="center",va="center",
                                  fontsize=max(12, queen_size - 2),fontweight="bold",
                                  color=DARK_RED,fontfamily="DejaVu Sans",zorder=7)
                x_marks.append(x)

            conf_line, = ax_conf.plot([],[],color=ACCENT,lw=2)
            conf_dot,  = ax_conf.plot([],[],">",color=RED,ms=8)
            title_text = ax_board.set_title("",fontsize=9,color="#cccccc",pad=6)
            status_txt.set_text("Preparing run...")
            status_txt.set_color("#888888")

            def animate(frame):
                sol  = sols[frame]
                conf = confs[frame]
                solved = conf==0

                conflict_cols = set()
                for i in range(n):
                    for j in range(i + 1, n):
                        if abs(sol[i] - sol[j]) == abs(i - j):
                            conflict_cols.add(i)
                            conflict_cols.add(j)

                for col,row in enumerate(sol):
                    queen_texts[col].set_position((col+0.5, row+0.5))
                    queen_texts[col].set_color(GREEN if solved else
                                               (RED if conf>0 else ACCENT))
                    x_marks[col].set_position((col+0.5, row+0.5))
                    x_marks[col].set_text("✕" if (not solved and col in conflict_cols) else "")

                conf_line.set_data(range(frame+1),confs[:frame+1])
                conf_dot.set_data([frame],[conf])

                title_text.set_text(
                    f"Generation {frame+1}/{actual_gens}  |  Conflicts: {conf}"
                    + ("  ✓ SOLVED!" if solved else ""))
                title_text.set_color(GREEN if solved else "#cccccc")
                status_txt.set_text("✓ OPTIMAL SOLUTION FOUND!" if solved else
                                    f"Searching...  conflicts={conf}")
                status_txt.set_color(GREEN if solved else "#888888")
                return *queen_texts, *x_marks, conf_line, conf_dot

            anim = animation.FuncAnimation(fig,animate,frames=actual_gens,
                                           interval=220,blit=False,repeat=False)
            state["anim"]=anim
            fig.canvas.draw_idle()
        finally:
            state["launching"] = False

    btn.on_clicked(launch)
    launch(None)
    plt.show()

if __name__ == "__main__":
    main()
