"""
Algorithm 1: Genetic Algorithm — Function Optimization
Maximize f(x) = x·sin(10πx) + 1  on [-1, 2]

Animated: watch the population evolve generation by generation.
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.widgets import Button, Slider
from matplotlib.patches import Wedge, Circle
import matplotlib.animation as animation

# ── Style ────────────────────────────────────────────────────────────────────
plt.rcParams.update({
    "figure.facecolor":  "#0d0d0d",
    "axes.facecolor":    "#141414",
    "axes.edgecolor":    "#2a2a2a",
    "axes.labelcolor":   "#aaaaaa",
    "xtick.color":       "#555555",
    "ytick.color":       "#555555",
    "text.color":        "#f0f0f0",
    "grid.color":        "#1e1e1e",
    "grid.linestyle":    "-",
    "lines.linewidth":   1.8,
    "font.family":       "monospace",
})

ACCENT   = "#00d4aa"
ACCENT2  = "#ff6b6b"
PALE     = "#1e3a35"

# ── GA parameters ─────────────────────────────────────────────────────────────
X_MIN, X_MAX  = -1.0, 2.0
POP_SIZE      = 40
GENERATIONS   = 100
CROSSOVER_PROB= 0.9
MUTATION_PROB = 0.2
MUTATION_STD  = 0.1


def fitness_function(x):
    return x * np.sin(10 * np.pi * x) + 1


def tournament_selection(pop, fit, k=3):
    out = []
    for _ in range(len(pop)):
        idx = np.random.choice(len(pop), k, replace=False)
        out.append(pop[idx[np.argmax(fit[idx])]])
    return np.array(out)


def arithmetic_crossover(p1, p2):
    a = np.random.rand()
    return a*p1+(1-a)*p2, a*p2+(1-a)*p1


def mutate(x):
    if np.random.rand() < MUTATION_PROB:
        x += np.random.normal(0, MUTATION_STD)
    return np.clip(x, X_MIN, X_MAX)


def run_ga(pop_size=POP_SIZE, gens=GENERATIONS,
           cross_prob=CROSSOVER_PROB, mut_prob=MUTATION_PROB,
           mut_std=MUTATION_STD):
    np.random.seed(42)
    pop = np.random.uniform(X_MIN, X_MAX, pop_size)
    history_pop, best_hist, mean_hist = [], [], []

    for _ in range(gens):
        fit = fitness_function(pop)
        best_hist.append(float(np.max(fit)))
        mean_hist.append(float(np.mean(fit)))
        history_pop.append(pop.copy())

        parents = tournament_selection(pop, fit)
        offspring = []
        np.random.shuffle(parents)
        for i in range(0, pop_size, 2):
            if np.random.rand() < cross_prob:
                c1, c2 = arithmetic_crossover(parents[i], parents[i+1])
            else:
                c1, c2 = parents[i], parents[i+1]
            offspring.extend([mutate(c1), mutate(c2)])
        pop = np.array(offspring[:pop_size])

    return history_pop, best_hist, mean_hist


# ── UI ────────────────────────────────────────────────────────────────────────
def main():
    fig = plt.figure(figsize=(14, 8), facecolor="#0d0d0d")
    fig.canvas.manager.set_window_title("GA — Function Optimization")

    gs = gridspec.GridSpec(2, 2, figure=fig,
                           left=0.07, right=0.96,
                           top=0.84, bottom=0.18,
                           hspace=0.45, wspace=0.35)

    ax_func  = fig.add_subplot(gs[0, :])   # function + population
    ax_best  = fig.add_subplot(gs[1, 0])   # best fitness
    ax_mean  = fig.add_subplot(gs[1, 1])   # roulette wheel selection

    # Title
    fig.text(0.5, 0.95, "Genetic Algorithm — Function Optimization",
             ha="center", va="top", fontsize=14, fontweight="bold",
             color=ACCENT, fontfamily="monospace")
    fig.text(0.5, 0.915, "f(x) = x · sin(10πx) + 1    maximize on x ∈ [-1, 2]",
             ha="center", va="top", fontsize=9, color="#888888",
             fontfamily="monospace")

    x_range = np.linspace(X_MIN, X_MAX, 600)
    y_range = fitness_function(x_range)

    # sliders axes
    ax_pop  = fig.add_axes([0.10, 0.08, 0.22, 0.025])
    ax_gen  = fig.add_axes([0.10, 0.04, 0.22, 0.025])
    ax_mut  = fig.add_axes([0.42, 0.08, 0.22, 0.025])
    ax_mstd = fig.add_axes([0.42, 0.04, 0.22, 0.025])

    sl_pop  = Slider(ax_pop,  "Pop",     10, 100, valinit=POP_SIZE,  valstep=5,   color=ACCENT)
    sl_gen  = Slider(ax_gen,  "Gens",    20, 200, valinit=GENERATIONS, valstep=10, color=ACCENT)
    sl_mut  = Slider(ax_mut,  "Mut p",   0.0, 0.9, valinit=MUTATION_PROB,          color=ACCENT2)
    sl_mstd = Slider(ax_mstd, "Mut σ",  0.01, 0.5, valinit=MUTATION_STD,           color=ACCENT2)

    for sl in [sl_pop, sl_gen, sl_mut, sl_mstd]:
        sl.label.set_color("#aaaaaa")
        sl.valtext.set_color(ACCENT)

    btn_ax  = fig.add_axes([0.76, 0.04, 0.10, 0.06])
    btn     = Button(btn_ax, "▶  RUN", color="#1a1a1a", hovercolor=ACCENT)
    btn.label.set_color(ACCENT)
    btn.label.set_fontfamily("monospace")
    btn.label.set_fontsize(9)

    state = {"anim": None, "running": False}

    # Place wheel explanation in the empty gap between bottom plots.
    info_help = fig.text(
        0.54, 0.47,
        "Color meaning:\n"
        "Green = higher selection chance\n"
        "Yellow = medium chance\n"
        "Red = lower selection chance\n"
        "Slice size = probability\n"
        "Red edge + pointer = selected",
        ha="left", va="top", fontsize=7, color="#bbbbbb", fontfamily="monospace",
        bbox=dict(facecolor="#111111", edgecolor="#2a2a2a", alpha=0.85, boxstyle="round,pad=0.28"),
    )
    info_top = fig.text(
        0.54, 0.30, "",
        ha="left", va="top", fontsize=7, color="#9fd7ae", fontfamily="monospace",
        bbox=dict(facecolor="#111111", edgecolor="#2a2a2a", alpha=0.75, boxstyle="round,pad=0.2"),
    )

    def setup_axes():
        for ax in [ax_func, ax_best, ax_mean]:
            ax.clear()
            ax.grid(True, alpha=0.3)
            ax.tick_params(labelsize=7)

        ax_func.plot(x_range, y_range, color=ACCENT, lw=1.5, alpha=0.8, label="f(x)")
        ax_func.set_title("Population on Fitness Landscape", fontsize=9, color="#cccccc", pad=6)
        ax_func.set_xlabel("x", fontsize=8)
        ax_func.set_ylabel("f(x)", fontsize=8)
        ax_func.legend(fontsize=7, facecolor="#1a1a1a", edgecolor="#2a2a2a")

        ax_best.set_title("Best Fitness / Generation", fontsize=9, color="#cccccc", pad=6)
        ax_best.set_xlabel("Generation", fontsize=8)
        ax_best.set_ylabel("Best f(x)", fontsize=8)

        ax_mean.set_title("Roulette Wheel Selection", fontsize=9, color="#cccccc", pad=6)
        ax_mean.set_aspect("equal")
        ax_mean.set_xlim(-1.2, 1.2)
        ax_mean.set_ylim(-1.2, 1.2)
        ax_mean.set_xticks([])
        ax_mean.set_yticks([])

    scatter    = [None]
    best_line  = [None]
    gen_label  = [None]

    def launch(_):
        if state["anim"] is not None:
            event_src = getattr(state["anim"], "event_source", None)
            if event_src is not None:
                event_src.stop()

        pop_size  = int(sl_pop.val)
        gens      = int(sl_gen.val)
        mut_prob  = sl_mut.val
        mut_std   = sl_mstd.val

        hist_pop, best_hist, mean_hist = run_ga(
            pop_size, gens, CROSSOVER_PROB, mut_prob, mut_std)

        setup_axes()

        sc = ax_func.scatter([], [], c=ACCENT2, s=60, zorder=5,
                             edgecolors="#0d0d0d", linewidths=0.6, alpha=0.9)
        bl, = ax_best.plot([], [], color=ACCENT,  lw=2)
        gl  = ax_func.text(0.02, 0.96, "", transform=ax_func.transAxes,
                           fontsize=8, color=ACCENT, va="top", fontfamily="monospace")

        scatter[0]   = sc
        best_line[0] = bl
        gen_label[0] = gl

        def draw_roulette_wheel(probs, selected_idx):
            ax_mean.clear()
            ax_mean.set_title("Roulette Wheel Selection", fontsize=9, color="#cccccc", pad=6)
            ax_mean.set_aspect("equal")
            ax_mean.set_xlim(-1.35, 1.05)
            ax_mean.set_ylim(-1.2, 1.2)
            ax_mean.set_xticks([])
            ax_mean.set_yticks([])
            ax_mean.grid(False)

            # Color encodes probability: red (low) -> yellow (mid) -> green (high)
            p_min = float(np.min(probs))
            p_rng = float(np.max(probs) - p_min)
            p_norm = (probs - p_min) / (p_rng + 1e-12)
            wheel_colors = plt.cm.RdYlGn(p_norm)

            start_angle = 90.0
            selected_mid = 90.0
            center_x = -0.15
            for i, p in enumerate(probs):
                end_angle = start_angle - (p * 360.0)
                wedge = Wedge(
                    center=(center_x, 0),
                    r=1.0,
                    theta1=end_angle,
                    theta2=start_angle,
                    width=0.42,
                    facecolor=wheel_colors[i],
                    edgecolor="#111111",
                    linewidth=1.0,
                    alpha=0.95,
                )
                if i == selected_idx:
                    wedge.set_edgecolor(ACCENT2)
                    wedge.set_linewidth(2.0)
                    selected_mid = (start_angle + end_angle) / 2.0
                ax_mean.add_patch(wedge)
                start_angle = end_angle

            ax_mean.add_patch(Circle((center_x, 0), 0.56, facecolor="#0d0d0d", edgecolor="#2a2a2a", linewidth=1.2))
            ax_mean.add_patch(Circle((center_x, 0), 0.05, facecolor=ACCENT2, edgecolor="#111111", linewidth=0.8))

            ang = np.deg2rad(selected_mid)
            ax_mean.plot([center_x, center_x + 1.05 * np.cos(ang)], [0, 1.05 * np.sin(ang)], color=ACCENT2, lw=2.2)

            top_k = min(4, len(probs))
            top_idx = np.argsort(probs)[-top_k:][::-1]
            top_lines = ["Top probabilities:"]
            for idx in top_idx:
                top_lines.append(f"#{int(idx):02d}  p={probs[int(idx)]:.3f}")
            info_top.set_text("\n".join(top_lines))

            ax_mean.text(0.5, -0.10,
                         f"Selected: #{selected_idx}  p={probs[selected_idx]:.3f}",
                         transform=ax_mean.transAxes, fontsize=8,
                         color=ACCENT2, ha="center", fontfamily="monospace")

        def animate(frame):
            pop = hist_pop[frame]
            fit = fitness_function(pop)

            sc.set_offsets(np.c_[pop, fit])

            bl.set_data(range(frame+1), best_hist[:frame+1])

            # Roulette-wheel probabilities (shifted to be strictly positive)
            shifted = fit - np.min(fit) + 1e-9
            probs = shifted / np.sum(shifted)
            selected_idx = int(np.random.choice(len(pop), p=probs))
            draw_roulette_wheel(probs, selected_idx)

            ax_best.set_xlim(0, gens)
            ax_best.set_ylim(min(best_hist)-0.1, max(best_hist)+0.2)

            gl.set_text(f"Gen {frame+1:>3}/{gens}  |  best={best_hist[frame]:.4f}")

            best_x = pop[np.argmax(fit)]
            best_y = np.max(fit)
            ax_func.set_title(
                f"Population on Fitness Landscape  —  best x={best_x:.4f}  f={best_y:.4f}",
                fontsize=9, color="#cccccc", pad=6)

            return sc, bl, gl

        anim = animation.FuncAnimation(
            fig, animate, frames=gens,
            interval=60, blit=False, repeat=False)
        state["anim"] = anim
        fig.canvas.draw_idle()

    btn.on_clicked(launch)
    setup_axes()
    launch(None)
    plt.show()


if __name__ == "__main__":
    main()
