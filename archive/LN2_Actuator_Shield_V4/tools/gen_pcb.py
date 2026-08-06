#!/usr/bin/env python3
"""Génère LN2_Actuator_Shield_V4.kicad_pcb — carte V4 « 3 sources », format allongé.

Carte 115 x 95 mm, 4 couches : F.Cu (signaux + rails alim visibles) / In1.Cu (GND)
/ In2.Cu (GND) / B.Cu (signaux). Routage 100 % H/V/45°.

CAHIER DES CHARGES V4 :
- TOUS les connecteurs sur la TRANCHE DROITE (x=145), accessibles hors blindage :
  J_TC (embase TC, y=42) / J10 (rack 24V, y~61) / J2 (relais, y~76) /
  J11 (USB-C alim, y~89) / USB-C de l'ESP32 (affleure, y~110).
- Blindage : capot 5 faces (couture de vias GND sur les bords haut/gauche/bas),
  ouverture = tranche droite.
- Tout le reste décalé à gauche : alim en bas-gauche, LEDs OK/ERR à gauche,
  zone batterie sérigraphiée en haut-gauche.
- Compromis soudure froide : module MAX31856 à ~15 mm de l'embase (zone haut-droit).
- ESP32 horizontal, USB-C affleurant à droite, antenne vers l'intérieur
  (keepout cuivre 4 couches ; WiFi -> WROOM-32U + SMA déportée, cf. CR).
La netlist vient de tools/netlist_v4.py (déjà validée contre le schéma) ;
le PCB est re-vérifié indépendamment par tools/validate_pcb.py.
"""
import re, os, uuid, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
PRJ = os.path.normpath(os.path.join(HERE, ".."))
LIB = os.path.join(PRJ, "LN2_libs", "LN2_Actuator.pretty")
NS = uuid.UUID("b7e31856-4444-4e32-9000-2b3000000004")

from netlist_v4 import NETS, PADNET

NET = {name: code for code, name in NETS}

def U(tag):
    return str(uuid.uuid5(NS, f"pcb-{tag}"))

def esc(s):
    return s.replace('"', '\\"')

# =====================================================================
# Empreintes standard embarquées (SOT-23 / SOD-123, comme en V3)
# =====================================================================
EXTRA_FP = {
"Package_TO_SOT_SMD:SOT-23": '''(footprint "Package_TO_SOT_SMD:SOT-23"
  (version 20240108) (generator "claude_ln2")
  (descr "SOT-23, standard JEDEC TO-236AB")
  (tags "SOT-23 transistor")
  (attr smd)
  (fp_text reference "REF**" (at 0 -2.5) (layer "F.SilkS") (uuid "{u0}")
    (effects (font (size 1 1) (thickness 0.15))))
  (fp_text value "VAL**" (at 0 2.5) (layer "F.Fab") (uuid "{u1}")
    (effects (font (size 1 1) (thickness 0.15))))
  (fp_line (start -1.6 -0.7) (end 1.6 -0.7) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))
  (fp_line (start -1.6 0.7) (end -1.55 0.7) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))
  (fp_line (start 1.55 0.7) (end 1.6 0.7) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))
  (fp_circle (center -1.85 1.1) (end -1.75 1.1) (stroke (width 0.2) (type solid)) (fill no) (layer "F.SilkS"))
  (fp_line (start -1.45 -0.65) (end 1.45 -0.65) (stroke (width 0.1) (type default)) (layer "F.Fab"))
  (fp_line (start 1.45 -0.65) (end 1.45 0.65) (stroke (width 0.1) (type default)) (layer "F.Fab"))
  (fp_line (start 1.45 0.65) (end -1.45 0.65) (stroke (width 0.1) (type default)) (layer "F.Fab"))
  (fp_line (start -1.45 0.65) (end -1.45 -0.65) (stroke (width 0.1) (type default)) (layer "F.Fab"))
  (fp_rect (start -1.7 -1.8) (end 1.7 1.8) (stroke (width 0.05) (type default)) (fill no) (layer "F.CrtYd"))
  (pad "1" smd roundrect (at -0.95 1.1) (size 0.8 0.9) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25))
  (pad "2" smd roundrect (at 0.95 1.1) (size 0.8 0.9) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25))
  (pad "3" smd roundrect (at 0 -1.1) (size 0.8 0.9) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25))
)''',
"Diode_SMD:D_SOD-123": '''(footprint "Diode_SMD:D_SOD-123"
  (version 20240108) (generator "claude_ln2")
  (descr "SOD-123")
  (tags "diode SOD-123")
  (attr smd)
  (fp_text reference "REF**" (at 0 -2) (layer "F.SilkS") (uuid "{u0}")
    (effects (font (size 1 1) (thickness 0.15))))
  (fp_text value "VAL**" (at 0 2) (layer "F.Fab") (uuid "{u1}")
    (effects (font (size 1 1) (thickness 0.15))))
  (fp_line (start -2.36 -1.05) (end 1.65 -1.05) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))
  (fp_line (start -2.36 1.05) (end 1.65 1.05) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))
  (fp_line (start -2.36 -1.05) (end -2.36 1.05) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))
  (fp_line (start -1.4 -0.9) (end 1.4 -0.9) (stroke (width 0.1) (type default)) (layer "F.Fab"))
  (fp_line (start 1.4 -0.9) (end 1.4 0.9) (stroke (width 0.1) (type default)) (layer "F.Fab"))
  (fp_line (start 1.4 0.9) (end -1.4 0.9) (stroke (width 0.1) (type default)) (layer "F.Fab"))
  (fp_line (start -1.4 0.9) (end -1.4 -0.9) (stroke (width 0.1) (type default)) (layer "F.Fab"))
  (fp_line (start -0.4 -0.9) (end -0.4 0.9) (stroke (width 0.1) (type default)) (layer "F.Fab"))
  (fp_rect (start -2.5 -1.15) (end 2.5 1.15) (stroke (width 0.05) (type default)) (fill no) (layer "F.CrtYd"))
  (pad "1" smd roundrect (at -1.65 0) (size 0.91 1.22) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25))
  (pad "2" smd roundrect (at 1.65 0) (size 0.91 1.22) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25))
)''',
}

# =====================================================================
# PLACEMENT (ref, footprint, x, y, rot, value)
# Tranche droite x=145 ; origine carte (30,30) -> (145,125)
# =====================================================================
PLACE = [
    # --- connectique tranche droite (haut -> bas) ---
    ("J_TC", "LN2:OMEGA_PCC-SMP-K-5", 137.4, 42.0, 0, "TC_TYPE_K"),
    ("J10", "LN2:TerminalBlock_Phoenix_MKDS-1,5-2_1x02_P5.00mm_Horizontal", 136.0, 64.0, 90, "RACK_24V_IN"),
    ("F1", "LN2:Fuse_1812", 127.0, 61.5, 180, "0.75A/33V"),
    ("J2", "LN2:TerminalBlock_Phoenix_MKDS-1,5-3_1x03_P5.00mm_Horizontal", 136.0, 81.0, 90, "RELAY_5V_OUT"),
    ("J11", "LN2:USB_C_6P_PowerOnly", 141.3, 89.5, 90, "USB_C_PWR"),
    ("A1", "LN2:ESP32_DevKitV1_30_Socket_2x15", 136.7, 110.5, 180, "ESP32_DevKitV1_30"),
    # --- mesure (haut-droit, proche embase = soudure froide) ---
    ("U1", "LN2:MAX31856_Adafruit_Module_1x09", 108.0, 41.5, 270, "MAX31856_Module"),
    ("C1", "LN2:C_0805_2012Metric", 101.0, 34.0, 0, "100nF"),
    ("C2", "LN2:C_0805_2012Metric", 96.5, 34.0, 0, "10uF"),
    # --- résistances CC de J11 ---
    ("R12", "LN2:R_0805_2012Metric", 135.3, 91.0, 180, "5.1K"),
    ("R13", "LN2:R_0805_2012Metric", 135.3, 88.0, 180, "5.1K"),
    # --- étage relais (gauche de J2, sous blindage) ---
    ("Q1", "Package_TO_SOT_SMD:SOT-23", 124.0, 74.0, 0, "2N7002"),
    ("Rg", "LN2:R_0805_2012Metric", 120.5, 71.0, 270, "100R"),
    ("Rgpd", "LN2:R_0805_2012Metric", 120.5, 77.0, 270, "100K"),
    ("R_DIR", "LN2:R_0805_2012Metric", 128.0, 66.0, 0, "0R"),
    ("D_RLY", "Diode_SMD:D_SOD-123", 126.5, 78.5, 270, "1N4148W"),
    # --- entrée 24V -> buck (bas-gauche) ---
    ("D10", "LN2:D_SMA", 44.0, 88.0, 180, "SS36"),
    ("D_TVS", "LN2:D_SMA", 50.0, 92.0, 270, "SMAJ26A"),
    ("C10", "LN2:C_0805_2012Metric", 54.5, 88.0, 90, "2.2uF/50V"),
    ("C11", "LN2:C_0805_2012Metric", 57.5, 88.0, 90, "2.2uF/50V"),
    ("C12", "LN2:C_0805_2012Metric", 60.5, 88.0, 90, "100nF/50V"),
    ("U2", "LN2:SOT-23-6", 64.0, 90.0, 180, "LMR51430XDDCR"),
    ("C_BST", "LN2:C_0805_2012Metric", 68.0, 87.5, 0, "100nF/25V"),
    ("L2", "LN2:L_5050", 70.0, 94.0, 0, "10uH"),
    ("R10", "LN2:R_0805_2012Metric", 66.0, 99.0, 270, "100K/1%"),
    ("R11", "LN2:R_0805_2012Metric", 62.0, 99.0, 90, "13K/1%"),
    ("C13", "LN2:C_1210_3225Metric", 76.0, 94.0, 90, "22uF/25V"),
    ("C14", "LN2:C_1210_3225Metric", 80.0, 94.0, 90, "22uF/25V"),
    # --- chargeur + partage de charge (centre-bas-gauche) ---
    ("D11", "LN2:D_SMA", 84.0, 90.0, 180, "SS34"),
    ("D12", "LN2:D_SMA", 88.0, 64.0, 180, "SS34"),
    ("U3", "LN2:SOT-23-5", 80.0, 68.0, 0, "MCP73831T-2ACI/OT"),
    ("R14", "LN2:R_0805_2012Metric", 76.5, 65.0, 180, "2K"),
    ("C15", "LN2:C_0805_2012Metric", 84.0, 72.0, 90, "4.7uF/16V"),
    ("C16", "LN2:C_0805_2012Metric", 83.0, 69.5, 0, "4.7uF/16V"),
    ("R15", "LN2:R_0805_2012Metric", 90.0, 68.0, 270, "1K"),
    ("D3", "LN2:LED_0805_2012Metric", 90.0, 73.5, 90, "ORANGE_CHG"),
    ("J12", "LN2:JST_PH_S2B", 38.0, 66.0, 180, "BATT_1S_JST"),
    ("Q2", "Package_TO_SOT_SMD:SOT-23", 79.0, 74.5, 0, "AO3401A"),
    ("R16", "LN2:R_0805_2012Metric", 71.0, 73.5, 0, "100K"),
    ("R21", "LN2:R_0805_2012Metric", 71.0, 76.0, 0, "0R"),
    ("D13", "LN2:D_SMA", 88.5, 80.0, 270, "SS34"),
    # --- interrupteur + boost (bas-centre) ---
    ("SW1", "LN2:SW_SPDT_TH", 74.0, 121.0, 0, "ON/OFF"),
    ("R17", "LN2:R_0805_2012Metric", 80.0, 117.0, 270, "100K"),
    ("U4", "LN2:SOT-563", 74.0, 106.0, 0, "TPS61023DRLR"),
    ("L3", "LN2:L_4040", 74.0, 101.5, 0, "1uH"),
    ("C17", "LN2:C_1210_3225Metric", 62.5, 106.0, 270, "22uF/25V"),
    ("R18", "LN2:R_0805_2012Metric", 69.5, 110.5, 270, "806K/1%"),
    ("R19", "LN2:R_0805_2012Metric", 66.0, 112.5, 270, "100K/1%"),
    ("C18", "LN2:C_1210_3225Metric", 84.0, 106.0, 270, "22uF/25V"),
    ("C19", "LN2:C_1210_3225Metric", 88.0, 106.0, 270, "22uF/25V"),
    ("C20", "LN2:CP_Poly_7343", 84.0, 112.5, 0, "220uF/6.3V"),
    ("D14", "LN2:D_SMA", 88.0, 98.0, 180, "SS34"),
    # --- LED gauche (CDC) + LED PWR ---
    ("R1", "LN2:R_0805_2012Metric", 42.0, 98.3, 180, "330R"),
    ("D1", "LN2:LED_0805_2012Metric", 37.5, 98.3, 0, "VERT"),
    ("R2", "LN2:R_0805_2012Metric", 42.0, 101.3, 180, "330R"),
    ("D2", "LN2:LED_0805_2012Metric", 37.5, 101.3, 0, "ROUGE"),
    ("R20", "LN2:R_0805_2012Metric", 96.0, 86.0, 270, "1K"),
    ("D4", "LN2:LED_0805_2012Metric", 96.0, 90.5, 90, "VERTE_PWR"),
    # --- points de test ---
    ("TP1", "LN2:TestPoint_Pad_D1.5mm", 91.0, 90.0, 0, "TP_3V3"),
    ("TP2", "LN2:TestPoint_Pad_D1.5mm", 91.0, 85.0, 0, "TP_GND"),
    ("TP3", "LN2:TestPoint_Pad_D1.5mm", 131.0, 86.5, 0, "TP_5V"),
    ("TP4", "LN2:TestPoint_Pad_D1.5mm", 68.0, 118.0, 0, "TP_SYS"),
    ("TP5", "LN2:TestPoint_Pad_D1.5mm", 42.0, 71.0, 0, "TP_VBAT"),
    # --- fixations ---
    ("H1", "LN2:MountingHole_3.2mm_M3", 34.5, 34.5, 0, "MountingHole"),
    ("H2", "LN2:MountingHole_3.2mm_M3", 34.5, 120.5, 0, "MountingHole"),
    ("H3", "LN2:MountingHole_3.2mm_M3", 89.0, 120.5, 0, "MountingHole"),
    ("H4", "LN2:MountingHole_3.2mm_M3", 120.0, 33.0, 0, "MountingHole"),
]

MPN = {
    "A1": "ESP32-DevKitV1-TypeC-30P", "U1": "Adafruit 3263",
    "J_TC": "Omega PCC-SMP-K-5", "J2": "Phoenix MKDS 1,5/3-5,08 (1715035)",
    "J10": "Phoenix MKDS 1,5/2-5,08 (1715022)",
    "J11": "GCT USB4135 / TYPE-C 6P (empreinte A VERIFIER)",
    "J12": "JST S2B-PH-K-S",
    "Q1": "2N7002", "Q2": "AO3401A",
    "Rg": "ERJ-6GEYJ101V", "Rgpd": "ERJ-6GEYJ104V", "R_DIR": "0R 0805 (DNP)",
    "D_RLY": "1N4148W", "C1": "X7R 50V 0805", "C2": "X5R 16V 0805",
    "R1": "ERJ-6GEYJ331V", "R2": "ERJ-6GEYJ331V",
    "D1": "LTST-C170GKT", "D2": "LTST-C170KRKT",
    "D3": "LTST-C170KFKT", "D4": "LTST-C170GKT",
    "F1": "Littelfuse 1812L075/33MR", "D10": "SS36", "D_TVS": "SMAJ26A",
    "C10": "GRM21BR71H225", "C11": "GRM21BR71H225", "C12": "X7R 50V 0805",
    "U2": "TI LMR51430XDDCR", "C_BST": "X7R 25V 0805",
    "L2": "SRN5040-100M", "R10": "ERA-6AEB104V", "R11": "ERA-6AEB1302V",
    "C13": "X5R 25V 1210", "C14": "X5R 25V 1210",
    "D11": "SS34", "D12": "SS34", "D13": "SS34", "D14": "SS34",
    "U3": "MCP73831T-2ACI/OT", "R14": "2k 1%", "C15": "X5R 16V 0805",
    "C16": "X5R 16V 0805", "R15": "1k", "R16": "100k", "R21": "0R",
    "R12": "5,1k", "R13": "5,1k",
    "SW1": "SS-12D00 (pas 2,54 A VERIFIER) ou header+cavalier",
    "R17": "100k", "U4": "TI TPS61023DRLR", "L3": "XGL4020-102ME",
    "C17": "X5R 25V 1210", "R18": "ERA-6AEB8063V", "R19": "ERA-6AEB104V",
    "C18": "X5R 25V 1210", "C19": "X5R 25V 1210", "C20": "Polymere 6,3V 7343",
    "D14_": "", "R20": "1k",
}

def rot_xy(px, py, rot):
    import math
    t = math.radians(rot)
    c, s = round(math.cos(t)), round(math.sin(t))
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
    s = re.sub(r'^\(footprint "([^"]+)"', '(footprint "LN2_Actuator:\\1"', s)
    return s

def place_footprint(ref, fpid, x, y, rot, value):
    s = load_fp(fpid)
    insert = f'\n  (layer "F.Cu")\n  (uuid "{U("fp-" + ref)}")\n  (at {x} {y}{" " + str(rot) if rot else ""})'
    m = re.search(r'\(generator[^)]*\)', s)
    m2 = re.search(r'\(generator_version[^)]*\)', s)
    pos = (m2.end() if m2 else m.end()) if (m or m2) else s.index("\n")
    s = s[:pos] + insert + s[pos:]
    s = s.replace('(fp_text reference "REF**"', f'(fp_text reference "{ref}"', 1)
    s = re.sub(r'\(fp_text reference REF\*\*', f'(fp_text reference "{ref}"', s, count=1)
    s = re.sub(r'\(fp_text value [^"\s()]+', f'(fp_text value "{esc(value)}"', s, count=1)
    s = re.sub(r'\(fp_text value "[^"]*"', f'(fp_text value "{esc(value)}"', s, count=1)
    s = re.sub(r'\(property "Reference" "[^"]*"', f'(property "Reference" "{ref}"', s, count=1)
    s = re.sub(r'\(property "Value" "[^"]*"', f'(property "Value" "{esc(value)}"', s, count=1)
    # référence -> F.Fab (sérigraphie = gr_text dédiés)
    s = re.sub(r'(\((?:fp_text reference|property "Reference") "' + re.escape(ref) +
               r'".{0,400}?\(layer ")F\.SilkS(")', r'\g<1>F.Fab\g<2>', s, count=1, flags=re.S)
    if ref in MPN:
        extra = (f'\n  (property "MPN" "{esc(MPN[ref])}" (at 0 0 0) (unlocked yes) (layer "F.Fab")'
                 f' (hide yes) (effects (font (size 1 1) (thickness 0.15))))')
        mtxt = re.search(r'\n\s*\((?:fp_text|property|pad|fp_line|fp_rect|fp_circle|fp_poly)[ \n"]', s)
        s = s[:mtxt.start()] + extra + s[mtxt.start():]
    if ref == "R_DIR":
        s = s.replace('(attr smd)', '(attr smd dnp)') if '(attr smd)' in s else s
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

def P(ref, pad):
    return PAD_GLOBAL[(ref, pad)]

# =====================================================================
# ROUTAGE (module séparé pour lisibilité)
# =====================================================================
SEGS = []
VIAS = []

def route(net, w, layer, pts):
    SEGS.append((pts, w, layer, net))

def via(x, y, net):
    VIAS.append((x, y, net))

import route_v4
route_v4.build(P, route, via)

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
    for x, y, net in VIAS:
        size, drill = (0.8, 0.4) if net in ("GND", "+3V3", "+5V", "VBUS_USB", "V5DC", "SYS", "VBAT", "VCHG", "VRACK_F") else (0.7, 0.35)
        out.append(f'  (via (at {x} {y}) (size {size}) (drill {drill}) (layers "F.Cu" "B.Cu")'
                   f' (net {NET[net]}) (uuid "{U(f"via-{x}-{y}")}"))')
    return "\n".join(out)

# =====================================================================
# CONTOUR 115 x 95, coins arrondis r=3
# =====================================================================
X0, Y0, X1, Y1, R = 30.0, 30.0, 145.0, 125.0, 3.0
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

# =====================================================================
# ZONES : keepout antenne (4 couches) + GND F/In1/In2/B
# =====================================================================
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
ant_pts = [(93.0, 96.0), (101.5, 96.0), (101.5, Y1), (93.0, Y1)]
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

# =====================================================================
# SÉRIGRAPHIE
# =====================================================================
TXT = []
def gtext(s, x, y, layer, size, rot=0, bold=False, mirror=False):
    b = " (bold yes)" if bold else ""
    j = " (justify mirror)" if mirror else ""
    TXT.append(f'''  (gr_text "{esc(s)}" (at {x} {y}{" " + str(rot) if rot else ""}) (layer "{layer}") (uuid "{U(f"gt-{s}-{x}-{y}-{layer}")}")
    (effects (font (size {size} {size}) (thickness {round(size*0.15,3)}){b}){j})
  )''')

def gline(x1, y1, x2, y2, layer="F.SilkS", w=0.15, style="dash"):
    TXT.append(f'  (gr_line (start {x1} {y1}) (end {x2} {y2}) (stroke (width {w}) (type {style})) (layer "{layer}") (uuid "{U(f"gl-{x1}-{y1}-{x2}-{y2}")}"))')

gtext("LN2-ACTUATOR  V4", 58.0, 32.7, "F.SilkS", 1.4, bold=True)
gtext("ESRF SE - YNB - 2026-07", 58.0, 35.0, "F.SilkS", 0.9)
# zone batterie
for a, b, c, d in [(33.0, 38.0, 96.0, 38.0), (96.0, 38.0, 96.0, 60.0),
                   (96.0, 60.0, 33.0, 60.0), (33.0, 60.0, 33.0, 38.0)]:
    gline(a, b, c, d)
gtext("BATTERIE 1S (18650 ou LiPo, PCM oblig.)", 64.0, 47.0, "F.SilkS", 1.1, bold=True)
gtext("fixation velcro/mousse - cable vers J12", 64.0, 49.5, "F.SilkS", 0.9)
# connectique tranche droite
gtext("TC TYPE K", 128.0, 32.5, "F.SilkS", 0.9, bold=True)
gtext("+", 126.8, 35.1, "F.SilkS", 0.9, bold=True)
gtext("-", 126.8, 48.8, "F.SilkS", 0.9, bold=True)
gtext("RACK 24V", 128.5, 56.6, "F.SilkS", 0.8, bold=True)
gtext("24V", 131.8, 59.0, "F.SilkS", 0.7)
gtext("0V", 131.8, 64.0, "F.SilkS", 0.7)
gtext("RELAIS", 128.0, 68.5, "F.SilkS", 0.8, bold=True)
gtext("CTRL", 132.0, 71.0, "F.SilkS", 0.6)
gtext("GND", 132.0, 76.0, "F.SilkS", 0.6)
gtext("5V", 132.5, 81.0, "F.SilkS", 0.6)
gtext("USB-C PWR", 132.0, 84.3, "F.SilkS", 0.8, bold=True)
gtext("USB-C ESP32 (flash)", 121.0, 106.3, "F.SilkS", 0.8)
# alim
gtext("24V->5V2", 52.0, 84.5, "F.SilkS", 0.8)
gtext("CHARGEUR 500mA", 78.0, 61.5, "F.SilkS", 0.8)
gtext("BOOST 5V44", 74.0, 100.3, "F.SilkS", 0.8)
gtext("B+", 39.5, 62.5, "F.SilkS", 0.8, bold=True)
gtext("B-", 35.0, 62.5, "F.SilkS", 0.8, bold=True)
gtext("ON", 71.0, 123.3, "F.SilkS", 0.8, bold=True)
gtext("OFF", 80.5, 123.3, "F.SilkS", 0.8)
gtext("CHG", 92.8, 73.5, "F.SilkS", 0.7)
gtext("PWR", 93.2, 91.5, "F.SilkS", 0.7)
gtext("OK", 34.5, 98.3, "F.SilkS", 0.7)
gtext("ERR", 34.2, 101.3, "F.SilkS", 0.7)
# TP
gtext("3V3", 100.0, 92.3, "F.SilkS", 0.7)
gtext("GND", 100.0, 83.0, "F.SilkS", 0.7)
gtext("5V", 128.0, 92.8, "F.SilkS", 0.7)
gtext("SYS", 68.0, 116.0, "F.SilkS", 0.7)
gtext("VBAT", 42.0, 73.3, "F.SilkS", 0.7)
# refs utiles
gtext("U1", 118.0, 36.0, "F.SilkS", 0.8)
gtext("A1", 105.0, 108.0, "F.SilkS", 0.8)
gtext("J2", 128.0, 74.0, "F.SilkS", 0.7)
gtext("J10", 128.5, 61.5, "F.SilkS", 0.7)
gtext("J11", 133.5, 94.3, "F.SilkS", 0.7)
gtext("J12", 41.5, 66.0, "F.SilkS", 0.7)
gtext("SW1", 74.0, 118.6, "F.SilkS", 0.7)
gtext("ANTENNE : zone sans cuivre", 97.2, 110.0, "F.SilkS", 0.7, rot=90)
gtext("LN2-ACTUATOR V4 - ESRF", 70.0, 118.0, "B.SilkS", 1.0, mirror=True)
# blindage : ligne de couture
gtext("<< capot blindage : couture GND 3 cotes, ouverture a droite >>", 62.0, 31.4, "F.SilkS", 0.7)
texts_s = "\n".join(TXT)

nets_s = "\n".join(f'  (net {c} "{esc(n)}")' for c, n in [(0, "")] + NETS)

# =====================================================================
# ASSEMBLAGE
# =====================================================================
pcb = f'''(kicad_pcb (version 20240108) (generator "claude_ln2")
  (general (thickness 1.6) (legacy_teardrops no))
  (paper "A4")
  (title_block
    (title "Carte V4 : ESP32 + MAX31856 + alimentation 3 sources (rack 24V / batterie / USB-C)")
    (date "2026-07-20")
    (rev "4.0")
    (company "ESRF - Groupe Sample Environment - Projet LN2-ACTUATOR")
    (comment 1 "115x95mm, 4 couches : F signaux+rails / In1 GND / In2 GND / B signaux")
    (comment 2 "Connectique tranche droite (hors blindage) - couture GND 3 cotes pour capot")
    (comment 3 "Concepteur : Younes Nait Benali (M1) - CAO KiCad 10 - assiste par Claude")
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
      (disableapertmacros no)
      (usegerberextensions no)
      (usegerberattributes yes)
      (usegerberadvancedattributes yes)
      (creategerberjobfile yes)
      (dashed_line_dash_ratio 12.000000)
      (dashed_line_gap_ratio 3.000000)
      (svgprecision 4)
      (plotframeref no)
      (viasonmask no)
      (mode 1)
      (useauxorigin no)
      (hpglpennumber 1)
      (hpglpenspeed 20)
      (hpglpendiameter 15.000000)
      (pdf_front_fp_property_popups yes)
      (pdf_back_fp_property_popups yes)
      (dxfpolygonmode yes)
      (dxfimperialunits yes)
      (dxfusepcbnewfont yes)
      (psnegative no)
      (psa4output no)
      (plotreference yes)
      (plotvalue yes)
      (plotfptext yes)
      (plotinvisibletext no)
      (sketchpadsonfab no)
      (subtractmaskfromsilk no)
      (outputformat 1)
      (mirror no)
      (drillshape 1)
      (scaleselection 1)
      (outputdirectory "")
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
dst = os.path.join(PRJ, "LN2_Actuator_Shield_V4.kicad_pcb")
if os.path.exists(dst) and '(generator "claude_ln2")' not in open(dst).read(300):
    if os.environ.get("FORCE") != "1":
        raise SystemExit("REFUS : le PCB a été modifié/enregistré sous KiCad. FORCE=1 pour écraser.")
open(dst, "w").write(pcb)
nseg = sum(len(p) - 1 for p, *_ in SEGS)
print(f"PCB V4 écrit : {dst} ({len(pcb)} octets)")
print(f"{len(NETS)} nets, {len(PLACE)} footprints, {nseg} segments, {len(VIAS)} vias")
