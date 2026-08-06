#!/usr/bin/env python3
"""V4 : ajoute les symboles (alim 3 sources) à LN2_Actuator.kicad_sym et crée les
nouvelles empreintes dans LN2_Actuator.pretty. Idempotent (ne double pas les ajouts).

Brochages VÉRIFIÉS sur datasheets (2026-07-20) :
- LMR51430 (SOT-23-6)  : 1=GND 2=SW 3=VIN 4=FB 5=EN 6=BST   (TI, VREF=0,6 V)
- TPS61023 (SOT-563)   : 1=FB 2=EN 3=VIN 4=GND 5=SW 6=VOUT  (TI, VREF=0,6 V, EVM 750k/100k)
- MCP73831 (SOT-23-5)  : 1=STAT 2=VSS 3=VBAT 4=VDD 5=PROG   (Microchip, I=1000/R)
Empreintes connecteurs USB-C / JST / interrupteur = GABARITS «À VÉRIFIER» (workflow SnapEDA
identique à l'embase PCC-SMP-K de la V3)."""
import os, re

HERE = os.path.dirname(os.path.abspath(__file__))
LIBSYM = os.path.join(HERE, "..", "LN2_libs", "LN2_Actuator.kicad_sym")
PRETTY = os.path.join(HERE, "..", "LN2_libs", "LN2_Actuator.pretty")

PIN = ('      (pin {ptype} line (at {x} {y} {ang}) (length {ln})'
       ' (name "{nm}" (effects (font (size 1.27 1.27))))'
       ' (number "{no}" (effects (font (size 1.27 1.27)))))')

def box_sym(name, desc, fp, w, h, pins, ref="U"):
    """pins: list of (number, name, side, offset, ptype) ; side L/R/T/B, offset = position sur le côté."""
    g = []
    g.append(f'      (rectangle (start {-w} {h}) (end {w} {-h}) (stroke (width 0.254) (type default)) (fill (type background)))')
    p = []
    for no, nm, side, off, ptype in pins:
        if side == "L":
            p.append(PIN.format(ptype=ptype, x=-w - 3.81, y=off, ang=0, ln=3.81, nm=nm, no=no))
        elif side == "R":
            p.append(PIN.format(ptype=ptype, x=w + 3.81, y=off, ang=180, ln=3.81, nm=nm, no=no))
        elif side == "B":
            p.append(PIN.format(ptype=ptype, x=off, y=-h - 3.81, ang=90, ln=3.81, nm=nm, no=no))
        elif side == "T":
            p.append(PIN.format(ptype=ptype, x=off, y=h + 3.81, ang=270, ln=3.81, nm=nm, no=no))
    return f'''  (symbol "{name}"
    (pin_names (offset 1.016)) (in_bom yes) (on_board yes)
    (property "Reference" "{ref}" (at {-w} {h + 1.27} 0) (effects (font (size 1.27 1.27)) (justify left)))
    (property "Value" "{name}" (at {-w} {-h - 1.905} 0) (effects (font (size 1.27 1.27)) (justify left)))
    (property "Footprint" "{fp}" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (property "Description" "{desc}" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (symbol "{name}_0_1"
{chr(10).join(g)}
    )
    (symbol "{name}_1_1"
{chr(10).join(p)}
    )
  )'''

SYMS = []

# --- Buck LMR51430 (pinout vérifié TI) ---
SYMS.append(box_sym("LMR51430", "Buck synchrone 4,5-36V 3A SOT-23-6 (1=GND 2=SW 3=VIN 4=FB 5=EN 6=BST) VREF=0,6V",
                    "LN2_Actuator:SOT-23-6", 8.89, 7.62,
                    [("3", "VIN", "L", 5.08, "power_in"),
                     ("5", "EN", "L", 0, "input"),
                     ("6", "BST", "R", 5.08, "passive"),
                     ("2", "SW", "R", 2.54, "passive"),
                     ("4", "FB", "R", -5.08, "input"),
                     ("1", "GND", "B", 0, "power_in")]))

# --- Boost TPS61023 (pinout vérifié TI + app note SLVAES4) ---
SYMS.append(box_sym("TPS61023", "Boost synchrone 0,5-5,5V 3,7A SOT-563 (1=FB 2=EN 3=VIN 4=GND 5=SW 6=VOUT) VREF=0,6V, true shutdown",
                    "LN2_Actuator:SOT-563", 8.89, 7.62,
                    [("3", "VIN", "L", 2.54, "power_in"),
                     ("2", "EN", "L", -2.54, "input"),
                     ("5", "SW", "R", 5.08, "passive"),
                     ("6", "VOUT", "R", 0, "passive"),
                     ("1", "FB", "R", -5.08, "input"),
                     ("4", "GND", "B", 0, "power_in")]))

# --- Chargeur MCP73831 (pinout vérifié Microchip) ---
SYMS.append(box_sym("MCP73831", "Chargeur Li-ion 1S 4,2V SOT-23-5 (1=STAT 2=VSS 3=VBAT 4=VDD 5=PROG) I=1000/Rprog",
                    "LN2_Actuator:SOT-23-5", 8.89, 7.62,
                    [("4", "VDD", "L", 2.54, "power_in"),
                     ("5", "PROG", "L", -2.54, "passive"),
                     ("3", "VBAT", "R", 2.54, "passive"),
                     ("1", "STAT", "R", -2.54, "open_collector"),
                     ("2", "VSS", "B", 0, "power_in")]))

# --- MOSFET P (partage de charge) : G=1 S=2 D=3 comme le NMOS de la lib ---
SYMS.append('''  (symbol "Q_PMOS_GSD"
    (pin_names (offset 1.016) hide) (in_bom yes) (on_board yes)
    (property "Reference" "Q" (at 5.08 1.905 0) (effects (font (size 1.27 1.27))))
    (property "Value" "Q_PMOS_GSD" (at 5.08 -1.905 0) (effects (font (size 1.27 1.27))))
    (property "Footprint" "Package_TO_SOT_SMD:SOT-23" (at 5.08 3.81 0) (effects (font (size 1.27 1.27)) hide))
    (property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (property "Description" "MOSFET P SOT-23 (G=1 S=2 D=3) - partage de charge batterie" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (symbol "Q_PMOS_GSD_0_1"
      (polyline (pts (xy -1.016 0) (xy 0.254 0)) (stroke (width 0) (type default)) (fill (type none)))
      (polyline (pts (xy 0.254 2.032) (xy 0.254 -2.032)) (stroke (width 0.254) (type default)) (fill (type none)))
      (polyline (pts (xy 0.762 2.032) (xy 0.762 0.762)) (stroke (width 0.254) (type default)) (fill (type none)))
      (polyline (pts (xy 0.762 0.635) (xy 0.762 -0.635)) (stroke (width 0.254) (type default)) (fill (type none)))
      (polyline (pts (xy 0.762 -0.762) (xy 0.762 -2.032)) (stroke (width 0.254) (type default)) (fill (type none)))
      (polyline (pts (xy 0.762 1.778) (xy 2.54 1.778) (xy 2.54 2.032)) (stroke (width 0) (type default)) (fill (type none)))
      (polyline (pts (xy 0.762 -1.778) (xy 2.54 -1.778) (xy 2.54 -2.032)) (stroke (width 0) (type default)) (fill (type none)))
      (polyline (pts (xy 0.762 0) (xy 2.54 0) (xy 2.54 1.778)) (stroke (width 0) (type default)) (fill (type none)))
      (polyline (pts (xy 0.889 0) (xy 1.651 0.381) (xy 1.651 -0.381) (xy 0.889 0)) (stroke (width 0) (type default)) (fill (type outline)))
    )
    (symbol "Q_PMOS_GSD_1_1"
      (pin input line (at -5.08 0 0) (length 4.064) (name "G" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
      (pin passive line (at 2.54 5.08 270) (length 3.048) (name "S" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
      (pin passive line (at 2.54 -5.08 90) (length 3.048) (name "D" (effects (font (size 1.27 1.27)))) (number "3" (effects (font (size 1.27 1.27)))))
    )
  )''')

# --- Inductance ---
SYMS.append('''  (symbol "L"
    (pin_names (offset 1.016) hide) (in_bom yes) (on_board yes)
    (property "Reference" "L" (at 2.54 1.27 0) (effects (font (size 1.27 1.27))))
    (property "Value" "L" (at 2.54 -1.27 0) (effects (font (size 1.27 1.27))))
    (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (property "Description" "Inductance de puissance" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (symbol "L_0_1"
      (arc (start 0 2.54) (mid 0.635 1.905) (end 0 1.27) (stroke (width 0.2) (type default)) (fill (type none)))
      (arc (start 0 1.27) (mid 0.635 0.635) (end 0 0) (stroke (width 0.2) (type default)) (fill (type none)))
      (arc (start 0 0) (mid 0.635 -0.635) (end 0 -1.27) (stroke (width 0.2) (type default)) (fill (type none)))
      (arc (start 0 -1.27) (mid 0.635 -1.905) (end 0 -2.54) (stroke (width 0.2) (type default)) (fill (type none)))
    )
    (symbol "L_1_1"
      (pin passive line (at 0 5.08 270) (length 2.54) (name "1" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
      (pin passive line (at 0 -5.08 90) (length 2.54) (name "2" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
    )
  )''')

# --- Fusible réarmable ---
SYMS.append('''  (symbol "Fuse"
    (pin_names (offset 1.016) hide) (in_bom yes) (on_board yes)
    (property "Reference" "F" (at 2.54 1.27 0) (effects (font (size 1.27 1.27))))
    (property "Value" "Fuse" (at 2.54 -1.27 0) (effects (font (size 1.27 1.27))))
    (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (property "Description" "Fusible / polyfuse" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (symbol "Fuse_0_1"
      (rectangle (start -0.762 2.54) (end 0.762 -2.54) (stroke (width 0.254) (type default)) (fill (type none)))
      (polyline (pts (xy 0 2.54) (xy 0 -2.54)) (stroke (width 0.2) (type default)) (fill (type none)))
    )
    (symbol "Fuse_1_1"
      (pin passive line (at 0 5.08 270) (length 2.54) (name "1" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
      (pin passive line (at 0 -5.08 90) (length 2.54) (name "2" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
    )
  )''')

# --- Interrupteur SPDT (utilisé ON/OFF entre 1 et 2) ---
SYMS.append('''  (symbol "SW_SPDT"
    (pin_names (offset 1.016) hide) (in_bom yes) (on_board yes)
    (property "Reference" "SW" (at 0 4.445 0) (effects (font (size 1.27 1.27))))
    (property "Value" "SW_SPDT" (at 0 -4.445 0) (effects (font (size 1.27 1.27))))
    (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (property "Description" "Interrupteur glissiere SPDT (ON/OFF entre broches 1-2)" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (symbol "SW_SPDT_0_1"
      (circle (center -2.032 1.27) (radius 0.4) (stroke (width 0.2) (type default)) (fill (type none)))
      (circle (center -2.032 -1.27) (radius 0.4) (stroke (width 0.2) (type default)) (fill (type none)))
      (circle (center 2.032 0) (radius 0.4) (stroke (width 0.2) (type default)) (fill (type none)))
      (polyline (pts (xy 1.651 0) (xy -1.651 1.016)) (stroke (width 0.254) (type default)) (fill (type none)))
    )
    (symbol "SW_SPDT_1_1"
      (pin passive line (at -5.08 1.27 0) (length 2.54) (name "A" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
      (pin passive line (at -5.08 -1.27 0) (length 2.54) (name "B" (effects (font (size 1.27 1.27)))) (number "3" (effects (font (size 1.27 1.27)))))
      (pin passive line (at 5.08 0 180) (length 2.54) (name "C" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
    )
  )''')

# --- USB-C alimentation seule (6 contacts + blindage) ---
SYMS.append(box_sym("USB_C_PWR", "Embase USB-C alimentation seule : VBUS/GND/CC1/CC2 (5,1k vers GND sur CC = sink 5V)",
                    "LN2_Actuator:USB_C_6P_PowerOnly", 7.62, 8.89,
                    [("2", "VBUS", "R", 6.35, "passive"),
                     ("5", "VBUS", "R", 3.81, "passive"),
                     ("3", "CC1", "R", 0, "passive"),
                     ("4", "CC2", "R", -2.54, "passive"),
                     ("1", "GND", "B", -2.54, "passive"),
                     ("6", "GND", "B", 0, "passive"),
                     ("S", "SHIELD", "B", 2.54, "passive")], ref="J"))

def main():
    lib = open(LIBSYM).read()
    added = 0
    for s in SYMS:
        m = re.search(r'\(symbol "([^"]+)"', s)
        name = m.group(1)
        if f'(symbol "{name}"' in lib:
            print(f"symbole {name} : déjà présent")
            continue
        lib = lib.rstrip()
        assert lib.endswith(")")
        lib = lib[:-1].rstrip() + "\n" + s + "\n)\n"
        added += 1
        print(f"symbole {name} : ajouté")
    open(LIBSYM, "w").write(lib)
    print(f"--- {added} symboles ajoutés → {os.path.normpath(LIBSYM)}")

    for name, body in FOOTPRINTS.items():
        p = os.path.join(PRETTY, name + ".kicad_mod")
        open(p, "w").write(body)
        print(f"empreinte {name} : écrite")

# =====================================================================
# EMPREINTES (format identique aux EXTRA_FP du gen_pcb V3)
# =====================================================================
def fp(name, descr, attr, body):
    return f'''(footprint "{name}"
  (version 20240108) (generator "claude_ln2")
  (descr "{descr}")
  (attr {attr})
  (fp_text reference "REF**" (at 0 -3.2) (layer "F.SilkS")
    (effects (font (size 1 1) (thickness 0.15))))
  (fp_text value "VAL**" (at 0 3.2) (layer "F.Fab")
    (effects (font (size 1 1) (thickness 0.15))))
{body}
)'''

def smd(no, x, y, sx, sy):
    return (f'  (pad "{no}" smd roundrect (at {x} {y}) (size {sx} {sy})'
            f' (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25))')

def tht(no, x, y, size, drill, shape="circle", oval=None):
    d = f'(drill oval {oval[0]} {oval[1]})' if oval else f'(drill {drill})'
    return (f'  (pad "{no}" thru_hole {shape} (at {x} {y}) (size {size if isinstance(size, str) else f"{size} {size}"}) {d}'
            f' (layers "*.Cu" "*.Mask"))')

def rect(x0, y0, x1, y1, layer, w=0.1):
    return f'  (fp_rect (start {x0} {y0}) (end {x1} {y1}) (stroke (width {w}) (type default)) (fill no) (layer "{layer}"))'

def line(x0, y0, x1, y1, layer, w=0.12):
    return f'  (fp_line (start {x0} {y0}) (end {x1} {y1}) (stroke (width {w}) (type solid)) (layer "{layer}"))'

FOOTPRINTS = {
"SOT-23-5": fp("SOT-23-5", "SOT-23-5 (MCP73831) - 1..3 en bas, 4=haut droit, 5=haut gauche", "smd", "\n".join([
    rect(-1.55, -0.9, 1.55, 0.9, "F.Fab"),
    line(-1.7, -1.0, 1.7, -1.0, "F.SilkS"), line(-1.7, 1.0, 1.7, 1.0, "F.SilkS"),
    f'  (fp_circle (center -1.9 1.4) (end -1.8 1.4) (stroke (width 0.2) (type solid)) (fill no) (layer "F.SilkS"))',
    rect(-1.8, -1.75, 1.8, 1.75, "F.CrtYd", 0.05),
    smd("1", -0.95, 1.3, 0.62, 1.2), smd("2", 0, 1.3, 0.62, 1.2), smd("3", 0.95, 1.3, 0.62, 1.2),
    smd("4", 0.95, -1.3, 0.62, 1.2), smd("5", -0.95, -1.3, 0.62, 1.2)])),

"SOT-23-6": fp("SOT-23-6", "SOT-23-6 / SOT-23-THIN DDC (LMR51430) - 1..3 en bas, 4..6 en haut (4=droit)", "smd", "\n".join([
    rect(-1.55, -0.9, 1.55, 0.9, "F.Fab"),
    line(-1.7, -1.0, 1.7, -1.0, "F.SilkS"), line(-1.7, 1.0, 1.7, 1.0, "F.SilkS"),
    f'  (fp_circle (center -1.9 1.4) (end -1.8 1.4) (stroke (width 0.2) (type solid)) (fill no) (layer "F.SilkS"))',
    rect(-1.8, -1.75, 1.8, 1.75, "F.CrtYd", 0.05),
    smd("1", -0.95, 1.3, 0.62, 1.2), smd("2", 0, 1.3, 0.62, 1.2), smd("3", 0.95, 1.3, 0.62, 1.2),
    smd("4", 0.95, -1.3, 0.62, 1.2), smd("5", 0, -1.3, 0.62, 1.2), smd("6", -0.95, -1.3, 0.62, 1.2)])),

"SOT-563": fp("SOT-563", "SOT-563 DRL (TPS61023) pas 0,5mm - 1..3 en bas (1 a gauche), 4..6 en haut (4=droit). Fer fin + flux.", "smd", "\n".join([
    rect(-0.8, -0.6, 0.8, 0.6, "F.Fab"),
    f'  (fp_circle (center -1.1 1.1) (end -1.0 1.1) (stroke (width 0.15) (type solid)) (fill no) (layer "F.SilkS"))',
    rect(-1.1, -1.2, 1.1, 1.2, "F.CrtYd", 0.05),
    smd("1", -0.5, 0.65, 0.3, 0.8), smd("2", 0, 0.65, 0.3, 0.8), smd("3", 0.5, 0.65, 0.3, 0.8),
    smd("4", 0.5, -0.65, 0.3, 0.8), smd("5", 0, -0.65, 0.3, 0.8), smd("6", -0.5, -0.65, 0.3, 0.8)])),

"D_SMA": fp("D_SMA", "Diode SMA / DO-214AC (SS34, SS36, SMAJ26A) - pad 1 = cathode (bande)", "smd", "\n".join([
    rect(-2.15, -1.3, 2.15, 1.3, "F.Fab"),
    line(-3.3, -1.45, 1.5, -1.45, "F.SilkS"), line(-3.3, 1.45, 1.5, 1.45, "F.SilkS"),
    line(-3.3, -1.45, -3.3, 1.45, "F.SilkS"),
    rect(-3.5, -1.55, 3.5, 1.55, "F.CrtYd", 0.05),
    smd("1", -2.1, 0, 2.3, 1.8), smd("2", 2.1, 0, 2.3, 1.8)])),

"Fuse_1812": fp("Fuse_1812", "Polyfuse 1812 (ex. 1812L075/33MR : 0,75A hold / 33V)", "smd", "\n".join([
    rect(-2.3, -1.7, 2.3, 1.7, "F.Fab"),
    line(-1.0, -1.85, 1.0, -1.85, "F.SilkS"), line(-1.0, 1.85, 1.0, 1.85, "F.SilkS"),
    rect(-3.6, -2.0, 3.6, 2.0, "F.CrtYd", 0.05),
    smd("1", -2.25, 0, 1.9, 3.6), smd("2", 2.25, 0, 1.9, 3.6)])),

"L_5050": fp("L_5050", "Inductance blindee 5x5mm (ex. SRN5040/XAL5030 10uH) - pads GENEREUX a verifier selon ref exacte", "smd", "\n".join([
    rect(-2.6, -2.6, 2.6, 2.6, "F.Fab"),
    line(-2.75, -2.75, 2.75, -2.75, "F.SilkS"), line(-2.75, 2.75, 2.75, 2.75, "F.SilkS"),
    rect(-3.3, -2.9, 3.3, 2.9, "F.CrtYd", 0.05),
    smd("1", -1.95, 0, 2.2, 4.8), smd("2", 1.95, 0, 2.2, 4.8)])),

"L_4040": fp("L_4040", "Inductance blindee 4x4mm (ex. XGL4020/SRP4020 1uH sat>=4A) - pads GENEREUX a verifier selon ref exacte", "smd", "\n".join([
    rect(-2.1, -2.1, 2.1, 2.1, "F.Fab"),
    line(-2.25, -2.25, 2.25, -2.25, "F.SilkS"), line(-2.25, 2.25, 2.25, 2.25, "F.SilkS"),
    rect(-2.8, -2.4, 2.8, 2.4, "F.CrtYd", 0.05),
    smd("1", -1.55, 0, 1.7, 4.4), smd("2", 1.55, 0, 1.7, 4.4)])),

"CP_Poly_7343": fp("CP_Poly_7343", "Condensateur polymere/tantale 7343 (D) - pad 1 = + (barre)", "smd", "\n".join([
    rect(-3.65, -2.15, 3.65, 2.15, "F.Fab"),
    line(-4.7, -2.3, 3.65, -2.3, "F.SilkS"), line(-4.7, 2.3, 3.65, 2.3, "F.SilkS"),
    line(-4.7, -2.3, -4.7, 2.3, "F.SilkS"),
    rect(-4.9, -2.45, 4.9, 2.45, "F.CrtYd", 0.05),
    smd("1", -3.15, 0, 2.5, 2.4), smd("2", 3.15, 0, 2.5, 2.4)])),

"USB_C_6P_PowerOnly": fp("USB_C_6P_PowerOnly",
    "GABARIT USB-C 6 contacts alimentation seule (type GCT USB4135 / TYPE-C-6P). A VERIFIER : remplacer par l'empreinte SnapEDA de la ref achetee AVANT fab (meme workflow que l'embase PCC-SMP-K). Bouche vers +Y.", "smd", "\n".join([
    rect(-4.5, -3.7, 4.5, 3.7, "F.Fab"),
    line(-4.65, -3.85, 4.65, -3.85, "F.SilkS"),
    rect(-5.8, -4.0, 5.8, 4.6, "F.CrtYd", 0.05),
    smd("1", -2.5, -3.3, 0.6, 1.6), smd("3", -1.5, -3.3, 0.6, 1.6), smd("2", -0.5, -3.3, 0.6, 1.6),
    smd("5", 0.5, -3.3, 0.6, 1.6), smd("4", 1.5, -3.3, 0.6, 1.6), smd("6", 2.5, -3.3, 0.6, 1.6),
    tht("S", -4.65, -2.6, "1.4 2.4", 0, shape="oval", oval=(0.7, 1.7)),
    tht("S", 4.65, -2.6, "1.4 2.4", 0, shape="oval", oval=(0.7, 1.7)),
    tht("S", -4.65, 1.6, "1.4 2.4", 0, shape="oval", oval=(0.7, 1.7)),
    tht("S", 4.65, 1.6, "1.4 2.4", 0, shape="oval", oval=(0.7, 1.7))])),

"JST_PH_S2B": fp("JST_PH_S2B",
    "JST PH 2 broches coudee S2B-PH-K-S (batterie 1S) - pas 2,0mm, percage 0,8. Sortie cable vers +Y. 1=BAT+ (repere), 2=GND. Verifier sens du detrompeur avant fab.", "through_hole", "\n".join([
    rect(-1.95, -1.7, 3.95, 6.3, "F.Fab"),
    line(-2.1, -1.85, 4.1, -1.85, "F.SilkS"), line(-2.1, 6.45, 4.1, 6.45, "F.SilkS"),
    line(-2.1, -1.85, -2.1, 6.45, "F.SilkS"), line(4.1, -1.85, 4.1, 6.45, "F.SilkS"),
    f'  (fp_text user "+" (at -1.4 -2.6) (layer "F.SilkS") (effects (font (size 0.9 0.9) (thickness 0.15) (bold yes))))',
    rect(-2.35, -2.1, 4.35, 6.7, "F.CrtYd", 0.05),
    tht("1", 0, 0, 1.6, 0.8, shape="rect"), tht("2", 2.0, 0, 1.6, 0.8)])),

"SW_SPDT_TH": fp("SW_SPDT_TH",
    "Interrupteur glissiere SPDT traversant, 3 broches pas 2,54 percage 1,0 (SS-12D00 si pas 2,54 VERIFIE, sinon header 1x3 + cavalier 1-2). ON = 1-2.", "through_hole", "\n".join([
    rect(-1.5, -2.0, 6.58, 2.0, "F.Fab"),
    line(-1.65, -2.15, 6.73, -2.15, "F.SilkS"), line(-1.65, 2.15, 6.73, 2.15, "F.SilkS"),
    rect(-1.9, -2.4, 6.98, 2.4, "F.CrtYd", 0.05),
    tht("1", 0, 0, 1.7, 1.0, shape="rect"), tht("2", 2.54, 0, 1.7, 1.0), tht("3", 5.08, 0, 1.7, 1.0)])),
}

if __name__ == "__main__":
    main()
