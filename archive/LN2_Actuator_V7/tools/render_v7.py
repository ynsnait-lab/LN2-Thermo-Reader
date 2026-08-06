#!/usr/bin/env python3
"""Aperçu 2D V7 (sans KiCad). F.Cu rouge / B.Cu bleu / vias / pads / silk / contour.
Usage: python3 render_v7.py [sortie.png] [--refs]"""
import os, sys, math
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import validate_pcb as V
V.PCB = os.path.join(V.PRJ, "LN2_Actuator_V7.kicad_pcb")

out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "rendu_V7.png")
show_refs = "--refs" in sys.argv

pads, segs, vias, texts, courtyards, edges, keepouts = V.read_pcb()
fig, ax = plt.subplots(figsize=(13, 14)); ax.set_facecolor("#0d1117")
for poly in keepouts:
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    ax.add_patch(Rectangle((min(xs), min(ys)), max(xs)-min(xs), max(ys)-min(ys),
                 fill=True, facecolor="#3a2a00", edgecolor="#c8a000", hatch="///", lw=0.8, alpha=0.5, zorder=1))
for a, b in edges:
    ax.plot([a[0], b[0]], [a[1], b[1]], color="#e8e8e8", lw=1.6, zorder=6)
for ref, (x0, y0, x1, y1) in courtyards.items():
    ax.add_patch(Rectangle((x0, y0), x1-x0, y1-y0, fill=False, edgecolor="#556", lw=0.5, ls=":", zorder=2))
    if show_refs:
        ax.text((x0+x1)/2, (y0+y1)/2, ref, color="#8ab", fontsize=6, ha="center", va="center", zorder=8)
COL = {"F.Cu": "#e05050", "B.Cu": "#4090e0"}
for a, b, w, lay, net in segs:
    ax.plot([a[0], b[0]], [a[1], b[1]], color=COL.get(lay, "#999"), lw=w*6,
            solid_capstyle="round", zorder=4 if lay == "F.Cu" else 3, alpha=0.95)
for p in pads:
    if p.npth:
        ax.add_patch(Circle((p.x, p.y), p.drill/2, fill=False, edgecolor="#bbb", lw=1.0, zorder=5)); continue
    color = "#d4b000" if p.drill else "#30b060"
    if p.shape == "circle":
        ax.add_patch(Circle((p.x, p.y), p.w/2, facecolor=color, edgecolor="none", zorder=5, alpha=0.9))
    else:
        ax.add_patch(Rectangle((p.x-p.w/2, p.y-p.h/2), p.w, p.h, facecolor=color, edgecolor="none", zorder=5, alpha=0.9))
    if p.drill:
        ax.add_patch(Circle((p.x, p.y), p.drill/2, facecolor="#0d1117", edgecolor="none", zorder=5))
for x, y, sz, dr, net in vias:
    ax.add_patch(Circle((x, y), sz/2, facecolor="#c0c0c0", edgecolor="none", zorder=5))
    ax.add_patch(Circle((x, y), dr/2, facecolor="#0d1117", edgecolor="none", zorder=5))
for x, y, s, sz, lay, rot in texts:
    if lay != "F.SilkS": continue
    ax.text(x, y, s, color="#f5f5f5", fontsize=sz*6.0, ha="center", va="center",
            rotation=(rot if rot in (0, 90) else 0), zorder=7)
exs = [p[0] for e in edges for p in e]; eys = [p[1] for e in edges for p in e]
ax.set_xlim(min(exs)-3, max(exs)+3); ax.set_ylim(max(eys)+3, min(eys)-3)
ax.set_aspect("equal")
nseg = len(segs)
ax.set_title(f"LN2 THERMO-READER V7 — {len(pads)} pads, {nseg} segments, {len(vias)} vias", color="#333", fontsize=12)
ax.axis("off"); plt.tight_layout()
plt.savefig(out, dpi=150, facecolor="white", bbox_inches="tight")
print("Aperçu écrit :", out)
