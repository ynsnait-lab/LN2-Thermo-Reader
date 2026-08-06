#!/usr/bin/env python3
"""Autorouteur V8 — grille A* 0,1 mm, 2 couches signal (F.Cu / B.Cu).
Couches internes = plans GND ; masses raccordées par via-stub (CMS) ou plan (THT).

A* vectorisé numpy + checkpoint : chaque appel route pendant ~33 s puis sauvegarde
son état (tools/_state_v8.pkl) et écrit tools/_routes_v8.py. Relancer jusqu'à
"COMPLETE". Ensuite : gen_v8.py puis validate_v8.py.
"""
import os, sys, math, heapq, time, pickle
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import validate_pcb as V
V.PCB = os.path.join(V.PRJ, "LN2_Actuator_V8.kicad_pcb")
import netlist_v8 as N

G = 0.1; CLR = 0.2; CLR_TC = 0.25; EDGE = 0.3; NPTH_CLR = 0.25
VIA_D = 0.8; LAYERS = ["F.Cu", "B.Cu"]
BUDGET = float(os.environ.get("BUDGET", 33.0))
STATE = os.path.join(HERE, "_state_v8.pkl")
OUT = os.path.join(HERE, "_routes_v8.py")

# Largeurs V8 (mm) : puissance dimensionnee en courant, signaux fins pour
# passer entre les pastilles a pas fin (USB-C 0,5 mm, SOT-563).
# SW_BOOST 0,25 : la pastille du SOT-563 ne fait que 0,30 mm de large, c'est
# ELLE le goulot ; la liaison U4.5->L3.2 fait ~3 mm (5,8 mOhm a 1 A).
WIDTH = {"SYS":0.4,"SW_BOOST":0.25,"V5BST":0.4,"+5V":0.5,
         "VBAT":0.5,"VCHG":0.4,"V5EXT":0.4,"V5EXT_RAW":0.4,"VBUS_USB":0.4,
         "+3V3":0.35,"GND":0.4,"TC_P":0.4,"TC_N":0.4}
def width(net): return WIDTH.get(net, 0.2)    # signaux 0,2 mm
def via_r(w): return 0.4 if w >= 0.35 else 0.3   # via 0.8mm (alim) ou 0.6mm (signal)

pads, segs, vias0, texts, courtyards, edges, keepouts = V.read_pcb()
NETID = {name: code for code, name in N.NETS}

exs = [p[0] for e in edges for p in e]; eys = [p[1] for e in edges for p in e]
X0 = min(exs) - 1.0; Y0 = min(eys) - 1.0
NX = int((max(exs) + 1.0 - X0) / G) + 1
NY = int((max(eys) + 1.0 - Y0) / G) + 1
def ci(x): return int(round((x - X0) / G))
def cj(y): return int(round((y - Y0) / G))
def cx(i): return round(X0 + i * G, 2)
def cy(j): return round(Y0 + j * G, 2)
BX0, BY0, BX1, BY1 = min(exs), min(eys), max(exs), max(eys); Rc = 3.0

xs_grid = X0 + np.arange(NX) * G; ys_grid = Y0 + np.arange(NY) * G
XX, YY = np.meshgrid(xs_grid, ys_grid)
inside = ((XX >= BX0+EDGE) & (XX <= BX1-EDGE) & (YY >= BY0+EDGE) & (YY <= BY1-EDGE))
for (cxr, cyr, sx, sy) in [(BX0+Rc,BY0+Rc,-1,-1),(BX1-Rc,BY0+Rc,1,-1),
                           (BX1-Rc,BY1-Rc,1,1),(BX0+Rc,BY1-Rc,-1,1)]:
    incorner = (sx*(XX-cxr) > 0) & (sy*(YY-cyr) > 0)
    far = ((XX-cxr)**2 + (YY-cyr)**2) > (Rc-EDGE)**2
    inside &= ~(incorner & far)
base = ~inside
via_forbid = np.zeros((NY, NX), bool)
for poly in keepouts:
    xmn=min(p[0] for p in poly); xmx=max(p[0] for p in poly)
    ymn=min(p[1] for p in poly); ymx=max(p[1] for p in poly)
    m = (XX>=xmn)&(XX<=xmx)&(YY>=ymn)&(YY<=ymx); base|=m; via_forbid|=m
for p in pads:
    if p.npth:
        r=p.drill/2+NPTH_CLR; m=((XX-p.x)**2+(YY-p.y)**2)<=r*r; base|=m; via_forbid|=m
via_forbid |= base

def pad_layers(p):
    out=[]
    if "F.Cu" in p.layers: out.append(0)
    if "B.Cu" in p.layers: out.append(1)
    return out or [0]

def stamp(ownerL, cxx, cyy, hw, hh, nid, circle=False):
    i0,i1 = max(0,ci(cxx-hw)), min(NX-1,ci(cxx+hw))
    j0,j1 = max(0,cj(cyy-hh)), min(NY-1,cj(cyy+hh))
    if circle:
        sub = ((XX[j0:j1+1,i0:i1+1]-cxx)**2+(YY[j0:j1+1,i0:i1+1]-cyy)**2) <= hw*hw
        reg = ownerL[j0:j1+1,i0:i1+1]; reg[sub] = nid
    else:
        ownerL[j0:j1+1,i0:i1+1] = nid

def pad_cells(p):
    cells=[]
    if p.shape=="circle":
        r=p.w/2
        for j in range(max(0,cj(p.y-r)),min(NY,cj(p.y+r)+1)):
            for i in range(max(0,ci(p.x-r)),min(NX,ci(p.x+r)+1)):
                if (xs_grid[i]-p.x)**2+(ys_grid[j]-p.y)**2 <= (r+1e-6)**2: cells.append((i,j))
    else:
        hw,hh=p.w/2,p.h/2
        for j in range(max(0,cj(p.y-hh)),min(NY,cj(p.y+hh)+1)):
            for i in range(max(0,ci(p.x-hw)),min(NX,ci(p.x+hw)+1)): cells.append((i,j))
    return cells

def dilate(mask, r):
    if r<=0: return mask.copy()
    out=mask
    for _ in range(r):
        n=out.copy()
        n[1:,:]|=out[:-1,:]; n[:-1,:]|=out[1:,:]; n[:,1:]|=out[:,:-1]; n[:,:-1]|=out[:,1:]
        n[1:,1:]|=out[:-1,:-1]; n[:-1,:-1]|=out[1:,1:]; n[1:,:-1]|=out[:-1,1:]; n[:-1,1:]|=out[1:,:-1]
        out=n
    return out

# =====================================================================
# DEGAGEMENTS DE PASTILLES A PAS FIN (« fan-out »)
# ---------------------------------------------------------------------
# Une pastille de SOT-563 fait 0,30 mm de large et la rangee CMS de l'USB-C
# est au pas 0,50 mm : impossible d'en sortir avec la largeur du TRONC
# (0,4 mm) sans violer l'isolement. On pose donc a la main un court troncon
# FIN dans l'axe de la broche ; l'autorouteur repart de son extremite, la ou
# il y a de la place pour la largeur nominale. C'est le fan-out classique.
#   (ref, pad, dx, dy, longueur mm, largeur mm)
STUBS = [
    ("U4", "5",  0, -1, 1.4, 0.2),   # SW_BOOST : broche centrale du SOT-563
    ("U4", "2",  0,  1, 1.4, 0.2),   # EN_BOOST : broche centrale
    ("U4", "3",  1,  0, 1.6, 0.2),   # SYS (VIN) : degagement lateral, sinon le
                                     # tronc 0,4 mm ne passe pas entre les
                                     # degagements voisins EN/FB
    ("U4", "6",  0, -1, 1.4, 0.2),   # V5BST (VOUT)
    ("U4", "1",  0,  1, 1.4, 0.2),   # FB
    ("J11", "A5", -1, 0, 1.6, 0.2),  # CC1 : rangee CMS pas 0,5 mm
]
PAD_BY = {(p.ref, p.num): p for p in pads}
STUB_CELLS = {}
def seg_cells(x1, y1, x2, y2, hw):
    """cellules couvertes par un troncon de demi-largeur hw."""
    out = []
    n = max(2, int(math.hypot(x2 - x1, y2 - y1) / G) + 1)
    rb = int(math.ceil(round(hw / G, 6)))
    for k in range(n + 1):
        t = k / n
        i0, j0 = ci(x1 + t * (x2 - x1)), cj(y1 + t * (y2 - y1))
        for dj in range(-rb, rb + 1):
            for di in range(-rb, rb + 1):
                if 0 <= i0 + di < NX and 0 <= j0 + dj < NY:
                    out.append((i0 + di, j0 + dj))
    return out

def place_stubs():
    for (ref, num, dx, dy, ln, w) in STUBS:
        p = PAD_BY.get((ref, num))
        if p is None or not p.net:
            continue
        x2, y2 = round(p.x + dx * ln, 3), round(p.y + dy * ln, 3)
        ROUTES.append((p.net, w, "F.Cu", [(p.x, p.y), (x2, y2)]))
        nid = NETID[p.net]
        cells = seg_cells(p.x, p.y, x2, y2, w / 2)
        for (i, j) in cells:
            owner[0][j, i] = nid
        STUB_CELLS.setdefault((ref, num), []).extend(cells)

# ---- état ----
if os.environ.get("FRESH") == "1" and os.path.exists(STATE):
    try: os.remove(STATE)
    except OSError: open(STATE, "wb").write(b"")   # neutralise
if os.path.exists(STATE) and os.path.getsize(STATE) > 0:
    st = pickle.load(open(STATE, "rb"))
    owner = st["owner"]; ROUTES = st["routes"]; VIAS = st["vias"]; done = set(st["done"])
    for (ref, num, dx, dy, ln, w) in STUBS:
        p = PAD_BY.get((ref, num))
        if p is not None and p.net:
            STUB_CELLS.setdefault((ref, num), []).extend(
                seg_cells(p.x, p.y, p.x + dx * ln, p.y + dy * ln, w / 2))
    print(f"reprise : {len(done)} nets faits, {len(ROUTES)} routes", flush=True)
else:
    owner = [np.zeros((NY,NX),np.int16), np.zeros((NY,NX),np.int16)]
    for p in pads:
        if p.npth: continue
        nid = NETID.get(p.net,0) if p.net else 0
        if nid==0 and p.net!="GND": nid=-1
        for L in pad_layers(p):
            stamp(owner[L], p.x, p.y, p.w/2, p.h/2, nid, circle=(p.shape=="circle"))
    ROUTES=[]; VIAS=[]; done=set()
    place_stubs()
    print(f"init : grille {NX}x{NY}, {len(STUBS)} degagements poses", flush=True)

# ---- A* arrays ----
gsc = np.empty((2,NY,NX), np.float32)
closed = np.empty((2,NY,NX), bool)
came = np.zeros((2,NY,NX), np.int8)
DIRS=[(1,0,1.0),(-1,0,1.0),(0,1,1.0),(0,-1,1.0),(1,1,1.4142),(1,-1,1.4142),(-1,1,1.4142),(-1,-1,1.4142)]
EPS=1.15; VIA_COST=14.0; CAP=int(os.environ.get("CAP", 900000))

def astar(blocked, via_blk, starts, goals_set, goal_pts):
    gsc.fill(1e18); closed.fill(False)
    pq=[]; cnt=0
    gpx=np.array([g[0] for g in goal_pts]); gpy=np.array([g[1] for g in goal_pts])
    def h(i,j):
        return float(np.min(np.hypot(gpx-i, gpy-j)))
    for (i,j,L) in starts:
        if 0.0 < gsc[L,j,i]:
            gsc[L,j,i]=0.0; cnt+=1; heapq.heappush(pq,(EPS*h(i,j),0.0,cnt,i,j,L))
    exp=0
    while pq:
        f,g,_,i,j,L = heapq.heappop(pq)
        if closed[L,j,i]: continue
        closed[L,j,i]=True
        if (i,j,L) in goals_set:      # but SPÉCIFIQUE À LA COUCHE (pastille CMS = 1 couche)
            return (i,j,L)
        exp+=1
        if exp>CAP: return None
        blL=blocked[L]
        for k in range(8):
            dx,dy,cost=DIRS[k]; ni=i+dx; nj=j+dy
            if ni<0 or nj<0 or ni>=NX or nj>=NY: continue
            if blL[nj,ni] or closed[L,nj,ni]: continue
            if dx and dy and (blL[j,ni] or blL[nj,i]): continue
            ng=g+cost
            if ng<gsc[L,nj,ni]:
                gsc[L,nj,ni]=ng; came[L,nj,ni]=k; cnt+=1
                heapq.heappush(pq,(ng+EPS*h(ni,nj),ng,cnt,ni,nj,L))
        if not via_blk[j,i]:      # via autorisé seulement si dégagé (rayon via + clr)
            L2=1-L
            if not closed[L2,j,i]:
                ng=g+VIA_COST
                if ng<gsc[L2,j,i]:
                    gsc[L2,j,i]=ng; came[L2,j,i]=8; cnt+=1
                    heapq.heappush(pq,(ng+EPS*h(i,j),ng,cnt,i,j,L2))
    return None

def reconstruct(endi,endj,endL):
    path=[(endi,endj,endL)]; i,j,L=endi,endj,endL
    while True:
        m=came[L,j,i]
        if m==-1 or (gsc[L,j,i]==0.0): break
        if m==8: L=1-L
        else:
            dx,dy,_=DIRS[m]; i-=dx; j-=dy
        path.append((i,j,L))
        if gsc[L,j,i]==0.0: break
    path.reverse(); return path

def add_path(path, net, w):
    pts=[(cx(i),cy(j),L) for (i,j,L) in path]
    k=0; n=len(pts)
    while k<n-1:
        L=pts[k][2]; run=[(pts[k][0],pts[k][1])]
        while k<n-1 and pts[k+1][2]==L:
            run.append((pts[k+1][0],pts[k+1][1])); k+=1
        simp=[run[0]]
        for a in range(1,len(run)-1):
            x0,y0=simp[-1]; x1,y1=run[a]; x2,y2=run[a+1]
            def nrm(ax,ay):
                mx=max(abs(ax),abs(ay)) or 1; return (round(ax/mx,3),round(ay/mx,3))
            if nrm(x1-x0,y1-y0)!=nrm(x2-x1,y2-y1): simp.append(run[a])
        simp.append(run[-1])
        if len(simp)>=2: ROUTES.append((net,w,LAYERS[L],simp))
        if k<n-1 and pts[k+1][2]!=L:
            VIAS.append((pts[k][0],pts[k][1],net)); k+=1   # consommer le via (changement de couche)

def mark(path, nid, hw, rv):
    rb=int(math.ceil(hw/G))
    for (i,j,L) in path:
        owner[L][max(0,j-rb):j+rb+1, max(0,i-rb):i+rb+1]=nid
    for a in range(len(path)-1):
        if path[a][2]!=path[a+1][2]:      # via : stamp les 2 couches au rayon réel
            i,j=path[a][0],path[a][1]
            owner[0][max(0,j-rv):j+rv+1, max(0,i-rv):i+rv+1]=nid
            owner[1][max(0,j-rv):j+rv+1, max(0,i-rv):i+rv+1]=nid

# Sanctuaire de l'ilot analogique : rectangle englobant la paire TC entre le
# bornier du module MAX31856 et l'embase, avec 1,5 mm de garde.
TC_BOX = (62.0, 33.0, 77.0, 53.0)
TC_SANCTUARY = ((XX >= TC_BOX[0]) & (XX <= TC_BOX[2]) &
                (YY >= TC_BOX[1]) & (YY <= TC_BOX[3]))

order = ["TC_P","TC_N",
         "SW_BOOST","EN_BOOST","FB_BOOST","V5BST","SYS","SW1_A",
         "SPI_SCK","SPI_MISO","SPI_MOSI","MAX_CS_N","MAX_FLT_N","MAX_DRDY_N",
         "USB_CC1","USB_CC2","STAT_N","VCHG_G","Net-(R14-Pad1)","Net-(D3-A)",
         "LED_OK","LED_ERR","Net-(D1-A)","Net-(D2-A)","Net-(D4-A)",
         "VBUS_USB","V5EXT_RAW","V5EXT","VCHG","VBAT","+5V","+3V3"]
net_pads={}
for p in pads:
    if p.net and not p.npth: net_pads.setdefault(p.net,[]).append(p)

def save():
    pickle.dump({"owner":owner,"routes":ROUTES,"vias":VIAS,"done":list(done)}, open(STATE,"wb"))
    write_routes()

def write_routes():
    with open(OUT,"w") as f:
        f.write("# généré par autoroute_v8.py\ndef apply(P, route, via):\n")
        if not ROUTES and not VIAS: f.write("    pass\n")
        for (net,w,lay,pts) in ROUTES:
            pp=", ".join(f"({x}, {y})" for x,y in pts)
            f.write(f'    route({net!r}, {w}, {lay!r}, [{pp}])\n')
        for (x,y,net) in VIAS:
            f.write(f'    via({x}, {y}, {net!r})\n')

t0=time.time(); fails=[]
for net in order:
    if net in done: continue
    if time.time()-t0 > BUDGET:
        print("budget atteint, sauvegarde", flush=True); save()
        print(f"PARTIAL done={len(done)}/{len(order)}", flush=True); sys.exit(0)
    plist=net_pads.get(net,[])
    if len(plist)<2: done.add(net); continue
    nid=NETID[net]; w=width(net); hw=w/2; vr=via_r(w); rv=int(math.ceil(vr/G))
    clr=CLR_TC if net in ("TC_P","TC_N") else CLR
    # NB : arrondi a 6 decimales AVANT le ceil. Sans cela (0.2+0.1)/0.1 vaut
    # 3.0000000000000004 en flottant et ceil() renvoie 4 : tous les isolements
    # etaient gonfles de 0,1 mm, ce qui rendait indegageables les pastilles a
    # pas fin (SOT-563 0,3 mm, rangee CMS de l'USB-C au pas 0,5 mm).
    r=int(math.ceil(round((clr+hw)/G, 6))); rb=int(math.ceil(round(hw/G, 6)))
    rvia=int(math.ceil(round((vr+clr)/G, 6)))
    others=[(owner[L]!=0)&(owner[L]!=nid) for L in range(2)]
    blocked=[dilate(others[L], r) | dilate(base, rb) for L in range(2)]
    # SANCTUAIRE THERMOCOUPLE : la paire TC et son voisinage immediat sont
    # interdits a tout autre net (le validateur impose 0,25 mm sur TC_*, mais
    # surtout on ne veut AUCUN signal logique le long de la paire differentielle
    # qui porte 40 uV/degre).
    if net not in ("TC_P", "TC_N", "GND"):
        for L in range(2):
            blocked[L] = blocked[L] | TC_SANCTUARY
    via_blk=(dilate(others[0], rvia) | dilate(others[1], rvia) | via_forbid)
    groups=[(p, pad_cells(p) + STUB_CELLS.get((p.ref, p.num), []), pad_layers(p)) for p in plist]
    connected=set(); csum=[0,0,0]
    for (i,j) in groups[0][1]:
        for L in groups[0][2]: connected.add((i,j,L))
    remaining=list(groups[1:]); oknet=True
    while remaining:
        # cibler la broche restante la plus proche du barycentre connecté
        cc=[(i,j) for (i,j,L) in connected]
        mx=sum(c[0] for c in cc)/len(cc); my=sum(c[1] for c in cc)/len(cc)
        remaining.sort(key=lambda G_: (G_[0].x-cx(round(mx)))**2+(G_[0].y-cy(round(my)))**2)
        p,cells,Ls=remaining[0]
        starts=list(connected)
        goals_set=set((i,j,L) for (i,j) in cells for L in Ls); goal_pts=[(ci(p.x),cj(p.y))]
        end=astar(blocked, via_blk, starts, goals_set, goal_pts)
        if end is None: fails.append(f"{net}->{p.ref}.{p.num}"); oknet=False; break
        path=reconstruct(*end)
        add_path(path, net, w); mark(path, nid, hw, rv)
        remaining.pop(0)
        for (i,j,L) in path: connected.add((i,j,L))
        # même net : le cuivre ajouté est autorisé -> pas de reconstruction des obstacles
    done.add(net)
    print(f"  {net} ok ({time.time()-t0:.1f}s)", flush=True)

# ---- GND : ancrages (couture blindage + vias en zones libres) puis
#      raccord de chaque pastille CMS au cuivre GND le plus proche par A* fin ----
def astar_gnd(blocked, via_blk, starts, goalarr):
    gsc.fill(1e18); closed.fill(False)
    pq=[]; cnt=0
    for (i,j,L) in starts:
        if 0.0 < gsc[L,j,i]:
            gsc[L,j,i]=0.0; cnt+=1; heapq.heappush(pq,(0.0,0.0,cnt,i,j,L))
    exp=0
    while pq:
        f,g,_,i,j,L=heapq.heappop(pq)
        if closed[L,j,i]: continue
        closed[L,j,i]=True
        if goalarr[L,j,i]: return (i,j,L)
        exp+=1
        if exp>CAP: return None
        blL=blocked[L]
        for k in range(8):
            dx,dy,cost=DIRS[k]; ni=i+dx; nj=j+dy
            if ni<0 or nj<0 or ni>=NX or nj>=NY: continue
            if blL[nj,ni] or closed[L,nj,ni]: continue
            if dx and dy and (blL[j,ni] or blL[nj,i]): continue
            ng=g+cost
            if ng<gsc[L,nj,ni]:
                gsc[L,nj,ni]=ng; came[L,nj,ni]=k; cnt+=1
                heapq.heappush(pq,(ng,ng,cnt,ni,nj,L))
        if not via_blk[j,i]:
            L2=1-L
            if not closed[L2,j,i]:
                ng=g+VIA_COST
                if ng<gsc[L2,j,i]:
                    gsc[L2,j,i]=ng; came[L2,j,i]=8; cnt+=1
                    heapq.heappush(pq,(ng,ng,cnt,i,j,L2))
    return None

if "__GND__" not in done:
    gnd=NETID["GND"]
    rr=int(math.ceil(round((0.8/2+CLR)/G, 6)))   # via GND 0,8 mm (cf. gen_v8.via_s)
    def area_ok(vi,vj):
        if vi-rr<0 or vj-rr<0 or vi+rr>=NX or vj+rr>=NY: return False
        if via_forbid[vj-rr:vj+rr+1,vi-rr:vi+rr+1].any(): return False
        o0=owner[0][vj-rr:vj+rr+1,vi-rr:vi+rr+1]; o1=owner[1][vj-rr:vj+rr+1,vi-rr:vi+rr+1]
        return not (((o0!=0)&(o0!=gnd)).any() or ((o1!=0)&(o1!=gnd)).any())
    def put_via(vi,vj,net="GND",sz=0.6):
        owner[0][vj-rr:vj+rr+1,vi-rr:vi+rr+1]=gnd; owner[1][vj-rr:vj+rr+1,vi-rr:vi+rr+1]=gnd
        VIAS.append((cx(vi),cy(vj),net))
    # 1) couture blindage haut/gauche/bas
    for x in range(int(BX0)+4,int(BX1)-3,7):
        for (vx,vy) in [(x,BY0+1.4),(x,BY1-1.4)]:
            vi,vj=ci(vx),cj(vy)
            if area_ok(vi,vj): put_via(vi,vj)
    for y in range(int(BY0)+7,int(BY1)-5,7):
        vi,vj=ci(BX0+1.4,),cj(y)
        if area_ok(vi,vj): put_via(vi,vj)
    # 2) vias d'ancrage GND en zones libres (grille 6mm)
    for yy in range(int(BY0)+6,int(BY1)-4,6):
        for xx in range(int(BX0)+6,int(BX1)-4,6):
            vi,vj=ci(xx),cj(yy)
            if area_ok(vi,vj): put_via(vi,vj)
    # 3) les pastilles GND CMS sont reliées par les plans/pours GND (F.Cu + B.Cu) :
    #    aucun stub nécessaire (comportement KiCad avec zones remplies). On ajoute
    #    tout de même des vias d'ancrage supplémentaires près des CI de puissance
    #    pour bien coudre le plan sous U3/U4.
    for (rx, ry) in [(26,84),(27,63),(29,92),(49,42),(21,63),(30,101)]:   # U3, U4, Q2, ilot TC, L3, D13
        for (dx,dy) in [(0,3.0),(0,-3.0),(3.0,0),(-3.0,0),(2.4,2.4),(-2.4,2.4)]:
            vi,vj=ci(rx+dx),cj(ry+dy)
            if area_ok(vi,vj): put_via(vi,vj); break
    done.add("__GND__")

save()
print(f"COMPLETE routes={len(ROUTES)} vias={len(VIAS)} fails={len(fails)} {fails[:12]}", flush=True)
