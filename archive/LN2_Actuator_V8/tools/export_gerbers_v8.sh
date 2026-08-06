#!/bin/bash
# Export des fichiers de fabrication V8 (necessite kicad-cli, KiCad >= 8)
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"; PRJ="$(dirname "$HERE")"
PCB="$PRJ/LN2_Actuator_V8.kicad_pcb"; OUT="$PRJ/FAB"
mkdir -p "$OUT"
kicad-cli pcb export gerbers --output "$OUT" \
  --layers F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts \
  --no-protel-ext --subtract-soldermask "$PCB"
kicad-cli pcb export drill --output "$OUT" --format excellon --drill-origin absolute \
  --excellon-separate-th --generate-map --map-format gerberx2 "$PCB"
kicad-cli pcb export pos --output "$OUT/LN2_Actuator_V8-pos.csv" --format csv --units mm --side both "$PCB"
kicad-cli pcb export step --output "$PRJ/LN2_Actuator_V8.step" --subst-models "$PCB"
kicad-cli sch export pdf --output "$PRJ/LN2_Actuator_V8_schema.pdf" "$PRJ/LN2_Actuator_V8.kicad_sch"
(cd "$OUT" && zip -q -r "LN2_Actuator_V8_gerbers.zip" *.gbr *.drl *.gbrjob 2>/dev/null || true)
echo "OK -> $OUT"
