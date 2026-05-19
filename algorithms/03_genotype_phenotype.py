"""
Algorithm 3: Genotype & Phenotype — Interactive Encoder/Decoder
Shows binary→int, binary→real, and gray code representations.
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.widgets import Button, TextBox, RadioButtons
import matplotlib.patches as mpatches

plt.rcParams.update({
    "figure.facecolor": "#0d0d0d", "axes.facecolor": "#141414",
    "axes.edgecolor": "#2a2a2a", "axes.labelcolor": "#aaaaaa",
    "xtick.color": "#555555", "ytick.color": "#555555",
    "text.color": "#f0f0f0", "grid.color": "#1e1e1e",
    "font.family": "monospace",
})
ACCENT = "#ffd93d"
CYAN   = "#00d4aa"
RED    = "#ff6b6b"
PURPLE = "#c77dff"

# ── Conversion functions ──────────────────────────────────────────────────────

def binary_to_integer(g): return int(g, 2)
def integer_to_binary(v, bits): return format(v, f'0{bits}b')
def binary_to_real(g, a, b):
    L = len(g); iv = int(g, 2)
    return a + iv*(b-a)/(2**L - 1) if 2**L > 1 else a
def real_to_binary(x, a, b, bits):
    iv = round((x-a)*(2**bits-1)/(b-a))
    return format(int(np.clip(iv,0,2**bits-1)), f'0{bits}b')
def binary_to_gray(b):
    g = b[0]
    for i in range(1,len(b)): g += str(int(b[i-1])^int(b[i]))
    return g
def gray_to_binary(g):
    b = g[0]
    for i in range(1,len(g)): b += str(int(b[i-1])^int(g[i]))
    return b

# ── Drawing helpers ───────────────────────────────────────────────────────────

def draw_bits(ax, bits_str, y=0.5, color=ACCENT, label="", label_color="#888888"):
    ax.set_xlim(-0.5, len(bits_str)+0.5)
    ax.set_ylim(0, 1)
    ax.axis("off")
    w = 0.9
    for i, bit in enumerate(bits_str):
        clr = color if bit=="1" else "#222222"
        ec  = color if bit=="1" else "#444444"
        rect = mpatches.FancyBboxPatch((i, y-0.22), w, 0.44,
                                       boxstyle="round,pad=0.03",
                                       facecolor=clr, edgecolor=ec, linewidth=1.5)
        ax.add_patch(rect)
        ax.text(i+w/2, y, bit, ha="center", va="center",
                fontsize=14, fontweight="bold",
                color="#0d0d0d" if bit=="1" else "#555555")
    if label:
        ax.text(-0.3, y, label, ha="right", va="center",
                fontsize=9, color=label_color, fontweight="bold")


def draw_info_box(ax, lines, colors):
    ax.clear(); ax.axis("off")
    ax.set_xlim(0,1); ax.set_ylim(0,1)
    rect = mpatches.FancyBboxPatch((0.02,0.02),0.96,0.96,
                                   boxstyle="round,pad=0.03",
                                   facecolor="#1a1a1a", edgecolor="#2a2a2a", linewidth=1)
    ax.add_patch(rect)
    n = len(lines)
    for i,(txt,clr) in enumerate(zip(lines,colors)):
        ax.text(0.5, 0.88-i*(0.85/max(n-1,1)), txt,
                ha="center", va="center", fontsize=10,
                color=clr, fontweight="bold", fontfamily="monospace")


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    fig = plt.figure(figsize=(14, 9), facecolor="#0d0d0d")
    fig.canvas.manager.set_window_title("Genotype & Phenotype — Explorer")

    gs = gridspec.GridSpec(3, 3, figure=fig,
                           left=0.05, right=0.97, top=0.88, bottom=0.12,
                           hspace=0.6, wspace=0.3)

    ax_input   = fig.add_subplot(gs[0, :2])
    ax_info    = fig.add_subplot(gs[0, 2])
    ax_binary  = fig.add_subplot(gs[1, :])
    ax_gray    = fig.add_subplot(gs[2, :])

    fig.text(0.5, 0.95, "Genotype ↔ Phenotype — Interactive Encoder",
             ha="center", fontsize=14, fontweight="bold",
             color=ACCENT, fontfamily="monospace")
    fig.text(0.5, 0.915, "Binary · Integer · Real · Gray Code",
             ha="center", fontsize=9, color="#888888", fontfamily="monospace")

    # Input widgets
    tb_ax  = fig.add_axes([0.10, 0.06, 0.25, 0.035])
    tb_a   = fig.add_axes([0.40, 0.06, 0.10, 0.035])
    tb_b   = fig.add_axes([0.55, 0.06, 0.10, 0.035])
    btn_ax = fig.add_axes([0.75, 0.055, 0.10, 0.045])

    tb_bin  = TextBox(tb_ax,  "Binary: ", initial="10110", color="#1a1a1a", hovercolor="#222222")
    tb_amin = TextBox(tb_a,   "a: ",      initial="0",     color="#1a1a1a", hovercolor="#222222")
    tb_amax = TextBox(tb_b,   "b: ",      initial="10",    color="#1a1a1a", hovercolor="#222222")
    btn     = Button(btn_ax,  "ENCODE ▶", color="#1a1a1a", hovercolor=ACCENT)

    for tb in [tb_bin, tb_amin, tb_amax]:
        tb.label.set_color("#aaaaaa"); tb.text_disp.set_color(ACCENT)
    btn.label.set_color(ACCENT); btn.label.set_fontfamily("monospace")

    def update(_=None):
        raw = tb_bin.text.strip()
        if not raw or any(c not in "01" for c in raw):
            raw = "10110"
        bits = raw; L = len(bits)

        try: a = float(tb_amin.text)
        except: a = 0.0
        try: b = float(tb_amax.text)
        except: b = 10.0
        if b <= a: b = a + 10.0

        int_val  = binary_to_integer(bits)
        real_val = binary_to_real(bits, a, b)
        gray     = binary_to_gray(bits)
        back_bin = gray_to_binary(gray)

        # panel 0: input
        ax_input.clear(); ax_input.axis("off")
        ax_input.set_title("Input Binary String", fontsize=9, color="#cccccc", pad=4)
        draw_bits(ax_input, bits, y=0.5, color=ACCENT, label="Genotype")

        # panel 1: info box
        draw_info_box(ax_info,
            [f"Binary:  {bits}",
             f"Integer: {int_val}",
             f"Real:    {real_val:.4f}",
             f"Range:   [{a}, {b}]",
             f"Bits:    {L}"],
            [ACCENT, CYAN, RED, "#888888", "#888888"])

        # panel 2: binary ↔ integer + real
        ax_binary.clear(); ax_binary.axis("off")
        ax_binary.set_title(
            f"Binary → Integer: {int_val}   |   Binary → Real [{a},{b}]: {real_val:.4f}",
            fontsize=9, color="#cccccc", pad=4)
        draw_bits(ax_binary, bits, y=0.6, color=CYAN,  label="Binary →")
        ax_binary.text(0.02, 0.15, "← Real", transform=ax_binary.transAxes,
                       ha="left", va="center", fontsize=9,
                       color="#888888", fontweight="bold")
        ax_binary.text(0.18, 0.15, f"{real_val:.4f}", transform=ax_binary.transAxes,
                       ha="left", va="center", fontsize=16,
                       color=RED, fontweight="bold", fontfamily="monospace",
                       bbox=dict(facecolor="#1a1a1a", edgecolor=RED, alpha=0.9, boxstyle="round,pad=0.25"))

        # panel 3: gray code
        ax_gray.clear(); ax_gray.axis("off")
        ax_gray.set_title(
            f"Binary ↔ Gray Code   |   Back-converted: {back_bin}  ✓" if back_bin==bits else
            f"Binary ↔ Gray Code   |   Back-converted: {back_bin}",
            fontsize=9, color="#cccccc", pad=4)
        draw_bits(ax_gray, bits, y=0.72, color=ACCENT, label="Binary →")
        draw_bits(ax_gray, gray,  y=0.28, color=PURPLE, label="Gray   →")

        fig.canvas.draw_idle()

    btn.on_clicked(update)
    tb_bin.on_submit(update)
    update()
    plt.show()

if __name__ == "__main__":
    main()
