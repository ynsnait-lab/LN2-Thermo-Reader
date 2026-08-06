#!/usr/bin/env python3
"""Génère LN2_Actuator_Shield.kicad_sch (format KiCad 8, lisible KiCad 10).
Carte add-on ESP32 DevKitC V4 <-> module Adafruit MAX31856 — projet ESRF LN2-ACTUATOR."""
import uuid, re, os

NS = uuid.UUID("a7e31856-0000-4e32-9000-1n2000000000".replace("1n2", "1a2"))
ROOT = str(uuid.uuid5(NS, "root-sheet"))

def U(tag):
    return str(uuid.uuid5(NS, tag))

# ---------- lib_symbols : reprend la lib projet + symboles power ----------
libpath = os.path.join(os.path.dirname(__file__), "..", "LN2_libs", "LN2_Actuator.kicad_sym")
libsrc = open(libpath).read()
defs = {}
# extraction grossière mais fiable : symboles de premier niveau (indentation 2)
for m in re.finditer(r'\n(  \(symbol "([^"]+)".*?\n  \))', libsrc, re.S):
    defs[m.group(2)] = m.group(1)

def lib_with_prefix(name):
    body = defs[name]
    return body.replace(f'(symbol "{name}"', f'(symbol "LN2_Actuator:{name}"', 1)

POWER_SYMS = '''  (symbol "LN2_power:GND" (power) (pin_names (offset 0)) (in_bom yes) (on_board yes)
    (property "Reference" "#PWR" (at 0 -6.35 0) (effects (font (size 1.27 1.27)) hide))
    (property "Value" "GND" (at 0 -3.81 0) (effects (font (size 1.27 1.27))))
    (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (property "Description" "Masse globale" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (symbol "GND_0_1"
      (polyline (pts (xy 0 0) (xy 0 -1.27) (xy 1.27 -1.27) (xy 0 -2.54) (xy -1.27 -1.27) (xy 0 -1.27))
        (stroke (width 0) (type default)) (fill (type none)))
    )
    (symbol "GND_1_1"
      (pin power_in line (at 0 0 270) (length 0) hide
        (name "GND" (effects (font (size 1.27 1.27))))
        (number "1" (effects (font (size 1.27 1.27))))
      )
    )
  )
  (symbol "LN2_power:+3V3" (power) (pin_names (offset 0)) (in_bom yes) (on_board yes)
    (property "Reference" "#PWR" (at 0 -3.81 0) (effects (font (size 1.27 1.27)) hide))
    (property "Value" "+3V3" (at 0 3.556 0) (effects (font (size 1.27 1.27))))
    (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (property "Description" "Alimentation 3.3V" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (symbol "+3V3_0_1"
      (polyline (pts (xy -0.762 1.27) (xy 0 2.54)) (stroke (width 0) (type default)) (fill (type none)))
      (polyline (pts (xy 0 0) (xy 0 2.54)) (stroke (width 0) (type default)) (fill (type none)))
      (polyline (pts (xy 0 2.54) (xy 0.762 1.27)) (stroke (width 0) (type default)) (fill (type none)))
    )
    (symbol "+3V3_1_1"
      (pin power_in line (at 0 0 90) (length 0) hide
        (name "+3V3" (effects (font (size 1.27 1.27))))
        (number "1" (effects (font (size 1.27 1.27))))
      )
    )
  )
  (symbol "LN2_power:+5V" (power) (pin_names (offset 0)) (in_bom yes) (on_board yes)
    (property "Reference" "#PWR" (at 0 -3.81 0) (effects (font (size 1.27 1.27)) hide))
    (property "Value" "+5V" (at 0 3.556 0) (effects (font (size 1.27 1.27))))
    (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (property "Description" "Alimentation 5V" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (symbol "+5V_0_1"
      (polyline (pts (xy -0.762 1.27) (xy 0 2.54)) (stroke (width 0) (type default)) (fill (type none)))
      (polyline (pts (xy 0 0) (xy 0 2.54)) (stroke (width 0) (type default)) (fill (type none)))
      (polyline (pts (xy 0 2.54) (xy 0.762 1.27)) (stroke (width 0) (type default)) (fill (type none)))
    )
    (symbol "+5V_1_1"
      (pin power_in line (at 0 0 90) (length 0) hide
        (name "+5V" (effects (font (size 1.27 1.27))))
        (number "1" (effects (font (size 1.27 1.27))))
      )
    )
  )
  (symbol "LN2_power:PWR_FLAG" (power) (pin_names (offset 0)) (in_bom yes) (on_board yes)
    (property "Reference" "#FLG" (at 0 1.905 0) (effects (font (size 1.27 1.27)) hide))
    (property "Value" "PWR_FLAG" (at 0 3.81 0) (effects (font (size 1.27 1.27))))
    (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (property "Description" "Drapeau ERC : ce net est alimente" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (symbol "PWR_FLAG_0_0"
      (pin power_out line (at 0 0 90) (length 0)
        (name "pwr" (effects (font (size 1.27 1.27))))
        (number "1" (effects (font (size 1.27 1.27))))
      )
    )
    (symbol "PWR_FLAG_0_1"
      (polyline (pts (xy 0 0) (xy 0 1.27) (xy -1.016 1.905) (xy 0 2.54) (xy 1.016 1.905) (xy 0 1.27))
        (stroke (width 0) (type default)) (fill (type none)))
    )
  )'''

lib_symbols = "\n".join([
    lib_with_prefix("ESP32_DevKitC_V4"),
    lib_with_prefix("MAX31856_Module"),
    lib_with_prefix("Screw_Terminal_01x02"),
    lib_with_prefix("Screw_Terminal_01x03"),
    lib_with_prefix("C"),
    lib_with_prefix("MountingHole"),
    lib_with_prefix("LED"),
    lib_with_prefix("R"),
    lib_with_prefix("TestPoint"),
    POWER_SYMS,
])

# ---------- helpers ----------
out = []

def wire(x1, y1, x2, y2):
    out.append(f'  (wire (pts (xy {x1} {y1}) (xy {x2} {y2}))\n'
               f'    (stroke (width 0) (type default))\n'
               f'    (uuid "{U(f"w-{x1}-{y1}-{x2}-{y2}")}")\n  )')

def junction(x, y):
    out.append(f'  (junction (at {x} {y}) (diameter 0) (color 0 0 0 0)\n'
               f'    (uuid "{U(f"j-{x}-{y}")}")\n  )')

def no_connect(x, y):
    out.append(f'  (no_connect (at {x} {y}) (uuid "{U(f"nc-{x}-{y}")}"))')

def glabel(name, x, y, angle):
    justify = "right" if angle == 180 else "left"
    out.append(f'''  (global_label "{name}" (shape bidirectional) (at {x} {y} {angle}) (fields_autoplaced yes)
    (effects (font (size 1.27 1.27)) (justify {justify}))
    (uuid "{U(f"gl-{name}-{x}-{y}")}")
    (property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {x} {y} 0)
      (effects (font (size 1.27 1.27)) hide))
  )''')

def text(s, x, y, size=1.5, bold=False):
    b = " (bold yes)" if bold else ""
    s_esc = s.replace('"', '\\"').replace("\n", "\\n")
    out.append(f'''  (text "{s_esc}" (exclude_from_sim no) (at {x} {y} 0)
    (effects (font (size {size} {size}){b}) (justify left bottom))
    (uuid "{U(f"t-{x}-{y}")}")
  )''')

def symbol(lib_id, ref, value, x, y, props=None, extra_fields=None, hide_value=False, footprint=None, mirror=None, in_bom="yes", angle=0):
    """props: dict champ->(val,) caché ; positions Ref/Value calculées simplement."""
    tag = f"sym-{ref}"
    uid = U(tag)
    fp = footprint or ""
    hv = " hide" if hide_value else ""
    fields = ""
    if extra_fields:
        for k, v in extra_fields.items():
            fields += f'''
    (property "{k}" "{v}" (at {x} {y} 0)
      (effects (font (size 1.27 1.27)) hide))'''
    refpos = props.get("refpos", (x, y - 5.08)) if props else (x, y - 5.08)
    valpos = props.get("valpos", (x, y + 5.08)) if props else (x, y + 5.08)
    mir = f' (mirror {mirror})' if mirror else ''
    s = f'''  (symbol (lib_id "{lib_id}") (at {x} {y} {angle}){mir} (unit 1)
    (exclude_from_sim no) (in_bom {in_bom}) (on_board yes) (dnp no) (fields_autoplaced no)
    (uuid "{uid}")
    (property "Reference" "{ref}" (at {refpos[0]} {refpos[1]} 0)
      (effects (font (size 1.27 1.27))))
    (property "Value" "{value}" (at {valpos[0]} {valpos[1]} 0)
      (effects (font (size 1.27 1.27)){hv}))
    (property "Footprint" "{fp}" (at {x} {y} 0)
      (effects (font (size 1.27 1.27)) hide))
    (property "Datasheet" "~" (at {x} {y} 0)
      (effects (font (size 1.27 1.27)) hide)){fields}
    (instances
      (project "LN2_Actuator_Shield"
        (path "/{ROOT}" (reference "{ref}") (unit 1))
      )
    )
  )'''
    out.append(s)

def power(kind, ref, x, y):
    val = kind.split(":")[1]
    vy = y + 3.81 if val == "GND" else y - 3.556
    s = f'''  (symbol (lib_id "{kind}") (at {x} {y} 0) (unit 1)
    (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (fields_autoplaced no)
    (uuid "{U(f"pwr-{ref}")}")
    (property "Reference" "{ref}" (at {x} {vy + 2.54} 0)
      (effects (font (size 1.27 1.27)) hide))
    (property "Value" "{val}" (at {x} {vy} 0)
      (effects (font (size 1.27 1.27))))
    (property "Footprint" "" (at {x} {y} 0)
      (effects (font (size 1.27 1.27)) hide))
    (property "Datasheet" "" (at {x} {y} 0)
      (effects (font (size 1.27 1.27)) hide))
    (instances
      (project "LN2_Actuator_Shield"
        (path "/{ROOT}" (reference "{ref}") (unit 1))
      )
    )
  )'''
    out.append(s)

# ---------- A1 : ESP32 DevKitC ----------
AX, AY = 69.85, 100.33
symbol("LN2_Actuator:ESP32_DevKitC_V4", "A1", "ESP32_DevKitC_V4", AX, AY,
       props={"refpos": (AX, 70.485), "valpos": (AX, 130.81)},
       footprint="LN2_Actuator:ESP32-DevKitC-V4_Socket_2x19",
       extra_fields={"MPN": "ESP32-DEVKITC-32E",
                     "Note_Montage": "Souder 2 connecteurs femelles 1x19 pas 2.54mm sur la carte ; DevKitC enfiche dessus, antenne au bord"})

# J2 (gauche) x=49.53 ; J3 (droite) x=90.17 ; y(n) = 76.2 + (n-1)*2.54
def jy(n):
    return round(76.2 + (n - 1) * 2.54, 2)

# 3V3
wire(44.45, 76.2, 49.53, 76.2); power("LN2_power:+3V3", "#PWR01", 44.45, 76.2)
# IO26 -> RLY_CTRL
wire(41.91, jy(10), 49.53, jy(10)); glabel("RLY_CTRL", 41.91, jy(10), 180)
# IO14 SCK / IO12 MISO
wire(41.91, jy(12), 49.53, jy(12)); glabel("SPI_SCK", 41.91, jy(12), 180)
wire(41.91, jy(13), 49.53, jy(13)); glabel("SPI_MISO", 41.91, jy(13), 180)
# GND J2.14
wire(35.56, jy(14), 49.53, jy(14)); wire(35.56, jy(14), 35.56, 124.46)
power("LN2_power:GND", "#PWR02", 35.56, 124.46)
# IO13 MOSI
wire(41.91, jy(15), 49.53, jy(15)); glabel("SPI_MOSI", 41.91, jy(15), 180)
# 5V
wire(44.45, jy(19), 49.53, jy(19)); power("LN2_power:+5V", "#PWR03", 44.45, jy(19))
# GND J3.1 & J3.7 (à droite)
wire(90.17, jy(1), 100.33, jy(1)); wire(100.33, jy(1), 100.33, 124.46)
wire(90.17, jy(7), 100.33, jy(7)); junction(100.33, jy(7))
power("LN2_power:GND", "#PWR04", 100.33, 124.46)
# IO15 -> MAX_CS_N (J3.16)
wire(90.17, jy(16), 107.95, jy(16)); glabel("MAX_CS_N", 107.95, jy(16), 0)
# no_connect DevKit
for n in [2, 3, 4, 5, 6, 7, 11, 16, 17, 18]:   # J2 inutilisées
    no_connect(49.53, jy(n))
for m in [2, 3, 4, 5, 6, 8, 9, 10, 11, 12, 13, 14, 15, 17, 18, 19]:  # J3 inutilisées
    no_connect(90.17, jy(m))

# ---------- U1 : module MAX31856 ----------
MX, MY = 203.2, 88.9
symbol("LN2_Actuator:MAX31856_Module", "U1", "MAX31856_Module", MX, MY,
       props={"refpos": (MX, 70.485), "valpos": (MX, 107.95)},
       footprint="LN2_Actuator:MAX31856_Adafruit_Module_1x09",
       extra_fields={"MPN": "Adafruit 3263",
                     "Note_Montage": "Souder 1 connecteur femelle 1x9 pas 2.54mm + 2 entretoises M2.5 ; module enfiche dessus, bornier TC vers le haut"})
# VIN -> +3V3
wire(177.8, 76.2, 185.42, 76.2); power("LN2_power:+3V3", "#PWR05", 177.8, 76.2)
# GND module
wire(163.83, 81.28, 185.42, 81.28); wire(163.83, 81.28, 163.83, 107.95)
power("LN2_power:GND", "#PWR06", 163.83, 107.95)
# SPI
wire(177.8, 86.36, 185.42, 86.36); glabel("SPI_SCK", 177.8, 86.36, 180)
wire(177.8, 88.9, 185.42, 88.9); glabel("SPI_MISO", 177.8, 88.9, 180)
wire(177.8, 91.44, 185.42, 91.44); glabel("SPI_MOSI", 177.8, 91.44, 180)
wire(177.8, 93.98, 185.42, 93.98); glabel("MAX_CS_N", 177.8, 93.98, 180)
# NC : 3Vo, FLT, DRDY (laisses non connectes pour le proto v1, cf. compte rendu)
no_connect(185.42, 78.74); no_connect(185.42, 99.06); no_connect(185.42, 101.6)
# T+ / T- vers bornier J1
wire(220.98, 78.74, 236.22, 78.74)
wire(220.98, 81.28, 236.22, 81.28)

# ---------- J1 : bornier thermocouple ----------
symbol("LN2_Actuator:Screw_Terminal_01x02", "J1", "TC_TYPE_K", 243.84, 80.01, mirror="x",
       props={"refpos": (243.84, 73.66), "valpos": (243.84, 87.63)},
       footprint="LN2_Actuator:TerminalBlock_Phoenix_MKDS-1,5-2_1x02_P5.00mm_Horizontal",
       extra_fields={"MPN": "Phoenix MKDS 1,5/2-5,08 (1715022)",
                     "Note_Montage": "Entree sonde thermocouple type K ; straps courts vers bornier du module (paire symetrique)"})

# ---------- J2 : bornier sortie relais ----------
symbol("LN2_Actuator:Screw_Terminal_01x03", "J2", "RELAY_5V_OUT", 243.84, 137.16,
       props={"refpos": (243.84, 129.54), "valpos": (243.84, 144.78)},
       footprint="LN2_Actuator:TerminalBlock_Phoenix_MKDS-1,5-3_1x03_P5.00mm_Horizontal",
       extra_fields={"MPN": "Phoenix MKDS 1,5/3-5,08 (1715035)",
                     "Note_Montage": "Vers module relais 5V externe (commande electrovanne Festo 24V) : 1=+5V 2=GND 3=CTRL(IO26)"})
wire(228.6, 134.62, 236.22, 134.62); power("LN2_power:+5V", "#PWR07", 228.6, 134.62)
wire(224.79, 137.16, 236.22, 137.16); wire(224.79, 137.16, 224.79, 147.32)
power("LN2_power:GND", "#PWR08", 224.79, 147.32)
wire(220.98, 139.7, 236.22, 139.7); glabel("RLY_CTRL", 220.98, 139.7, 180)

# ---------- C1 / C2 : découplage ----------
symbol("LN2_Actuator:C", "C1", "100nF", 172.72, 132.08,
       props={"refpos": (168.91, 129.54), "valpos": (167.64, 134.62)},
       footprint="LN2_Actuator:C_0805_2012Metric",
       extra_fields={"MPN": "X7R 50V 0805", "Note_Montage": "Au plus pres du pad VIN du module"})
symbol("LN2_Actuator:C", "C2", "10uF", 180.34, 132.08,
       props={"refpos": (181.61, 129.54), "valpos": (181.61, 134.62)},
       footprint="LN2_Actuator:C_0805_2012Metric",
       extra_fields={"MPN": "X5R 16V 0805", "Note_Montage": "Reservoir local rail 3V3"})
wire(172.72, 125.73, 172.72, 128.27); wire(180.34, 125.73, 180.34, 128.27)
wire(172.72, 125.73, 180.34, 125.73)
power("LN2_power:+3V3", "#PWR09", 172.72, 125.73); junction(172.72, 125.73)
wire(172.72, 135.89, 172.72, 138.43); wire(180.34, 135.89, 180.34, 138.43)
wire(172.72, 138.43, 180.34, 138.43)
power("LN2_power:GND", "#PWR10", 176.53, 138.43); junction(176.53, 138.43)


# ---------- Supervision : LED verte (OK) sur IO25, LED rouge (DEFAUT) sur IO33 ----------
# IO33 = J2.8 (y=93.98) ; IO25 = J2.9 (y=96.52) — chaines verticales hors zone labels
# Chaine IO33 -> R2 -> D2 (rouge) -> GND, colonne x=20.32
wire(20.32, jy(8), 49.53, jy(8))
symbol("LN2_Actuator:R", "R2", "330R", 20.32, 97.79,
       props={"refpos": (17.78, 96.52), "valpos": (16.51, 99.06)},
       footprint="LN2_Actuator:R_0805_2012Metric",
       extra_fields={"MPN": "ERJ-6GEYJ331V", "Note_Montage": "Limitation courant LED rouge (~3mA)"})
symbol("LN2_Actuator:LED", "D2", "ROUGE", 20.32, 105.41, angle=90,
       props={"refpos": (15.9, 103.51), "valpos": (15.24, 107.95)},
       footprint="LN2_Actuator:LED_0805_2012Metric",
       extra_fields={"MPN": "LTST-C170KRKT", "Note_Montage": "LED DEFAUT/DEBUG (rouge) - K vers GND"})
power("LN2_power:GND", "#PWR12", 20.32, 109.22)
# Chaine IO25 -> R1 -> D1 (verte) -> GND, colonne x=25.4
wire(25.4, jy(9), 49.53, jy(9))
symbol("LN2_Actuator:R", "R1", "330R", 25.4, 100.33,
       props={"refpos": (27.94, 99.06), "valpos": (29.21, 101.6)},
       footprint="LN2_Actuator:R_0805_2012Metric",
       extra_fields={"MPN": "ERJ-6GEYJ331V", "Note_Montage": "Limitation courant LED verte (~3mA)"})
symbol("LN2_Actuator:LED", "D1", "VERT", 25.4, 107.95, angle=90,
       props={"refpos": (28.7, 106.05), "valpos": (29.85, 110.49)},
       footprint="LN2_Actuator:LED_0805_2012Metric",
       extra_fields={"MPN": "LTST-C170GKT", "Note_Montage": "LED OK (verte) - K vers GND"})
power("LN2_power:GND", "#PWR13", 25.4, 111.76)
text("SUPERVISION LED (rev 1.1)\nverte IO25 = OK / rouge IO33 = DEFAUT-DEBUG", 13.97, 88.9, 1.2, True)

# ---------- Points de test alimentation (rev 1.1) ----------
symbol("LN2_Actuator:TestPoint", "TP1", "TP_3V3", 53.34, 165.1,
       props={"refpos": (53.34, 160.02), "valpos": (53.34, 170.18)}, hide_value=True, in_bom="no",
       footprint="LN2_Actuator:TestPoint_Pad_D1.5mm",
       extra_fields={"Note_Montage": "Point de test +3V3 (sonde/multimetre)"})
power("LN2_power:+3V3", "#PWR14", 53.34, 167.64)
symbol("LN2_Actuator:TestPoint", "TP2", "TP_GND", 63.5, 165.1,
       props={"refpos": (63.5, 160.02), "valpos": (63.5, 170.18)}, hide_value=True, in_bom="no",
       footprint="LN2_Actuator:TestPoint_Pad_D1.5mm",
       extra_fields={"Note_Montage": "Point de test GND (reference sonde)"})
power("LN2_power:GND", "#PWR15", 63.5, 167.64)
symbol("LN2_Actuator:TestPoint", "TP3", "TP_5V", 73.66, 165.1,
       props={"refpos": (73.66, 160.02), "valpos": (73.66, 170.18)}, hide_value=True, in_bom="no",
       footprint="LN2_Actuator:TestPoint_Pad_D1.5mm",
       extra_fields={"Note_Montage": "Point de test +5V (sonde/multimetre)"})
power("LN2_power:+5V", "#PWR16", 73.66, 167.64)
text("POINTS DE TEST ALIMENTATION (rev 1.1)", 48.26, 158.75, 1.2, True)

# ---------- PWR_FLAG sur GND ----------
power("LN2_power:PWR_FLAG", "#FLG01", 40.64, 165.1)
wire(40.64, 165.1, 40.64, 167.64)
power("LN2_power:GND", "#PWR11", 40.64, 167.64)

# ---------- Trous de fixation ----------
for i, hx in enumerate([251.46, 259.08, 266.7, 274.32]):
    symbol("LN2_Actuator:MountingHole", f"H{i+1}", "MountingHole", hx, 165.1,
           props={"refpos": (hx, 161.29), "valpos": (hx, 168.91)}, hide_value=True,
           footprint="LN2_Actuator:MountingHole_3.2mm_M3", in_bom="no")

# ---------- Textes documentaires ----------
text("ESP32 DevKitC V4 (clipse sur 2 connecteurs femelles 1x19)", 40.64, 67.31, 1.7, True)
text("CONVERSION THERMOCOUPLE - module Adafruit MAX31856", 162.56, 67.31, 1.7, True)
text("Straps courts (~15 mm) entre J1 et le bornier a vis\ndu module (T+/T-), paire torsadee/symetrique", 218.44, 95.25, 1.1)
text("DECOUPLAGE 3V3\n(au plus pres du module)", 165.1, 146.05, 1.1)
text("SORTIE RELAIS (extension v1.0, justifiee par le montage existant :\netiquette << 5V for relay >> -> commande electrovanne Festo VUVG 24V)", 195.58, 153.67, 1.1)
text("3Vo, FLT et DRDY laisses non connectes pour la validation\ndu prototype v1 (cf. compte rendu de conception)", 162.56, 113.03, 1.1)
text("MATRICE DE CABLAGE VALIDEE (tuteur) :\nVIN->3V3   GND->GND   SCK->GPIO14   SDO/MISO->GPIO12\nSDI/MOSI->GPIO13   CS->GPIO15   +  CTRL relais->GPIO26", 40.64, 153.67, 1.3)
text("Trous de fixation M3\n(boitier imprime 3D)", 251.46, 174.625, 1.1)

# ---------- assemblage ----------
sch = f'''(kicad_sch (version 20231120) (generator "claude_ln2")
  (uuid "{ROOT}")
  (paper "A4")
  (title_block
    (title "Carte Add-On Clip-On : ESP32 DevKitC V4 <-> MAX31856")
    (date "2026-06-10")
    (rev "1.1")
    (company "ESRF - Groupe Sample Environment - Projet LN2-ACTUATOR")
    (comment 1 "Monitoring & regulation de niveau d'azote liquide (Dewar)")
    (comment 2 "Concepteur : Younes Nait Benali (M1) - CAO KiCad 10 - assiste par Claude")
    (comment 3 "SPI : SCK=IO14 MISO=IO12 MOSI=IO13 CS=IO15 ; relais : IO26 ; LED : IO25/IO33")
    (comment 4 "Rev 1.1 : LED supervision + points de test + 2e plan GND (revue ingenieur)")
  )
  (lib_symbols
{lib_symbols}
  )
{chr(10).join(out)}
  (sheet_instances
    (path "/" (page "1"))
  )
)
'''
dst = os.path.join(os.path.dirname(__file__), "..", "LN2_Actuator_Shield.kicad_sch")
open(dst, "w").write(sch)
print(f"Schema ecrit : {os.path.abspath(dst)} ({len(sch)} octets)")
print(f"ROOT UUID = {ROOT}")
