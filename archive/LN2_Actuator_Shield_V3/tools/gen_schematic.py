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
    lib_with_prefix("ESP32_DevKitV1_30"),
    lib_with_prefix("MAX31856_Module"),
    lib_with_prefix("Screw_Terminal_01x02"),
    lib_with_prefix("Screw_Terminal_01x03"),
    lib_with_prefix("C"),
    lib_with_prefix("MountingHole"),
    lib_with_prefix("LED"),
    lib_with_prefix("R"),
    lib_with_prefix("Q_NMOS_GSD"),
    lib_with_prefix("D"),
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

def symbol(lib_id, ref, value, x, y, props=None, extra_fields=None, hide_value=False, footprint=None, mirror=None, in_bom="yes", angle=0, dnp="no"):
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
    (exclude_from_sim no) (in_bom {in_bom}) (on_board yes) (dnp {dnp}) (fields_autoplaced no)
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
      (project "LN2_Actuator_Shield_V3"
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
      (project "LN2_Actuator_Shield_V3"
        (path "/{ROOT}" (reference "{ref}") (unit 1))
      )
    )
  )'''
    out.append(s)

# ---------- A1 : ESP32 DevKit V1 30 broches (USB-C) — brochage releve sur la carte ----------
AX, AY = 70.0, 100.0
symbol("LN2_Actuator:ESP32_DevKitV1_30", "A1", "ESP32_DevKitV1_30", AX, AY,
       props={"refpos": (AX, 75.0), "valpos": (AX, 125.0)},
       footprint="LN2_Actuator:ESP32_DevKitV1_30_Socket_2x15",
       extra_fields={"MPN": "ESP32-DevKitV1-TypeC-30P",
                     "Note_Montage": "Souder 2 barrettes femelles 1x15 pas 2.54 (entraxe 22.86mm) AVEC l ESP32 enfiche dessus (gabarit). Antenne au bord, USB-C au bord."})
# rangee gauche (broches 1-15), stub a gauche (x=53.49)
wire(53.49, 82.22, 47.14, 82.22); power("LN2_power:+5V", "#PWR01", 47.14, 82.22)      # 1 VIN
wire(53.49, 84.76, 47.14, 84.76); power("LN2_power:GND", "#PWR02", 47.14, 84.76)      # 2 GND
wire(53.49, 87.3, 45.72, 87.3); glabel("SPI_MOSI", 45.72, 87.3, 180)                  # 3 IO13
wire(53.49, 89.84, 45.72, 89.84); glabel("SPI_MISO", 45.72, 89.84, 180)               # 4 IO12
wire(53.49, 92.38, 45.72, 92.38); glabel("SPI_SCK", 45.72, 92.38, 180)                # 5 IO14
no_connect(53.49, 94.92)                                                              # 6 IO27
wire(53.49, 97.46, 45.72, 97.46); glabel("RLY_CTRL", 45.72, 97.46, 180)               # 7 IO26
wire(53.49, 100.0, 45.72, 100.0); glabel("LED_OK", 45.72, 100.0, 180)                 # 8 IO25
wire(53.49, 102.54, 45.72, 102.54); glabel("LED_ERR", 45.72, 102.54, 180)             # 9 IO33
no_connect(53.49, 105.08)                                                             # 10 IO32
wire(53.49, 107.62, 45.72, 107.62); glabel("MAX_DRDY_N", 45.72, 107.62, 180)          # 11 IO35
wire(53.49, 110.16, 45.72, 110.16); glabel("MAX_FLT_N", 45.72, 110.16, 180)           # 12 IO34
no_connect(53.49, 112.7)                                                              # 13 IO39
no_connect(53.49, 115.24)                                                             # 14 IO36
no_connect(53.49, 117.78)                                                             # 15 EN
# rangee droite (broches 16-30), stub a droite (x=86.51)
wire(86.51, 82.22, 92.86, 82.22); power("LN2_power:+3V3", "#PWR03", 92.86, 82.22)     # 16 3V3
wire(86.51, 84.76, 92.86, 84.76); power("LN2_power:GND", "#PWR04", 92.86, 84.76)      # 17 GND
wire(86.51, 87.3, 94.28, 87.3); glabel("MAX_CS_N", 94.28, 87.3, 0)                    # 18 IO15
for _y in [89.84, 92.38, 94.92, 97.46, 100.0, 102.54, 105.08, 107.62, 110.16, 112.7, 115.24, 117.78]:
    no_connect(86.51, _y)   # 19-30 IO2 IO4 IO16 IO17 IO5 IO18 IO19 IO21 IO3 IO1 IO22 IO23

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
no_connect(185.42, 78.74)  # 3Vo NC (module alimente par VIN=3V3)
wire(177.8, 99.06, 185.42, 99.06); glabel("MAX_FLT_N", 177.8, 99.06, 180)   # FLT pin8 [V1.3]
wire(177.8, 101.6, 185.42, 101.6); glabel("MAX_DRDY_N", 177.8, 101.6, 180)  # DRDY pin9 [V1.3]
# T+/T- du module -> embase thermocouple (V3 : fiche verte enfichable, courte liaison)
wire(220.98, 78.74, 226.06, 78.74); glabel("TC_P", 226.06, 78.74, 0)
wire(220.98, 81.28, 226.06, 81.28); glabel("TC_N", 226.06, 81.28, 0)
# ---------- Embase thermocouple miniature type K (Omega PCC-SMP-K) ----------
# V3.1 : mirror="x" SUPPRIME — il inversait la polarite (pin1/T+ tombait sur TC_N).
# Sans mirror : pin1 (T+) = fil y=78.74 = TC_P ; pin2 (T-) = fil y=81.28 = TC_N. CORRECT.
symbol("LN2_Actuator:Screw_Terminal_01x02", "J_TC", "TC_TYPE_K", 250.19, 80.01,
       props={"refpos": (250.19, 73.66), "valpos": (250.19, 87.63)},
       footprint="LN2_Actuator:OMEGA_PCC-SMP-K-5",
       extra_fields={"MPN": "Omega PCC-SMP-K-5",
                     "Note_Montage": "Embase TC miniature type K : la fiche verte s enfiche. Empreinte VERIFIEE SnapEDA (pads P/N renommes 1/2). Reliee au bornier du module."})
wire(242.57, 78.74, 236.86, 78.74); glabel("TC_P", 236.86, 78.74, 180)
wire(242.57, 81.28, 236.86, 81.28); glabel("TC_N", 236.86, 81.28, 180)

# ---------- J1 supprime en V1.3 : le thermocouple entre directement dans le bornier du module ----------

# ---------- J2 : bornier sortie relais ----------
symbol("LN2_Actuator:Screw_Terminal_01x03", "J2", "RELAY_5V_OUT", 243.84, 137.16,
       props={"refpos": (243.84, 129.54), "valpos": (243.84, 144.78)},
       footprint="LN2_Actuator:TerminalBlock_Phoenix_MKDS-1,5-3_1x03_P5.00mm_Horizontal",
       extra_fields={"MPN": "Phoenix MKDS 1,5/3-5,08 (1715035)",
                     "Note_Montage": "1=+5V 2=GND 3=COIL-/CTRL. DEFAUT mode DRIVER (relais NU 5V ou module actif-bas). Mode DIRECT (peupler R_DIR) : 3=IO26 logique (module intelligent)"})
wire(228.6, 134.62, 236.22, 134.62); power("LN2_power:+5V", "#PWR07", 228.6, 134.62)
wire(224.79, 137.16, 236.22, 137.16); wire(224.79, 137.16, 224.79, 147.32)
power("LN2_power:GND", "#PWR08", 224.79, 147.32)
wire(220.98, 139.7, 236.22, 139.7); glabel("RLY_COIL", 220.98, 139.7, 180)   # V1.3 : sortie via etage relais

# ---------- Etage de commande relais UNIVERSEL (V1.3) ----------
# DEFAUT = DRIVER (sur si relais inconnu) : Q1+Rg+Rgpd+D_RLY peuples, R_DIR en DNP.
#   -> pilote un relais NU 5V (bobine entre J2.1=+5V et J2.3=COIL-) ou un module actif-bas. Roue libre embarquee.
# DIRECT (module "intelligent" a driver integre) : peupler R_DIR (0R), retirer Q1/Rg/Rgpd/D_RLY.
#   -> J2.3 = IO26 logique direct (= comportement v1.1 valide).
# Rg (100R) grille ; Rgpd (100k) maintient Q1 bloque au boot ; D_RLY anti-retour inductif.
symbol("LN2_Actuator:R", "Rg", "100R", 190.5, 165.1,
       props={"refpos": (187.96, 163.83), "valpos": (186.69, 166.37)},
       footprint="LN2_Actuator:R_0805_2012Metric",
       extra_fields={"MPN": "ERJ-6GEYJ101V", "Note_Montage": "Grille MOSFET relais (mode DRIVER)"})
wire(190.5, 161.29, 190.5, 158.75); wire(190.5, 158.75, 185.42, 158.75); glabel("RLY_CTRL", 185.42, 158.75, 180)
wire(190.5, 168.91, 185.42, 168.91); glabel("RLY_GATE", 185.42, 168.91, 180)
symbol("LN2_Actuator:R", "Rgpd", "100K", 200.66, 165.1,
       props={"refpos": (198.12, 163.83), "valpos": (196.85, 166.37)},
       footprint="LN2_Actuator:R_0805_2012Metric",
       extra_fields={"MPN": "ERJ-6GEYJ104V", "Note_Montage": "Pull-down grille (Q1 bloque au boot/reset)"})
wire(200.66, 161.29, 200.66, 158.75); wire(200.66, 158.75, 207.01, 158.75); glabel("RLY_GATE", 207.01, 158.75, 0)
wire(200.66, 168.91, 200.66, 172.72); power("LN2_power:GND", "#PWR30", 200.66, 172.72)
symbol("LN2_Actuator:Q_NMOS_GSD", "Q1", "2N7002", 213.36, 165.1,
       props={"refpos": (219.71, 162.56), "valpos": (219.71, 168.91)},
       footprint="Package_TO_SOT_SMD:SOT-23",
       extra_fields={"MPN": "2N7002 (AO3400 si I>200mA)", "Note_Montage": "MOSFET N low-side (mode DRIVER)"})
wire(208.28, 165.1, 203.2, 165.1); glabel("RLY_GATE", 203.2, 165.1, 180)
wire(215.9, 160.02, 209.55, 160.02); glabel("RLY_COIL", 209.55, 160.02, 180)
wire(215.9, 170.18, 215.9, 172.72); power("LN2_power:GND", "#PWR31", 215.9, 172.72)
symbol("LN2_Actuator:D", "D_RLY", "1N4148W", 222.25, 156.21,
       props={"refpos": (222.25, 151.13), "valpos": (222.25, 161.29)},
       footprint="Diode_SMD:D_SOD-123",
       extra_fields={"MPN": "1N4148W (SS14 si I>200mA)", "Note_Montage": "Roue libre : K(pin1)=+5V, A(pin2)=COIL (mode DRIVER)"})
wire(218.44, 156.21, 214.63, 156.21); power("LN2_power:+5V", "#PWR32", 214.63, 156.21)
wire(226.06, 156.21, 231.14, 156.21); glabel("RLY_COIL", 231.14, 156.21, 0)
symbol("LN2_Actuator:R", "R_DIR", "0R", 231.14, 165.1, dnp="yes", in_bom="no",
       props={"refpos": (228.6, 163.83), "valpos": (227.33, 166.37)},
       footprint="LN2_Actuator:R_0805_2012Metric",
       extra_fields={"MPN": "0R 0805 (DNP par defaut)", "Note_Montage": "Pont DIRECT IO26->J2.3 : peupler SEUL en mode module intelligent (retirer Q1/Rg/Rgpd/D_RLY)"})
wire(231.14, 161.29, 231.14, 158.75); glabel("RLY_CTRL", 231.14, 158.75, 0)
wire(231.14, 168.91, 231.14, 171.45); wire(231.14, 171.45, 224.79, 171.45); glabel("RLY_COIL", 224.79, 171.45, 180)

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
wire(20.32, 93.98, 31.0, 93.98); glabel("LED_ERR", 31.0, 93.98, 0)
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
wire(25.4, 96.52, 31.0, 96.52); glabel("LED_OK", 31.0, 96.52, 0)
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
text("ESP32 DevKit V1 30 broches USB-C (s enfiche sur 2 supports 1x15)", 36.0, 67.31, 1.5, True)
text("CONVERSION THERMOCOUPLE - module Adafruit MAX31856 (100% enfichable)", 162.56, 67.31, 1.7, True)
text("Thermocouple type K visse DIRECTEMENT dans le bornier du module\n(V1.3 : zero strap, module 100% enfichable ; soudure froide au plus juste)", 214.0, 92.71, 1.0)
text("DECOUPLAGE 3V3\n(au plus pres du module)", 165.1, 146.05, 1.1)
text("SORTIE RELAIS UNIVERSELLE (V1.3) - defaut DRIVER : Q1+Rg+Rgpd+D_RLY (relais nu 5V / module actif-bas).\nModule intelligent : peupler R_DIR seul (retirer Q1/Rg/Rgpd/D_RLY) => IO26 direct sur J2.3 (= v1.1).", 150.0, 181.0, 1.0)
text("3Vo NC (module alimente par VIN=3V3).\nFLT->IO34 et DRDY->IO35 : diagnostic defaut/data-ready (V1.3)", 162.56, 113.03, 1.0)
text("MATRICE DE CABLAGE VALIDEE (tuteur) + ajouts V1.3 :\nVIN->3V3  GND->GND  SCK->IO14  SDO/MISO->IO12  SDI/MOSI->IO13  CS->IO15\nFLT->IO34  DRDY->IO35  |  relais->IO26  |  LED : OK=IO25 / ERR=IO33", 40.64, 153.67, 1.3)
text("Trous de fixation M3\n(boitier imprime 3D)", 251.46, 174.625, 1.1)

# ---------- assemblage ----------
sch = f'''(kicad_sch (version 20231120) (generator "claude_ln2")
  (uuid "{ROOT}")
  (paper "A4")
  (title_block
    (title "Carte Add-On Clip-On V3 : ESP32 DevKit V1 30br + module MAX31856 + embase TC (tout enfichable)")
    (date "2026-07-10")
    (rev "3.0")
    (company "ESRF - Groupe Sample Environment - Projet LN2-ACTUATOR")
    (comment 1 "Monitoring & regulation de niveau d'azote liquide (Dewar)")
    (comment 2 "Concepteur : Younes Nait Benali (M1) - CAO KiCad 10 - assiste par Claude")
    (comment 3 "SPI : SCK=IO14 MISO=IO12 MOSI=IO13 CS=IO15 ; relais : IO26 ; LED : IO25/IO33")
    (comment 4 "V1.3 : module 100% enfichable (TC dans le module) + FLT/DRDY + relais universel (driver/direct)")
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
dst = os.path.join(os.path.dirname(__file__), "..", "LN2_Actuator_Shield_V3.kicad_sch")
open(dst, "w").write(sch)
print(f"Schema ecrit : {os.path.abspath(dst)} ({len(sch)} octets)")
print(f"ROOT UUID = {ROOT}")
