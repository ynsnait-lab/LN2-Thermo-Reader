#!/usr/bin/env python3
"""Génère le schéma HIÉRARCHIQUE V4 (KiCad 8/10) — 4 feuilles :
  page 1  LN2_Actuator_Shield_V4.kicad_sch  : racine (synoptique + renvois)
  page 2  01_MCU_Mesure.kicad_sch           : ESP32 + MAX31856 + embase TC + LED + TP
  page 3  02_Alimentation.kicad_sch         : rack 24V / batterie 1S / USB-C (3 sources)
  page 4  03_Sortie_Relais.kicad_sch        : bornier J2 + étage relais universel + fixations
Connectivité inter-feuilles par labels GLOBAUX + rails (GND/+3V3/+5V).
Netlist de référence : tools/netlist_v4.py — vérifiée par tools/check_sch_v4.py."""
import os
import re

from schlib import Sheet, sheet_block, render_root, ROOT
from sheet_mcu_relais import build_mcu, build_relais
from sheet_alim import build_alim

HERE = os.path.dirname(os.path.abspath(__file__))
PRJ = os.path.normpath(os.path.join(HERE, ".."))

DATE = "2026-07-20"
REV = "4.0"
COMPANY = "ESRF - Groupe Sample Environment - Projet LN2-ACTUATOR"

# ---------- lib_symbols : lib projet + symboles power ----------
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
    lib_with_prefix("Screw_Terminal_01x03"),
    lib_with_prefix("C"),
    lib_with_prefix("MountingHole"),
    lib_with_prefix("LED"),
    lib_with_prefix("R"),
    lib_with_prefix("Q_NMOS_GSD"),
    lib_with_prefix("D"),
    lib_with_prefix("TestPoint"),
    lib_with_prefix("LMR51430"),
    lib_with_prefix("TPS61023"),
    lib_with_prefix("MCP73831"),
    lib_with_prefix("Q_PMOS_GSD"),
    lib_with_prefix("L"),
    lib_with_prefix("Fuse"),
    lib_with_prefix("SW_SPDT"),
    lib_with_prefix("USB_C_PWR"),
    POWER_SYMS,
])

# =====================================================================
# Feuilles filles
# =====================================================================
sh_mcu = Sheet("MCU & Mesure TC", "01_MCU_Mesure.kicad_sch", 2, paper="A4",
               title="V4 - Feuille 2 : ESP32 DevKit V1 30br + module MAX31856 + embase TC",
               comments=("ESP32 et module 100% enfichables (supports 2x15 et 1x9)",
                         "SPI : SCK=IO14 MISO=IO12 MOSI=IO13 CS=IO15 ; FLT=IO34 DRDY=IO35",
                         "LED : OK=IO25 / ERR=IO33 ; relais : IO26 (feuille 4)"))
build_mcu(sh_mcu)

sh_alim = Sheet("Alimentation 3 sources", "02_Alimentation.kicad_sch", 3, paper="A4",
                title="V4 - Feuille 3 : alimentation 3 sources + charge batterie (power-path)",
                comments=("Rack 24V -> buck LMR51430 5,2V | USB-C dedie | batterie Li-ion 1S",
                          "Chargeur MCP73831 500mA + partage de charge Q2/D13 (charge pendant fonctionnement)",
                          "Boost TPS61023 5,44V -> D14 -> rail +5V (VIN ESP32 + relais)",
                          "Brochages CI verifies datasheets TI / Microchip (2026-07-20)"))
build_alim(sh_alim)

sh_rly = Sheet("Sortie relais", "03_Sortie_Relais.kicad_sch", 4, paper="A4",
               title="V4 - Feuille 4 : sortie relais universelle (DRIVER/DIRECT) + fixations",
               comments=("J2 : 1=+5V 2=GND 3=COIL-/CTRL - pilote l'electrovanne Festo 24V via relais",
                         "Mode DRIVER (defaut) : Q1+Rg+Rgpd+D_RLY | mode DIRECT : R_DIR seul",
                         "Le +5V de J2 vient du rail alim 3 sources (feuille 3)"))
build_relais(sh_rly)

SHEETS = [sh_mcu, sh_alim, sh_rly]

# =====================================================================
# Feuille RACINE : renvois + synoptique
# =====================================================================
root = Sheet("__root__", "LN2_Actuator_Shield_V4.kicad_sch", 1, paper="A4")
root.text("LN2-ACTUATOR  V4", 20.0, 28.0, 3.2, True)
root.text("ESP32 + MAX31856 + alimentation 3 sources (rack 24V / batterie 1S / USB-C) - blindage 5 faces, connectique tranche droite", 20.0, 33.5, 1.4)

# --- synoptique ---
root.box(20, 44, 44, 54, "RACK 24V\nJ10", size=1.15)
root.box(52, 44, 76, 54, "BUCK\n5,2V", size=1.15)
root.box(20, 60, 44, 70, "USB-C\nJ11", size=1.15)
root.box(84, 44, 112, 58, "CHARGEUR\nMCP73831", size=1.15)
root.box(84, 68, 112, 78, "BATT 1S\nJ12", size=1.15)
root.box(120, 44, 144, 54, "BOOST\n5,44V", size=1.15)
root.box(152, 44, 172, 54, "RAIL +5V", size=1.15)
root.box(180, 40, 210, 58, "ESP32\nDevKit V1", size=1.15)
root.box(180, 68, 210, 80, "MAX31856", size=1.15)
root.box(218, 68, 238, 80, "TC K\nJ_TC", size=1.15)
root.box(218, 40, 244, 58, "RELAIS\nJ2", size=1.15)
root.arrow(44, 49, 52, 49)          # rack -> buck
root.arrow(76, 49, 84, 49)          # buck -> chargeur
root.arrow(44, 65, 80, 65); root.arrow(80, 65, 80, 56)  # usb -> chargeur (coude)
root.arrow(98, 58, 98, 68)          # chargeur -> batterie (charge)
root.arrow(103, 68, 103, 58)        # batterie -> systeme (decharge)
root.arrow(112, 49, 120, 49)        # chargeur/SYS -> boost
root.arrow(144, 49, 152, 49)        # boost -> +5V
root.arrow(172, 49, 180, 49)        # +5V -> ESP32
root.arrow(195, 58, 195, 68)        # ESP32 -> MAX (SPI)
root.arrow(210, 74, 218, 74)        # MAX -> TC (paire TC)
root.arrow(210, 49, 218, 49)        # ESP32 IO26 -> relais
root.text("SPI", 196.5, 64.5, 1.0)
root.text("IO26", 211.0, 47.5, 1.0)
root.text("paire TC", 209.5, 72.0, 0.9)

# --- renvois de feuilles ---
root.text("FEUILLES :", 20.0, 96.0, 1.8, True)
BLOCKS = [(sh_mcu, 20.0, 100.0, 78.0, 22.0),
          (sh_alim, 20.0, 130.0, 78.0, 22.0),
          (sh_rly, 20.0, 160.0, 78.0, 22.0)]
sheet_blocks = "\n".join(sheet_block(s, x, y, w, h) for s, x, y, w, h in BLOCKS)
root.text("page 2 - ESP32, module MAX31856, embase thermocouple, LED, points de test", 104.0, 114.0, 1.2)
root.text("page 3 - rack 24V/buck, USB-C, chargeur+partage de charge, boost, interrupteur", 104.0, 144.0, 1.2)
root.text("page 4 - bornier relais J2 (electrovanne Festo), etage DRIVER/DIRECT, trous M3", 104.0, 174.0, 1.2)

# --- légende modes + blindage ---
root.text("MODES D'ALIMENTATION (bascule automatique, sans configuration) :\n"
          "  1. RACK 24V     : alimente le systeme ET charge la batterie (500 mA)\n"
          "  2. BATTERIE 1S  : autonome - Q2 (partage de charge) -> SYS -> boost -> +5V\n"
          "  3. USB-C carte  : alimente le systeme ET charge la batterie (standalone/dev)\n"
          "  USB-C de l'ESP32 : flash/debug (alimente le DevKit seul ; D14 isole le boost)", 20.0, 200.0, 1.3)
root.text("BLINDAGE : capot 5 faces, ouverture sur la TRANCHE DROITE (tous les connecteurs).\n"
          "WiFi : prevoir DevKit WROOM-32U + antenne SMA deportee a travers\nle panneau droit (voir Compte_Rendu_V4).", 165.0, 197.0, 1.15)

root_body = "\n".join(root.out) + "\n" + sheet_blocks
root_txt = render_root(ROOT, "A4",
                       "LN2-ACTUATOR V4 - Vue d'ensemble (hierarchie + synoptique)",
                       DATE, REV, COMPANY,
                       ("Racine : synoptique + renvois vers les 3 feuilles",
                        "Feuille 2 : MCU & mesure | Feuille 3 : alimentation 3 sources | Feuille 4 : sortie relais",
                        "Concepteur : Younes Nait Benali (M1) - CAO KiCad 10 - assiste par Claude",
                        "Netlist verifiee par tools/check_sch_v4.py (159 broches / 40 nets)"),
                       "", root_body)

# =====================================================================
# Écriture des fichiers
# =====================================================================
open(os.path.join(PRJ, "LN2_Actuator_Shield_V4.kicad_sch"), "w").write(root_txt)
print(f"racine : LN2_Actuator_Shield_V4.kicad_sch ({len(root_txt)} octets)")
for s in SHEETS:
    txt = s.render(LIB_SYMBOLS, DATE, REV, COMPANY)
    open(os.path.join(PRJ, s.filename), "w").write(txt)
    print(f"page {s.page} : {s.filename} ({len(txt)} octets)")
print(f"ROOT UUID = {ROOT}")
