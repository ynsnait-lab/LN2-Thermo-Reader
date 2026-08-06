#!/usr/bin/env python3
"""BOM V8 générée depuis le PCB réel (empreintes + champ MPN embarqué)."""
import os, re, sys, csv
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
PRJ = os.path.normpath(os.path.join(HERE, ".."))
src = open(os.path.join(PRJ, "LN2_Actuator_V8.kicad_pcb")).read()

rows = []
for m in re.finditer(r'\(footprint "([^"]+)"(.*?)\n\)\n', src, re.S):
    fp, body = m.group(1), m.group(2)
    ref = re.search(r'\((?:fp_text reference|property "Reference") "([^"]+)"', body)
    val = re.search(r'\((?:fp_text value|property "Value") "([^"]+)"', body)
    mpn = re.search(r'\(property "MPN" "([^"]*)"', body)
    if not ref: continue
    rows.append({"Reference": ref.group(1), "Valeur": val.group(1) if val else "",
                 "Empreinte": fp.split(":")[-1], "MPN / remarque": mpn.group(1) if mpn else ""})
rows.sort(key=lambda r: (re.sub(r'\d', '', r["Reference"]),
                         int(re.sub(r'\D', '', r["Reference"]) or 0)))

ACCESS = [
 ("-", "Barrettes femelles 1x15 pas 2,54 (x2)", "support ESP32", "a souder AVEC l'ESP32 enfiche (gabarit)"),
 ("-", "Barrette femelle 1x9 pas 2,54", "support module MAX31856", "+ 2 entretoises M2,5"),
 ("-", "Accu Li-ion 1S PROTEGE (PCM) >= 1000 mAh", "externe", "cordon JST PH 2 br - PCM OBLIGATOIRE"),
 ("-", "Thermocouple type K, fiche plate miniature", "externe", "s'enfiche dans J_TC"),
 ("-", "Capot de blindage 3 faces + 4 entretoises M3", "mecanique", "ouverture sur la tranche droite"),
]
out = os.path.normpath(os.path.join(PRJ, "..", "..", "04_Fabrication", "LN2_Actuator_BOM_V8.csv"))
os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, delimiter=";")
    w.writerow(["Reference", "Valeur", "Empreinte", "MPN / remarque"])
    for r in rows: w.writerow([r["Reference"], r["Valeur"], r["Empreinte"], r["MPN / remarque"]])
    w.writerow([]); w.writerow(["--- ACCESSOIRES (hors PCB) ---"])
    for a in ACCESS: w.writerow(list(a))
print(f"BOM V8 : {out} ({len(rows)} lignes composants + {len(ACCESS)} accessoires)")
