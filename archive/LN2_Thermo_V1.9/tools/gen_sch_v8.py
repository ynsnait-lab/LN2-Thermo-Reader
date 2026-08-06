#!/usr/bin/env python3
"""Génère le schéma HIÉRARCHIQUE V8 (KiCad 8/10) — 3 feuilles :
  page 1  LN2_Actuator_V8.kicad_sch  : racine (synoptique + renvois)
  page 2  01_MCU_Mesure.kicad_sch    : ESP32 + MAX31856 + EMBASE TC + LED + TP + fixations
  page 3  02_Alimentation.kicad_sch  : 3 sources 5 V + charge accu + boost
Connectivité inter-feuilles par labels GLOBAUX + rails (GND/+3V3/+5V).
Netlist de référence : tools/netlist_v8.py — vérifiée par tools/check_sch_v8.py.
"""
import os
import re

from schlib import Sheet, sheet_block, render_root, ROOT
from sheet_v8_mcu import build_mcu
from sheet_v8_alim import build_alim

HERE = os.path.dirname(os.path.abspath(__file__))
PRJ = os.path.normpath(os.path.join(HERE, ".."))

DATE = "2026-07-26"
REV = "8.0"
COMPANY = "ESRF - Groupe Sample Environment - Projet LN2-ACTUATOR"

# ---------- lib_symbols : lib projet + symboles d'alimentation ----------
libsrc = open(os.path.join(PRJ, "LN2_libs", "LN2_Actuator.kicad_sym")).read()
defs = {}
for m in re.finditer(r'\n(  \(symbol "([^"]+)".*?\n  \))', libsrc, re.S):
    defs[m.group(2)] = m.group(1)


def lib_with_prefix(name):
    return defs[name].replace(f'(symbol "{name}"', f'(symbol "LN2_Actuator:{name}"', 1)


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

LIB_SYMBOLS = "\n".join([
    lib_with_prefix("ESP32_DevKitV1_30"),
    lib_with_prefix("MAX31856_Module"),
    lib_with_prefix("Screw_Terminal_01x02"),
    lib_with_prefix("C"),
    lib_with_prefix("MountingHole"),
    lib_with_prefix("LED"),
    lib_with_prefix("R"),
    lib_with_prefix("D"),
    lib_with_prefix("TestPoint"),
    lib_with_prefix("TPS61023"),
    lib_with_prefix("MCP73831"),
    lib_with_prefix("Q_PMOS_GSD"),
    lib_with_prefix("L"),
    lib_with_prefix("Fuse"),
    lib_with_prefix("SW_SPDT"),
    lib_with_prefix("USB_C_PWR_24P"),
    POWER_SYMS,
])

# =====================================================================
# Feuilles filles
# =====================================================================
sh_mcu = Sheet("MCU & Mesure TC", "01_MCU_Mesure.kicad_sch", 2, paper="A4",
               title="V8 - Feuille 2 : ESP32 DevKit V1 30 br + MAX31856 + EMBASE thermocouple type K",
               comments=("ESP32 et module 100% enfichables (supports 2x15 et 1x9)",
                         "SPI : SCK=IO14 MISO=IO12 MOSI=IO13 CS=IO15 ; FLT=IO34 DRDY=IO35",
                         "V8 : embase Omega PCC-SMP-K-5 a la place du bornier a vis de la V7",
                         "LED : OK=IO25 / ERR=IO33"))
build_mcu(sh_mcu)

sh_alim = Sheet("Alimentation 3 sources", "02_Alimentation.kicad_sch", 3, paper="A4",
                title="V8 - Feuille 3 : 3 sources 5 V + charge Li-ion 1S (power-path) + boost",
                comments=("Bornier 5 V protege (F1 + TVS) | USB-C dedie 24 br | accu Li-ion 1S",
                          "Chargeur MCP73831 249 mA + partage de charge Q2/D13 (charge en fonctionnement)",
                          "Boost TPS61023 5,44 V -> D14 -> rail +5V ; reservoir C20 en aval de D14",
                          "SW1 : ON-ON RS 734-7066, 3e voie a la masse (arret franc)",
                          "Brochages CI verifies datasheets TI / Microchip / CIE / RS"))
build_alim(sh_alim)

SHEETS = [sh_mcu, sh_alim]

# =====================================================================
# Feuille RACINE : synoptique + renvois
# =====================================================================
root = Sheet("__root__", "LN2_Actuator_V8.kicad_sch", 1, paper="A4")
root.text("LN2 THERMO-READER  V8", 18.0, 26.0, 3.2, True)
root.text("ESP32 + MAX31856 + embase thermocouple type K - 3 sources 5 V (bornier / USB-C / accu 1S) "
          "avec charge en fonctionnement", 18.0, 31.5, 1.35)
root.text("Blindage sur 3 faces : toute la connectique debouche sur la TRANCHE DROITE.", 18.0, 35.5, 1.35)

# --- synoptique ---
root.box(18, 46, 46, 58, "BORNIER 5V\nJ13", size=1.1)
root.box(18, 64, 46, 76, "USB-C carte\nJ11", size=1.1)
root.box(54, 46, 76, 58, "F1 + TVS\nD5", size=1.1)
root.box(86, 52, 116, 66, "OR-ing\nD11 / D12", size=1.1)
root.box(126, 46, 158, 60, "CHARGEUR\nMCP73831\n249 mA", size=1.05)
root.box(126, 72, 158, 84, "ACCU 1S\nJ12", size=1.1)
root.box(168, 52, 196, 66, "PARTAGE\nQ2 + D13", size=1.05)
root.box(206, 52, 230, 66, "BOOST\n5,44 V", size=1.1)
root.box(240, 52, 262, 66, "D14\nRAIL +5V", size=1.05)
root.box(206, 78, 262, 96, "ESP32 DevKit V1\n(3V3 embarque)", size=1.15)
root.box(206, 104, 240, 118, "MAX31856", size=1.15)
root.box(250, 104, 276, 118, "EMBASE\nTC type K", size=1.05)
root.box(168, 78, 196, 90, "SW1 ON-ON\n-> EN", size=1.0)

root.arrow(46, 52, 54, 52)
root.arrow(76, 52, 86, 55)
root.arrow(46, 70, 86, 70); root.arrow(86, 70, 96, 66)
root.arrow(116, 57, 126, 55)
root.arrow(142, 60, 142, 72)
root.arrow(148, 72, 148, 60)
root.arrow(158, 57, 168, 57)
root.arrow(196, 59, 206, 59)
root.arrow(230, 59, 240, 59)
root.arrow(251, 66, 251, 78)
root.arrow(224, 96, 224, 104)
root.arrow(240, 111, 250, 111)
root.arrow(182, 78, 182, 68)
root.text("charge", 143.5, 69.0, 0.9)
root.text("decharge", 149.0, 69.0, 0.9)
root.text("SPI", 226.0, 101.0, 1.0)
root.text("paire TC", 238.0, 108.5, 0.9)
root.text("EN", 183.0, 74.0, 0.9)

# --- renvois de feuilles ---
root.text("FEUILLES :", 18.0, 132.0, 1.8, True)
BLOCKS = [(sh_mcu, 18.0, 136.0, 76.0, 20.0),
          (sh_alim, 18.0, 164.0, 76.0, 20.0)]
sheet_blocks = "\n".join(sheet_block(s, x, y, w, h) for s, x, y, w, h in BLOCKS)
root.text("page 2 - ESP32, module MAX31856, EMBASE thermocouple type K, LED, points de test, fixations",
          100.0, 148.0, 1.2)
root.text("page 3 - bornier 5 V protege, USB-C 24 br, chargeur + partage de charge, interrupteur, boost",
          100.0, 176.0, 1.2)

root.text("EVOLUTIONS V7 -> V8\n"
          "  1. J_TC : embase Omega PCC-SMP-K-5 (au lieu du bornier a vis) - empreinte SnapEDA verifiee\n"
          "  2. J11  : USB-C 24 br CIE USBTC127 conforme a la piece achetee (4 x VBUS, 4 x GND)\n"
          "  3. Entree bornier 5 V protegee : F1 polyfuse 1,1 A/33 V + D5 TVS SMAJ5.0A\n"
          "  4. Charge ramenee a 249 mA (R14 = 4,02k) - thermique du SOT-23-5\n"
          "  5. C20 (220 uF) deplace en aval de D14 : derating et reservoir au pied de l'ESP32\n"
          "  6. SW1 : 3e voie a la masse (le RS 734-7066 est un ON-ON, sans position ouverte)",
          18.0, 194.0, 1.2)

root_body = "\n".join(root.out) + "\n" + sheet_blocks
root_txt = render_root(ROOT, "A4",
                       "LN2 THERMO-READER V8 - Vue d'ensemble (hierarchie + synoptique)",
                       DATE, REV, COMPANY,
                       ("Racine : synoptique + renvois vers les 2 feuilles",
                        "Feuille 2 : MCU & mesure thermocouple | Feuille 3 : alimentation 3 sources",
                        "Concepteur : Younes Nait Benali (M2) - CAO KiCad 10 - assiste par Claude",
                        "Netlist verifiee par tools/check_sch_v8.py"),
                       "", root_body)

# =====================================================================
# Écriture
# =====================================================================
open(os.path.join(PRJ, "LN2_Actuator_V8.kicad_sch"), "w").write(root_txt)
print(f"racine : LN2_Actuator_V8.kicad_sch ({len(root_txt)} octets)")
for s in SHEETS:
    txt = s.render(LIB_SYMBOLS, DATE, REV, COMPANY)
    open(os.path.join(PRJ, s.filename), "w").write(txt)
    print(f"page {s.page} : {s.filename} ({len(txt)} octets)")

# =====================================================================
# Synchronisation du .kicad_pro avec la hierarchie REELLE
# ---------------------------------------------------------------------
# Deux champs doivent correspondre au schema, sinon KiCad n'associe pas les
# feuilles filles au projet :
#   - schematic.top_level_sheets[0].uuid  = uuid de la feuille racine
#   - sheets = [uuid, numero de page] pour la racine ET chaque feuille fille
# C'est precisement ce qui manquait : le .kicad_pro avait garde l'uuid de
# racine herite de la V7.
import json
pro_path = os.path.join(PRJ, "LN2_Actuator_V8.kicad_pro")
pro = json.load(open(pro_path))
pro.setdefault("schematic", {})["top_level_sheets"] = [{
    "filename": "LN2_Actuator_V8.kicad_sch",
    "name": "LN2_Actuator_V8",
    "uuid": ROOT,
}]
pro["sheets"] = [[ROOT, "Racine"]] + [[s.uuid, s.name] for s in SHEETS]
json.dump(pro, open(pro_path, "w"), indent=2)
print(f"kicad_pro synchronise : racine {ROOT} + {len(SHEETS)} feuilles filles")
print(f"ROOT UUID = {ROOT}")
