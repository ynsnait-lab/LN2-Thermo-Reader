#!/bin/bash
# Export gerbers + perçages V4 — à lancer SUR LE MAC de Younes (KiCad 10 installé).
# AVANT de lancer : ouvrir le PCB dans KiCad, touche B (remplir les zones), ⌘S, fermer.
#
# ⚠️ NE PAS COMMANDER tant que :
#   1. J11 (USB-C) a l'empreinte GABARIT -> remplacer par l'empreinte SnapEDA de la
#      référence achetée (même workflow que l'embase PCC-SMP-K en V3), re-router les
#      4 bouts de piste VBUS/CC, DRC.
#   2. SW1 : vérifier le pas réel de l'interrupteur acheté (2,54 supposé).
#   3. L2/L3 : vérifier les pads vs la référence exacte des selfs.
set -e
CLI="/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
HERE="$(cd "$(dirname "$0")/.." && pwd)"
PCB="$HERE/LN2_Actuator_Shield_V4.kicad_pcb"
OUT="$HERE/../../04_Fabrication/gerbers_V4"
mkdir -p "$OUT"

"$CLI" pcb export gerbers \
  --layers "F.Cu,In1.Cu,In2.Cu,B.Cu,F.SilkS,B.SilkS,F.Mask,B.Mask,F.Paste,Edge.Cuts" \
  --subtract-soldermask --use-drill-file-origin \
  --output "$OUT/" "$PCB"

"$CLI" pcb export drill \
  --format excellon --drill-origin plot --excellon-separate-th \
  --generate-map --map-format gerberx2 \
  --output "$OUT/" "$PCB"

cd "$OUT/.." && zip -r "LN2_Actuator_Shield_V4_gerbers.zip" "$(basename "$OUT")"
echo "OK -> $OUT et LN2_Actuator_Shield_V4_gerbers.zip (prêt JLCPCB/PCBWay : 4 couches, 1,6 mm, HASL sans plomb)"
