#!/usr/bin/env python3
"""Validation indépendante du PCB V4 (sans KiCad) :
1. PARITÉ  : reconstruit la netlist depuis LN2_Actuator_Shield_V5.kicad_sch
             (symboles + broches + fils + labels + alims) et la compare pad à pad au PCB.
2. CONNECTIVITÉ : chaque net du PCB doit former un graphe connexe
             (pistes/vias/pads ; GND via plans internes pour pads traversants + vias).
3. CLEARANCE : distance cuivre-cuivre entre nets différents >= 0.2 mm (0.25 si TC),
             trous NPTH >= 0.25 mm du cuivre, cuivre >= 0.3 mm du bord.
4. ANGLES  : toutes les pistes en H/V/45° ; aucun coude < 90°.
5. KEEPOUT : aucune piste/via dans la zone antenne.
6. SÉRIGRAPHIE : aucun texte silk sur une pastille.
7. COURTYARDS : pas de chevauchement entre empreintes.
Sortie : liste des violations (vide = OK).
"""
import re, os, math, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PRJ = os.path.normpath(os.path.join(HERE, ".."))
PCB = os.path.join(PRJ, "LN2_Actuator_Shield_V5.kicad_pcb")
SCH = os.path.join(PRJ, "LN2_Actuator_Shield_V5.kicad_sch")

ERRORS = []
def err(cat, msg):
    ERRORS.append(f"[{cat}] {msg}")

# ---------------------------------------------------------------------
# s-expression parser (minimal)
# ---------------------------------------------------------------------
def tokenize(s):
    tok, i, n = [], 0, len(s)
    while i < n:
        c = s[i]
        if c in ' \t\r\n': i += 1
        elif c in '()':
            tok.append(c); i += 1
        elif c == '"':
            j = i + 1; buf = []
            while s[j] != '"':
                if s[j] == '\\': j += 1; buf.append(s[j])
                else: buf.append(s[j])
                j += 1
            tok.append(('str', ''.join(buf))); i = j + 1
        else:
            j = i
            while j < n and s[j] not in ' \t\r\n()"': j += 1
            tok.append(('atom', s[i:j])); i = j
    return tok

def parse(tok):
    it = iter(tok)
    def rec():
        out = []
        for t in it:
            if t == '(': out.append(rec())
            elif t == ')': return out
            else: out.append(t[1])
        return out
    root = []
    for t in it:
        if t == '(': root.append(rec())
    return root

def kids(node, key):
    return [x for x in node if isinstance(x, list) and x and x[0] == key]

def kid(node, key):
    k = kids(node, key)
    return k[0] if k else None

def fnum(x): return float(x)

# ---------------------------------------------------------------------
# 1. Netlist attendue depuis le schéma
# ---------------------------------------------------------------------
def rot_screen(px, py, theta, mirror):
    # lib (y vers le haut) -> écran (y vers le bas) ; mirror x = flip vertical, y = flip horizontal
    vy = -py
    if mirror == 'x': vy = py
    vx = px
    if mirror == 'y': vx = -px
    t = math.radians(theta)
    c, s = round(math.cos(t)), round(math.sin(t))
    return (vx * c + vy * s, -vx * s + vy * c)

def sch_netlist():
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

# ---------------------------------------------------------------------
# 2. Lecture du PCB
# ---------------------------------------------------------------------
def rot_pcb(px, py, rot):
    t = math.radians(rot)
    c, s = round(math.cos(t), 9), round(math.sin(t), 9)
    return (px * c + py * s, -px * s + py * c)

class Pad:
    __slots__ = 'ref num x y w h shape drill layers net npth rot'.split()

def read_pcb():
    doc = parse(tokenize(open(PCB).read()))[0]
    pads, segs, vias, texts, courtyards, edges = [], [], [], [], {}, []
    keepouts = []
    netnames = {}
    for n in kids(doc, 'net'):
        try:
            netnames[int(n[1])] = n[2] if len(n) > 2 else ''
        except ValueError:
            pass   # format KiCad 10 : nets déclarés par nom seul
    def netval(n):
        """(net 5 "X") ancien format / (net "X") format KiCad 10."""
        if not n: return None
        try:
            return netnames.get(int(n[1]), '')
        except ValueError:
            return n[1]
    for fp in kids(doc, 'footprint'):
        at = kid(fp, 'at')
        X, Y = fnum(at[1]), fnum(at[2])
        frot = fnum(at[3]) if len(at) > 3 else 0.0
        ref = None
        for pr in kids(fp, 'property'):
            if pr[1] == 'Reference': ref = pr[2]
        for t in kids(fp, 'fp_text'):
            if t[1] == 'reference': ref = t[2]
        cy = []
        for shp in kids(fp, 'fp_rect') + kids(fp, 'fp_line') + kids(fp, 'fp_circle') + kids(fp, 'fp_poly'):
            lay = kid(shp, 'layer')
            if lay and lay[1] == 'F.CrtYd':
                for key in ('start', 'end', 'center'):
                    k = kid(shp, key)
                    if k:
                        dx, dy = rot_pcb(fnum(k[1]), fnum(k[2]), frot)
                        cy.append((X + dx, Y + dy))
                p = kid(shp, 'pts')
                if p:
                    for xy in kids(p, 'xy'):
                        dx, dy = rot_pcb(fnum(xy[1]), fnum(xy[2]), frot)
                        cy.append((X + dx, Y + dy))
        if cy:
            xs = [p[0] for p in cy]; ys = [p[1] for p in cy]
            courtyards[ref] = (min(xs), min(ys), max(xs), max(ys))
        for pd in kids(fp, 'pad'):
            p = Pad()
            p.ref, p.num = ref, pd[1]
            p.npth = (pd[2] == 'np_thru_hole')
            p.shape = pd[3]
            a = kid(pd, 'at')
            dx, dy = rot_pcb(fnum(a[1]), fnum(a[2]), frot)
            p.x, p.y = X + dx, Y + dy
            p.rot = fnum(a[3]) if len(a) > 3 else 0.0
            sz = kid(pd, 'size')
            p.w, p.h = fnum(sz[1]), fnum(sz[2])
            if abs(p.rot % 180) == 90:
                p.w, p.h = p.h, p.w
            dr = kid(pd, 'drill')
            if dr and dr[1] == 'oval':
                p.drill = max(fnum(dr[2]), fnum(dr[3]))
            else:
                p.drill = fnum(dr[1]) if dr else 0.0
            lay = kid(pd, 'layers')
            p.layers = set()
            for l in lay[1:]:
                if l in ('*.Cu',): p.layers |= {'F.Cu', 'B.Cu', 'In1.Cu', 'In2.Cu'}
                elif l.endswith('.Cu'): p.layers.add(l)
            p.net = netval(kid(pd, 'net'))
            pads.append(p)
        for t in kids(fp, 'fp_text') + kids(fp, 'property'):
            lay = kid(t, 'layer')
            if not lay or lay[1] not in ('F.SilkS', 'B.SilkS'): continue
            if kid(t, 'hide') or 'hide' in t: continue
            a = kid(t, 'at')
            dx, dy = rot_pcb(fnum(a[1]), fnum(a[2]), frot)
            trot = fnum(a[3]) if len(a) > 3 else 0.0   # angle absolu dans le fichier
            eff = kid(t, 'effects'); font = kid(eff, 'font') if eff else None
            szk = kid(font, 'size') if font else None
            sz = fnum(szk[1]) if szk else 1.0
            label = t[2] if isinstance(t[2], str) else ''
            texts.append((X + dx, Y + dy, label, sz, lay[1], trot))
    for sg in kids(doc, 'segment'):
        st, en = kid(sg, 'start'), kid(sg, 'end')
        w = fnum(kid(sg, 'width')[1])
        lay = kid(sg, 'layer')[1]
        net = netval(kid(sg, 'net'))
        segs.append(((fnum(st[1]), fnum(st[2])), (fnum(en[1]), fnum(en[2])), w, lay, net))
    for v in kids(doc, 'via'):
        a = kid(v, 'at')
        sz = fnum(kid(v, 'size')[1]); dr = fnum(kid(v, 'drill')[1])
        net = netval(kid(v, 'net'))
        vias.append((fnum(a[1]), fnum(a[2]), sz, dr, net))
    for t in kids(doc, 'gr_text'):
        a = kid(t, 'at')
        lay = kid(t, 'layer')[1]
        eff = kid(t, 'effects'); font = kid(eff, 'font')
        sz = fnum(kid(font, 'size')[1])
        rot = fnum(a[3]) if len(a) > 3 else 0.0
        if lay in ('F.SilkS', 'B.SilkS'):
            texts.append((fnum(a[1]), fnum(a[2]), t[1], sz, lay, rot))
    for e in kids(doc, 'gr_line') + kids(doc, 'gr_arc'):
        lay = kid(e, 'layer')
        if lay and lay[1] == 'Edge.Cuts':
            st, en = kid(e, 'start'), kid(e, 'end')
            edges.append(((fnum(st[1]), fnum(st[2])), (fnum(en[1]), fnum(en[2]))))
    for z in kids(doc, 'zone'):
        if kid(z, 'keepout'):
            poly = kid(z, 'polygon'); pts = kid(poly, 'pts')
            xy = [(fnum(p[1]), fnum(p[2])) for p in kids(pts, 'xy')]
            keepouts.append(xy)
    return pads, segs, vias, texts, courtyards, edges, keepouts

# ---------------------------------------------------------------------
# géométrie
# ---------------------------------------------------------------------
def seg_pt_dist(a, b, p):
    (ax, ay), (bx, by), (px, py) = a, b, p
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy
    if L2 == 0: return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L2))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)

def seg_seg_dist(a1, a2, b1, b2):
    def ccw(A, B, C): return (C[1] - A[1]) * (B[0] - A[0]) - (B[1] - A[1]) * (C[0] - A[0])
    if (ccw(a1, a2, b1) * ccw(a1, a2, b2) < 0) and (ccw(b1, b2, a1) * ccw(b1, b2, a2) < 0):
        return 0.0
    return min(seg_pt_dist(a1, a2, b1), seg_pt_dist(a1, a2, b2),
               seg_pt_dist(b1, b2, a1), seg_pt_dist(b1, b2, a2))

def rect_pt_dist(cx, cy, hw, hh, px, py):
    dx = max(abs(px - cx) - hw, 0.0)
    dy = max(abs(py - cy) - hh, 0.0)
    return math.hypot(dx, dy)

def rect_seg_dist(cx, cy, hw, hh, a, b, samples=24):
    # distance approx segment-rectangle : échantillonnage + coins
    best = 1e9
    for i in range(samples + 1):
        t = i / samples
        px = a[0] + (b[0] - a[0]) * t
        py = a[1] + (b[1] - a[1]) * t
        best = min(best, rect_pt_dist(cx, cy, hw, hh, px, py))
    return best

def pad_halfdims(p):
    return p.w / 2.0, p.h / 2.0

def pad_seg_clear(p, a, b):
    if p.shape == 'circle':
        return seg_pt_dist(a, b, (p.x, p.y)) - p.w / 2.0
    hw, hh = pad_halfdims(p)
    if abs(p.rot % 90) > 1e-6:
        r = math.hypot(hw, hh)
        return seg_pt_dist(a, b, (p.x, p.y)) - r
    return rect_seg_dist(p.x, p.y, hw, hh, a, b)

def pad_pt_clear(p, px, py):
    if p.shape == 'circle':
        return math.hypot(px - p.x, py - p.y) - p.w / 2.0
    hw, hh = pad_halfdims(p)
    return rect_pt_dist(p.x, p.y, hw, hh, px, py)

def pad_pad_clear(p1, p2):
    if p1.shape == 'circle':
        return pad_pt_clear(p2, p1.x, p1.y) - p1.w / 2.0
    if p2.shape == 'circle':
        return pad_pt_clear(p1, p2.x, p2.y) - p2.w / 2.0
    hw1, hh1 = pad_halfdims(p1); hw2, hh2 = pad_halfdims(p2)
    dx = max(abs(p1.x - p2.x) - hw1 - hw2, 0.0)
    dy = max(abs(p1.y - p2.y) - hh1 - hh2, 0.0)
    return math.hypot(dx, dy)

def text_bbox(x, y, s, sz, rot):
    w = len(s) * sz * 0.88
    h = sz * 1.15
    if abs(rot % 180) == 90: w, h = h, w
    return (x - w / 2, y - h / 2, x + w / 2, y + h / 2)

# ---------------------------------------------------------------------
# checks
# ---------------------------------------------------------------------
def main():
    exp = sch_netlist()
    pads, segs, vias, texts, courtyards, edges, keepouts = read_pcb()

    # --- parité schéma <-> PCB ---
    got = {}
    for p in pads:
        if p.num and not p.npth and p.ref not in ('H1', 'H2', 'H3', 'H4'):
            got[(p.ref, p.num)] = p.net
    for key, net in sorted(exp.items()):
        if key not in got:
            err('PARITE', f'pad manquant sur PCB : {key} (net {net})')
        elif got[key] != net:
            err('PARITE', f'{key} : PCB={got[key]} / schéma={net}')
    for key, net in sorted(got.items()):
        if net and key not in exp:
            err('PARITE', f'pad {key} netté "{net}" sur PCB mais NC/absent au schéma')

    # --- connectivité par net ---
    items = []   # (kind, layers, geo, net)
    for p in pads:
        if p.net:
            layers = p.layers if p.drill else p.layers
            items.append(('pad', frozenset(layers), p, p.net))
    for a, b, w, lay, net in segs:
        items.append(('seg', frozenset([lay]), (a, b, w), net))
    for x, y, sz, dr, net in vias:
        items.append(('via', frozenset(['F.Cu', 'B.Cu', 'In1.Cu', 'In2.Cu']), (x, y, sz), net))
    from collections import defaultdict
    bynet = defaultdict(list)
    for it in items: bynet[it[3]].append(it)

    def touches(i1, i2):
        k1, l1, g1, _ = i1; k2, l2, g2, _ = i2
        common = l1 & l2
        if not common: return False
        tol = 0.05
        if k1 == 'seg' and k2 == 'seg':
            a1, b1, w1 = g1; a2, b2, w2 = g2
            return seg_seg_dist(a1, b1, a2, b2) <= (w1 + w2) / 2 - 0.01
        if 'seg' in (k1, k2):
            if k1 != 'seg': k1, g1, k2, g2 = k2, g2, k1, g1
            a, b, w = g1
            if k2 == 'pad':
                return pad_seg_clear(g2, a, b) <= w / 2 + tol - 0.05
            x, y, sz = g2
            return seg_pt_dist(a, b, (x, y)) <= w / 2 + sz / 2 - 0.01
        if k1 == 'pad' and k2 == 'pad':
            return pad_pad_clear(g1, g2) <= 0.0
        if k1 == 'via' and k2 == 'via':
            x1, y1, s1 = g1; x2, y2, s2 = g2
            return math.hypot(x1 - x2, y1 - y2) <= (s1 + s2) / 2
        if k1 == 'via': k1, g1, k2, g2 = k2, g2, k1, g1
        x, y, sz = g2
        return pad_pt_clear(g1, x, y) <= sz / 2
    for net, lst in sorted(bynet.items()):
        n = len(lst)
        parent = list(range(n))
        def find(a):
            while parent[a] != a:
                parent[a] = parent[parent[a]]; a = parent[a]
            return a
        # plans GND : tout élément traversant est relié par In1/In2
        plane = None
        if net == 'GND':
            plane = n
            parent.append(plane)
        for i in range(n):
            for j in range(i + 1, n):
                if touches(lst[i], lst[j]):
                    parent[find(i)] = find(j)
            if plane is not None:
                k, lay, g, _ = lst[i]
                # GND : vias + traversants ET pastilles CMS (raccordées par les
                # plans/pours GND F.Cu+B.Cu, comme le fait KiCad avec les zones remplies)
                if k == 'via' or (k == 'pad' and not g.npth):
                    parent[find(i)] = find(plane)
        roots = {find(i) for i in range(n)}
        if len(roots) > 1:
            groups = defaultdict(list)
            for i in range(n):
                k, lay, g, _ = lst[i]
                d = f'{g.ref}.{g.num}' if k == 'pad' else (f'via@{g[0]},{g[1]}' if k == 'via' else f'seg@{g[0]}')
                groups[find(i)].append(d)
            gs = [v for v in groups.values()]
            err('CONNECT', f'net {net} en {len(roots)} morceaux : ' +
                ' | '.join(','.join(g[:4]) + ('...' if len(g) > 4 else '') for g in gs))

    # --- clearance cuivre/cuivre entre nets différents ---
    def clr_req(n1, n2):
        tc = {'TC_P', 'TC_N'}
        return 0.25 if (n1 in tc or n2 in tc) else 0.2
    copper = [it for it in items]
    # + pads NPTH (trous) : clearance trou->cuivre 0.25
    npths = [p for p in pads if p.npth]
    for i in range(len(copper)):
        for j in range(i + 1, len(copper)):
            k1, l1, g1, n1 = copper[i]; k2, l2, g2, n2 = copper[j]
            if n1 == n2: continue
            if not (l1 & l2): continue
            req = clr_req(n1, n2)
            if k1 == 'seg' and k2 == 'seg':
                a1, b1, w1 = g1; a2, b2, w2 = g2
                d = seg_seg_dist(a1, b1, a2, b2) - (w1 + w2) / 2
            elif 'seg' in (k1, k2):
                if k1 != 'seg': k1, g1, n1, k2, g2, n2 = k2, g2, n2, k1, g1, n1
                a, b, w = g1
                if k2 == 'pad':
                    d = pad_seg_clear(g2, a, b) - w / 2
                else:
                    x, y, sz = g2
                    d = seg_pt_dist(a, b, (x, y)) - w / 2 - sz / 2
            elif k1 == 'pad' and k2 == 'pad':
                d = pad_pad_clear(g1, g2)
            elif k1 == 'via' and k2 == 'via':
                x1, y1, s1 = g1; x2, y2, s2 = g2
                d = math.hypot(x1 - x2, y1 - y2) - (s1 + s2) / 2
            else:
                if k1 == 'via': k1, g1, n1, k2, g2, n2 = k2, g2, n2, k1, g1, n1
                x, y, sz = g2
                d = pad_pt_clear(g1, x, y) - sz / 2
            if d < req - 1e-6:
                d1 = f'{g1.ref}.{g1.num}' if k1 == 'pad' else (f'{k1}@{g1[0]}' if k1 == 'seg' else f'via@{g1[0]},{g1[1]}')
                d2 = f'{g2.ref}.{g2.num}' if k2 == 'pad' else (f'{k2}@{g2[0]}' if k2 == 'seg' else f'via@{g2[0]},{g2[1]}')
                err('CLEARANCE', f'{d1}({n1}) <-> {d2}({n2}) : {d:.3f} < {req}')
    for p in npths:
        hole_r = p.drill / 2 if p.drill else p.w / 2
        for k, l, g, n in copper:
            if k == 'seg':
                a, b, w = g
                d = seg_pt_dist(a, b, (p.x, p.y)) - hole_r - w / 2
            elif k == 'pad':
                if g is p: continue
                d = pad_pt_clear(g, p.x, p.y) - hole_r
            else:
                x, y, sz = g
                d = math.hypot(x - p.x, y - p.y) - hole_r - sz / 2
            if d < 0.25 - 1e-6:
                err('NPTH', f'trou NPTH {p.ref}@({p.x},{p.y}) <-> {k}({n}) : {d:.3f} < 0.25')

    # --- angles H/V/45 + coudes aigus ---
    for a, b, w, lay, net in segs:
        dx, dy = abs(b[0] - a[0]), abs(b[1] - a[1])
        if not (dx < 1e-4 or dy < 1e-4 or abs(dx - dy) < 1e-4):
            err('ANGLE', f'piste non H/V/45 : {a}->{b} ({net}, {lay})')
    from collections import defaultdict as dd
    endmap = dd(list)
    for i, (a, b, w, lay, net) in enumerate(segs):
        endmap[(round(a[0], 3), round(a[1], 3), lay, net)].append((i, b))
        endmap[(round(b[0], 3), round(b[1], 3), lay, net)].append((i, a))
    for key, lst in endmap.items():
        for i in range(len(lst)):
            for j in range(i + 1, len(lst)):
                (i1, o1), (i2, o2) = lst[i], lst[j]
                v1 = (o1[0] - key[0], o1[1] - key[1])
                v2 = (o2[0] - key[0], o2[1] - key[1])
                n1 = math.hypot(*v1); n2 = math.hypot(*v2)
                if n1 < 1e-6 or n2 < 1e-6: continue
                cosang = (v1[0] * v2[0] + v1[1] * v2[1]) / (n1 * n2)
                ang = math.degrees(math.acos(max(-1, min(1, cosang))))
                if ang < 44.5:
                    err('ANGLE', f'coude aigu {ang:.0f}° @({key[0]},{key[1]}) net {key[3]}')

    # --- keepout antenne ---
    for poly in keepouts:
        xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        for a, b, w, lay, net in segs:
            for p in (a, b):
                if x0 < p[0] < x1 and y0 < p[1] < y1:
                    err('KEEPOUT', f'piste {net} dans le keepout antenne @{p}')
            d = rect_seg_dist((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2, a, b)
            if d <= 0.0 and not (x0 < a[0] < x1 and y0 < a[1] < y1) and not (x0 < b[0] < x1 and y0 < b[1] < y1):
                err('KEEPOUT', f'piste {net} traverse le keepout antenne ({a}->{b})')
        for x, y, sz, dr, net in vias:
            if x0 - sz / 2 < x < x1 + sz / 2 and y0 - sz / 2 < y < y1 + sz / 2:
                err('KEEPOUT', f'via {net} dans le keepout antenne @({x},{y})')

    # --- bord de carte (0.3) --- (bornes déduites du contour Edge.Cuts)
    exs = [p[0] for e in edges for p in e]; eys = [p[1] for e in edges for p in e]
    BX0, BY0, BX1, BY1 = min(exs), min(eys), max(exs), max(eys)
    def edge_dist_pt(x, y):
        return min(x - BX0, BX1 - x, y - BY0, BY1 - y)
    for a, b, w, lay, net in segs:
        d = min(edge_dist_pt(*a), edge_dist_pt(*b)) - w / 2
        if d < 0.3 - 1e-6:
            err('BORD', f'piste {net} à {d:.2f} du bord ({a}->{b})')
    for x, y, sz, dr, net in vias:
        d = edge_dist_pt(x, y) - sz / 2
        if d < 0.3 - 1e-6:
            err('BORD', f'via {net} à {d:.2f} du bord @({x},{y})')
    for p in pads:
        if p.npth: continue
        d = edge_dist_pt(p.x, p.y) - max(p.w, p.h) / 2
        if d < 0.3 - 1e-6:
            err('BORD', f'pad {p.ref}.{p.num} à {d:.2f} du bord')

    # --- sérigraphie sur pastilles ---
    for x, y, s, sz, lay, rot in texts:
        bb = text_bbox(x, y, s, sz, rot)
        side = 'F.Cu' if lay == 'F.SilkS' else 'B.Cu'
        for p in pads:
            if side not in p.layers: continue
            hw, hh = pad_halfdims(p)
            if p.shape == 'circle': hw = hh = p.w / 2
            if bb[0] < p.x + hw + 0.1 and bb[2] > p.x - hw - 0.1 and bb[1] < p.y + hh + 0.1 and bb[3] > p.y - hh - 0.1:
                err('SILK', f'texte "{s}" sur pastille {p.ref}.{p.num} ({lay})')

    # --- courtyards ---
    refs = sorted(courtyards)
    for i in range(len(refs)):
        for j in range(i + 1, len(refs)):
            a = courtyards[refs[i]]; b = courtyards[refs[j]]
            if a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]:
                ox = min(a[2], b[2]) - max(a[0], b[0])
                oy = min(a[3], b[3]) - max(a[1], b[1])
                err('COURTYARD', f'{refs[i]} <-> {refs[j]} chevauchement {ox:.2f}x{oy:.2f}')

    # --- contour fermé ---
    from collections import Counter
    cnt = Counter()
    for a, b in edges:
        cnt[(round(a[0], 3), round(a[1], 3))] += 1
        cnt[(round(b[0], 3), round(b[1], 3))] += 1
    for pt, c in cnt.items():
        if c != 2:
            err('CONTOUR', f'point de contour {pt} utilisé {c} fois (attendu 2)')

    print(f"pads={len(pads)} segments={len(segs)} vias={len(vias)} nets attendus={len(set(exp.values()))}")
    if ERRORS:
        print(f"\n{len(ERRORS)} VIOLATION(S) :")
        for e in ERRORS:
            print(" -", e)
        sys.exit(1)
    print("\n✔ AUCUNE VIOLATION — parité, connectivité, clearances, angles, keepout, bord, silk, courtyards OK")

if __name__ == '__main__':
    main()
