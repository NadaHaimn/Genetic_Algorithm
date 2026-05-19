"""
╔══════════════════════════════════════════════════════╗
║     Genetic Algorithm & Optimization Visualizer      ║
║          10 Algorithms — Interactive Suite           ║
╚══════════════════════════════════════════════════════╝
Run: python main.py
"""

import tkinter as tk
from tkinter import ttk, font
import subprocess
import sys
import os

ALGORITHMS = [
    ("1", "Genetic Algorithm (Function Optimization)", "algorithms/01_genetic_algorithm.py", "#00d4aa"),
    ("2", "Knapsack Problem",                          "algorithms/02_knapsack.py",           "#ff6b6b"),
    ("3", "Genotype & Phenotype",                     "algorithms/03_genotype_phenotype.py",  "#ffd93d"),
    ("4", "TSP — Travelling Salesman",                "algorithms/04_tsp.py",                "#6bcb77"),
    ("5", "VRP — Vehicle Routing",                    "algorithms/05_vrp.py",                "#4d96ff"),
    ("6", "N-Queens Problem",                         "algorithms/06_nqueens.py",             "#c77dff"),
    ("7", "Nurse Scheduling",                         "algorithms/07_nurse_scheduling.py",    "#ff9a3c"),
    ("8", "Graph Coloring",                           "algorithms/08_graph_coloring.py",      "#00b4d8"),
    ("9", "Feature Selection (ML)",                   "algorithms/09_feature_selection.py",   "#ef476f"),
    ("10","PSO — Particle Swarm Optimization",        "algorithms/10_pso.py",                "#06d6a0"),
]

BG      = "#0d0d0d"
PANEL   = "#141414"
CARD    = "#1a1a1a"
BORDER  = "#2a2a2a"
TEXT    = "#f0f0f0"
SUBTEXT = "#888888"


class LauncherApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("GA Visualizer — Algorithm Suite")
        self.configure(bg=BG)
        self.resizable(False, False)
        self._build_ui()
        self._center()

    def _center(self):
        self.update_idletasks()
        w, h = self.winfo_width(), self.winfo_height()
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        self.geometry(f"+{(sw-w)//2}+{(sh-h)//2}")

    def _build_ui(self):
        # Header
        hdr = tk.Frame(self, bg=BG)
        hdr.pack(fill="x", padx=32, pady=(28, 8))

        tk.Label(hdr, text="⬡  GA VISUALIZER", font=("Courier", 13, "bold"),
                 fg="#00d4aa", bg=BG).pack(anchor="w")
        tk.Label(hdr, text="Genetic Algorithm & Optimization Suite — 10 Algorithms",
                 font=("Courier", 9), fg=SUBTEXT, bg=BG).pack(anchor="w")

        sep = tk.Frame(self, bg=BORDER, height=1)
        sep.pack(fill="x", padx=32, pady=(8, 16))

        # Cards grid
        grid = tk.Frame(self, bg=BG)
        grid.pack(padx=32, pady=(0, 24))

        for idx, (num, name, script, color) in enumerate(ALGORITHMS):
            row, col = divmod(idx, 2)
            self._card(grid, num, name, script, color).grid(
                row=row, column=col, padx=8, pady=6, sticky="ew"
            )

        grid.columnconfigure(0, weight=1)
        grid.columnconfigure(1, weight=1)

        # Footer
        tk.Label(self, text="Select an algorithm to launch its interactive visualization",
                 font=("Courier", 8), fg=SUBTEXT, bg=BG).pack(pady=(0, 20))

    def _card(self, parent, num, name, script, color):
        frame = tk.Frame(parent, bg=CARD, relief="flat",
                         highlightbackground=BORDER, highlightthickness=1,
                         width=340, height=70)
        frame.pack_propagate(False)

        inner = tk.Frame(frame, bg=CARD)
        inner.pack(fill="both", expand=True, padx=14, pady=10)

        left = tk.Frame(inner, bg=color, width=4)
        left.pack(side="left", fill="y", padx=(0, 12))

        tk.Label(inner, text=f"#{num:>2}", font=("Courier", 9, "bold"),
                 fg=color, bg=CARD, width=3).pack(side="left")

        tk.Label(inner, text=name, font=("Courier", 10, "bold"),
                 fg=TEXT, bg=CARD, anchor="w", wraplength=220,
                 justify="left").pack(side="left", fill="x", expand=True)

        btn = tk.Button(inner, text="▶  RUN",
                        font=("Courier", 8, "bold"),
                        fg=BG, bg=color, relief="flat",
                        activebackground=TEXT, activeforeground=BG,
                        padx=10, pady=4, cursor="hand2",
                        command=lambda s=script, c=color: self._launch(s, c))
        btn.pack(side="right")

        for w in [frame, inner, inner.winfo_children()[0]]:
            try:
                w.bind("<Enter>", lambda e, f=frame: f.configure(highlightbackground=color))
                w.bind("<Leave>", lambda e, f=frame: f.configure(highlightbackground=BORDER))
            except Exception:
                pass

        return frame

    def _launch(self, script, color):
        path = os.path.join(os.path.dirname(__file__), script)
        subprocess.Popen([sys.executable, path])


if __name__ == "__main__":
    app = LauncherApp()
    app.mainloop()
