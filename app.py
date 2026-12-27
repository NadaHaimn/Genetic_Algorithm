"""Streamlit Web Visualizer for the 10-Algorithm Genetic Algorithm & Optimization Suite.

Reuses the existing solver functions inside `algorithms/01_*.py` .. `algorithms/10_*.py`
without modifying the desktop Tkinter launcher (`main.py`).
"""

from pathlib import Path
import importlib.util
import time

import matplotlib

matplotlib.use("Agg")  # Headless backend for Streamlit Cloud

import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import streamlit as st
from sklearn.datasets import load_breast_cancer, load_wine

BASE_DIR = Path(__file__).resolve().parent
ALG_DIR = BASE_DIR / "algorithms"

ALGORITHMS = [
    ("01", "Genetic Algorithm (Function Optimization)", "01_genetic_algorithm.py", "#00d4aa"),
    ("02", "Knapsack Problem", "02_knapsack.py", "#ff6b6b"),
    ("03", "Genotype & Phenotype", "03_genotype_phenotype.py", "#ffd93d"),
    ("04", "TSP — Travelling Salesman", "04_tsp.py", "#6bcb77"),
    ("05", "VRP — Vehicle Routing", "05_vrp.py", "#4d96ff"),
    ("06", "N-Queens Problem", "06_nqueens.py", "#c77dff"),
    ("07", "Nurse Scheduling", "07_nurse_scheduling.py", "#ff9a3c"),
    ("08", "Graph Coloring", "08_graph_coloring.py", "#00b4d8"),
    ("09", "Feature Selection (ML)", "09_feature_selection.py", "#ef476f"),
    ("10", "PSO — Particle Swarm Optimization", "10_pso.py", "#06d6a0"),
]

st.set_page_config(
    page_title="GA Visualizer — 10-Algorithm Suite",
    page_icon="🧬",
    layout="wide",
)

# Dark theme matching main.py (#0d0d0d / #141414)
st.markdown(
    """
    <style>
      .stApp { background-color: #0d0d0d; color: #f0f0f0; }
      section[data-testid="stSidebar"] { background-color: #141414; border-right: 1px solid #2a2a2a; }
      .alg-banner {
        background: #141414;
        border: 1px solid #2a2a2a;
        border-radius: 12px;
        padding: 1rem 1.25rem;
        margin-bottom: 1rem;
      }
      .alg-banner h2 { margin: 0; font-size: 1.45rem; }
      .alg-banner p { margin: 0.25rem 0 0; color: #9ca3af; font-size: 0.92rem; }
    </style>
    """,
    unsafe_allow_html=True,
)


def apply_dark_mpl():
    plt.rcParams.update(
        {
            "figure.facecolor": "#0d0d0d",
            "axes.facecolor": "#141414",
            "axes.edgecolor": "#2a2a2a",
            "axes.labelcolor": "#aaaaaa",
            "xtick.color": "#777777",
            "ytick.color": "#777777",
            "text.color": "#f0f0f0",
            "grid.color": "#1e1e1e",
            "font.family": "monospace",
        }
    )


@st.cache_resource
def load_alg_module(filename: str):
    path = ALG_DIR / filename
    if not path.exists():
        raise FileNotFoundError(
            f"Algorithm file not found at `{path}`. Make sure `app.py` is placed in the repo root next to `algorithms/`."
        )
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def animate_or_scrub(total_frames: int, render_fn, key_prefix: str):
    """Shared generation scrubber + optional Play Animation button."""
    c1, c2 = st.columns([4, 1])
    with c1:
        frame = st.slider(
            "Generation / Iteration",
            min_value=1,
            max_value=total_frames,
            value=total_frames,
            key=f"{key_prefix}_frame",
        )
    with c2:
        st.write("")
        play = st.button("▶ Play Animation", key=f"{key_prefix}_play", use_container_width=True)

    slot = st.empty()
    if play:
        step = max(1, total_frames // 25)
        frames_to_show = list(range(0, total_frames, step))
        if frames_to_show[-1] != total_frames - 1:
            frames_to_show.append(total_frames - 1)
        for idx in frames_to_show:
            fig = render_fn(idx)
            slot.pyplot(fig)
            plt.close(fig)
            time.sleep(0.06)
    else:
        fig = render_fn(frame - 1)
        slot.pyplot(fig)
        plt.close(fig)


# ── Sidebar Navigation ───────────────────────────────────────────────────────
st.sidebar.title("🧬 GA Visualizer")
st.sidebar.caption("10 Optimization & Evolutionary Algorithms")

labels = [f"{num}. {name}" for num, name, _, _ in ALGORITHMS]
selected_label = st.sidebar.radio("Choose Algorithm", labels)
selected_idx = labels.index(selected_label)
alg_num, alg_name, alg_file, ACCENT = ALGORITHMS[selected_idx]

st.markdown(
    f"""
    <div class="alg-banner" style="border-left: 4px solid {ACCENT};">
      <h2 style="color: {ACCENT};">{alg_num}. {alg_name}</h2>
      <p>Adjust parameters in the sidebar, scrub any generation, or click <b>▶ Play Animation</b>.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

apply_dark_mpl()
mod = load_alg_module(alg_file)

# ── 01: Genetic Algorithm (Function Optimization) ────────────────────────────
if alg_num == "01":
    pop_size = st.sidebar.slider("Population Size", 10, 120, 40, 5)
    gens = st.sidebar.slider("Generations", 10, 100, 40, 5)
    cross_prob = st.sidebar.slider("Crossover Probability", 0.1, 1.0, 0.8, 0.05)
    mut_prob = st.sidebar.slider("Mutation Probability", 0.01, 0.5, 0.15, 0.01)
    mut_std = st.sidebar.slider("Mutation Std Dev", 0.01, 0.5, 0.1, 0.01)

    @st.cache_data
    def solve_01(p, g, cp, mp, ms):
        np.random.seed(42)
        return mod.run_ga(p, g, cp, mp, ms)

    history_pop, best_hist, mean_hist = solve_01(pop_size, gens, cross_prob, mut_prob, mut_std)
    m1, m2, m3 = st.columns(3)
    m1.metric("Best Fitness", f"{best_hist[-1]:.4f}")
    m2.metric("Mean Fitness (Final)", f"{mean_hist[-1]:.4f}")
    m3.metric("Best x", f"{history_pop[-1][int(np.argmax(mod.fitness_function(history_pop[-1])))]:.4f}")

    xs = np.linspace(-1.0, 2.0, 500)
    ys = mod.fitness_function(xs)

    def render_01(idx: int):
        pop = history_pop[idx]
        fit = mod.fitness_function(pop)
        bi = int(np.argmax(fit))
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.5))
        ax1.plot(xs, ys, color="#555555", lw=1.5, label="f(x) = x·sin(10πx)+1")
        ax1.scatter(pop, fit, color=ACCENT, s=36, alpha=0.85, label="Population")
        ax1.scatter([pop[bi]], [fit[bi]], color="#ffd93d", s=110, zorder=5, label="Best")
        ax1.set_title(f"Population — Gen {idx + 1}/{len(history_pop)}", color=ACCENT)
        ax1.set_xlabel("x")
        ax1.set_ylabel("f(x)")
        ax1.grid(True)
        ax1.legend(facecolor="#141414", edgecolor="#2a2a2a")

        ax2.plot(range(1, idx + 2), best_hist[: idx + 1], color=ACCENT, lw=2, label="Best Fitness")
        ax2.plot(range(1, idx + 2), mean_hist[: idx + 1], color="#ffd93d", lw=1.5, ls="--", label="Mean Fitness")
        ax2.set_xlim(1, len(history_pop))
        ax2.set_title("Fitness Convergence", color=ACCENT)
        ax2.set_xlabel("Generation")
        ax2.set_ylabel("Fitness")
        ax2.grid(True)
        ax2.legend(facecolor="#141414", edgecolor="#2a2a2a")
        fig.tight_layout()
        return fig

    animate_or_scrub(len(history_pop), render_01, "alg01")

# ── 02: Knapsack Problem ─────────────────────────────────────────────────────
elif alg_num == "02":
    capacity = st.sidebar.slider("Knapsack Capacity", 5, 50, mod.DEFAULT_CAPACITY, 1)
    pop_size = st.sidebar.slider("Population Size", 10, 120, 40, 5)
    gens = st.sidebar.slider("Generations", 10, 120, 50, 5)
    mut_rate = st.sidebar.slider("Mutation Rate", 0.01, 0.5, 0.1, 0.01)

    @st.cache_data
    def solve_02(cap, p, g, m):
        return mod.run_knapsack(
            mod.DEFAULT_ITEMS, mod.DEFAULT_VALUES, mod.DEFAULT_WEIGHTS, cap, p, g, m
        )

    history, best_chroms, best, best_fit = solve_02(capacity, pop_size, gens, mut_rate)
    chosen = [mod.DEFAULT_ITEMS[i] for i, b in enumerate(best) if b]
    used_w = sum(mod.DEFAULT_WEIGHTS[i] for i, b in enumerate(best) if b)

    m1, m2, m3 = st.columns(3)
    m1.metric("Best Value", f"{best_fit}")
    m2.metric("Weight Used", f"{used_w} / {capacity}")
    m3.metric("Items Packed", f"{len(chosen)} / {len(mod.DEFAULT_ITEMS)}")
    st.caption(f"**Selected Items:** {', '.join(chosen) if chosen else 'None'}")

    def render_02(idx: int):
        chrom = best_chroms[idx]
        colors = [ACCENT if b else "#2a2a2a" for b in chrom]
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.5))
        ax1.bar(mod.DEFAULT_ITEMS, mod.DEFAULT_VALUES, color=colors, edgecolor="#444444")
        ax1.set_title(f"Selected Items — Gen {idx + 1}/{len(history)}", color=ACCENT)
        ax1.set_ylabel("Value")
        ax1.tick_params(axis="x", rotation=40)
        ax1.grid(True, axis="y")

        ax2.plot(range(1, idx + 2), history[: idx + 1], color=ACCENT, lw=2)
        ax2.set_xlim(1, len(history))
        ax2.set_title("Value Convergence", color=ACCENT)
        ax2.set_xlabel("Generation")
        ax2.set_ylabel("Total Value")
        ax2.grid(True)
        fig.tight_layout()
        return fig

    animate_or_scrub(len(history), render_02, "alg02")

# ── 03: Genotype & Phenotype ─────────────────────────────────────────────────
elif alg_num == "03":
    mode = st.sidebar.radio("Encoding Mode", ["Integer ↔ Binary ↔ Gray", "Real Number ↔ Binary"])
    bits = st.sidebar.slider("Bit Length", 4, 16, 8, 1)

    if mode == "Integer ↔ Binary ↔ Gray":
        max_val = (2**bits) - 1
        val = st.sidebar.slider("Integer Value (Phenotype)", 0, max_val, min(42, max_val), 1)
        b_str = mod.integer_to_binary(val, bits)
        g_str = mod.binary_to_gray(b_str)
        decoded = mod.binary_to_integer(mod.gray_to_binary(g_str))

        c1, c2, c3 = st.columns(3)
        c1.metric("Phenotype (Integer)", str(val))
        c2.metric("Binary Genotype", b_str)
        c3.metric("Gray Code", g_str)

        fig, ax = plt.subplots(figsize=(10, 3.2))
        ax.set_xlim(-0.5, bits + 0.5)
        ax.set_ylim(-0.5, 2.5)
        ax.axis("off")
        for i, bit in enumerate(b_str):
            ax.add_patch(plt.Rectangle((i, 1.3), 0.85, 0.75, color=ACCENT if bit == "1" else "#222222"))
            ax.text(i + 0.425, 1.67, bit, ha="center", va="center", color="#0d0d0d" if bit == "1" else "#888888", fontsize=14, fontweight="bold")
        for i, bit in enumerate(g_str):
            ax.add_patch(plt.Rectangle((i, 0.2), 0.85, 0.75, color="#00d4aa" if bit == "1" else "#222222"))
            ax.text(i + 0.425, 0.57, bit, ha="center", va="center", color="#0d0d0d" if bit == "1" else "#888888", fontsize=14, fontweight="bold")
        ax.text(-0.4, 2.2, f"Binary (decoded = {decoded})", color=ACCENT, fontsize=11, fontweight="bold")
        ax.text(-0.4, 1.05, "Gray Code (single-bit neighbor transitions)", color="#00d4aa", fontsize=11, fontweight="bold")
        st.pyplot(fig)
        plt.close(fig)
    else:
        lo = st.sidebar.number_input("Range Min (a)", value=-5.0)
        hi = st.sidebar.number_input("Range Max (b)", value=5.0)
        if hi <= lo:
            st.error("Range Max must be greater than Range Min.")
            st.stop()
        x_val = st.sidebar.slider("Real Value x", float(lo), float(hi), float((lo + hi) / 2), 0.05)
        b_str = mod.real_to_binary(x_val, lo, hi, bits)
        approx = mod.binary_to_real(b_str, lo, hi)
        err = abs(x_val - approx)

        c1, c2, c3 = st.columns(3)
        c1.metric("Input Real x", f"{x_val:.4f}")
        c2.metric("Quantized Value", f"{approx:.4f}")
        c3.metric("Quantization Error", f"{err:.5f}")
        st.code(f"Binary Genotype ({bits} bits): {b_str}", language="text")

# ── 04: TSP — Travelling Salesman ────────────────────────────────────────────
elif alg_num == "04":
    n_cities = st.sidebar.slider("Number of Cities", 6, 30, 15, 1)
    pop_size = st.sidebar.slider("Population Size", 20, 150, 60, 10)
    gens = st.sidebar.slider("Generations", 20, 200, 80, 10)
    mut_rate = st.sidebar.slider("Mutation Rate", 0.01, 0.5, 0.15, 0.01)
    seed = st.sidebar.number_input("Random Seed", value=42, step=1)

    @st.cache_data
    def solve_04(nc, p, g, m, s):
        return mod.run_tsp(nc, p, g, m, int(s))

    coords, labels_c, history_tours, history_cost = solve_04(n_cities, pop_size, gens, mut_rate, seed)
    m1, m2, m3 = st.columns(3)
    m1.metric("Initial Distance", f"{history_cost[0]:.2f}")
    m2.metric("Best Distance", f"{history_cost[-1]:.2f}")
    m3.metric("Improvement", f"{(1 - history_cost[-1] / history_cost[0]) * 100:.1f}%")

    def render_04(idx: int):
        tour = history_tours[idx]
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.6))
        ordered = np.array([coords[i] for i in tour] + [coords[tour[0]]])
        ax1.plot(ordered[:, 0], ordered[:, 1], color=ACCENT, lw=1.8, alpha=0.85)
        ax1.scatter(coords[:, 0], coords[:, 1], color="#ffd93d", s=55, zorder=5)
        for i, lbl in enumerate(labels_c):
            ax1.text(coords[i, 0] + 0.15, coords[i, 1] + 0.15, lbl, color="#f0f0f0", fontsize=8)
        ax1.set_title(f"Best Tour — Gen {idx + 1}/{len(history_cost)} (dist={history_cost[idx]:.2f})", color=ACCENT)
        ax1.grid(True)

        ax2.plot(range(1, idx + 2), history_cost[: idx + 1], color=ACCENT, lw=2)
        ax2.set_xlim(1, len(history_cost))
        ax2.set_title("Tour Distance Convergence", color=ACCENT)
        ax2.set_xlabel("Generation")
        ax2.set_ylabel("Distance")
        ax2.grid(True)
        fig.tight_layout()
        return fig

    animate_or_scrub(len(history_cost), render_04, "alg04")

# ── 05: VRP — Vehicle Routing ────────────────────────────────────────────────
elif alg_num == "05":
    n_cust = st.sidebar.slider("Customers", 6, 30, 16, 1)
    n_veh = st.sidebar.slider("Vehicles", 2, 6, 3, 1)
    pop_size = st.sidebar.slider("Population Size", 20, 120, 50, 10)
    gens = st.sidebar.slider("Generations", 20, 150, 70, 10)
    mut_rate = st.sidebar.slider("Mutation Rate", 0.01, 0.5, 0.15, 0.01)
    seed = st.sidebar.number_input("Random Seed", value=42, step=1)

    @st.cache_data
    def solve_05(nc, nv, p, g, m, s):
        return mod.run_vrp(nc, nv, p, g, m, int(s))

    depot, customers, history_routes, history_dist = solve_05(n_cust, n_veh, pop_size, gens, mut_rate, seed)
    m1, m2, m3 = st.columns(3)
    m1.metric("Initial Total Distance", f"{history_dist[0]:.2f}")
    m2.metric("Best Total Distance", f"{history_dist[-1]:.2f}")
    m3.metric("Vehicles", str(n_veh))

    palette = ["#4d96ff", "#6bcb77", "#ff6b6b", "#ffd93d", "#c77dff", "#00d4aa"]

    def render_05(idx: int):
        routes = history_routes[idx]
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.6))
        for v_i, route in enumerate(routes):
            if not route:
                continue
            pts = np.vstack([depot, customers[route], depot])
            ax1.plot(pts[:, 0], pts[:, 1], color=palette[v_i % len(palette)], lw=2, label=f"Vehicle {v_i + 1}")
        ax1.scatter(customers[:, 0], customers[:, 1], color="#f0f0f0", s=45, zorder=5)
        ax1.scatter([depot[0]], [depot[1]], color="#ff6b6b", marker="s", s=130, zorder=6, label="Depot")
        ax1.set_title(f"Routes — Gen {idx + 1}/{len(history_dist)} (dist={history_dist[idx]:.2f})", color=ACCENT)
        ax1.grid(True)
        ax1.legend(facecolor="#141414", edgecolor="#2a2a2a", fontsize=8)

        ax2.plot(range(1, idx + 2), history_dist[: idx + 1], color=ACCENT, lw=2)
        ax2.set_xlim(1, len(history_dist))
        ax2.set_title("Total Distance Convergence", color=ACCENT)
        ax2.set_xlabel("Generation")
        ax2.set_ylabel("Distance")
        ax2.grid(True)
        fig.tight_layout()
        return fig

    animate_or_scrub(len(history_dist), render_05, "alg05")

# ── 06: N-Queens Problem ─────────────────────────────────────────────────────
elif alg_num == "06":
    n_q = st.sidebar.slider("Board Size (N)", 4, 14, 8, 1)
    pop_size = st.sidebar.slider("Population Size", 20, 150, 60, 10)
    gens = st.sidebar.slider("Generations", 20, 200, 100, 10)
    mut_rate = st.sidebar.slider("Mutation Rate", 0.05, 0.6, 0.2, 0.05)

    @st.cache_data
    def solve_06(n, p, g, m):
        return mod.run_nqueens(n, p, g, m)

    history_sol, history_conf = solve_06(n_q, pop_size, gens, mut_rate)
    m1, m2, m3 = st.columns(3)
    m1.metric("Board Size", f"{n_q} × {n_q}")
    m2.metric("Final Conflicts", str(history_conf[-1]))
    m3.metric("Status", "Solved ✔" if history_conf[-1] == 0 else "Near-Optimal")

    def render_06(idx: int):
        sol = history_sol[idx]
        board = np.indices((n_q, n_q)).sum(axis=0) % 2
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.6))
        ax1.imshow(board, cmap="gray", vmin=-0.5, vmax=2.5)
        for col, row in enumerate(sol):
            ax1.text(col, row, "♛", ha="center", va="center", color=ACCENT, fontsize=max(14, 180 // n_q))
        ax1.set_xticks(range(n_q))
        ax1.set_yticks(range(n_q))
        ax1.set_title(f"Board — Gen {idx + 1}/{len(history_conf)} (conflicts={history_conf[idx]})", color=ACCENT)

        ax2.plot(range(1, idx + 2), history_conf[: idx + 1], color=ACCENT, lw=2)
        ax2.set_xlim(1, len(history_conf))
        ax2.set_title("Conflict Reduction", color=ACCENT)
        ax2.set_xlabel("Generation")
        ax2.set_ylabel("Attacking Pairs")
        ax2.grid(True)
        fig.tight_layout()
        return fig

    animate_or_scrub(len(history_conf), render_06, "alg06")

# ── 07: Nurse Scheduling ─────────────────────────────────────────────────────
elif alg_num == "07":
    num_nurses = st.sidebar.slider("Nurses", 4, 14, 8, 1)
    days = st.sidebar.slider("Days", 5, 14, 7, 1)
    max_shifts = st.sidebar.slider("Max Shifts / Nurse", 2, days, min(5, days), 1)
    pop_size = st.sidebar.slider("Population Size", 20, 120, 50, 10)
    gens = st.sidebar.slider("Generations", 20, 150, 60, 10)
    mut_rate = st.sidebar.slider("Mutation Rate", 0.01, 0.4, 0.1, 0.01)

    @st.cache_data
    def solve_07(nn, d, ms, p, g, m):
        return mod.run_nurse(nn, d, ms, p, g, m)

    history_sched, history_fit = solve_07(num_nurses, days, max_shifts, pop_size, gens, mut_rate)
    m1, m2, m3 = st.columns(3)
    m1.metric("Best Schedule Fitness", f"{history_fit[-1]:.2f}")
    m2.metric("Nurses", str(num_nurses))
    m3.metric("Days", str(days))

    def render_07(idx: int):
        sched = np.array(history_sched[idx])
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.6))
        ax1.imshow(sched, aspect="auto", cmap="YlOrRd", vmin=0, vmax=max(1, sched.max()))
        ax1.set_title(f"Schedule Matrix — Gen {idx + 1}/{len(history_fit)}", color=ACCENT)
        ax1.set_xlabel("Day")
        ax1.set_ylabel("Nurse")
        ax1.set_xticks(range(days))
        ax1.set_yticks(range(num_nurses))

        ax2.plot(range(1, idx + 2), history_fit[: idx + 1], color=ACCENT, lw=2)
        ax2.set_xlim(1, len(history_fit))
        ax2.set_title("Fitness Convergence", color=ACCENT)
        ax2.set_xlabel("Generation")
        ax2.set_ylabel("Fitness")
        ax2.grid(True)
        fig.tight_layout()
        return fig

    animate_or_scrub(len(history_fit), render_07, "alg07")

# ── 08: Graph Coloring ───────────────────────────────────────────────────────
elif alg_num == "08":
    n_nodes = st.sidebar.slider("Nodes", 6, 24, 12, 1)
    n_edges = st.sidebar.slider("Edges", n_nodes, min(60, n_nodes * (n_nodes - 1) // 2), min(22, n_nodes * 2), 1)
    n_colors = st.sidebar.slider("Colors", 2, 6, 4, 1)
    pop_size = st.sidebar.slider("Population Size", 20, 120, 50, 10)
    gens = st.sidebar.slider("Generations", 20, 150, 60, 10)
    mut_rate = st.sidebar.slider("Mutation Rate", 0.02, 0.5, 0.15, 0.01)
    seed = st.sidebar.number_input("Random Seed", value=42, step=1)

    @st.cache_data
    def solve_08(nn, ne, nc, p, g, m, s):
        G, pos, hist_sol, hist_conf = mod.run_graph_coloring(nn, ne, nc, p, g, m, int(s))
        return list(G.edges()), {k: tuple(v) for k, v in pos.items()}, hist_sol, hist_conf

    edges, pos, history_sol, history_conf = solve_08(n_nodes, n_edges, n_colors, pop_size, gens, mut_rate, seed)
    G = nx.Graph()
    G.add_nodes_from(range(n_nodes))
    G.add_edges_from(edges)

    m1, m2, m3 = st.columns(3)
    m1.metric("Final Edge Conflicts", str(history_conf[-1]))
    m2.metric("Colors Used", str(n_colors))
    m3.metric("Status", "Valid Coloring ✔" if history_conf[-1] == 0 else "Has Conflicts")

    color_map = ["#00b4d8", "#ff6b6b", "#6bcb77", "#ffd93d", "#c77dff", "#ff9a3c"]

    def render_08(idx: int):
        sol = history_sol[idx]
        node_colors = [color_map[c % len(color_map)] for c in sol]
        edge_colors = ["#ff4444" if sol[u] == sol[v] else "#3a3a3a" for u, v in G.edges()]
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.6))
        nx.draw(
            G,
            pos=pos,
            ax=ax1,
            node_color=node_colors,
            edge_color=edge_colors,
            with_labels=True,
            font_color="#0d0d0d",
            font_weight="bold",
            node_size=420,
            width=1.8,
        )
        ax1.set_title(f"Graph Coloring — Gen {idx + 1}/{len(history_conf)} (conflicts={history_conf[idx]})", color=ACCENT)

        ax2.plot(range(1, idx + 2), history_conf[: idx + 1], color=ACCENT, lw=2)
        ax2.set_xlim(1, len(history_conf))
        ax2.set_title("Conflict Convergence", color=ACCENT)
        ax2.set_xlabel("Generation")
        ax2.set_ylabel("Conflicting Edges")
        ax2.grid(True)
        fig.tight_layout()
        return fig

    animate_or_scrub(len(history_conf), render_08, "alg08")

# ── 09: Feature Selection (ML) ───────────────────────────────────────────────
elif alg_num == "09":
    ds_name = st.sidebar.selectbox("Dataset", ["Wine (13 features)", "Breast Cancer (30 features)"])
    pop_size = st.sidebar.slider("Population Size", 10, 60, 24, 2)
    gens = st.sidebar.slider("Generations", 10, 60, 25, 5)
    mut_rate = st.sidebar.slider("Mutation Rate", 0.02, 0.4, 0.1, 0.02)

    @st.cache_data
    def solve_09(name, p, g, m):
        data = load_wine() if "Wine" in name else load_breast_cancer()
        hist_mask, hist_fit = mod.run_feature_selection(
            data.data, data.target, list(data.feature_names), p, g, m
        )
        return list(data.feature_names), hist_mask, hist_fit

    feat_names, history_mask, history_fit = solve_09(ds_name, pop_size, gens, mut_rate)
    final_mask = history_mask[-1]
    selected_feats = [feat_names[i] for i, b in enumerate(final_mask) if b]

    m1, m2, m3 = st.columns(3)
    m1.metric("Best Accuracy", f"{history_fit[-1] * 100:.2f}%")
    m2.metric("Selected Features", f"{sum(final_mask)} / {len(feat_names)}")
    m3.metric("Feature Reduction", f"{(1 - sum(final_mask) / len(feat_names)) * 100:.1f}%")
    st.caption(f"**Selected Features:** {', '.join(selected_feats)}")

    def render_09(idx: int):
        mask = history_mask[idx]
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.8))
        colors = [ACCENT if b else "#2a2a2a" for b in mask]
        ax1.barh(range(len(feat_names)), [1] * len(feat_names), color=colors)
        ax1.set_yticks(range(len(feat_names)))
        ax1.set_yticklabels(feat_names, fontsize=7)
        ax1.set_xticks([])
        ax1.set_title(f"Feature Mask ({sum(mask)}/{len(feat_names)} selected)", color=ACCENT)

        ax2.plot(range(1, idx + 2), [f * 100 for f in history_fit[: idx + 1]], color=ACCENT, lw=2)
        ax2.set_xlim(1, len(history_fit))
        ax2.set_title("Decision Tree Accuracy (%)", color=ACCENT)
        ax2.set_xlabel("Generation")
        ax2.set_ylabel("Accuracy (%)")
        ax2.grid(True)
        fig.tight_layout()
        return fig

    animate_or_scrub(len(history_fit), render_09, "alg09")

# ── 10: PSO — Particle Swarm Optimization ────────────────────────────────────
elif alg_num == "10":
    n_particles = st.sidebar.slider("Particles", 10, 80, 30, 5)
    n_iter = st.sidebar.slider("Iterations", 15, 120, 50, 5)
    w = st.sidebar.slider("Inertia (w)", 0.1, 1.0, 0.7, 0.05)
    c1 = st.sidebar.slider("Cognitive (c1)", 0.2, 3.0, 1.5, 0.1)
    c2 = st.sidebar.slider("Social (c2)", 0.2, 3.0, 1.5, 0.1)
    v_max = st.sidebar.slider("Max Velocity", 0.2, 3.0, 1.0, 0.1)
    seed = st.sidebar.number_input("Random Seed", value=42, step=1)

    @st.cache_data
    def solve_10(np_, ni, w_, c1_, c2_, vm, s):
        return mod.run_pso(np_, ni, (-5.0, 5.0), w_, c1_, c2_, vm, int(s))

    history_pos, history_gbest, history_fit = solve_10(n_particles, n_iter, w, c1, c2, v_max, seed)
    m1, m2, m3 = st.columns(3)
    m1.metric("Best Ackley Value", f"{history_fit[-1]:.5f}")
    m2.metric("Global Best (x, y)", f"({history_gbest[-1][0]:.3f}, {history_gbest[-1][1]:.3f})")
    m3.metric("Global Optimum", "0.00000 at (0, 0)")

    grid_x = np.linspace(-5, 5, 100)
    gx, gy = np.meshgrid(grid_x, grid_x)
    gz = np.vectorize(mod.ackley)(gx, gy)

    def render_10(idx: int):
        pos = np.array(history_pos[idx])
        gb = history_gbest[idx]
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.6))
        ax1.contourf(gx, gy, gz, levels=25, cmap="magma", alpha=0.8)
        ax1.scatter(pos[:, 0], pos[:, 1], color=ACCENT, s=36, edgecolor="#0d0d0d", label="Particles")
        ax1.scatter([gb[0]], [gb[1]], color="#ffd93d", marker="*", s=180, zorder=6, label="Global Best")
        ax1.set_xlim(-5, 5)
        ax1.set_ylim(-5, 5)
        ax1.set_title(f"Swarm on Ackley — Iter {idx + 1}/{len(history_fit)}", color=ACCENT)
        ax1.legend(facecolor="#141414", edgecolor="#2a2a2a", fontsize=8)

        ax2.plot(range(1, idx + 2), history_fit[: idx + 1], color=ACCENT, lw=2)
        ax2.set_xlim(1, len(history_fit))
        ax2.set_title("Global Best Convergence", color=ACCENT)
        ax2.set_xlabel("Iteration")
        ax2.set_ylabel("Ackley f(x, y)")
        ax2.grid(True)
        fig.tight_layout()
        return fig

    animate_or_scrub(len(history_fit), render_10, "alg10")
