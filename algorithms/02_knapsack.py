"""
Algorithm 2: Knapsack Problem — Genetic Algorithm
Animated step-by-step visualization with chromosome display.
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
ACCENT = "#ff6b6b"
GREEN  = "#6bcb77"
GOLD   = "#ffd93d"

DEFAULT_ITEMS   = ["Laptop","Camera","Headphones","Book","Shoes","Tent","Phone","Watch","Jacket","Tablet"]
DEFAULT_VALUES  = [150, 90, 50, 20, 40, 80, 100, 60, 70, 110]
DEFAULT_WEIGHTS = [10,   7,  4,  2,  5,  9,   3,  2,  4,   6]
DEFAULT_CAPACITY= 20
DEFAULT_ITEMS_STR   = ",".join(DEFAULT_ITEMS)
DEFAULT_VALUES_STR  = ",".join(str(v) for v in DEFAULT_VALUES)
DEFAULT_WEIGHTS_STR = ",".join(str(w) for w in DEFAULT_WEIGHTS)
DEFAULT_CAPACITY_STR = str(DEFAULT_CAPACITY)
DEFAULT_CAPACITY_STR = str(DEFAULT_CAPACITY)


def run_knapsack(items, values, weights, capacity,
                 pop_size=30, generations=50, mutation_rate=0.1):
    n = len(items)
    random.seed(42)

    def fitness(chrom):
        tv, tw = 0, 0
        for i, bit in enumerate(chrom):
            if bit:
                tv += values[i]; tw += weights[i]
        return tv if tw <= capacity else 0

    pop = [[random.randint(0,1) for _ in range(n)] for _ in range(pop_size)]
    history, best_chroms = [], []

    for _ in range(generations):
        fits = [fitness(c) for c in pop]
        best_idx = int(np.argmax(fits))
        history.append(fits[best_idx])
        best_chroms.append(pop[best_idx][:])

        total = sum(fits) or 1
        probs = [f/total for f in fits]

        new_pop = []
        for _ in range(pop_size):
            p1 = random.choices(pop, probs)[0]
            p2 = random.choices(pop, probs)[0]
            pt = random.randint(1, n-1)
            child = p1[:pt] + p2[pt:]
            child = [1-b if random.random()<mutation_rate else b for b in child]
            new_pop.append(child)
        pop = new_pop

    fits = [fitness(c) for c in pop]
    best = pop[int(np.argmax(fits))]
    return history, best_chroms, best, fitness(best)


def main():
    fig = plt.figure(figsize=(15, 9), facecolor="#0d0d0d")
    fig.canvas.manager.set_window_title("GA — Knapsack Problem")

    gs = gridspec.GridSpec(1, 2, figure=fig,
                           left=0.06, right=0.94, top=0.84, bottom=0.28,
                           hspace=0.3, wspace=0.35)

    ax_items = fig.add_subplot(gs[0, 0])
    ax_chrom = fig.add_subplot(gs[0, 1])

    status_txt = fig.text(0.5, 0.955, "", ha="center", fontsize=10, color=GOLD, fontweight="bold")
    fig.text(0.5, 0.915, "Genetic Algorithm — 0/1 Knapsack Problem",
             ha="center", fontsize=15, fontweight="bold", color=ACCENT, fontfamily="monospace")

    # Text input boxes for items, weights, values — BOTTOM CONTROL PANEL
    tb_items_ax = fig.add_axes([0.05, 0.145, 0.24, 0.035])
    tb_wts_ax   = fig.add_axes([0.05, 0.095, 0.24, 0.035])
    tb_vals_ax  = fig.add_axes([0.05, 0.045, 0.24, 0.035])

    tb_items = TextBox(tb_items_ax, "Items:", initial=DEFAULT_ITEMS_STR)
    tb_wts   = TextBox(tb_wts_ax,   "Weights:", initial=DEFAULT_WEIGHTS_STR)
    tb_vals  = TextBox(tb_vals_ax,  "Values:", initial=DEFAULT_VALUES_STR)

    for tb in [tb_items, tb_wts, tb_vals]:
        tb.label.set_color("#999999")
        tb.label.set_fontsize(8)
        tb.text_disp.set_color("#000000")
        tb.text_disp.set_fontsize(8)
        tb.ax.set_facecolor("#f6f6f6")

    fig.text(0.05, 0.185, "Comma-separated values (e.g., item1,item2 or 10,20)", 
             fontsize=7, color="#666666")

    # Sliders — repositioned to right of inputs
    sl_axes = {
        "pop":  fig.add_axes([0.38, 0.145, 0.14, 0.028]),
        "gen":  fig.add_axes([0.38, 0.095, 0.14, 0.028]),
        "cap":  fig.add_axes([0.56, 0.145, 0.10, 0.028]),
        "mut":  fig.add_axes([0.56, 0.095, 0.10, 0.028]),
    }
    sl_pop = Slider(sl_axes["pop"], "Pop",  10, 100, valinit=30,  valstep=5,  color=ACCENT)
    sl_gen = Slider(sl_axes["gen"], "Gens", 10, 200, valinit=50,  valstep=10, color=ACCENT)
    sl_mut = Slider(sl_axes["mut"], "Mut",  0.0, 0.5, valinit=0.1,           color=GOLD)
    sl_cap = Slider(sl_axes["cap"], "Cap",  5, 50,  valinit=DEFAULT_CAPACITY, valstep=1, color=GREEN)

    for sl in [sl_pop, sl_gen, sl_mut, sl_cap]:
        sl.label.set_color("#999999")
        sl.label.set_fontsize(8)
        sl.valtext.set_visible(False)
        sl.valtext.set_alpha(0.0)

    state = {"anim": None, "items": DEFAULT_ITEMS, "values": DEFAULT_VALUES,
             "weights": DEFAULT_WEIGHTS, "capacity": DEFAULT_CAPACITY}

    def parse_items(text):
        try:
            items = [x.strip() for x in text.split(",") if x.strip()]
            return items or DEFAULT_ITEMS
        except:
            return DEFAULT_ITEMS

    def parse_numbers(text, default):
        try:
            vals = [float(x.strip()) for x in text.split(",") if x.strip()]
            return vals or default
        except:
            return default

    def update_items(_):
        state["items"] = parse_items(tb_items.text)
        state["weights"] = parse_numbers(tb_wts.text, DEFAULT_WEIGHTS)[:len(state["items"])]
        state["values"] = parse_numbers(tb_vals.text, DEFAULT_VALUES)[:len(state["items"])]
        if len(state["items"]) < len(DEFAULT_ITEMS):
            state["weights"] += DEFAULT_WEIGHTS[len(state["items"]):]
            state["values"] += DEFAULT_VALUES[len(state["items"]):]

    tb_items.on_submit(update_items)
    tb_wts.on_submit(update_items)
    tb_vals.on_submit(update_items)

    btn_ax = fig.add_axes([0.80, 0.08, 0.15, 0.065])
    btn    = Button(btn_ax, "▶  RUN", color="#1a1a1a", hovercolor=ACCENT)
    btn.label.set_color(ACCENT)
    btn.label.set_fontfamily("monospace")
    btn.label.set_fontsize(11)
    btn.label.set_fontweight("bold")

    def launch(_):
        if state["anim"]:
            event_src = getattr(state["anim"], "event_source", None)
            if event_src is not None:
                event_src.stop()
        state["anim"] = None

        update_items(None)
        # read capacity directly from slider (no textbox exists anymore)
        try:
            state["capacity"] = int(sl_cap.val)
        except:
            state["capacity"] = DEFAULT_CAPACITY

        cap   = state["capacity"]
        gens  = int(sl_gen.val)
        pop   = int(sl_pop.val)
        mut   = sl_mut.val
        items = state["items"]
        vals  = state["values"][:len(items)]
        wts   = state["weights"][:len(items)]

        history, best_chroms, final_best, final_val = run_knapsack(
            items, vals, wts, cap, pop, gens, mut)

        # Setup axes
        for ax in [ax_items, ax_chrom]:
            ax.clear(); ax.grid(True, alpha=0.3)

        ax_items.set_title("Item Values vs Weights", fontsize=11, color="#cccccc", pad=8, fontweight="bold")
        sc = ax_items.scatter(wts, vals, c=[ACCENT if b else "#333333" for b in final_best],
                      s=120, edgecolors="#0d0d0d", zorder=5)
        for i,(w,v,nm) in enumerate(zip(wts,vals,items)):
            ax_items.annotate(nm[:4], (w,v), fontsize=7, color="#aaaaaa",
                              xytext=(5,5), textcoords="offset points")
        ax_items.set_xlabel("Weight", fontsize=9, fontweight="bold"); ax_items.set_ylabel("Value", fontsize=9, fontweight="bold")
        ax_items.tick_params(labelsize=8)

        ax_chrom.set_title("Chromosome (Best Individual per Generation)",
                           fontsize=11, color="#cccccc", pad=8, fontweight="bold")
        ax_chrom.set_xlim(-0.5, len(items)-0.5)
        ax_chrom.set_ylim(-0.3, 1.3)
        ax_chrom.set_xticks(range(len(items)))
        ax_chrom.set_xticklabels(items, rotation=35, ha="right", fontsize=8)
        ax_chrom.set_yticks([0,1]); ax_chrom.set_yticklabels(["OUT","IN"], fontsize=8)
        ax_chrom.tick_params(labelsize=8)

        bars      = ax_chrom.bar(range(len(items)), [0]*len(items),
                     color="#2a2a2a", edgecolor="#444444", width=0.7)

        def animate(frame):
            chrom = best_chroms[frame]
            # update scatter colors to reflect current chromosome selection
            try:
                cols = [ACCENT if b else "#333333" for b in chrom]
                sc.set_facecolor(cols)
                sc.set_edgecolors(["#0d0d0d"] * len(cols))
            except Exception:
                pass
            for bar, bit in zip(bars, chrom):
                bar.set_height(bit)
                bar.set_color(GREEN if bit else "#1e1e1e")
                bar.set_edgecolor(ACCENT if bit else "#2a2a2a")
            tw = sum(wts[i] for i,b in enumerate(chrom) if b)
            status_txt.set_text(
                f"Gen {frame+1:>3}/{gens}  |  Value: {history[frame]}  |  Weight: {tw}/{cap}  |  Items: {sum(chrom)}/{len(items)}")
            return *bars, status_txt

        anim = animation.FuncAnimation(fig, animate, frames=gens,
                                       interval=80, blit=False, repeat=False)
        state["anim"] = anim
        fig.canvas.draw_idle()

    btn.on_clicked(launch)
    launch(None)
    plt.show()

if __name__ == "__main__":
    main()
