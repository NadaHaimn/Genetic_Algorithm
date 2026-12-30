# GA Visualizer — 10 Algorithm Interactive Suite

[![Live Streamlit Demo](https://img.shields.io/badge/🚀_Live_Demo-Streamlit_App-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://geneticalgorithm-xk2iv2cvvcv7uhkubwga4h.streamlit.app/)

> **Try it live:** https://geneticalgorithm-xk2iv2cvvcv7uhkubwga4h.streamlit.app/


A professional animated visualization suite for Genetic Algorithms and
Optimization, built with Python + Matplotlib.

---

## ▶ Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Launch the main menu
```bash
python main.py
```

Click **▶ RUN** next to any algorithm to open its visualization window.

---

## Run algorithms individually

Each algorithm is standalone:
```bash
python algorithms/01_genetic_algorithm.py
python algorithms/02_knapsack.py
python algorithms/03_genotype_phenotype.py
python algorithms/04_tsp.py
python algorithms/05_vrp.py
python algorithms/06_nqueens.py
python algorithms/07_nurse_scheduling.py
python algorithms/08_graph_coloring.py
python algorithms/09_feature_selection.py
python algorithms/10_pso.py
```

---

## Algorithms

| # | Algorithm | Inputs |
|---|-----------|--------|
| 1 | **GA — Function Optimization** | Pop size, generations, mutation prob & std — sliders |
| 2 | **Knapsack Problem** | Pop, generations, mutation rate, capacity — sliders |
| 3 | **Genotype & Phenotype** | Binary string, range [a,b] — text input + button |
| 4 | **TSP — Travelling Salesman** | City count, pop, generations, mutation — sliders |
| 5 | **VRP — Vehicle Routing** | Customer count, vehicles, generations — sliders |
| 6 | **N-Queens** | N, pop, generations, mutation — sliders |
| 7 | **Nurse Scheduling** | Nurses, days, generations, mutation — sliders |
| 8 | **Graph Coloring** | Nodes, edges, colors, generations — sliders |
| 9 | **Feature Selection (ML)** | Dataset radio, pop, generations, mutation — mixed |
| 10 | **PSO — Particle Swarm** | Particles, iterations, ω, c₁, c₂, v_max — sliders |

---

## Controls
- **Sliders / inputs**: adjust parameters before running
- **▶ RUN button**: (re)starts the animation with current parameters
- **Close window**: closes that algorithm, return to launcher

---

## Requirements
- Python 3.9+
- numpy, matplotlib, scikit-learn, networkx
