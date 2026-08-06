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
    lib_with_prefix("MAX31856MUD"),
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
      (project "LN2_Actuator_Shield_V2"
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
      (project "LN2_Actuator_Shield_V2"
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
# FLT / DRDY vers entrees input-only IO34 / IO35 (rev V2)
wire(41.91, jy(5), 49.53, jy(5)); glabel("MAX_FLT_N", 41.91, jy(5), 180)
wire(41.91, jy(6), 49.53, jy(6)); glabel("MAX_DRDY_N", 41.91, jy(6), 180)
# GND J3.1 & J3.7 (à droite)
wire(90.17, jy(1), 100.33, jy(1)); wire(100.33, jy(1), 100.33, 124.46)
wire(90.17, jy(7), 100.33, jy(7)); junction(100.33, jy(7))
power("LN2_power:GND", "#PWR04", 100.33, 124.46)
# IO15 -> MAX_CS_N (J3.16)
wire(90.17, jy(16), 107.95, jy(16)); glabel("MAX_CS_N", 107.95, jy(16), 0)
# no_connect DevKit
for n in [2, 3, 4, 7, 11, 16, 17, 18]:   # J2 inutilisées
    no_connect(49.53, jy(n))
for m in [2, 3, 4, 5, 6, 8, 9, 10, 11, 12, 13, 14, 15, 17, 18, 19]:  # J3 inutilisées
    no_connect(90.17, jy(m))

# ---------- U2 : puce MAX31856MUD+ (TSSOP-14) + front-end (design de reference Adafruit) ----------
MX, MY = 203.2, 88.9
symbol("LN2_Actuator:MAX31856MUD", "U2", "MAX31856MUD+", MX, MY,
       props={"refpos": (MX, 70.485), "valpos": (MX, 112.395)},
       footprint="LN2_Actuator:TSSOP-14_4.4x5mm_P0.65mm",
       extra_fields={"MPN": "MAX31856MUD+", "Note_Montage": "TSSOP-14 - zone isotherme pres du bornier TC, loin des sources de chaleur"})
wire(177.8, 78.74, 185.42, 78.74); glabel("SPI_SCK", 177.8, 78.74, 180)
wire(177.8, 81.28, 185.42, 81.28); glabel("SPI_MOSI", 177.8, 81.28, 180)
wire(177.8, 83.82, 185.42, 83.82); glabel("SPI_MISO", 177.8, 83.82, 180)
wire(177.8, 86.36, 185.42, 86.36); glabel("MAX_CS_N", 177.8, 86.36, 180)
wire(177.8, 91.44, 185.42, 91.44); glabel("MAX_FLT_N", 177.8, 91.44, 180)
wire(177.8, 93.98, 185.42, 93.98); glabel("MAX_DRDY_N", 177.8, 93.98, 180)
symbol("LN2_Actuator:R", "R5", "10K", 162.56, 80.01,
       props={"refpos": (165.1, 78.74), "valpos": (166.37, 81.28)},
       footprint="LN2_Actuator:R_0805_2012Metric",
       extra_fields={"MPN": "ERJ-6GEYJ103V", "Note_Montage": "Pull-up /CS (anti-transactions parasites au boot)"})
power("LN2_power:+3V3", "#PWR05", 162.56, 76.2)
wire(162.56, 83.82, 162.56, 86.36)
glabel("MAX_CS_N", 162.56, 86.36, 180)
power("LN2_power:+3V3", "#PWR06", 200.66, 68.58)
power("LN2_power:+3V3", "#PWR17", 205.74, 68.58)
power("LN2_power:GND", "#PWR18", 200.66, 109.22)
power("LN2_power:GND", "#PWR19", 205.74, 109.22)
no_connect(210.82, 109.22)
symbol("LN2_Actuator:R", "R3", "100R", 232.41, 76.2, angle=90,
       props={"refpos": (231.14, 73.66), "valpos": (235.585, 73.66)},
       footprint="LN2_Actuator:R_0805_2012Metric",
       extra_fields={"MPN": "ERJ-6GEYJ101V", "Note_Montage": "Serie T+ (design ref Adafruit R2)"})
symbol("LN2_Actuator:R", "R4", "100R", 231.14, 86.36, angle=90,
       props={"refpos": (229.87, 88.9), "valpos": (234.315, 88.9)},
       footprint="LN2_Actuator:R_0805_2012Metric",
       extra_fields={"MPN": "ERJ-6GEYJ101V", "Note_Montage": "Serie T- (design ref Adafruit R1)"})
wire(220.98, 76.2, 228.6, 76.2)
wire(236.22, 76.2, 236.22, 78.74)
wire(220.98, 86.36, 227.33, 86.36)
wire(234.95, 86.36, 234.95, 81.28); wire(234.95, 81.28, 236.22, 81.28)
symbol("LN2_Actuator:C", "C4", "100nF", 223.52, 80.01,
       props={"refpos": (220.345, 78.74), "valpos": (219.075, 81.28)},
       footprint="LN2_Actuator:C_0805_2012Metric",
       extra_fields={"MPN": "X7R 50V 0805", "Note_Montage": "Filtre differentiel TC (ref Adafruit C2)"})
junction(223.52, 76.2)
wire(223.52, 83.82, 223.52, 86.36); junction(223.52, 86.36)
symbol("LN2_Actuator:C", "C5", "10nF", 226.06, 80.01,
       props={"refpos": (228.6, 78.74), "valpos": (228.6, 81.28)},
       footprint="LN2_Actuator:C_0805_2012Metric",
       extra_fields={"MPN": "X7R 50V 0805", "Note_Montage": "Mode commun T+ (ref Adafruit C3)"})
junction(226.06, 76.2)
wire(226.06, 83.82, 226.06, 90.17)
power("LN2_power:GND", "#PWR20", 226.06, 90.17)
symbol("LN2_Actuator:C", "C6", "10nF", 222.25, 90.17,
       props={"refpos": (218.44, 88.9), "valpos": (217.17, 91.44)},
       footprint="LN2_Actuator:C_0805_2012Metric",
       extra_fields={"MPN": "X7R 50V 0805", "Note_Montage": "Mode commun T- (ref Adafruit C1)"})
junction(222.25, 86.36)
power("LN2_power:GND", "#PWR21", 222.25, 93.98)
wire(220.98, 91.44, 219.71, 92.71)
wire(219.71, 92.71, 219.71, 99.06)
wire(219.71, 99.06, 234.95, 99.06)
wire(234.95, 99.06, 234.95, 86.36); junction(234.95, 86.36)

# ---------- J1 : bornier thermocouple ----------
symbol("LN2_Actuator:Screw_Terminal_01x02", "J1", "TC_TYPE_K", 243.84, 80.01, mirror="x",
       props={"refpos": (243.84, 73.66), "valpos": (243.84, 87.63)},
       footprint="LN2_Actuator:TerminalBlock_Phoenix_MKDS-1,5-2_1x02_P5.00mm_Horizontal",
       extra_fields={"MPN": "Phoenix MKDS 1,5/2-5,08 (1715022)",
                     "Note_Montage": "Entree sonde thermocouple type K (vert=+, blanc=-) ; filtree par le front-end"})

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

# ---------- Decouplage puce : C1 100n (DVDD), C2 100n (AVDD), C3 10u (bulk 3V3) ----------
for ref_c, val_c, cx, mpn_c, note_c in [
    ("C1", "100nF", 185.42, "X7R 50V 0805", "Decouplage DVDD au plus pres de la broche 8"),
    ("C2", "100nF", 190.5, "X7R 50V 0805", "Decouplage AVDD au plus pres de la broche 5"),
    ("C3", "10uF", 195.58, "X5R 16V 0805", "Reservoir local rail 3V3"),
]:
    symbol("LN2_Actuator:C", ref_c, val_c, cx, 111.76,
           props={"refpos": (cx + 1.905, 110.49), "valpos": (cx + 1.905, 113.03)},
           footprint="LN2_Actuator:C_0805_2012Metric",
           extra_fields={"MPN": mpn_c, "Note_Montage": note_c})
power("LN2_power:+3V3", "#PWR09", 185.42, 107.95)
power("LN2_power:+3V3", "#PWR22", 190.5, 107.95)
power("LN2_power:+3V3", "#PWR23", 195.58, 107.95)
power("LN2_power:GND", "#PWR10", 185.42, 115.57)
power("LN2_power:GND", "#PWR24", 190.5, 115.57)
power("LN2_power:GND", "#PWR25", 195.58, 115.57)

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
# Chaine PWR : +3V3 -> R6 -> D3 (verte) -> GND : allumee des que le 3V3 est present
symbol("LN2_Actuator:R", "R6", "1K", 15.24, 101.6,
       props={"refpos": (12.7, 100.33), "valpos": (12.07, 102.87)},
       footprint="LN2_Actuator:R_0805_2012Metric",
       extra_fields={"MPN": "ERJ-6GEYJ102V", "Note_Montage": "Limitation LED PWR (~1.3mA)"})
power("LN2_power:+3V3", "#PWR26", 15.24, 97.79)
symbol("LN2_Actuator:LED", "D3", "VERT", 15.24, 109.22, angle=90,
       props={"refpos": (12.7, 107.95), "valpos": (11.43, 110.49)},
       footprint="LN2_Actuator:LED_0805_2012Metric",
       extra_fields={"MPN": "LTST-C170GKT", "Note_Montage": "LED PWR - eteinte = pas d alimentation"})
power("LN2_power:GND", "#PWR27", 15.24, 113.03)
text("SUPERVISION LED (V2)\nPWR (hard) = alim presente / verte IO25 = OK / rouge IO33 = DEFAUT\nEteintes = rien ne passe (pas de 3V3)", 12.7, 88.9, 1.2, True)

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
text("CONVERSION THERMOCOUPLE - puce MAX31856MUD+ integree (option B industrielle)", 152.4, 67.31, 1.7, True)
text("Front-end reproduit du design de reference Adafruit :\nR serie 100R, filtre 100n diff + 2x10n,\nBIAS polarise la branche T-", 240.03, 99.06, 1.0)
text("DECOUPLAGE 3V3\n(au plus pres du module)", 165.1, 146.05, 1.1)
text("SORTIE RELAIS (extension v1.0, justifiee par le montage existant :\netiquette << 5V for relay >> -> commande electrovanne Festo VUVG 24V)", 195.58, 153.67, 1.1)
text("FLT et DRDY raccordes aux entrees input-only\nIO34 / IO35 (sorties push-pull de la puce)", 153.67, 120.65, 1.0)
text("MATRICE DE CABLAGE VALIDEE (tuteur) :\nVIN->3V3   GND->GND   SCK->GPIO14   SDO/MISO->GPIO12\nSDI/MOSI->GPIO13  CS->GPIO15  FLT->GPIO34  DRDY->GPIO35\nCTRL relais->GPIO26  LED : PWR(hard) / OK=IO25 / ERR=IO33", 40.64, 153.67, 1.3)
text("Trous de fixation M3\n(boitier imprime 3D)", 251.46, 174.625, 1.1)

# ---------- assemblage ----------
sch = f'''(kicad_sch (version 20231120) (generator "claude_ln2")
  (uuid "{ROOT}")
  (paper "A4")
  (title_block
    (title "Carte Add-On Clip-On V2 : ESP32 DevKitC V4 + MAX31856MUD+ integre")
    (date "2026-06-10")
    (rev "2.0")
    (company "ESRF - Groupe Sample Environment - Projet LN2-ACTUATOR")
    (comment 1 "Monitoring & regulation de niveau d'azote liquide (Dewar)")
    (comment 2 "Concepteur : Younes Nait Benali (M1) - CAO KiCad 10 - assiste par Claude")
    (comment 3 "SPI : SCK=IO14 MISO=IO12 MOSI=IO13 CS=IO15 ; relais : IO26 ; LED : IO25/IO33")
    (comment 4 "V2 industrielle : puce TSSOP-14 + front-end Adafruit ; LED PWR/OK/ERR ; TP")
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
dst = os.path.join(os.path.dirname(__file__), "..", "LN2_Actuator_Shield_V2.kicad_sch")
open(dst, "w").write(sch)
print(f"Schema ecrit : {os.path.abspath(dst)} ({len(sch)} octets)")
print(f"ROOT UUID = {ROOT}")
