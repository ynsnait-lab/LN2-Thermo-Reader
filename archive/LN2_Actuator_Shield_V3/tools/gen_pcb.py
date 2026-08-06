#!/usr/bin/env python3
"""Génère LN2_Actuator_Shield_V3.kicad_pcb — carte V3 « tout enfichable », ROUTÉE.

Carte 86 x 55 mm, 4 couches : F.Cu (signaux + rail 3V3 visible) / In1.Cu (plan GND)
/ In2.Cu (plan GND) / B.Cu (signaux SPI/diagnostic/5V).
Routage 100 % H/V/45° (aucun angle droit, aucun angle aigu).
La netlist est embarquée ci-dessous et vérifiée indépendamment par tools/validate_pcb.py
(qui la reconstruit depuis le .kicad_sch et compare).

Placement (repère KiCad, y vers le bas) :
- A1  ESP32 DevKit V1 30 br : vertical à gauche, antenne au bord haut (keepout 4 couches),
      USB-C vers le bord bas (la carte dépasse de 3 mm sous le DevKit -> zone TP).
- U1  module MAX31856 : centre-droit, bornier TC vers le haut (pads straps 10/11).
- J_TC embase Omega PCC-SMP-K : bord droit (la fiche verte arrive par la droite).
- J2  bornier relais + étage universel Q1/Rg/Rgpd/D_RLY/R_DIR : bas droit.
- LED OK/ERR + R : bande centrale ; TP1/TP2 : bas gauche ; TP3 : près de J2.
"""
import re, os, uuid

HERE = os.path.dirname(os.path.abspath(__file__))
PRJ = os.path.normpath(os.path.join(HERE, ".."))
LIB = os.path.join(PRJ, "LN2_libs", "LN2_Actuator.pretty")
NS = uuid.UUID("b7e31856-3333-4e32-9000-2b3000000003")

def U(tag):
    return str(uuid.uuid5(NS, f"pcb-{tag}"))

def esc(s):
    return s.replace('"', '\\"')

# =====================================================================
# NETLIST V3 (source : schéma V3 corrigé — polarité embase pin1=T+=TC_P)
# =====================================================================
NETS = [
    (1, "GND"), (2, "+3V3"), (3, "+5V"),
    (4, "SPI_SCK"), (5, "SPI_MISO"), (6, "SPI_MOSI"),
    (7, "MAX_CS_N"), (8, "MAX_FLT_N"), (9, "MAX_DRDY_N"),
    (10, "RLY_CTRL"), (11, "RLY_GATE"), (12, "RLY_COIL"),
    (13, "TC_P"), (14, "TC_N"),
    (15, "LED_OK"), (16, "LED_ERR"),
    (17, "Net-(D1-A)"), (18, "Net-(D2-A)"),
]
NET = {name: code for code, name in NETS}

PADNET = {
    # ESP32 DevKit V1 30 broches (rangée A = 1..15 côté VIN, rangée B = 16..30 côté 3V3)
    ("A1", "1"): "+5V", ("A1", "2"): "GND",
    ("A1", "3"): "SPI_MOSI", ("A1", "4"): "SPI_MISO", ("A1", "5"): "SPI_SCK",
    ("A1", "7"): "RLY_CTRL", ("A1", "8"): "LED_OK", ("A1", "9"): "LED_ERR",
    ("A1", "11"): "MAX_DRDY_N", ("A1", "12"): "MAX_FLT_N",
    ("A1", "16"): "+3V3", ("A1", "17"): "GND", ("A1", "18"): "MAX_CS_N",
    # Module MAX31856 (1..9 header ; 10/11 = straps bornier T+/T-)
    ("U1", "1"): "+3V3", ("U1", "3"): "GND",
    ("U1", "4"): "SPI_SCK", ("U1", "5"): "SPI_MISO", ("U1", "6"): "SPI_MOSI",
    ("U1", "7"): "MAX_CS_N", ("U1", "8"): "MAX_FLT_N", ("U1", "9"): "MAX_DRDY_N",
    ("U1", "10"): "TC_P", ("U1", "11"): "TC_N",
    # Embase thermocouple (pad1 = T+)
    ("J_TC", "1"): "TC_P", ("J_TC", "2"): "TC_N",
    # Bornier relais
    ("J2", "1"): "+5V", ("J2", "2"): "GND", ("J2", "3"): "RLY_COIL",
    # Étage relais universel
    ("Q1", "1"): "RLY_GATE", ("Q1", "2"): "GND", ("Q1", "3"): "RLY_COIL",
    ("Rg", "1"): "RLY_CTRL", ("Rg", "2"): "RLY_GATE",
    ("Rgpd", "1"): "RLY_GATE", ("Rgpd", "2"): "GND",
    ("D_RLY", "1"): "+5V", ("D_RLY", "2"): "RLY_COIL",
    ("R_DIR", "1"): "RLY_CTRL", ("R_DIR", "2"): "RLY_COIL",
    # Découplage
    ("C1", "1"): "+3V3", ("C1", "2"): "GND",
    ("C2", "1"): "+3V3", ("C2", "2"): "GND",
    # Supervision
    ("R1", "1"): "LED_OK", ("R1", "2"): "Net-(D1-A)",
    ("D1", "2"): "Net-(D1-A)", ("D1", "1"): "GND",
    ("R2", "1"): "LED_ERR", ("R2", "2"): "Net-(D2-A)",
    ("D2", "2"): "Net-(D2-A)", ("D2", "1"): "GND",
    # Points de test
    ("TP1", "1"): "+3V3", ("TP2", "1"): "GND", ("TP3", "1"): "+5V",
}

# =====================================================================
# Empreintes standard KiCad embarquées (SOT-23 / SOD-123)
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
# PLACEMENT  (ref, footprint, x, y, rot, value, ref_sur_fab)
# =====================================================================
A1X, A1Y = 71.9, 95.5          # anchor ESP32 (rot 90 : antenne vers le haut)
XA = A1X + 11.43               # colonne rangée A (VIN, GND, D13...) = 83.33
XB = A1X - 11.43               # colonne rangée B (3V3, GND, D15...) = 60.47
U1X, U1Y = 106.0, 84.0

PLACE = [
    ("A1", "LN2:ESP32_DevKitV1_30_Socket_2x15", A1X, A1Y, 90, "ESP32_DevKitV1_30", True),
    ("U1", "LN2:MAX31856_Adafruit_Module_1x09", U1X, U1Y, 0, "MAX31856_Module", True),
    ("J_TC", "LN2:Thermocouple_Jack_PCC-SMP-K", 128.0, 70.2, 90, "TC_TYPE_K", True),
    ("J2", "LN2:TerminalBlock_Phoenix_MKDS-1,5-3_1x03_P5.00mm_Horizontal", 109.0, 98.0, 0, "RELAY_5V_OUT", True),
    ("Q1", "Package_TO_SOT_SMD:SOT-23", 101.0, 92.5, 0, "2N7002", True),
    ("Rg", "LN2:R_0805_2012Metric", 98.0, 91.0, 270, "100R", True),
    ("Rgpd", "LN2:R_0805_2012Metric", 96.4, 95.4, 270, "100K", True),
    ("R_DIR", "LN2:R_0805_2012Metric", 104.8, 89.5, 270, "0R", True),
    ("D_RLY", "Diode_SMD:D_SOD-123", 112.8, 91.0, 0, "1N4148W", True),
    ("C1", "LN2:C_0805_2012Metric", 92.55, 87.1, 270, "100nF", True),
    ("C2", "LN2:C_0805_2012Metric", 92.1, 95.3, 0, "10uF", True),
    ("R1", "LN2:R_0805_2012Metric", 87.5, 79.9, 270, "330R", True),
    ("R2", "LN2:R_0805_2012Metric", 89.75, 77.06, 270, "330R", True),
    ("D1", "LN2:LED_0805_2012Metric", 87.5, 83.5, 90, "VERT", True),
    ("D2", "LN2:LED_0805_2012Metric", 89.75, 80.66, 90, "ROUGE", True),
    ("TP1", "LN2:TestPoint_Pad_D1.5mm", 66.0, 105.2, 0, "TP_3V3", True),
    ("TP2", "LN2:TestPoint_Pad_D1.5mm", 72.0, 105.2, 0, "TP_GND", True),
    ("TP3", "LN2:TestPoint_Pad_D1.5mm", 104.2, 95.9, 0, "TP_5V", True),
    ("H1", "LN2:MountingHole_3.2mm_M3", 53.6, 55.7, 0, "MountingHole", True),
    ("H2", "LN2:MountingHole_3.2mm_M3", 132.4, 55.7, 0, "MountingHole", True),
    ("H3", "LN2:MountingHole_3.2mm_M3", 53.6, 103.3, 0, "MountingHole", True),
    ("H4", "LN2:MountingHole_3.2mm_M3", 132.4, 103.3, 0, "MountingHole", True),
]

# champs custom repris de la BOM/schéma (parité douce)
MPN = {
    "A1": "ESP32-DevKitV1-TypeC-30P", "U1": "Adafruit 3263",
    "J_TC": "Omega PCC-SMP-K-5", "J2": "Phoenix MKDS 1,5/3-5,08 (1715035)",
    "Q1": "2N7002", "Rg": "ERJ-6GEYJ101V", "Rgpd": "ERJ-6GEYJ104V",
    "R_DIR": "0R 0805 (DNP)", "D_RLY": "1N4148W",
    "C1": "X7R 50V 0805", "C2": "X5R 16V 0805",
    "R1": "ERJ-6GEYJ331V", "R2": "ERJ-6GEYJ331V",
    "D1": "LTST-C170GKT", "D2": "LTST-C170KRKT",
}

def rot_xy(px, py, rot):
    """Transformation KiCad footprint -> global (y vers le bas, rotation CCW visuelle)."""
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

PAD_GLOBAL = {}   # (ref, pad) -> (x, y)  rempli par place_footprint

def load_fp(fpid):
    if fpid in EXTRA_FP:
        s = EXTRA_FP[fpid]
        return s.replace("{u0}", str(uuid.uuid4())).replace("{u1}", str(uuid.uuid4()))
    name = fpid.split(":")[1]
    s = open(os.path.join(LIB, name + ".kicad_mod")).read().strip()
    s = re.sub(r'^\(footprint "([^"]+)"', '(footprint "LN2_Actuator:\\1"', s)
    return s

def place_footprint(ref, fpid, x, y, rot, value, ref_fab):
    s = load_fp(fpid)
    insert = f'\n  (layer "F.Cu")\n  (uuid "{U("fp-" + ref)}")\n  (at {x} {y}{" " + str(rot) if rot else ""})'
    m = re.search(r'\(generator[^)]*\)', s)
    m2 = re.search(r'\(generator_version[^)]*\)', s)
    pos = (m2.end() if m2 else m.end()) if (m or m2) else s.index("\n")
    s = s[:pos] + insert + s[pos:]
    s = s.replace('(fp_text reference "REF**"', f'(fp_text reference "{ref}"', 1)
    s = re.sub(r'\(fp_text value "[^"]*"', f'(fp_text value "{esc(value)}"', s, count=1)
    s = re.sub(r'\(property "Reference" "[^"]*"', f'(property "Reference" "{ref}"', s, count=1)
    s = re.sub(r'\(property "Value" "[^"]*"', f'(property "Value" "{esc(value)}"', s, count=1)
    # référence -> F.Fab (la sérigraphie utilise des gr_text dédiés, lisibles et sans chevauchement)
    if ref_fab:
        s = re.sub(r'(\((?:fp_text reference|property "Reference") "' + re.escape(ref) +
                   r'".{0,400}?\(layer ")F\.SilkS(")', r'\g<1>F.Fab\g<2>', s, count=1, flags=re.S)
    # champ MPN caché (parité BOM)
    if ref in MPN:
        extra = (f'\n  (property "MPN" "{esc(MPN[ref])}" (at 0 0 0) (unlocked yes) (layer "F.Fab")'
                 f' (hide yes) (effects (font (size 1 1) (thickness 0.15))))')
        mtxt = re.search(r'\n\s*\((?:fp_text|property|pad|fp_line|fp_rect|fp_circle|fp_poly)[ \n"]', s)
        s = s[:mtxt.start()] + extra + s[mtxt.start():]
    # DNP pour R_DIR
    if ref == "R_DIR":
        s = s.replace('(attr smd)', '(attr smd dnp)') if '(attr smd)' in s else s
    # rotation absolue des pads
    if rot:
        def fix_pad_rot(mm):
            return mm.group(1) + " " + str(rot) + ")"
        s = re.sub(r'(\(pad\s+"[^"]*"[^(]*?\(at\s+[-\d.]+\s+[-\d.]+)\)', fix_pad_rot, s)
        # rotation absolue des textes (angle final = angle lib + rot ; 180->0 et 270->90 pour lisibilité)
        def fix_text_rot(mm):
            ang = (float(mm.group(2)) if mm.group(2) else 0.0) + rot
            ang %= 360
            if ang == 180: ang = 0
            elif ang == 270: ang = 90
            sfx = f" {int(ang)}" if ang else ""
            return mm.group(1) + sfx + ")"
        s = re.sub(r'(\((?:fp_text|property)\s+[^()]*?\(at\s+[-\d.]+\s+[-\d.]+)(?:\s+([-\d.]+))?\)',
                   fix_text_rot, s)
    # injection des nets + collecte des positions globales
    out = []
    for m in re.finditer(r'\(pad\s+"([^"]*)"', s):
        j = find_close(s, m.start())
        pad_num = m.group(1)
        block = s[m.start():j]
        am = re.search(r'\(at\s+([-\d.]+)\s+([-\d.]+)', block)
        px, py = float(am.group(1)), float(am.group(2))
        gx, gy = rot_xy(px, py, rot)
        if pad_num:
            PAD_GLOBAL[(ref, pad_num)] = (round(x + gx, 4), round(y + gy, 4))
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

# --- garde-fous : le routage ci-dessous suppose ces positions exactes ---
def _chk(ref, pad, exp):
    got = P(ref, pad)
    assert abs(got[0] - exp[0]) < 1e-6 and abs(got[1] - exp[1]) < 1e-6, \
        f"{ref}.{pad} = {got}, attendu {exp}"
_chk("A1", "1", (83.33, 95.5)); _chk("A1", "5", (83.33, 85.34))
_chk("A1", "16", (60.47, 95.5)); _chk("A1", "18", (60.47, 90.42))
_chk("U1", "1", (95.84, 84.0)); _chk("U1", "9", (116.16, 84.0))
_chk("U1", "10", (104.25, 68.76)); _chk("U1", "11", (107.75, 68.76))
_chk("J_TC", "1", (128.0, 73.4)); _chk("J_TC", "2", (128.0, 67.0))
_chk("J2", "1", (109.0, 98.0)); _chk("J2", "3", (119.0, 98.0))
_chk("Q1", "1", (100.05, 93.6)); _chk("Q1", "2", (101.95, 93.6)); _chk("Q1", "3", (101.0, 91.4))
_chk("Rg", "1", (98.0, 90.0875)); _chk("Rg", "2", (98.0, 91.9125))
_chk("Rgpd", "1", (96.4, 94.4875)); _chk("Rgpd", "2", (96.4, 96.3125))
_chk("R_DIR", "1", (104.8, 88.5875)); _chk("R_DIR", "2", (104.8, 90.4125))
_chk("D_RLY", "1", (111.15, 91.0)); _chk("D_RLY", "2", (114.45, 91.0))
_chk("C1", "1", (92.55, 86.15)); _chk("C1", "2", (92.55, 88.05))
_chk("C2", "1", (91.15, 95.3)); _chk("C2", "2", (93.05, 95.3))
_chk("R1", "1", (87.5, 78.9875)); _chk("R1", "2", (87.5, 80.8125))
_chk("D1", "2", (87.5, 82.5625)); _chk("D1", "1", (87.5, 84.4375))
_chk("R2", "1", (89.75, 76.1475)); _chk("R2", "2", (89.75, 77.9725))
_chk("D2", "2", (89.75, 79.7225)); _chk("D2", "1", (89.75, 81.5975))

# =====================================================================
# ROUTAGE — tout en H/V/45°
# =====================================================================
SEGS = []   # (pts, width, layer, netname)
VIAS = []   # (x, y, netname)

def route(net, w, layer, pts):
    SEGS.append((pts, w, layer, net))

def via(x, y, net):
    VIAS.append((x, y, net))

# --- SPI + CS + diagnostic : B.Cu (pads traversants des deux côtés) ---
route("SPI_SCK", 0.3, "B.Cu", [P("A1", "5"), (102.12, 85.34), P("U1", "4")])
route("SPI_MISO", 0.3, "B.Cu", [P("A1", "4"), (102.12, 87.88), P("U1", "5")])
route("SPI_MOSI", 0.3, "B.Cu", [P("A1", "3"), (102.12, 90.42), P("U1", "6")])
# CS : passe dans la fenêtre médiane entre les rangées de pads (y = 91.69)
route("MAX_CS_N", 0.25, "B.Cu", [P("A1", "18"), (61.74, 91.69), (103.39, 91.69), P("U1", "7")])
# FLT : lane haute y=69.2 (passe entre le trou NPTH du module et les pads T+/T-)
route("MAX_FLT_N", 0.3, "B.Cu", [P("A1", "12"), (84.97, 69.2), (98.82, 69.2), P("U1", "8")])
# DRDY : lane y=71 puis SAUT en F.Cu (2 vias) pour enjamber la diagonale de FLT
# (topologie : FLT part au-dessus et arrive à gauche -> croisement obligatoire sur 1 couche)
route("MAX_DRDY_N", 0.3, "B.Cu", [P("A1", "11"), (84.23, 71.0), (99.2, 71.0)])
via(99.2, 71.0, "MAX_DRDY_N")
route("MAX_DRDY_N", 0.3, "F.Cu", [(99.2, 71.0), (100.45, 72.25), (104.41, 72.25), (105.66, 73.5)])
via(105.66, 73.5, "MAX_DRDY_N")
route("MAX_DRDY_N", 0.3, "B.Cu", [(105.66, 73.5), P("U1", "9")])

# --- RLY_CTRL : B.Cu jusqu'au groupe relais, via, F.Cu vers R_DIR + Rg ---
route("RLY_CTRL", 0.3, "B.Cu", [P("A1", "7"), (103.86, 80.26), (104.8, 81.2)])
via(104.8, 81.2, "RLY_CTRL")
route("RLY_CTRL", 0.25, "F.Cu", [(104.8, 81.2), P("R_DIR", "1")])
route("RLY_CTRL", 0.25, "F.Cu", [P("R_DIR", "1"), (104.3875, 89.0), (99.0875, 89.0), P("Rg", "1")])

# --- RLY_GATE (F.Cu) ---
route("RLY_GATE", 0.25, "F.Cu", [P("Rg", "2"), (98.0, 92.7), (98.9, 93.6), P("Q1", "1")])
route("RLY_GATE", 0.25, "F.Cu", [P("Rgpd", "1"), (97.2875, 93.6), (98.9, 93.6)])

# --- RLY_COIL (F.Cu, 0.5) : drain Q1 -> J2.3, + roue libre + pont DIRECT ---
route("RLY_COIL", 0.5, "F.Cu", [P("Q1", "3"), (102.7, 89.7), (111.9, 89.7), (119.0, 96.8), P("J2", "3")])
route("RLY_COIL", 0.3, "F.Cu", [P("R_DIR", "2"), (104.8, 89.7)])
route("RLY_COIL", 0.4, "F.Cu", [P("D_RLY", "2"), (113.2, 91.0)])

# --- +5V : B.Cu (lane sud) puis F.Cu local autour de J2 ---
route("+5V", 0.7, "B.Cu", [P("A1", "1"), (86.83, 99.0), (107.5, 99.0), (108.5, 98.0), P("J2", "1")])
route("+5V", 0.5, "F.Cu", [P("J2", "1"), (109.0, 93.15), P("D_RLY", "1")])
route("+5V", 0.5, "F.Cu", [(109.0, 95.9), P("TP3", "1")])

# --- +3V3 : rail visible en face avant (rev 1.1 conservée) ---
route("+3V3", 0.7, "F.Cu", [P("A1", "16"), (60.47, 97.8), (61.97, 99.3), (88.45, 99.3),
                            (91.05, 96.7), (91.05, 86.2), (91.75, 85.5), (94.34, 85.5), P("U1", "1")])
route("+3V3", 0.5, "F.Cu", [(66.0, 99.3), P("TP1", "1")])
route("+3V3", 0.5, "F.Cu", [(92.55, 85.5), P("C1", "1")])
route("+3V3", 0.5, "F.Cu", [(91.05, 95.3), P("C2", "1")])

# --- LED de supervision (F.Cu) ---
route("LED_OK", 0.3, "F.Cu", [P("A1", "8"), (86.2325, 77.72), P("R1", "1")])
route("Net-(D1-A)", 0.3, "F.Cu", [P("R1", "2"), P("D1", "2")])
route("LED_ERR", 0.3, "F.Cu", [P("A1", "9"), (88.7825, 75.18), P("R2", "1")])
route("Net-(D2-A)", 0.3, "F.Cu", [P("R2", "2"), P("D2", "2")])

# --- Paire thermocouple (F.Cu, 0.4, quasi symétrique, vias de garde GND) ---
route("TC_P", 0.4, "F.Cu", [P("U1", "10"), (108.39, 72.9), (124.5, 72.9), (125.0, 73.4), P("J_TC", "1")])
route("TC_N", 0.4, "F.Cu", [P("U1", "11"), (110.25, 71.26), (117.4, 71.26), (121.66, 67.0), P("J_TC", "2")])

# --- Stubs GND -> vias (SMD vers plans In1/In2) ---
GND_STUBS = [
    ([P("Rgpd", "2"), (96.4, 96.95)], (96.4, 96.95)),
    ([P("Q1", "2"), (102.85, 94.5)], (102.85, 94.5)),
    ([P("D1", "1"), (86.2, 84.4375)], (86.2, 84.4375)),
    ([P("D2", "1"), (90.85, 82.6975)], (90.85, 82.6975)),
    ([P("C1", "2"), (92.55, 89.15)], (92.55, 89.15)),
    ([P("C2", "2"), (94.1, 95.3)], (94.1, 95.3)),
    ([P("TP2", "1"), (72.0, 104.15)], (72.0, 104.15)),
]
for pts, v in GND_STUBS:
    route("GND", 0.3, "F.Cu", pts)
    via(*v, "GND")

# --- Vias de garde paire TC + couture GND ---
for vx, vy in [(112.0, 69.7), (118.0, 68.8), (124.0, 70.3),
               (112.0, 74.7), (118.0, 74.7), (124.0, 75.9),
               (89.0, 60.5), (98.0, 63.0), (118.0, 58.0), (98.5, 74.5)]:
    via(vx, vy, "GND")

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
        size, drill = (0.8, 0.4) if net in ("GND", "+3V3", "+5V") else (0.7, 0.35)
        out.append(f'  (via (at {x} {y}) (size {size}) (drill {drill}) (layers "F.Cu" "B.Cu")'
                   f' (net {NET[net]}) (uuid "{U(f"via-{x}-{y}")}"))')
    return "\n".join(out)

# =====================================================================
# CONTOUR 86 x 55, coins arrondis r=3
# =====================================================================
X0, Y0, X1, Y1, R = 50.0, 52.0, 136.0, 107.0, 3.0
edge = []
def gl(x1, y1, x2, y2):
    edge.append(f'  (gr_line (start {x1} {y1}) (end {x2} {y2}) (stroke (width 0.1) (type default)) (layer "Edge.Cuts") (uuid "{U(f"e-{x1}-{y1}-{x2}-{y2}")}"))')
def ga(sx, sy, mx, my, ex, ey):
    edge.append(f'  (gr_arc (start {sx} {sy}) (mid {mx} {my}) (end {ex} {ey}) (stroke (width 0.1) (type default)) (layer "Edge.Cuts") (uuid "{U(f"a-{sx}-{sy}-{ex}-{ey}")}"))')
k = R * (1 - 0.70710678)
gl(X0 + R, Y0, X1 - R, Y0)
ga(X1 - R, Y0, X1 - k, Y0 + k, X1, Y0 + R)
gl(X1, Y0 + R, X1, Y1 - R)
ga(X1, Y1 - R, X1 - k, Y1 - k, X1 - R, Y1)
gl(X1 - R, Y1, X0 + R, Y1)
ga(X0 + R, Y1, X0 + k, Y1 - k, X0, Y1 - R)
gl(X0, Y1 - R, X0, Y0 + R)
ga(X0, Y0 + R, X0 + k, Y0 + k, X0 + R, Y0)
edge_s = "\n".join(edge)

# =====================================================================
# ZONES : keepout antenne (4 couches) + GND sur F/In1/In2/B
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
ant_pts = [(56.9, Y0), (86.9, Y0), (86.9, 58.2), (56.9, 58.2)]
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
# SÉRIGRAPHIE (gr_text) — références utiles + repères fonctionnels
# =====================================================================
TXT = []
def gtext(s, x, y, layer, size, rot=0, bold=False, mirror=False):
    b = " (bold yes)" if bold else ""
    j = " (justify mirror)" if mirror else ""
    TXT.append(f'''  (gr_text "{esc(s)}" (at {x} {y}{" " + str(rot) if rot else ""}) (layer "{layer}") (uuid "{U(f"gt-{s}-{x}-{y}-{layer}")}")
    (effects (font (size {size} {size}) (thickness {round(size*0.15,3)}){b}){j})
  )''')

gtext("LN2-ACTUATOR  V3", 105.0, 55.3, "F.SilkS", 1.2, bold=True)
gtext("ESRF SE - YNB - 2026-07", 105.0, 57.6, "F.SilkS", 0.9)
gtext("A1", 58.6, 91.5, "F.SilkS", 0.8, rot=90)
gtext("U1", 106.0, 82.0, "F.SilkS", 0.8)
gtext("J2", 114.0, 95.3, "F.SilkS", 0.8)
gtext("5V", 109.0, 100.2, "F.SilkS", 0.7)
gtext("GND", 114.0, 100.2, "F.SilkS", 0.7)
gtext("CTRL", 119.0, 100.2, "F.SilkS", 0.7)
gtext("Q1", 101.0, 95.4, "F.SilkS", 0.7)
gtext("Rg", 95.7, 89.3, "F.SilkS", 0.7)
gtext("Rgpd", 94.2, 98.4, "F.SilkS", 0.7)
gtext("RDIR", 104.8, 86.8, "F.SilkS", 0.7)
gtext("DRLY", 112.8, 93.3, "F.SilkS", 0.7)
gtext("OK", 85.35, 81.9, "F.SilkS", 0.7)
gtext("ERR", 92.2, 80.3, "F.SilkS", 0.7)
gtext("TC TYPE K", 123.5, 58.5, "F.SilkS", 0.8)
gtext("+", 125.4, 73.4, "F.SilkS", 0.9, bold=True)
gtext("-", 125.4, 67.0, "F.SilkS", 0.9, bold=True)
gtext("3V3", 63.4, 106.1, "F.SilkS", 0.8)
gtext("GND", 74.6, 106.1, "F.SilkS", 0.8)
gtext("5V", 102.5, 97.1, "F.SilkS", 0.7)
gtext("RELAIS: DRIVER = Q1,Rg,Rgpd,DRLY", 96.2, 101.6, "F.SilkS", 0.7)
gtext("DIRECT = RDIR seul", 96.2, 102.9, "F.SilkS", 0.7)
gtext("LN2-ACTUATOR V3 - ESRF", 99.0, 75.6, "B.SilkS", 1.0, mirror=True)
texts_s = "\n".join(TXT)

nets_s = "\n".join(f'  (net {c} "{esc(n)}")' for c, n in [(0, "")] + NETS)

# =====================================================================
# ASSEMBLAGE
# =====================================================================
pcb = f'''(kicad_pcb (version 20240108) (generator "claude_ln2")
  (general (thickness 1.6) (legacy_teardrops no))
  (paper "A4")
  (title_block
    (title "Carte Add-On V3 : ESP32 DevKit V1 30br + module MAX31856 + embase TC (tout enfichable)")
    (date "2026-07-10")
    (rev "3.0")
    (company "ESRF - Groupe Sample Environment - Projet LN2-ACTUATOR")
    (comment 1 "4 couches : Top signaux + rail 3V3 / plan GND / plan GND / Bottom signaux")
    (comment 2 "Concepteur : Younes Nait Benali (M1) - CAO KiCad 10 - assiste par Claude")
    (comment 3 "Routage H/V/45 - paire TC blindee entre 2 plans GND - antenne keepout 4 couches")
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
dst = os.path.join(PRJ, "LN2_Actuator_Shield_V3.kicad_pcb")
# GARDE-FOU : si le fichier existant a été enregistré par KiCad (éditions manuelles de Younes),
# on refuse d'écraser sauf FORCE=1. Le .kicad_pcb édité dans KiCad est désormais le fichier maître.
if os.path.exists(dst) and '(generator "claude_ln2")' not in open(dst).read(300):
    if os.environ.get("FORCE") != "1":
        raise SystemExit("REFUS : le PCB a été modifié/enregistré sous KiCad (routage manuel). "
                         "Relancer avec FORCE=1 uniquement si tu veux VRAIMENT régénérer et perdre ces éditions.")
open(dst, "w").write(pcb)
nseg = sum(len(p) - 1 for p, *_ in SEGS)
print(f"PCB V3 écrit : {dst} ({len(pcb)} octets)")
print(f"{len(NETS)} nets, {len(PLACE)} footprints, {nseg} segments, {len(VIAS)} vias")
