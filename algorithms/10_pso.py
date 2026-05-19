"""
Algorithm 10: PSO — Particle Swarm Optimization
Animated 2D swarm on the Ackley function surface.
"""

import numpy as np
import math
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
ACCENT = "#06d6a0"
RED    = "#ff6b6b"
GOLD   = "#ffd93d"


def ackley(x, y):
    a,b,c = 20, 0.2, 2*math.pi
    return (-a*np.exp(-b*np.sqrt((x**2+y**2)/2))
            - np.exp((np.cos(c*x)+np.cos(c*y))/2)
            + a + math.e)


def run_pso(n_particles, n_iter, bounds, w, c1, c2, v_max, seed=42):
    np.random.seed(seed)
    lo, hi = bounds

    pos = np.random.uniform(lo, hi, (n_particles, 2))
    vel = np.random.uniform(-v_max, v_max, (n_particles, 2))
    pbest_pos = pos.copy()
    pbest_fit = np.array([ackley(p[0],p[1]) for p in pos])

    gbest_idx = int(np.argmin(pbest_fit))
    gbest_pos = pbest_pos[gbest_idx].copy()
    gbest_fit = pbest_fit[gbest_idx]

    history_pos, history_gbest, history_fit = [], [], []

    for _ in range(n_iter):
        r1 = np.random.rand(n_particles, 2)
        r2 = np.random.rand(n_particles, 2)
        vel = (w * vel
               + c1 * r1 * (pbest_pos - pos)
               + c2 * r2 * (gbest_pos - pos))
        vel = np.clip(vel, -v_max, v_max)
        pos = np.clip(pos + vel, lo, hi)

        fits = np.array([ackley(p[0],p[1]) for p in pos])
        improved = fits < pbest_fit
        pbest_pos[improved] = pos[improved].copy()
        pbest_fit[improved] = fits[improved]

        if fits.min() < gbest_fit:
            gbest_fit = fits.min()
            gbest_pos = pos[np.argmin(fits)].copy()

        history_pos.append(pos.copy())
        history_gbest.append(gbest_pos.copy())
        history_fit.append(gbest_fit)

    return history_pos, history_gbest, history_fit


def main():
    fig = plt.figure(figsize=(14,8), facecolor="#0d0d0d")
    fig.canvas.manager.set_window_title("PSO — Particle Swarm Optimization")

    gs = gridspec.GridSpec(1,2,figure=fig,
                           left=0.06,right=0.97,top=0.88,bottom=0.18,wspace=0.35)
    ax_swarm = fig.add_subplot(gs[0,0])
    ax_conv  = fig.add_subplot(gs[0,1])

    fig.text(0.5,0.95,"Particle Swarm Optimization — Ackley Function",
             ha="center",fontsize=14,fontweight="bold",color=ACCENT,fontfamily="monospace")
    fig.text(0.5,0.915,"Global minimum: f(0,0) = 0",
             ha="center",fontsize=9,color="#888888",fontfamily="monospace")

    # Background surface
    BOUND = 5
    x_r = np.linspace(-BOUND, BOUND, 200)
    y_r = np.linspace(-BOUND, BOUND, 200)
    X, Y = np.meshgrid(x_r, y_r)
    Z = ackley(X, Y)

    sl_axes={
        "part": fig.add_axes([0.06,0.09,0.16,0.025]),
        "iter": fig.add_axes([0.06,0.05,0.16,0.025]),
        "w":    fig.add_axes([0.30,0.09,0.16,0.025]),
        "c1":   fig.add_axes([0.30,0.05,0.16,0.025]),
        "c2":   fig.add_axes([0.52,0.09,0.16,0.025]),
        "vmax": fig.add_axes([0.52,0.05,0.16,0.025]),
    }
    sl_part = Slider(sl_axes["part"],"Particles", 10,100,valinit=30, valstep=5,  color=ACCENT)
    sl_iter = Slider(sl_axes["iter"],"Iterations",20,200,valinit=80, valstep=10, color=ACCENT)
    sl_w    = Slider(sl_axes["w"],   "ω (inertia)",0.1,1.0,valinit=0.7,          color=GOLD)
    sl_c1   = Slider(sl_axes["c1"],  "c₁ (cognitive)",0.5,3.0,valinit=1.5,       color=RED)
    sl_c2   = Slider(sl_axes["c2"],  "c₂ (social)",  0.5,3.0,valinit=1.5,        color=RED)
    sl_vmax = Slider(sl_axes["vmax"],"v_max",        0.1,2.0,valinit=0.5,        color="#c77dff")
    for sl in [sl_part,sl_iter,sl_w,sl_c1,sl_c2,sl_vmax]:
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
        n_part = int(sl_part.val); n_iter=int(sl_iter.val)
        w=sl_w.val; c1=sl_c1.val; c2=sl_c2.val; vmax=sl_vmax.val

        all_pos, all_gbest, all_fit = run_pso(
            n_part, n_iter, (-BOUND,BOUND), w, c1, c2, vmax)

        for ax in [ax_swarm, ax_conv]:
            ax.clear(); ax.tick_params(labelsize=7)

        # Draw contour
        ax_swarm.contourf(X,Y,Z,levels=25,cmap="RdYlGn_r",alpha=0.6)
        ax_swarm.contour( X,Y,Z,levels=12,colors="#1a1a1a",linewidths=0.3,alpha=0.5)
        ax_swarm.set_title("Swarm on Ackley Surface",fontsize=9,color="#cccccc",pad=6)
        ax_swarm.set_xlabel("x₁",fontsize=8); ax_swarm.set_ylabel("x₂",fontsize=8)
        ax_swarm.set_xlim(-BOUND,BOUND); ax_swarm.set_ylim(-BOUND,BOUND)
        ax_swarm.plot(0,0,"*",ms=15,color=GOLD,zorder=10,label="Global min (0,0)")

        ax_conv.set_title("Convergence — Best Fitness",fontsize=9,color="#cccccc",pad=6)
        ax_conv.set_xlabel("Iteration",fontsize=8); ax_conv.set_ylabel("f(gbest)",fontsize=8)
        ax_conv.set_xlim(0,n_iter); ax_conv.set_ylim(-0.1, max(all_fit)*1.05+0.5)
        ax_conv.axhline(0,color=GOLD,lw=1,linestyle="--",label="Global min f=0")
        ax_conv.grid(True,alpha=0.3)
        ax_conv.legend(fontsize=7,facecolor="#1a1a1a",edgecolor="#2a2a2a")

        particles = ax_swarm.scatter([],[],s=50,c=ACCENT,
                                     edgecolors="#0d0d0d",linewidths=0.8,
                                     alpha=0.85,zorder=5,label="Particles")
        gbest_dot = ax_swarm.scatter([],[],s=180,c=RED,marker="X",
                                     zorder=8,edgecolors="#0d0d0d",lw=1.5,label="gBest")
        ax_swarm.legend(fontsize=7,facecolor="#1a1a1a",edgecolor="#2a2a2a",loc="upper right")

        conv_line, = ax_conv.plot([],[],color=ACCENT,lw=2)
        iter_text  = ax_conv.text(0.98,0.96,"",transform=ax_conv.transAxes,
                                   fontsize=8,color=ACCENT,va="top",ha="right")
        best_text  = ax_swarm.text(0.02,0.96,"",transform=ax_swarm.transAxes,
                                    fontsize=8,color=RED,va="top",fontweight="bold")

        trails = [ax_swarm.plot([],[],"-",color=ACCENT,lw=0.5,alpha=0.2)[0]
                  for _ in range(n_part)]
        trail_data = [[],[],[]] # per-particle [xs,ys] — actually store deque
        from collections import deque
        trail_bufs = [[deque(maxlen=8),deque(maxlen=8)] for _ in range(n_part)]

        def animate(frame):
            pos    = all_pos[frame]
            gpos   = all_gbest[frame]
            fit    = all_fit[frame]

            particles.set_offsets(pos)
            gbest_dot.set_offsets([gpos])

            for i,p in enumerate(pos):
                trail_bufs[i][0].append(p[0])
                trail_bufs[i][1].append(p[1])
                trails[i].set_data(list(trail_bufs[i][0]),list(trail_bufs[i][1]))

            conv_line.set_data(range(frame+1),all_fit[:frame+1])
            iter_text.set_text(f"Iter {frame+1}/{n_iter}  f={fit:.5f}")
            best_text.set_text(f"gBest: ({gpos[0]:.3f}, {gpos[1]:.3f})\nf={fit:.5f}")
            return particles, gbest_dot, conv_line, iter_text, best_text, *trails

        anim=animation.FuncAnimation(fig,animate,frames=n_iter,
                                     interval=60,blit=False,repeat=False)
        state["anim"]=anim
        fig.canvas.draw_idle()

    btn.on_clicked(launch)
    launch(None)
    plt.show()

if __name__ == "__main__":
    main()
