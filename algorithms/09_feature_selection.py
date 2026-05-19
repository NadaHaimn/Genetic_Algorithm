"""
Algorithm 9: Feature Selection (ML) — GA selects optimal features.
Uses sklearn datasets. Animated feature mask + accuracy convergence.
"""

import random, numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.widgets import Button, Slider, RadioButtons
import matplotlib.animation as animation

from sklearn.datasets import load_breast_cancer, load_wine, load_digits
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

plt.rcParams.update({
    "figure.facecolor": "#0d0d0d", "axes.facecolor": "#141414",
    "axes.edgecolor": "#2a2a2a", "axes.labelcolor": "#aaaaaa",
    "xtick.color": "#aaaaaa", "ytick.color": "#555555",
    "text.color": "#f0f0f0", "grid.color": "#1e1e1e",
    "font.family": "monospace",
})
ACCENT = "#ef476f"
GREEN  = "#6bcb77"
GOLD   = "#ffd93d"


DATASETS = {
    "Breast Cancer (30 features)": load_breast_cancer,
    "Wine (13 features)":          load_wine,
}


def run_feature_selection(X, y, feat_names, pop_size, generations, mutation_rate):
    random.seed(42)
    n = X.shape[1]
    X_tr,X_te,y_tr,y_te = train_test_split(X,y,test_size=0.3,random_state=42)
    model = DecisionTreeClassifier(random_state=42)

    def fitness(ind):
        if sum(ind)==0: return 0.0
        sel=[i for i,b in enumerate(ind) if b]
        model.fit(X_tr[:,sel],y_tr)
        return accuracy_score(y_te,model.predict(X_te[:,sel]))

    def create(): return [random.randint(0,1) for _ in range(n)]

    def sel_op(pop):
        return max(random.sample(pop,3),key=fitness)[:]

    def crossover(p1,p2):
        pt=random.randint(1,n-1)
        return p1[:pt]+p2[pt:]

    def mutate(ind):
        if random.random()<mutation_rate:
            i=random.randint(0,n-1); ind[i]=1-ind[i]
        return ind

    pop=[create() for _ in range(pop_size)]
    history_fit, history_mask=[],[]

    for _ in range(generations):
        new_pop=[]
        for _ in range(pop_size):
            new_pop.append(mutate(crossover(sel_op(pop),sel_op(pop))))
        pop=new_pop
        best=max(pop,key=fitness)
        history_fit.append(fitness(best))
        history_mask.append(best[:])

    return history_mask, history_fit


def main():
    fig = plt.figure(figsize=(14,8), facecolor="#0d0d0d")
    fig.canvas.manager.set_window_title("GA — Feature Selection")

    gs = gridspec.GridSpec(2,2,figure=fig,
                           left=0.07,right=0.97,top=0.88,bottom=0.18,
                           hspace=0.5,wspace=0.35)
    ax_mask = fig.add_subplot(gs[0,:])
    ax_acc  = fig.add_subplot(gs[1,0])
    ax_pie  = fig.add_subplot(gs[1,1])

    fig.text(0.5,0.95,"Genetic Algorithm — ML Feature Selection",
             ha="center",fontsize=14,fontweight="bold",color=ACCENT,fontfamily="monospace")

    # Dataset radio
    radio_ax = fig.add_axes([0.06,0.06,0.20,0.07])
    radio_ax.set_facecolor("#1a1a1a")
    radio = RadioButtons(radio_ax, list(DATASETS.keys()), activecolor=ACCENT)
    for lbl in radio.labels: lbl.set_fontsize(7); lbl.set_color("#cccccc")

    sl_pop = fig.add_axes([0.36,0.09,0.15,0.025])
    sl_gen = fig.add_axes([0.36,0.05,0.15,0.025])
    sl_mut = fig.add_axes([0.58,0.07,0.15,0.025])
    slp = Slider(sl_pop,"Pop",  10,80, valinit=20,valstep=5,  color=ACCENT)
    slg = Slider(sl_gen,"Gens", 10,100,valinit=30,valstep=5,  color=ACCENT)
    slm = Slider(sl_mut,"Mut",  0,0.9, valinit=0.3,           color=GOLD)
    for sl in [slp,slg,slm]:
        sl.label.set_color("#aaaaaa"); sl.valtext.set_color(ACCENT)

    btn_ax = fig.add_axes([0.82,0.05,0.10,0.06])
    btn    = Button(btn_ax,"▶  RUN",color="#1a1a1a",hovercolor=ACCENT)
    btn.label.set_color(ACCENT); btn.label.set_fontfamily("monospace")

    state={"anim":None}

    # Baseline accuracy
    def baseline_acc(X,y,feat_names):
        X_tr,X_te,y_tr,y_te=train_test_split(X,y,test_size=0.3,random_state=42)
        m=DecisionTreeClassifier(random_state=42)
        m.fit(X_tr,y_tr)
        return accuracy_score(y_te,m.predict(X_te))

    def launch(_):
        if state["anim"]:
            event_src = getattr(state["anim"], "event_source", None)
            if event_src is not None:
                event_src.stop()
        ds_name = radio.value_selected
        data    = DATASETS[ds_name]()
        X,y,feat_names = data.data, data.target, data.feature_names
        n       = X.shape[1]
        pop     = int(slp.val); gens=int(slg.val); mut=slm.val
        base    = baseline_acc(X,y,feat_names)

        masks,fits = run_feature_selection(X,y,feat_names,pop,gens,mut)

        for ax in [ax_mask,ax_acc,ax_pie]:
            ax.clear(); ax.tick_params(labelsize=7)

        ax_mask.set_title("Selected Features (Best Individual)",fontsize=9,color="#cccccc",pad=6)
        ax_mask.set_xlim(-0.5,n-0.5); ax_mask.set_ylim(-0.2,1.4)
        ax_mask.set_xticks(range(n))
        ax_mask.set_xticklabels(feat_names,rotation=45,ha="right",fontsize=6)
        ax_mask.set_yticks([0,1]); ax_mask.set_yticklabels(["OUT","IN"],fontsize=7)
        ax_mask.axhline(0.5,color="#2a2a2a",lw=0.8)

        bars=ax_mask.bar(range(n),[0]*n,color="#1e1e1e",edgecolor="#2a2a2a",width=0.8)

        ax_acc.set_title("Accuracy per Generation",fontsize=9,color="#cccccc",pad=6)
        ax_acc.set_xlabel("Generation",fontsize=8); ax_acc.set_ylabel("Accuracy",fontsize=8)
        ax_acc.set_xlim(0,gens); ax_acc.set_ylim(0.3,1.05)
        ax_acc.axhline(base,color=GOLD,lw=1.2,linestyle="--",
                       label=f"Baseline (all feats): {base:.3f}")
        ax_acc.legend(fontsize=7,facecolor="#1a1a1a",edgecolor="#2a2a2a")
        ax_acc.grid(True,alpha=0.3)

        acc_line,=ax_acc.plot([],[],color=ACCENT,lw=2)
        acc_dot, =ax_acc.plot([],[],">",color=GREEN,ms=7)
        gen_text =ax_acc.text(0.02,0.06,"",transform=ax_acc.transAxes,
                               fontsize=8,color=ACCENT,va="bottom")

        def animate(frame):
            mask=masks[frame]; acc=fits[frame]
            n_sel=sum(mask)
            for i,(bar,bit) in enumerate(zip(bars,mask)):
                bar.set_height(bit)
                bar.set_color(GREEN if bit else "#1e1e1e")
                bar.set_edgecolor(ACCENT if bit else "#2a2a2a")

            acc_line.set_data(range(frame+1),fits[:frame+1])
            acc_dot.set_data([frame],[acc])
            gen_text.set_text(f"Gen {frame+1}/{gens}  acc={acc:.4f}  feats={n_sel}/{n}")

            # Pie
            ax_pie.clear()
            ax_pie.set_title("Feature Split",fontsize=9,color="#cccccc",pad=6)
            ax_pie.pie([n_sel,n-n_sel],labels=[f"Selected\n{n_sel}",f"Dropped\n{n-n_sel}"],
                       colors=[GREEN,"#2a2a2a"],startangle=90,
                       wedgeprops=dict(edgecolor="#0d0d0d",linewidth=2),
                       textprops=dict(color="#cccccc",fontsize=8))

            return *bars, acc_line, acc_dot, gen_text

        anim=animation.FuncAnimation(fig,animate,frames=gens,
                                     interval=100,blit=False,repeat=False)
        state["anim"]=anim
        fig.canvas.draw_idle()

    btn.on_clicked(launch)
    launch(None)
    plt.show()

if __name__ == "__main__":
    main()
