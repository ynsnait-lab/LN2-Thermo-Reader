#!/usr/bin/env python3
"""Écrit dans les libs V7 les empreintes vérifiées SW1 (734-7066) et USB-C
(USBTC127) — rangée B en pads Ø0.60 (clearance 0.20 respectée) + NPTH Ø0.50
symétriques. Cf. datasheets RS 734-7066 / CIE 20211039 (RS 895-0556)."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
PRETTY = os.path.join(HERE, "..", "LN2_libs", "LN2_Actuator.pretty")

def line(x0, y0, x1, y1, layer="F.SilkS", w=0.12):
    return f'  (fp_line (start {x0} {y0}) (end {x1} {y1}) (stroke (width {w}) (type solid)) (layer "{layer}"))'
def rect(x0, y0, x1, y1, layer, w=0.1):
    return f'  (fp_rect (start {x0} {y0}) (end {x1} {y1}) (stroke (width {w}) (type default)) (fill no) (layer "{layer}"))'
def smd(no, x, y, sx, sy):
    return f'  (pad "{no}" smd roundrect (at {x} {y}) (size {sx} {sy}) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.2))'
def tht(no, x, y, size, drill, clearance=None):
    c = f' (clearance {clearance})' if clearance else ''
    return f'  (pad "{no}" thru_hole circle (at {x} {y}) (size {size} {size}) (drill {drill}) (layers "*.Cu" "*.Mask"){c})'
def tht_oval(no, x, y, sx, sy, dx, dy):
    return f'  (pad "{no}" thru_hole oval (at {x} {y}) (size {sx} {sy}) (drill oval {dx} {dy}) (layers "*.Cu" "*.Mask"))'
def npth(x, y, drill):
    return f'  (pad "" np_thru_hole circle (at {x} {y}) (size {drill} {drill}) (drill {drill}) (layers "*.Cu" "*.Mask"))'

# --- SW1 : RS PRO 734-7066 (1MS1), entraxe 4.70, corps décalé 2.03 ---
BX0, BX1 = -3.43 - 2.03, 3.43 - 2.03
SW = f'''(footprint "SW_Toggle_SPDT_RS734-7066"
  (version 20240108) (generator "claude_ln2")
  (descr "RS PRO SPDT Toggle On-On 5A PCB (RS 734-7066, 1MS1). Entraxe 4.70, percage 1.4. COMM=pin2. Cotes datasheet RS.")
  (tags "toggle switch SPDT RS-PRO 734-7066 1MS1")
  (attr through_hole)
  (fp_text reference "REF**" (at 0 -7.6) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))
  (fp_text value "VAL**" (at 0 7.6) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))
{rect(BX0, -6.35, BX1, 6.35, "F.Fab")}
  (fp_circle (center {round((BX0+BX1)/2,2)} 0) (end {round((BX0+BX1)/2+1.46,2)} 0) (stroke (width 0.1) (type default)) (fill no) (layer "F.Fab"))
{line(BX0 - 0.12, -6.6, BX1 + 0.12, -6.6)}
{line(BX0 - 0.12, 6.6, BX1 + 0.12, 6.6)}
{line(BX0 - 0.12, -6.6, BX0 - 0.12, 6.6)}
  (fp_text user "COMM" (at -3.4 0 90) (layer "F.Fab") (effects (font (size 0.6 0.6) (thickness 0.1))))
{rect(round(BX0 - 0.4, 2), -6.85, round(BX1 + 0.4, 2), 6.85, "F.CrtYd", 0.05)}
{tht("1", 0, -4.7, 2.3, 1.4)}
{tht("2", 0, 0, 2.3, 1.4)}
{tht("3", 0, 4.7, 2.3, 1.4)}
)'''

# --- J11 : USB-C 24br USBTC127 (RS 895-0556) hybride ---
usb = []
for i in range(12):
    usb.append(smd(f"A{i+1}", round(-2.75 + i * 0.5, 3), -0.45, 0.3, 1.0))
BROW = [("B12", -2.80, 0.65), ("B11", -2.40, 1.35), ("B10", -1.60, 1.35),
        ("B9", -1.20, 0.65), ("B8", -0.80, 1.35), ("B7", -0.40, 0.65),
        ("B6", 0.40, 0.65), ("B5", 0.80, 1.35), ("B4", 1.20, 0.65),
        ("B3", 1.60, 1.35), ("B2", 2.40, 1.35), ("B1", 2.80, 0.65)]
for no, x, y in BROW:
    usb.append(tht(no, x, y, 0.60, 0.40, clearance=0.1))
usb.append(npth(-3.60, 0.0, 0.50))
usb.append(npth(3.60, 0.0, 0.50))
usb.append(tht_oval("S1", -4.13, 1.25, 0.80, 1.40, 0.50, 1.10))
usb.append(tht_oval("S2", 4.13, 1.25, 0.80, 1.40, 0.50, 1.10))
usb.append(tht_oval("S3", -4.49, 5.64, 0.80, 1.40, 0.50, 1.10))
usb.append(tht_oval("S4", 4.49, 5.64, 0.80, 1.40, 0.50, 1.10))
USB = f'''(footprint "USB_C_USBTC127"
  (version 20240108) (generator "claude_ln2")
  (descr "USB-C femelle 24br CIE USBTC127 / USB C-1020-2493N (RS 895-0556). Hybride 12 CMS + 12 THT 0.40 quinconce pastille 0.60 + 2 NPTH 0.50 + 4 fentes blindage. Bouche vers +Y, bord a +8.09.")
  (tags "USB-C Type-C USBTC127 RS-895-0556 24pin hybrid")
  (attr through_hole)
  (fp_text reference "REF**" (at 0 -2.4) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))
  (fp_text value "VAL**" (at 0 4.0 90) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))
{rect(-4.47, -1.0, 4.47, 8.09, "F.Fab")}
{line(-4.6, -1.15, -3.9, -1.15)}
{line(4.6, -1.15, 3.9, -1.15)}
{rect(-5.2, -1.35, 5.2, 8.2, "F.CrtYd", 0.05)}
{chr(10).join(usb)}
)'''

for name, body in {"SW_Toggle_SPDT_RS734-7066": SW, "USB_C_USBTC127": USB}.items():
    open(os.path.join(PRETTY, name + ".kicad_mod"), "w").write(body)
    print("empreinte écrite :", name)
print("OK V7.")
