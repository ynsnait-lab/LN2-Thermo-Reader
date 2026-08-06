#!/usr/bin/env python3
"""Adapte validate_pcb.py au schéma HIÉRARCHIQUE V4 : sch_netlist() lit la racine
puis toutes les feuilles (Sheetfile), et fusionne la connectivité par labels
globaux / symboles d'alimentation. Idempotent."""
import os, re

HERE = os.path.dirname(os.path.abspath(__file__))
VP = os.path.join(HERE, "validate_pcb.py")
src = open(VP).read()

NEW = '''def sch_netlist():
    # V4 : schéma hiérarchique — racine + feuilles référencées par Sheetfile.
    rootdoc = parse(tokenize(open(SCH).read()))[0]
    docs = [rootdoc]
    base = os.path.dirname(SCH)
    for sh in kids(rootdoc, 'sheet'):
        for pr in kids(sh, 'property'):
            if pr[1] == 'Sheetfile':
                docs.append(parse(tokenize(open(os.path.join(base, pr[2])).read()))[0])
    libpins = {}   # lib_id -> [(num, name, x, y)] (identique dans toutes les feuilles)
    for doc in docs:
        for ls in kids(doc, 'lib_symbols'):
            for sym in kids(ls, 'symbol'):
                lid = sym[1]
                pins = []
                for sub in kids(sym, 'symbol'):
                    for pin in kids(sub, 'pin'):
                        at = kid(pin, 'at')
                        num = kid(pin, 'number')[1]
                        namek = kid(pin, 'name')
                        nm = namek[1] if namek else ''
                        pins.append((num, nm, fnum(at[1]), fnum(at[2])))
                libpins[lid] = pins
    wires = []      # (fidx, (x1,y1), (x2,y2))
    junctions = []  # (fidx, (x,y))
    ncs = set()     # (fidx, (x,y))
    pinnodes = []   # (fidx, x, y, ref, padnum, pinname)
    powernodes = [] # (fidx, x, y, netname|None)
    labels = []     # (fidx, x, y, name)
    for f, doc in enumerate(docs):
        for w in kids(doc, 'wire'):
            pts = kid(w, 'pts'); xs = kids(pts, 'xy')
            wires.append((f, (fnum(xs[0][1]), fnum(xs[0][2])), (fnum(xs[1][1]), fnum(xs[1][2]))))
        for j in kids(doc, 'junction'):
            at = kid(j, 'at'); junctions.append((f, (fnum(at[1]), fnum(at[2]))))
        for nc in kids(doc, 'no_connect'):
            at = kid(nc, 'at'); ncs.add((f, (fnum(at[1]), fnum(at[2]))))
        for gl in kids(doc, 'global_label'):
            at = kid(gl, 'at'); labels.append((f, fnum(at[1]), fnum(at[2]), gl[1]))
        for sym in kids(doc, 'symbol'):
            lid = kid(sym, 'lib_id')[1]
            at = kid(sym, 'at')
            X, Y = fnum(at[1]), fnum(at[2])
            theta = fnum(at[3]) if len(at) > 3 else 0.0
            mir = kid(sym, 'mirror')
            mirror = mir[1] if mir else None
            ref = None; val = None
            for pr in kids(sym, 'property'):
                if pr[1] == 'Reference': ref = pr[2]
                if pr[1] == 'Value': val = pr[2]
            if lid not in libpins:
                err('SCH', f'lib_id inconnu {lid}'); continue
            for num, nm, px, py in libpins[lid]:
                dx, dy = rot_screen(px, py, theta, mirror)
                gx, gy = round(X + dx, 3), round(Y + dy, 3)
                if lid.startswith('LN2_power:'):
                    if lid.endswith('PWR_FLAG'):
                        powernodes.append((f, gx, gy, None))
                    else:
                        powernodes.append((f, gx, gy, val))
                else:
                    pinnodes.append((f, gx, gy, ref, num, nm))
    parent = {}
    def find(a):
        parent.setdefault(a, a)
        while parent[a] != a:
            parent[a] = parent[parent[a]]; a = parent[a]
        return a
    def union(a, b):
        parent[find(a)] = find(b)
    def on_seg(p, a, b, tol=0.01):
        (px, py), (ax, ay), (bx, by) = p, a, b
        cross = (bx - ax) * (py - ay) - (by - ay) * (px - ax)
        if abs(cross) > tol * (abs(bx - ax) + abs(by - ay) + 1): return False
        dot = (px - ax) * (bx - ax) + (py - ay) * (by - ay)
        L2 = (bx - ax) ** 2 + (by - ay) ** 2
        return -tol <= dot and dot <= L2 + tol
    for i, (f, a, b) in enumerate(wires):
        union(('w', i), ('p', f, a)); union(('w', i), ('p', f, b))
    for i, (f, a, b) in enumerate(wires):
        for j, (f2, c, d) in enumerate(wires):
            if i == j or f != f2: continue
            for p in (a, b):
                if on_seg(p, c, d): union(('w', i), ('w', j))
    for f, jp in junctions:
        for i, (f2, a, b) in enumerate(wires):
            if f == f2 and on_seg(jp, a, b): union(('p', f, jp), ('w', i))
    def attach(f, x, y):
        p = (x, y)
        for i, (f2, a, b) in enumerate(wires):
            if f == f2 and on_seg(p, a, b):
                union(('p', f, p), ('w', i)); return True
        return False
    clusters_pins = {}
    for f, gx, gy, ref, num, nm in pinnodes:
        attach(f, gx, gy)
        clusters_pins.setdefault(find(('p', f, (gx, gy))), []).append((ref, num, nm, f, gx, gy))
    names = {}
    for f, gx, gy, name in powernodes:
        attach(f, gx, gy)
        r = find(('p', f, (gx, gy)))
        if name: names.setdefault(r, set()).add(name)
    for f, gx, gy, name in labels:
        attach(f, gx, gy)
        r = find(('p', f, (gx, gy)))
        names.setdefault(r, set()).add(name)
    net_of_pad = {}
    for root, plist in clusters_pins.items():
        nset = names.get(root, set())
        if len(nset) > 1:
            err('SCH', f'plusieurs noms sur un même net : {nset}')
        if nset:
            nm = sorted(nset)[0]
        else:
            if len(plist) == 1:
                ref, num, pnm, f, gx, gy = plist[0]
                if (f, (gx, gy)) not in ncs:
                    err('SCH', f'broche flottante sans no_connect : {ref}.{num} @f{f}({gx},{gy})')
                continue
            ref, num, pnm, _, _, _ = sorted(plist)[0]
            nm = f'Net-({ref}-{pnm if pnm and pnm != "~" else "Pad" + num})'
        for ref, num, pnm, _, _, _ in plist:
            net_of_pad[(ref, num)] = nm
    return net_of_pad
'''

if "V4 : schéma hiérarchique" in src:
    print("validate_pcb.py : déjà patché")
else:
    m0 = src.index("def sch_netlist():")
    marker = "# ---------------------------------------------------------------------\n# 2. Lecture du PCB"
    m1 = src.index(marker)
    src = src[:m0] + NEW + "\n" + src[m1:]
    open(VP, "w").write(src)
    print("validate_pcb.py : sch_netlist() remplacé (multi-feuilles)")
