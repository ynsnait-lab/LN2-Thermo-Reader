#!/usr/bin/env python3
"""Aperçu 2D du routage V5 (sans KiCad) -> 05_Rendus/rendu_V8_routage.png
F.Cu rouge / B.Cu bleu / vias / pads / sérigraphie / contour / keepout antenne."""
import os, sys, math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyArrow

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import validate_pcb as V
import os as _os
V.PCB=_os.path.join(V.PRJ,"LN2_Actuator_V8.kicad_pcb")

pads, segs, vias, texts, courtyards, edges, keepouts = V.read_pcb()

fig, ax = plt.subplots(figsize=(15, 12))
ax.set_facecolor("#0d1117")

# keepout antenne
for poly in keepouts:
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    ax.add_patch(Rectangle((min(xs), min(ys)), max(xs) - min(xs), max(ys) - min(ys),
                           fill=True, facecolor="#3a2a00", edgecolor="#c8a000",
                           hatch="///", lw=0.8, alpha=0.5, zorder=1))

# contour
for a, b in edges:
    ax.plot([a[0], b[0]], [a[1], b[1]], color="#e8e8e8", lw=1.6, zorder=6)

# courtyards (discret)
for ref, (x0, y0, x1, y1) in courtyards.items():
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False,
                           edgecolor="#555", lw=0.5, ls=":", zorder=2))

# pistes
COL = {"F.Cu": "#e05050", "B.Cu": "#4090e0"}
for a, b, w, lay, net in segs:
    ax.plot([a[0], b[0]], [a[1], b[1]], color=COL.get(lay, "#999"),
            lw=w * 6, solid_capstyle="round", zorder=4 if lay == "F.Cu" else 3, alpha=0.95)

# pads
for p in pads:
    if p.npth:
        ax.add_patch(Circle((p.x, p.y), p.drill / 2, fill=False, edgecolor="#bbb", lw=1.0, zorder=5))
        continue
    color = "#d4b000" if p.drill else "#30b060"
    if p.shape == "circle":
        ax.add_patch(Circle((p.x, p.y), p.w / 2, facecolor=color, edgecolor="none", zorder=5, alpha=0.9))
    else:
        ax.add_patch(Rectangle((p.x - p.w / 2, p.y - p.h / 2), p.w, p.h,
                               facecolor=color, edgecolor="none", zorder=5, alpha=0.9))
    if p.drill:
        ax.add_patch(Circle((p.x, p.y), p.drill / 2, facecolor="#0d1117", edgecolor="none", zorder=5))

# vias
for x, y, sz, dr, net in vias:
    ax.add_patch(Circle((x, y), sz / 2, facecolor="#c0c0c0", edgecolor="none", zorder=5))
    ax.add_patch(Circle((x, y), dr / 2, facecolor="#0d1117", edgecolor="none", zorder=5))

# sérigraphie
for x, y, s, sz, lay, rot in texts:
    if lay != "F.SilkS":
        continue
    ax.text(x, y, s, color="#f5f5f5", fontsize=sz * 6.5, ha="center", va="center",
            rotation=(rot if rot in (0, 90) else 0), zorder=7,
            fontfamily="DejaVu Sans", weight="normal")

ax.set_xlim(27, 123)
ax.set_ylim(123, 27)   # y inversé (repère KiCad)
ax.set_aspect("equal")
ax.set_title("LN2 THERMO-READER V8 — routage (F.Cu rouge / B.Cu bleu / plans GND internes non représentés)",
             color="#333", fontsize=13)
ax.axis("off")
out = os.path.normpath(os.path.join(HERE, "..", "..", "..", "05_Rendus", "rendu_V8_routage.png"))
plt.tight_layout()
plt.savefig(out, dpi=150, facecolor="white", bbox_inches="tight")
print("Aperçu écrit :", out)
