#!/usr/bin/env python3
"""Génère LN2_Actuator_Shield.kicad_pcb (format KiCad 8, lisible KiCad 10).
Carte 76 x 52 mm, 4 couches : F.Cu (signaux) / In1.Cu (plan GND) / In2.Cu (plan 3V3) / B.Cu (signaux).
Le mapping pads->nets est lu depuis la netlist exportée du schéma (/tmp/ln2.net)."""
import re, os, uuid

HERE = os.path.dirname(os.path.abspath(__file__))
PRJ = os.path.normpath(os.path.join(HERE, ".."))
LIB = os.path.join(PRJ, "LN2_libs", "LN2_Actuator.pretty")
NS = uuid.UUID("b7e31856-1111-4e32-9000-2b3000000000")

def U(tag):
    return str(uuid.uuid5(NS, f"pcb-{tag}"))

# ---------------- netlist -> nets + mapping ----------------
nl = open("/tmp/ln2.net").read()
nets = []           # [(code, name)]
padnet = {}         # (ref, pad) -> (code, name)
for m in re.finditer(r'\(net\s+\(code "(\d+)"\)\s+\(name "([^"]+)"\)\s+\(class "[^"]+"\)(.*?)(?=\n\t\t\(net\s|\n\t\))', nl, re.S):
    code, name, body = int(m.group(1)), m.group(2), m.group(3)
    nets.append((code, name))
    for n in re.finditer(r'\(ref "([^"]+)"\)\s+\(pin "([^"]+)"\)', body):
        padnet[(n.group(1), n.group(2))] = (code, name)

def esc(s):
    return s.replace('"', '\\"')

# champs custom par composant (depuis la netlist)
comp_fields = {}
for m in re.finditer(r'\(comp\s+\(ref "([^"]+)"\)(.*?)(?=\n\t\t\(comp\s|\n\t\)\n)', nl, re.S):
    ref, body = m.group(1), m.group(2)
    fields = dict(re.findall(r'\(field\s+\(name "([^"]+)"\)\s*"([^"]*)"\)', body))
    comp_fields[ref] = {k: v for k, v in fields.items() if k in ("MPN", "Note_Montage")}

nets_s = "\n".join(f'  (net {c} "{esc(n)}")' for c, n in nets)

# ---------------- placement ----------------
# (ref, fichier footprint, x, y, rot, value)
PLACE = [
    ("A1", "ESP32-DevKitC-V4_Socket_2x19", 72.0, 76.5, 0, "ESP32_DevKitC_V4"),
    ("U1", "MAX31856_Adafruit_Module_1x09", 106.0, 86.0, 0, "MAX31856_Module"),
    ("J1", "TerminalBlock_Phoenix_MKDS-1,5-2_1x02_P5.00mm_Horizontal", 108.5, 56.0, 180, "TC_TYPE_K"),
    ("J2", "TerminalBlock_Phoenix_MKDS-1,5-3_1x03_P5.00mm_Horizontal", 101.0, 96.5, 0, "RELAY_5V_OUT"),
    ("C1", "C_0805_2012Metric", 91.0, 80.0, 0, "100nF"),
    ("C2", "C_0805_2012Metric", 91.0, 76.5, 0, "10uF"),
    ("R1", "R_0805_2012Metric", 56.3, 76.2, 270, "330R"),
    ("R2", "R_0805_2012Metric", 56.3, 72.37, 270, "330R"),
    ("D1", "LED_0805_2012Metric", 54.4, 78.1, 90, "VERT"),
    ("D2", "LED_0805_2012Metric", 54.4, 74.27, 90, "ROUGE"),
    ("TP1", "TestPoint_Pad_D1.5mm", 55.0, 61.0, 0, "TP_3V3"),
    ("TP2", "TestPoint_Pad_D1.5mm", 55.0, 65.0, 0, "TP_GND"),
    ("TP3", "TestPoint_Pad_D1.5mm", 116.5, 93.5, 0, "TP_5V"),
    ("H1", "MountingHole_3.2mm_M3", 54.0, 54.0, 0, "MountingHole"),
    ("H2", "MountingHole_3.2mm_M3", 122.0, 54.0, 0, "MountingHole"),
    ("H3", "MountingHole_3.2mm_M3", 54.0, 98.0, 0, "MountingHole"),
    ("H4", "MountingHole_3.2mm_M3", 122.0, 98.0, 0, "MountingHole"),
]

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

def place_footprint(ref, fname, x, y, rot, value):
    s = open(os.path.join(LIB, fname + ".kicad_mod")).read().strip()
    # nom complet de lib
    s = re.sub(r'^\(footprint "([^"]+)"', f'(footprint "LN2_Actuator:\\1"', s)
    # insertion layer/at/uuid après la ligne d'en-tête + version/generator
    insert = f'\n  (layer "F.Cu")\n  (uuid "{U("fp-" + ref)}")\n  (at {x} {y}{" " + str(rot) if rot else ""})'
    m = re.search(r'\(generator[^)]*\)', s)
    pos = m.end() if m else s.index("\n")
    s = s[:pos] + insert + s[pos:]
    # reference / value
    s = s.replace('(fp_text reference "REF**"', f'(fp_text reference "{ref}"', 1)
    s = re.sub(r'\(fp_text value "[^"]*"', f'(fp_text value "{esc(value)}"', s, count=1)
    # propriétés modernes éventuelles (footprints KiCad officiels >= v8 : (property "Reference" ...))
    s = re.sub(r'\(property "Reference" "[^"]*"', f'(property "Reference" "{ref}"', s, count=1)
    s = re.sub(r'\(property "Value" "[^"]*"', f'(property "Value" "{esc(value)}"', s, count=1)
    # rotation des textes : compense pour lisibilité (ajoute rot aux fp_text/property at)
    # (volontairement omis : rot 180 reste lisible tête en bas, acceptable)
    # injection des champs custom (parité symbole/empreinte)
    extra = ""
    for k, v in comp_fields.get(ref, {}).items():
        if f'(property "{k}"' in s: continue
        extra += f'\n  (property "{k}" "{esc(v)}" (at 0 0 0) (unlocked yes) (layer "F.Fab") (hide yes) (effects (font (size 1 1) (thickness 0.15))))'
    if extra:
        mtxt = re.search(r'\n\s*\((?:fp_text|property|pad)[ \n]', s)
        s = s[:mtxt.start()] + extra + s[mtxt.start():]
    # repositionnement des références (lisibilité / clearance bord)
    REFPOS = {"A1": (-9, 24.5), "U1": (0, -2), "J2": (-4.5, -2.5),
              "H1": (-1.8, 4.8), "H2": (0, 4.8), "H3": (0, -4.8), "H4": (0, -4.8)}
    if ref in ("R1", "R2", "D1", "D2", "TP1", "TP2", "TP3"):
        s = re.sub(r'(\((?:fp_text|property) (?:reference |"Reference" )"' + ref + r'".{0,200}?\(layer ")F\.SilkS(")',
                   r'\g<1>F.Fab\g<2>', s, count=1, flags=re.S)
    if ref in REFPOS:
        rx, ry = REFPOS[ref]
        s = re.sub(r'(\(fp_text reference "' + ref + r'"\s*\n?\s*\(at )[-\d.]+ [-\d.]+( ?[-\d.]*\))',
                   f'\\g<1>{rx} {ry}\\g<2>', s, count=1)
        s = re.sub(r'(\(property "Reference" "' + ref + r'"\s*\n?\s*\(at )[-\d.]+ [-\d.]+( ?[-\d.]*\))',
                   f'\\g<1>{rx} {ry}\\g<2>', s, count=1)
    # rotation des formes de pads (angle absolu = angle footprint)
    if rot:
        s = re.sub(r'(\(pad\s+"[^"]*"[^(]*\(at\s+[-\d.]+\s+[-\d.]+)\)', f'\\g<1> {rot})', s)
    # injection des nets dans les pads numérotés
    out = []
    i = 0
    for m in re.finditer(r'\(pad\s+"([^"]*)"', s):
        j = find_close(s, m.start())
        pad_num = m.group(1)
        block = s[m.start():j]
        if pad_num and (ref, pad_num) in padnet:
            code, name = padnet[(ref, pad_num)]
            block = block + f' (net {code} "{esc(name)}")'
        out.append((m.start(), j, block))
        i = j
    res = []; last = 0
    for a, b, blk in out:
        res.append(s[last:a]); res.append(blk); last = b
    res.append(s[last:])
    s = "".join(res)
    # indentation : les .kicad_mod sont à racine 0 ; on garde tel quel (KiCad s'en moque)
    return s

footprints = "\n".join(place_footprint(*p) for p in PLACE)

# ---------------- routage ----------------
SEGS = []   # (x1,y1,x2,y2,width,layer,netcode)
VIAS = []   # (x,y,netcode)

NET = {name: code for code, name in nets}

def seg(pts, w, layer, net):
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        SEGS.append((x1, y1, x2, y2, w, layer, NET[net]))

def via(x, y, net):
    VIAS.append((x, y, NET[net]))

# --- SPI (F.Cu, 0.3) — fenêtres de passage entre pads J3 : y = 82.85 / 87.93 / 90.47
seg([(59.3,81.58),(60.57,82.85),(101.51,82.85),(103.46,84.8),(103.46,86.0)], 0.3, "F.Cu", "SPI_SCK")
seg([(59.3,84.12),(63.11,87.93),(105.0,87.93),(106.0,86.93),(106.0,86.0)], 0.3, "F.Cu", "SPI_MISO")
seg([(59.3,89.2),(60.57,90.47),(107.0,90.47),(108.54,88.93),(108.54,86.0)], 0.3, "F.Cu", "SPI_MOSI")
# --- CS (B.Cu) depuis J3.16
seg([(84.7,91.74),(108.0,91.74),(111.08,88.66),(111.08,86.0)], 0.3, "B.Cu", "MAX_CS_N")
# --- RLY_CTRL (B.Cu) : IO26 -> J2.3 ; traverse J3 entre pads 18/19 (y=98.09)
seg([(59.3,76.5),(62.0,79.2),(62.0,95.39),(64.7,98.09),(84.7,98.09),(86.0,98.09),(88.3,95.79),(88.3,94.3),(89.1,93.5),(109.2,93.5),(111.0,95.3),(111.0,96.5)], 0.3, "B.Cu", "RLY_CTRL")
# --- +5V (B.Cu, 0.7) : J2.19 -> J2.1
seg([(59.3,99.36),(60.74,100.8),(96.7,100.8),(101.0,96.5)], 0.7, "B.Cu", "+5V")
# --- Paire thermocouple (F.Cu, 0.4) : symetrie miroir autour de x=106
seg([(104.25,70.76),(104.25,56.75),(103.5,56.0)], 0.4, "F.Cu", "Net-(J1-P2)")
seg([(107.75,70.76),(107.75,56.75),(108.5,56.0)], 0.4, "F.Cu", "Net-(J1-P1)")
# --- 3V3 en piste visible (rev 1.1) : J2.1 -> bord gauche -> traversee fenetres -> condos -> VIN
seg([(59.3,53.64),(57.8,53.64),(51.3,60.14),(51.3,79.54),(52.07,80.31),(58.5,80.31)], 0.7, "F.Cu", "+3V3")
seg([(58.5,80.31),(60.1,80.31)], 0.4, "F.Cu", "+3V3")   # fenetre J2 IO27/IO14
seg([(60.1,80.31),(83.6,80.31)], 0.7, "F.Cu", "+3V3")
seg([(83.6,80.31),(85.8,80.31)], 0.4, "F.Cu", "+3V3")   # fenetre J3 IO17/IO16
seg([(85.8,80.31),(88.78,80.31),(89.09,80.0),(90.05,80.0)], 0.7, "F.Cu", "+3V3")
seg([(90.05,80.0),(90.05,76.5)], 0.5, "F.Cu", "+3V3")   # C1.1 -> C2.1
seg([(90.05,80.0),(88.65,80.0)], 0.5, "F.Cu", "+3V3"); via(88.65, 80.0, "+3V3")
seg([(88.65,80.0),(91.5,82.85),(94.65,86.0),(95.84,86.0)], 0.7, "B.Cu", "+3V3")  # -> VIN
# GND des condensateurs vers plans
seg([(91.95,80.0),(93.1,80.0)], 0.4, "F.Cu", "GND"); via(93.1, 80.0, "GND")
seg([(91.95,76.5),(93.1,76.5)], 0.4, "F.Cu", "GND"); via(93.1, 76.5, "GND")
# --- Supervision LED (rev 1.1)
seg([(59.3,71.42),(56.3,71.42)], 0.3, "F.Cu", "Net-(A1-IO33)")
seg([(56.3,73.32),(54.4,73.32)], 0.3, "F.Cu", "Net-(D2-A)")
seg([(54.4,75.22),(52.4,75.22)], 0.3, "F.Cu", "GND"); via(52.4, 75.22, "GND")
seg([(59.3,73.96),(58.01,75.25),(56.3,75.25)], 0.3, "F.Cu", "Net-(A1-IO25)")
seg([(56.3,77.15),(54.4,77.15)], 0.3, "F.Cu", "Net-(D1-A)")
seg([(54.4,79.05),(52.4,79.05)], 0.3, "F.Cu", "GND"); via(52.4, 79.05, "GND")
# --- Points de test (rev 1.1)
seg([(51.3,61.0),(55.0,61.0)], 0.5, "F.Cu", "+3V3")
seg([(52.4,65.0),(55.0,65.0)], 0.5, "F.Cu", "GND"); via(52.4, 65.0, "GND")
seg([(116.5,93.5),(104.5,93.5),(101.5,96.5),(101.0,96.5)], 0.5, "F.Cu", "+5V")
# --- vias de couture GND (garde TC + dispersion)
for vx, vy in [(100.5,58.5),(111.5,58.5),(88.0,73.0),(119.5,90.0)]:
    via(vx, vy, "GND")

segs_s = "\n".join(
    f'  (segment (start {x1} {y1}) (end {x2} {y2}) (width {w}) (layer "{ly}") (net {nc}) (uuid "{U(f"seg-{x1}-{y1}-{x2}-{y2}-{ly}")}"))'
    for x1, y1, x2, y2, w, ly, nc in SEGS)
vias_s = "\n".join(
    f'  (via (at {x} {y}) (size 0.7) (drill 0.35) (layers "F.Cu" "B.Cu") (net {nc}) (uuid "{U(f"via-{x}-{y}")}"))'
    for x, y, nc in VIAS)

# ---------------- contour (coins arrondis r=3) ----------------
X0, Y0, X1, Y1, R = 50.0, 50.0, 126.0, 102.0, 3.0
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

# ---------------- zones ----------------
def zone(name, layer, net, netname, priority, pts, keepout=False):
    pts_s = " ".join(f"(xy {x} {y})" for x, y in pts)
    if keepout:
        body = '(hatch edge 0.5)\n    (connect_pads (clearance 0))\n    (min_thickness 0.25) (filled_areas_thickness no)\n    (keepout (tracks not_allowed) (vias not_allowed) (pads allowed) (copperpour not_allowed) (footprints allowed))\n    (fill (thermal_gap 0.5) (thermal_bridge_width 0.5))'
    else:
        body = f'(hatch edge 0.5)\n    (priority {priority})\n    (connect_pads (clearance 0.3))\n    (min_thickness 0.25) (filled_areas_thickness no)\n    (fill yes (thermal_gap 0.4) (thermal_bridge_width 0.6))'
    return f'''  (zone (net {net}) (net_name "{netname}") (layer "{layer}") (uuid "{U(f"z-{name}")}") (name "{name}")
    {body}
    (polygon (pts {pts_s}))
  )'''

board_pts = [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)]
ant_pts = [(60.0, 49.5), (84.0, 49.5), (84.0, 53.8), (60.0, 53.8)]
zones_s = "\n".join([
    # keepout antenne : multi-couches => une zone par couche cuivre
    f'''  (zone (net 0) (net_name "") (layers "F.Cu" "In1.Cu" "In2.Cu" "B.Cu") (uuid "{U("z-ant")}") (name "ANTENNE_KEEPOUT")
    (hatch edge 0.5)
    (connect_pads (clearance 0))
    (min_thickness 0.25) (filled_areas_thickness no)
    (keepout (tracks not_allowed) (vias not_allowed) (pads allowed) (copperpour not_allowed) (footprints allowed))
    (fill (thermal_gap 0.5) (thermal_bridge_width 0.5))
    (polygon (pts {" ".join(f"(xy {x} {y})" for x, y in ant_pts)}))
  )''',
    zone("GND_TOP", "F.Cu", NET["GND"], "GND", 0, board_pts),
    zone("GND_PLANE", "In1.Cu", NET["GND"], "GND", 0, board_pts),
    zone("GND2_PLANE", "In2.Cu", NET["GND"], "GND", 0, board_pts),
    zone("GND_BOT", "B.Cu", NET["GND"], "GND", 0, board_pts),
])

# ---------------- textes ----------------
TXT = []
def gtext(s, x, y, layer, size, rot=0, bold=False, mirror=False):
    b = " (bold yes)" if bold else ""
    j = " (justify mirror)" if mirror else ""
    TXT.append(f'''  (gr_text "{esc(s)}" (at {x} {y}{" " + str(rot) if rot else ""}) (layer "{layer}") (uuid "{U(f"gt-{x}-{y}-{layer}")}")
    (effects (font (size {size} {size}) (thickness {round(size*0.15,3)}){b}){j})
  )''')

gtext("LN2-ACTUATOR v1.1", 92.0, 51.7, "F.SilkS", 0.9, bold=True)
gtext("ESRF - SE - YNB - 2026-06", 124.4, 76.0, "F.SilkS", 1.2, rot=90)
gtext("ANTENNE WiFi - ZONE DEGAGEE", 72.0, 52.0, "F.SilkS", 0.8)
gtext("USB", 72.0, 101.0, "F.SilkS", 0.9)
gtext("3V3", 55.9, 58.8, "F.SilkS", 0.8)
gtext("GND", 55.0, 63.0, "F.SilkS", 0.8)
gtext("5V", 116.5, 91.3, "F.SilkS", 0.8)
gtext("ERR", 54.4, 72.2, "F.SilkS", 0.8)
gtext("OK", 54.4, 81.3, "F.SilkS", 0.8)
gtext("+", 103.5, 62.7, "F.SilkS", 1.0, bold=True)
gtext("-", 108.5, 62.7, "F.SilkS", 1.0, bold=True)
gtext("TC TYPE K", 114.3, 56.5, "F.SilkS", 0.8, rot=90)
gtext("5V", 101.0, 89.4, "F.SilkS", 0.8)
gtext("GND", 106.0, 89.4, "F.SilkS", 0.8)
gtext("IO26", 111.0, 89.4, "F.SilkS", 0.8)
# dos (miroir)
gtext("LN2-ACTUATOR v1.1 - ESRF", 106.0, 74.0, "B.SilkS", 1.0, mirror=True)
gtext("TC+", 103.5, 58.3, "B.SilkS", 0.9, mirror=True)
gtext("TC-", 108.5, 58.3, "B.SilkS", 0.9, mirror=True)
texts_s = "\n".join(TXT)

# ---------------- assemblage ----------------
pcb = f'''(kicad_pcb (version 20240108) (generator "claude_ln2")
  (general (thickness 1.6) (legacy_teardrops no))
  (paper "A4")
  (title_block
    (title "Carte Add-On Clip-On : ESP32 DevKitC V4 <-> MAX31856")
    (date "2026-06-10")
    (rev "1.0")
    (company "ESRF - Groupe Sample Environment - Projet LN2-ACTUATOR")
    (comment 1 "4 couches : Top signaux / GND / 3V3 / Bottom signaux")
    (comment 2 "Concepteur : Younes Nait Benali (M1) - CAO KiCad 10 - assiste par Claude")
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
{segs_s}
{vias_s}
{zones_s}
{edge_s}
{texts_s}
)
'''
dst = os.path.join(PRJ, "LN2_Actuator_Shield.kicad_pcb")
open(dst, "w").write(pcb)
print(f"PCB écrit : {dst} ({len(pcb)} octets)")
print(f"{len(nets)} nets, {len(PLACE)} footprints, {len(SEGS)} segments, {len(VIAS)} vias")
