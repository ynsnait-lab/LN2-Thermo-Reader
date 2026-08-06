#!/usr/bin/env python3
"""Chirurgie V4 du 2026-07-21 (avec sauvegarde .bak) :
1. Supprime les 3 micro-segments « épingle 0° » laissés par l'édition à la souris :
   SW_BUCK (68,6;88,25)->(68,85;88,25) / VBUCK_IN (58,91;90,5)->(58,95;90,5)
   / +5V (99,5;93,4)->(99,0;93,4). La connectivité est préservée (les extrémités
   restantes reposent sur le pad ou la piste principale) et re-vérifiée ensuite.
2. Sérigraphie : taille UNIQUE 0,6 mm / trait 0,1 pour tous les textes F.SilkS et
   B.SilkS — SAUF les noms de la carte (textes contenant « LN2-ACTUATOR »).
3. Supprime les textes sans utilité sur la carte physique (note capot).
4. Réduit les textes F.Fab/B.Fab (réf/valeur fantômes, non imprimés) à 0,7 mm.
Relancer ensuite : python3 tools/validate_pcb.py"""
import os
import re
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PRJ = os.path.normpath(os.path.join(HERE, ".."))
PCB = os.path.join(PRJ, "LN2_Actuator_Shield_V4.kicad_pcb")

# ---------- outillage s-expression minimal ----------
def find_close(s, i):
    depth = 0; j = i; in_str = False; e = False
    while True:
        ch = s[j]
        if in_str:
            if e: e = False
            elif ch == "\\": e = True
            elif ch == '"': in_str = False
        elif ch == '"': in_str = True
        elif ch == '(': depth += 1
        elif ch == ')':
            depth -= 1
            if depth == 0: return j
        j += 1

def fnum(x):
    return float(x)

# ---------- sauvegarde ----------
stamp = time.strftime("%Y-%m-%d-%H%M")
bak = PCB + f".bak-{stamp}"
shutil.copy2(PCB, bak)
print(f"sauvegarde : {os.path.basename(bak)}")

s = open(PCB).read()

# =====================================================================
# 1. Suppression des 3 épingles (segments exacts, tolérance 1 µm)
# =====================================================================
HAIRPINS = [((68.60, 88.25), (68.85, 88.25)),
            ((58.91, 90.50), (58.95, 90.50)),
            ((99.50, 93.40), (99.00, 93.40))]

def seg_matches(a, b, target):
    (tx1, ty1), (tx2, ty2) = target
    def eq(p, q):
        return abs(p[0] - q[0]) < 1e-3 and abs(p[1] - q[1]) < 1e-3
    return (eq(a, (tx1, ty1)) and eq(b, (tx2, ty2))) or \
           (eq(a, (tx2, ty2)) and eq(b, (tx1, ty1)))

removed = 0
out = []
i = 0
while True:
    k = s.find("(segment", i)
    if k < 0:
        out.append(s[i:])
        break
    j = find_close(s, k)
    block = s[k:j + 1]
    m1 = re.search(r'\(start\s+([-\d.]+)\s+([-\d.]+)\)', block)
    m2 = re.search(r'\(end\s+([-\d.]+)\s+([-\d.]+)\)', block)
    a = (fnum(m1.group(1)), fnum(m1.group(2)))
    b = (fnum(m2.group(1)), fnum(m2.group(2)))
    drop = any(seg_matches(a, b, t) for t in HAIRPINS)
    out.append(s[i:k])
    if drop:
        removed += 1
        print(f"  épingle supprimée : ({a[0]},{a[1]}) -> ({b[0]},{b[1]})")
    else:
        out.append(block)
    i = j + 1
s = "".join(out)
print(f"1. épingles supprimées : {removed}/3")

# =====================================================================
# 2+3+4. Textes : harmonisation + suppressions
# =====================================================================
KEEP_BIG = "LN2-ACTUATOR"          # noms de la carte : intouchés
DELETE_STARTS = ("<< capot blindage",)  # textes sans lien physique : supprimés
SILK = ('(layer "F.SilkS")', '(layer "B.SilkS")')
FAB = ('(layer "F.Fab")', '(layer "B.Fab")')

def set_font(block, size, thick):
    block = re.sub(r'\(size\s+[\d.]+\s+[\d.]+\)', f'(size {size} {size})', block, count=1)
    if "(thickness" in block:
        block = re.sub(r'\(thickness\s+[\d.]+\)', f'(thickness {thick})', block, count=1)
    else:
        block = block.replace(f'(size {size} {size})',
                              f'(size {size} {size}) (thickness {thick})', 1)
    return block

stats = {"silk": 0, "fab": 0, "del": 0, "kept": 0}
out = []
i = 0
while True:
    ks = [(s.find(tag, i), tag) for tag in ("(gr_text", "(fp_text", '(property "')]
    ks = [(k, tag) for k, tag in ks if k >= 0]
    if not ks:
        out.append(s[i:])
        break
    k, tag = min(ks)
    j = find_close(s, k)
    block = s[k:j + 1]
    out.append(s[i:k])
    i = j + 1

    mtxt = re.search(r'^\((?:gr_text|fp_text\s+\w+|property)\s+"((?:[^"\\]|\\.)*)"', block)
    text = mtxt.group(1) if mtxt else ""

    if any(t in block for t in SILK):
        if KEEP_BIG in text:
            stats["kept"] += 1
            out.append(block)
        elif any(text.startswith(d) for d in DELETE_STARTS):
            stats["del"] += 1
            print(f"  texte supprimé : {text[:60]!r}")
        else:
            stats["silk"] += 1
            out.append(set_font(block, 0.6, 0.1))
    elif any(t in block for t in FAB):
        stats["fab"] += 1
        out.append(set_font(block, 0.7, 0.1))
    else:
        out.append(block)
s = "".join(out)
print(f"2. sérigraphie harmonisée 0,6 mm : {stats['silk']} textes "
      f"({stats['kept']} nom(s) de carte conservés)")
print(f"3. textes supprimés : {stats['del']}")
print(f"4. textes Fab réduits à 0,7 mm : {stats['fab']}")

open(PCB, "w").write(s)
print("PCB écrit.\n--- re-validation ---")
r = subprocess.run([sys.executable, os.path.join(HERE, "validate_pcb.py")],
                   capture_output=True, text=True)
print(r.stdout[-1500:] or r.stderr[-1500:])
sys.exit(r.returncode)
