#!/usr/bin/env python3
"""Génère LN2_Actuator_V8.kicad_pcb — 76 x 100 mm, 4 couches.

    F.Cu   signaux + alimentation
    In1.Cu plan GND
    In2.Cu plan GND
    B.Cu   signaux + alimentation

STRATÉGIE DE PLACEMENT (contrainte boîtier : blindage sur 3 faces, seule la
TRANCHE DROITE est ouverte) :

  colonne DROITE (x >= 74) = toute la connectique externe, de haut en bas :
      SW1 (marche/arrêt) - EMBASE THERMOCOUPLE - bornier 5 V - USB-C carte -
      ESP32 (son USB-C affleure le bord)
  bandeau HAUT-DROIT       = les 4 LED (PWR/CHG/OK/ERR), visibles par
                             l'ouverture (V7 les mettait à gauche, invisibles)
  ÎLOT ANALOGIQUE (centre-haut) = embase TC + module MAX31856 accolés :
      paire TC de ~9 mm, symétrique ; la soudure froide est aux contacts de
      l'embase, donc embase et puce doivent rester ISOTHERMES
  COLONNE GAUCHE (x <= 38)  = toute l'électronique de puissance (boost,
      chargeur, partage de charge, accu) : >= 25 mm de l'îlot analogique,
      c'est la distance qui garantit le gradient thermique le plus faible
  COULOIR CENTRAL (y 65..78) = protections d'entrée + OR-ing (continu, pas de
      découpage) : c'est le seul chemin entre la connectique droite et la
      puissance gauche

Netlist : tools/netlist_v8.py (source de vérité, partagée avec le schéma).
Routage : tools/route_v8.py (rempli par tools/autoroute_v8.py).
Vérif   : tools/validate_v8.py (parité schéma/PCB + géométrie).
"""
import re, os, uuid, sys, math

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
PRJ = os.path.normpath(os.path.join(HERE, ".."))
LIB = os.path.join(PRJ, "LN2_libs", "LN2_Actuator.pretty")
NS = uuid.UUID("b7e31856-8888-4e32-9000-2b3000000008")

from netlist_v8 import NETS, PADNET

NET = {name: code for code, name in NETS}

def U(tag): return str(uuid.uuid5(NS, f"pcb-{tag}"))
def esc(s): return s.replace('"', '\\"')

# ------- empreintes standard embarquées (comme V4/V7) -------
EXTRA_FP = {
"Package_TO_SOT_SMD:SOT-23": '''(footprint "Package_TO_SOT_SMD:SOT-23"
  (version 20240108) (generator "claude_ln2")
  (descr "SOT-23")(tags "SOT-23")(attr smd)
  (fp_text reference "REF**" (at 0 -2.5) (layer "F.SilkS") (uuid "{u0}") (effects (font (size 1 1) (thickness 0.15))))
  (fp_text value "VAL**" (at 0 2.5) (layer "F.Fab") (uuid "{u1}") (effects (font (size 1 1) (thickness 0.15))))
  (fp_rect (start -1.7 -1.8) (end 1.7 1.8) (stroke (width 0.05) (type default)) (fill no) (layer "F.CrtYd"))
  (pad "1" smd roundrect (at -0.95 1.1) (size 0.8 0.9) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25))
  (pad "2" smd roundrect (at 0.95 1.1) (size 0.8 0.9) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25))
  (pad "3" smd roundrect (at 0 -1.1) (size 0.8 0.9) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25))
)''',
}

# =====================================================================
# PLACEMENT V8  (ref, footprint, x, y, rot, value)
# Carte : X 14..90 , Y 12..112  (76 x 100 mm)
# =====================================================================
MK2 = "LN2:TerminalBlock_Phoenix_MKDS-1,5-2_1x02_P5.00mm_Horizontal"
PLACE = [
    # ---------- TRANCHE DROITE : connectique externe (seule face non blindée) ----------
    ("SW1",  "LN2:SW_Toggle_SPDT_RS734-7066", 85.5, 21.0, 0,   "ON/OFF"),
    ("J_TC", "LN2:OMEGA_PCC-SMP-K-5",         82.4, 42.0, 0,   "TC_TYPE_K"),
    ("J13",  MK2,                             84.5, 61.0, 90,  "5V_IN"),
    ("J11",  "LN2:USB_C_USBTC127",            81.9, 74.05, 90,  "USB_C_PWR"),
    ("A1",   "LN2:ESP32_DevKitV1_30_Socket_2x15", 82.0, 95.0, 180, "ESP32_DevKitV1_30"),

    # ---------- BANDEAU HAUT-DROIT : les 4 LED, visibles par l'ouverture ----------
    ("R20", "LN2:R_0805_2012Metric",   70.0, 15.0, 0,   "1K"),
    ("D4",  "LN2:LED_0805_2012Metric", 76.0, 15.0, 180, "VERTE_PWR"),
    ("R15", "LN2:R_0805_2012Metric",   70.0, 19.0, 0,   "1K"),
    ("D3",  "LN2:LED_0805_2012Metric", 76.0, 19.0, 180, "ORANGE_CHG"),
    ("R1",  "LN2:R_0805_2012Metric",   70.0, 23.0, 0,   "330R"),
    ("D1",  "LN2:LED_0805_2012Metric", 76.0, 23.0, 180, "VERT"),
    ("R2",  "LN2:R_0805_2012Metric",   70.0, 27.0, 0,   "330R"),
    ("D2",  "LN2:LED_0805_2012Metric", 76.0, 27.0, 180, "ROUGE"),

    # ---------- ÎLOT ANALOGIQUE ISOTHERME : embase TC + MAX31856 ----------
    # rot 270 : le bornier TC du module (pads 10/11) regarde l'embase (+X)
    ("U1",  "LN2:MAX31856_Adafruit_Module_1x09", 49.0, 42.0, 270, "MAX31856_Module"),
    ("C1",  "LN2:C_0805_2012Metric", 42.0, 30.0, 0, "100nF"),
    ("C2",  "LN2:C_0805_2012Metric", 42.0, 34.0, 0, "10uF"),

    # ---------- points de test (bandeau haut) ----------
    ("TP1", "LN2:TestPoint_Pad_D1.5mm", 52.0, 17.0, 0, "TP_3V3"),
    ("TP2", "LN2:TestPoint_Pad_D1.5mm", 56.0, 17.0, 0, "TP_GND"),
    ("TP3", "LN2:TestPoint_Pad_D1.5mm", 60.0, 17.0, 0, "TP_5V"),

    # ---------- COULOIR CENTRAL : protections d'entrée + OR-ing (continu) ----------
    ("F1",  "LN2:Fuse_1812",           76.0, 68.0, 0,  "1.1A/33V"),
    ("D5",  "LN2:D_SMA",               68.5, 68.0, 0,  "SMAJ5.0A"),
    ("C13", "LN2:C_1210_3225Metric",   62.5, 68.0, 90, "22uF/25V"),
    ("D11", "LN2:D_SMA",               55.0, 68.0, 0,  "SS34"),
    ("D12", "LN2:D_SMA",               55.0, 74.0, 0,  "SS34"),
    ("R12", "LN2:R_0805_2012Metric",   74.0, 77.0, 0,  "5.1K"),
    ("R13", "LN2:R_0805_2012Metric",   78.0, 77.0, 0,  "5.1K"),

    # ---------- COLONNE GAUCHE : boost 5 V ----------
    ("L3",  "LN2:L_4040",            27.0, 57.5, 270, "1uH"),
    ("U4",  "LN2:SOT-563",           27.0, 63.0, 0,  "TPS61023DRLR"),
    ("C17", "LN2:C_1210_3225Metric", 31.0, 63.0, 90, "22uF/25V"),
    ("D14", "LN2:D_SMA",             37.5, 63.0, 0,  "SS34"),
    ("C18", "LN2:C_1210_3225Metric", 24.0, 68.5, 90, "22uF/25V"),
    ("C19", "LN2:C_1210_3225Metric", 29.0, 68.5, 90, "22uF/25V"),
    ("R18", "LN2:R_0805_2012Metric", 34.0, 68.0, 0,  "806K/1%"),
    ("R19", "LN2:R_0805_2012Metric", 34.0, 71.5, 0,  "100K/1%"),
    ("C20", "LN2:CP_Poly_7343",      41.5, 75.0, 0,  "220uF/6.3V"),
    ("R22", "LN2:R_0805_2012Metric", 21.0, 57.0, 0,  "10K"),
    ("R17", "LN2:R_0805_2012Metric", 33.0, 57.0, 0,  "100K"),

    # ---------- COLONNE GAUCHE : chargeur Li-ion ----------
    ("U3",  "LN2:SOT-23-5",          26.0, 84.0, 0,  "MCP73831T-2ACI/OT"),
    ("R14", "LN2:R_0805_2012Metric", 20.0, 88.0, 0,  "4.02K/1%"),
    ("C15", "LN2:C_0805_2012Metric", 31.0, 84.0, 90, "4.7uF/16V"),
    ("C16", "LN2:C_0805_2012Metric", 26.0, 89.0, 0,  "4.7uF/16V"),

    # ---------- COLONNE GAUCHE : accu + partage de charge ----------
    ("J12", "LN2:JST_PH_S2B",        18.0, 98.0, 0, "BATT_1S_JST"),
    ("Q2",  "Package_TO_SOT_SMD:SOT-23", 29.0, 92.0, 0, "AO3401A"),
    ("R21", "LN2:R_0805_2012Metric", 34.5, 92.0, 0,  "0R"),
    ("R16", "LN2:R_0805_2012Metric", 29.0, 96.5, 0, "100K"),
    ("D13", "LN2:D_SMA",             30.0, 101.0, 0, "SS34"),
    ("TP4", "LN2:TestPoint_Pad_D1.5mm", 35.5, 100.0, 0, "TP_SYS"),
    ("TP5", "LN2:TestPoint_Pad_D1.5mm", 35.5, 104.0, 0, "TP_VBAT"),

    # ---------- fixations M3 ----------
    ("H1", "LN2:MountingHole_3.2mm_M3", 18.0, 16.0,  0, "MountingHole"),
    ("H2", "LN2:MountingHole_3.2mm_M3", 44.0, 16.0,  0, "MountingHole"),
    ("H3", "LN2:MountingHole_3.2mm_M3", 18.0, 108.0, 0, "MountingHole"),
    ("H4", "LN2:MountingHole_3.2mm_M3", 30.0, 108.0, 0, "MountingHole"),
]

MPN = {
    "A1": "ESP32-DevKitV1-TypeC-30P", "U1": "Adafruit 3263 (MAX31856)",
    "J_TC": "Omega PCC-SMP-K-5 (embase thermocouple miniature type K)",
    "J13": "Phoenix MKDS 1,5/2-5,08 (entree 5V)",
    "J11": "CIE USBTC127 / USB C-1020-2493N (RS 895-0556)",
    "J12": "JST S2B-PH-K-S (accu 1S AVEC PCM)",
    "Q2": "AO3401A", "U3": "MCP73831T-2ACI/OT", "U4": "TI TPS61023DRLR",
    "D5": "SMAJ5.0A (TVS)", "F1": "Littelfuse 1812L110/33MR (PPTC 1,1A/33V)",
    "D11": "SS34", "D12": "SS34", "D13": "SS34", "D14": "SS34",
    "L3": "XGL4020-102ME (1uH >=4A)",
    "SW1": "RS PRO 734-7066 (SPDT ON-ON 5A, 1MS1, entraxe 4,70)",
    "C13": "X5R 25V 1210", "C17": "X5R 25V 1210", "C18": "X5R 25V 1210",
    "C19": "X5R 25V 1210", "C20": "Polymere 6,3V 7343",
    "R12": "5,1k", "R13": "5,1k", "R14": "4,02k 1%", "R15": "1k", "R16": "100k",
    "R17": "100k", "R18": "806k 1%", "R19": "100k 1%", "R20": "1k",
    "R21": "0R", "R22": "10k",
    "R1": "330R", "R2": "330R",
    "D1": "LTST-C170GKT (vert)", "D2": "LTST-C170KRKT (rouge)",
    "D3": "LTST-C170KFKT (orange)", "D4": "LTST-C170GKT (vert)",
    "C1": "X7R 50V 0805", "C2": "X5R 16V 0805",
    "C15": "X5R 16V 0805", "C16": "X5R 16V 0805",
}

def rot_xy(px, py, rot):
    t = math.radians(rot); c, s = round(math.cos(t)), round(math.sin(t))
    return (px * c + py * s, -px * s + py * c)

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

PAD_GLOBAL = {}

def load_fp(fpid):
    if fpid in EXTRA_FP:
        s = EXTRA_FP[fpid]
        return s.replace("{u0}", str(uuid.uuid4())).replace("{u1}", str(uuid.uuid4()))
    name = fpid.split(":")[1]
    s = open(os.path.join(LIB, name + ".kicad_mod")).read().strip()
    s = re.sub(r'^\(footprint "?([^"\s)]+)"?', '(footprint "LN2_Actuator:\\1"', s)
    return s

def place_footprint(ref, fpid, x, y, rot, value):
    s = load_fp(fpid)
    insert = f'\n  (layer "F.Cu")\n  (uuid "{U("fp-" + ref)}")\n  (at {x} {y}{" " + str(rot) if rot else ""})'
    m = re.search(r'\(generator[^)]*\)', s)
    m2 = re.search(r'\(generator_version[^)]*\)', s)
    m3 = re.search(r'\(tedit[^)]*\)', s)
    pos = (m2.end() if m2 else (m.end() if m else (m3.end() if m3 else s.index("\n"))))
    s = s[:pos] + insert + s[pos:]
    s = s.replace('(fp_text reference "REF**"', f'(fp_text reference "{ref}"', 1)
    s = re.sub(r'\(fp_text reference REF\*\*', f'(fp_text reference "{ref}"', s, count=1)
    s = re.sub(r'\(fp_text value [^"\s()]+', f'(fp_text value "{esc(value)}"', s, count=1)
    s = re.sub(r'\(fp_text value "[^"]*"', f'(fp_text value "{esc(value)}"', s, count=1)
    s = re.sub(r'\(property "Reference" "[^"]*"', f'(property "Reference" "{ref}"', s, count=1)
    s = re.sub(r'\(property "Value" "[^"]*"', f'(property "Value" "{esc(value)}"', s, count=1)
    # la référence lisible est portée par les gr_text de la carte -> réf en F.Fab
    s = re.sub(r'(\((?:fp_text reference|property "Reference") "' + re.escape(ref) +
               r'".{0,400}?\(layer ")F\.SilkS(")', r'\g<1>F.Fab\g<2>', s, count=1, flags=re.S)
    if ref in MPN:
        extra = (f'\n  (property "MPN" "{esc(MPN[ref])}" (at 0 0 0) (unlocked yes) (layer "F.Fab")'
                 f' (hide yes) (effects (font (size 1 1) (thickness 0.15))))')
        mtxt = re.search(r'\n\s*\((?:fp_text|property|pad|fp_line|fp_rect|fp_circle|fp_poly)[ \n"]', s)
        s = s[:mtxt.start()] + extra + s[mtxt.start():]
    if rot:
        def fix_pad_rot(mm):
            return mm.group(1) + " " + str(rot) + ")"
        s = re.sub(r'(\(pad\s+"?[^"\s]*"?[^(]*?\(at\s+[-\d.]+\s+[-\d.]+)\)', fix_pad_rot, s)
        def fix_text_rot(mm):
            ang = (float(mm.group(2)) if mm.group(2) else 0.0) + rot
            ang %= 360
            if ang == 180: ang = 0
            elif ang == 270: ang = 90
            sfx = f" {int(ang)}" if ang else ""
            return mm.group(1) + sfx + ")"
        s = re.sub(r'(\((?:fp_text|property)\s+[^()]*?\(at\s+[-\d.]+\s+[-\d.]+)(?:\s+([-\d.]+))?\)',
                   fix_text_rot, s)
    out = []
    for m in re.finditer(r'\(pad\s+("[^"]*"|[^\s()]+)', s):
        j = find_close(s, m.start())
        pad_num = m.group(1).strip('"')
        block = s[m.start():j]
        am = re.search(r'\(at\s+([-\d.]+)\s+([-\d.]+)', block)
        px, py = float(am.group(1)), float(am.group(2))
        gx, gy = rot_xy(px, py, rot)
        if pad_num:
            PAD_GLOBAL.setdefault((ref, pad_num), (round(x + gx, 4), round(y + gy, 4)))
        if pad_num and (ref, pad_num) in PADNET:
            name = PADNET[(ref, pad_num)]
            block = block + f'\n\t\t(net {NET[name]} "{esc(name)}")'
        out.append((m.start(), j, block))
    res = []; last = 0
    for a, b, blk in out:
        res.append(s[last:a]); res.append(blk); last = b
    res.append(s[last:])
    return "".join(res)

footprints = "\n".join(place_footprint(*p) for p in PLACE)

def P(ref, pad): return PAD_GLOBAL[(ref, pad)]

# ------- routage (module séparé, rempli par l'autorouteur) -------
SEGS = []; VIAS = []
def route(net, w, layer, pts): SEGS.append((pts, w, layer, net))
def via(x, y, net): VIAS.append((x, y, net))
try:
    import route_v8
    route_v8.build(P, route, via)
except Exception as e:
    sys.stderr.write(f"[gen_v8] route_v8 non applique : {e}\n")

def seg_s():
    out = []
    for pts, w, layer, net in SEGS:
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            out.append(f'  (segment (start {round(x1,4)} {round(y1,4)}) (end {round(x2,4)} {round(y2,4)})'
                       f' (width {w}) (layer "{layer}") (net {NET[net]})'
                       f' (uuid "{U(f"seg-{x1}-{y1}-{x2}-{y2}-{layer}")}"))')
    return "\n".join(out)

def via_s():
    out = []
    WIDE = ("GND", "+3V3", "+5V", "VBUS_USB", "V5EXT", "V5EXT_RAW", "SYS",
            "VBAT", "VCHG", "V5BST", "SW_BOOST")
    for x, y, net in VIAS:
        size, drill = (0.8, 0.4) if net in WIDE else (0.6, 0.3)
        out.append(f'  (via (at {x} {y}) (size {size}) (drill {drill}) (layers "F.Cu" "B.Cu")'
                   f' (net {NET[net]}) (uuid "{U(f"via-{x}-{y}-{net}")}"))')
    return "\n".join(out)

# =====================================================================
# CONTOUR + zones + sérigraphie
# =====================================================================
X0, Y0, X1, Y1, R = 14.0, 12.0, 90.0, 112.0, 3.0
edge = []
def gl_(x1, y1, x2, y2):
    edge.append(f'  (gr_line (start {x1} {y1}) (end {x2} {y2}) (stroke (width 0.1) (type default)) (layer "Edge.Cuts") (uuid "{U(f"e-{x1}-{y1}-{x2}-{y2}")}"))')
def ga_(sx, sy, mx, my, ex, ey):
    edge.append(f'  (gr_arc (start {sx} {sy}) (mid {mx} {my}) (end {ex} {ey}) (stroke (width 0.1) (type default)) (layer "Edge.Cuts") (uuid "{U(f"a-{sx}-{sy}-{ex}-{ey}")}"))')
k = R * (1 - 0.70710678)
gl_(X0 + R, Y0, X1 - R, Y0)
ga_(X1 - R, Y0, X1 - k, Y0 + k, X1, Y0 + R)
gl_(X1, Y0 + R, X1, Y1 - R)
ga_(X1, Y1 - R, X1 - k, Y1 - k, X1 - R, Y1)
gl_(X1 - R, Y1, X0 + R, Y1)
ga_(X0 + R, Y1, X0 + k, Y1 - k, X0, Y1 - R)
gl_(X0, Y1 - R, X0, Y0 + R)
ga_(X0, Y0 + R, X0 + k, Y0 + k, X0 + R, Y0)
edge_s = "\n".join(edge)

def zone(name, layer, netcode, netname, pts):
    pts_s = " ".join(f"(xy {x} {y})" for x, y in pts)
    return f'''  (zone (net {netcode}) (net_name "{netname}") (layer "{layer}") (uuid "{U(f"z-{name}")}") (name "{name}")
    (hatch edge 0.5)
    (connect_pads (clearance 0.3))
    (min_thickness 0.25) (filled_areas_thickness no)
    (fill yes (thermal_gap 0.4) (thermal_bridge_width 0.6))
    (polygon (pts {pts_s}))
  )'''

board_pts = [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)]
# keepout antenne : A1 rot 180 en (82,95) -> méandre WiFi en x 38.9..44.5
ant_pts = [(38.2, 79.6), (45.2, 79.6), (45.2, Y1), (38.2, Y1)]
zones_s = "\n".join([
    f'''  (zone (net 0) (net_name "") (layers "F.Cu" "In1.Cu" "In2.Cu" "B.Cu") (uuid "{U("z-ant")}") (name "ANTENNE_KEEPOUT")
    (hatch edge 0.5)
    (connect_pads (clearance 0))
    (min_thickness 0.25) (filled_areas_thickness no)
    (keepout (tracks not_allowed) (vias not_allowed) (pads allowed) (copperpour not_allowed) (footprints allowed))
    (fill (thermal_gap 0.5) (thermal_bridge_width 0.5))
    (polygon (pts {" ".join(f"(xy {x} {y})" for x, y in ant_pts)}))
  )''',
    zone("GND_TOP", "F.Cu", NET["GND"], "GND", board_pts),
    zone("GND_PLANE", "In1.Cu", NET["GND"], "GND", board_pts),
    zone("GND2_PLANE", "In2.Cu", NET["GND"], "GND", board_pts),
    zone("GND_BOT", "B.Cu", NET["GND"], "GND", board_pts),
])

TXT = []
def gtext(t, x, y, layer, size, rot=0, bold=False, mirror=False):
    b = " (bold yes)" if bold else ""; j = " (justify mirror)" if mirror else ""
    TXT.append(f'''  (gr_text "{esc(t)}" (at {x} {y}{" "+str(rot) if rot else ""}) (layer "{layer}") (uuid "{U(f"gt-{t}-{x}-{y}-{layer}")}")
    (effects (font (size {size} {size}) (thickness {round(size*0.15,3)}){b}){j})
  )''')

gtext("LN2 THERMO-READER V8", 31.0, 21.0, "F.SilkS", 1.1, bold=True)
gtext("ESRF SE - YNB - 07/2026", 31.0, 24.0, "F.SilkS", 0.7)
gtext("ouverture blindage a DROITE >>", 31.0, 27.0, "F.SilkS", 0.6)
# repères de connectique (tranche droite)
gtext("ON/OFF", 78.6, 21.0, "F.SilkS", 0.6, bold=True, rot=90)
gtext("THERMOCOUPLE K", 70.4, 42.0, "F.SilkS", 0.6, bold=True, rot=90)
gtext("5V IN", 77.8, 58.5, "F.SilkS", 0.6, bold=True, rot=90)
gtext("USB-C", 79.0, 74.0, "F.SilkS", 0.6, bold=True, rot=90)
gtext("ESP32 USB-C >>", 62.0, 81.5, "F.SilkS", 0.6)
# LED
gtext("PWR", 79.2, 15.0, "F.SilkS", 0.6)
gtext("CHG", 79.2, 19.0, "F.SilkS", 0.6)
gtext("OK", 79.2, 23.0, "F.SilkS", 0.6)
gtext("ERR", 79.2, 27.0, "F.SilkS", 0.6)
# zones fonctionnelles
gtext("ILOT ISOTHERME TC", 45.0, 26.5, "F.SilkS", 0.7, bold=True)
gtext("BOOST 5V", 22.0, 52.0, "F.SilkS", 0.6, bold=True)
gtext("CHARGE Li-ion 1S", 19.0, 79.0, "F.SilkS", 0.6, bold=True)
gtext("PARTAGE DE CHARGE", 24.0, 94.0, "F.SilkS", 0.55)
gtext("BAT 1S", 17.5, 95.0, "F.SilkS", 0.6, bold=True)
gtext("PROTECTION 5V EXT", 55.0, 64.0, "F.SilkS", 0.55)
gtext("ANT", 41.7, 88.0, "F.SilkS", 0.7, rot=90)
gtext("3V3", 52.0, 14.8, "F.SilkS", 0.55)
gtext("GND", 56.0, 14.8, "F.SilkS", 0.55)
gtext("+5V", 60.0, 14.8, "F.SilkS", 0.55)
gtext("SYS", 38.4, 100.0, "F.SilkS", 0.55)
gtext("VBAT", 38.7, 104.0, "F.SilkS", 0.55)
gtext("LN2 THERMO-READER V8 - ESRF SE", 52.0, 60.0, "B.SilkS", 1.0, mirror=True)
texts_s = "\n".join(TXT)

nets_s = "\n".join(f'  (net {c} "{esc(n)}")' for c, n in [(0, "")] + NETS)

pcb = f'''(kicad_pcb (version 20240108) (generator "claude_ln2")
  (general (thickness 1.6) (legacy_teardrops no))
  (paper "A4")
  (title_block
    (title "LN2 THERMO-READER V8 : ESP32 + MAX31856 + embase TC type K, 3 sources 5V")
    (date "2026-07-26")
    (rev "8.0")
    (company "ESRF - Groupe Sample Environment - Projet LN2-ACTUATOR")
    (comment 1 "76x100mm, 4 couches : F signaux+alim / In1 GND / In2 GND / B signaux")
    (comment 2 "Blindage 3 faces - toute la connectique sur la TRANCHE DROITE")
    (comment 3 "Ilot isotherme embase TC + MAX31856, a distance des convertisseurs")
    (comment 4 "Concepteur : Younes Nait Benali (M2) - CAO KiCad 10 - assiste par Claude")
  )
  (layers
    (0 "F.Cu" signal)
    (1 "In1.Cu" power "GND.Cu")
    (2 "In2.Cu" power "GND2.Cu")
    (31 "B.Cu" signal)
    (32 "B.Adhes" user "B.Adhesive")
    (33 "F.Adhes" user "F.Adhesive")
    (34 "B.Paste" user)
    (35 "F.Paste" user)
    (36 "B.SilkS" user "B.Silkscreen")
    (37 "F.SilkS" user "F.Silkscreen")
    (38 "B.Mask" user)
    (39 "F.Mask" user)
    (40 "Dwgs.User" user "User.Drawings")
    (41 "Cmts.User" user "User.Comments")
    (42 "Eco1.User" user "User.Eco1")
    (43 "Eco2.User" user "User.Eco2")
    (44 "Edge.Cuts" user)
    (45 "Margin" user)
    (46 "B.CrtYd" user "B.Courtyard")
    (47 "F.CrtYd" user "F.Courtyard")
    (48 "B.Fab" user)
    (49 "F.Fab" user)
  )
  (setup
    (stackup
      (layer "F.SilkS" (type "Top Silk Screen"))
      (layer "F.Paste" (type "Top Solder Paste"))
      (layer "F.Mask" (type "Top Solder Mask") (thickness 0.01))
      (layer "F.Cu" (type "copper") (thickness 0.035))
      (layer "dielectric 1" (type "prepreg") (thickness 0.2104) (material "FR4") (epsilon_r 4.4) (loss_tangent 0.02))
      (layer "In1.Cu" (type "copper") (thickness 0.0152))
      (layer "dielectric 2" (type "core") (thickness 1.065) (material "FR4") (epsilon_r 4.6) (loss_tangent 0.02))
      (layer "In2.Cu" (type "copper") (thickness 0.0152))
      (layer "dielectric 3" (type "prepreg") (thickness 0.2104) (material "FR4") (epsilon_r 4.4) (loss_tangent 0.02))
      (layer "B.Cu" (type "copper") (thickness 0.035))
      (layer "B.Mask" (type "Bottom Solder Mask") (thickness 0.01))
      (layer "B.Paste" (type "Bottom Solder Paste"))
      (layer "B.SilkS" (type "Bottom Silk Screen"))
      (copper_finish "HAL lead-free")
      (dielectric_constraints no)
    )
    (pad_to_mask_clearance 0)
    (allow_soldermask_bridges_in_footprints no)
    (pcbplotparams
      (layerselection 0x00010fc_ffffffff)
      (plot_on_all_layers_selection 0x0000000_00000000)
      (disableapertmacros no) (usegerberextensions no) (usegerberattributes yes)
      (usegerberadvancedattributes yes) (creategerberjobfile yes)
      (dashed_line_dash_ratio 12.000000) (dashed_line_gap_ratio 3.000000)
      (svgprecision 4) (plotframeref no) (viasonmask no) (mode 1) (useauxorigin no)
      (hpglpennumber 1) (hpglpenspeed 20) (hpglpendiameter 15.000000)
      (pdf_front_fp_property_popups yes) (pdf_back_fp_property_popups yes)
      (dxfpolygonmode yes) (dxfimperialunits yes) (dxfusepcbnewfont yes)
      (psnegative no) (psa4output no) (plotreference yes) (plotvalue yes)
      (plotfptext yes) (plotinvisibletext no) (sketchpadsonfab no)
      (subtractmaskfromsilk no) (outputformat 1) (mirror no) (drillshape 1)
      (scaleselection 1) (outputdirectory "")
    )
  )
{nets_s}
{footprints}
{seg_s()}
{via_s()}
{zones_s}
{edge_s}
{texts_s}
)
'''
dst = os.path.join(PRJ, "LN2_Actuator_V8.kicad_pcb")
if os.path.exists(dst) and '(generator "claude_ln2")' not in open(dst).read(300):
    if os.environ.get("FORCE") != "1":
        raise SystemExit("REFUS : PCB modifie sous KiCad. FORCE=1 pour ecraser.")
open(dst, "w").write(pcb)
nseg = sum(len(p) - 1 for p, *_ in SEGS)
print(f"PCB V8 ecrit : {dst} ({len(pcb)} octets)")
print(f"{len(NETS)} nets, {len(PLACE)} empreintes, {nseg} segments, {len(VIAS)} vias")
