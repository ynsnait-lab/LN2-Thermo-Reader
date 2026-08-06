#!/usr/bin/env python3
"""BOM V4 générée depuis le .kicad_pcb (source de vérité, éditions manuelles incluses).
Sortie : 04_Fabrication/LN2_Actuator_Shield_BOM_V4.csv
Groupement par (valeur, empreinte, MPN) ; DNP et hors-BOM signalés."""
import csv
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import validate_pcb as V

PRJ = os.path.normpath(os.path.join(HERE, ".."))
OUT = os.path.normpath(os.path.join(PRJ, "..", "..", "04_Fabrication",
                                    "LN2_Actuator_Shield_BOM_V4.csv"))

NOTES = {
    "A1": "S'enfiche sur 2 barrettes femelles 1x15 (entraxe 22,86) ; WiFi -> preferer WROOM-32U + SMA deportee",
    "U1": "Module enfichable sur support 1x9 + 2 entretoises M2.5",
    "J_TC": "Empreinte SnapEDA VERIFIEE ; la fiche TC arrive par la tranche droite",
    "J11": "EMPREINTE GABARIT - remplacer par l'empreinte SnapEDA de la ref achetee AVANT fab",
    "J12": "Accu 1S AVEC PROTECTION (PCM) obligatoire, >= 1000 mAh",
    "SW1": "Pas 2,54 A VERIFIER selon ref achetee (sinon header 1x3 + cavalier 1-2)",
    "L2": "Saturation >= 2 A ; pads genereux, verifier la ref exacte",
    "L3": "Saturation >= 4 A ; pads genereux, verifier la ref exacte",
    "R_DIR": "DNP par defaut - a peupler SEUL en mode relais DIRECT",
    "F1": "Polyfuse 0,75 A hold / 33 V",
    "D_TVS": "TVS unidirectionnelle 26 V standoff",
    "U2": "Buck 24V->5,2V - pinout verifie datasheet TI",
    "U3": "Chargeur 1S 500 mA - pinout verifie datasheet Microchip",
    "U4": "Boost SYS->5,44V - pinout verifie datasheet TI (fer fin + flux, pas 0,5 mm)",
}

doc = V.parse(V.tokenize(open(V.PCB).read()))[0]
rows = []
for fp in V.kids(doc, 'footprint'):
    name = fp[1]
    ref = val = mpn = None
    for pr in V.kids(fp, 'property'):
        if pr[1] == 'Reference':
            ref = pr[2]
        elif pr[1] == 'Value':
            val = pr[2]
        elif pr[1] == 'MPN':
            mpn = pr[2]
    attr = V.kid(fp, 'attr') or []
    dnp = 'dnp' in attr
    in_bom = 'exclude_from_bom' not in attr and not (ref or '').startswith(('TP', 'H'))
    rows.append((ref, val, name.split(':')[-1], mpn or '', dnp, in_bom))

groups = {}
for ref, val, fpn, mpn, dnp, in_bom in rows:
    if not in_bom:
        continue
    key = (val, fpn, mpn, dnp)
    groups.setdefault(key, []).append(ref)

def refkey(r):
    m = re.match(r'([A-Za-z_]+)(\d*)', r)
    return (m.group(1), int(m.group(2) or 0))

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", newline="") as f:
    w = csv.writer(f, delimiter=';')
    w.writerow(["Reperes", "Qte", "Valeur", "Empreinte", "Reference constructeur (MPN)",
                "Statut", "Notes montage"])
    for (val, fpn, mpn, dnp), refs in sorted(groups.items(),
                                             key=lambda kv: refkey(sorted(kv[1], key=refkey)[0])):
        refs = sorted(refs, key=refkey)
        note = "; ".join(NOTES[r] for r in refs if r in NOTES)
        w.writerow([", ".join(refs), len(refs), val, fpn, mpn,
                    "DNP (ne pas monter)" if dnp else "A monter", note])
    # rappels hors groupement
    w.writerow([])
    w.writerow(["-- ACCESSOIRES (hors PCB) --"])
    w.writerow(["", 2, "Barrette femelle 1x15 pas 2,54 (support ESP32)", "-", "-", "A monter",
                "Souder AVEC l'ESP32 enfiche dessus (gabarit d'alignement)"])
    w.writerow(["", 1, "Barrette femelle 1x9 pas 2,54 (support module MAX)", "-", "-", "A monter", ""])
    w.writerow(["", 1, "Accu Li-ion 1S protege (PCM) >= 1000 mAh, cable JST-PH", "-", "-", "A prevoir",
                "18650 ou LiPo - zone serigraphiee, fixation velcro/mousse"])
    w.writerow(["", 1, "Capot blindage 5 faces (ouverture tranche droite)", "-", "-", "A prevoir",
                "Couture de vias GND sur 3 cotes ; decoupe SW1 ; presse-etoupe/SMA si WiFi"])

n = sum(len(r) for r in groups.values())
print(f"BOM V4 : {len(groups)} lignes / {n} composants -> {OUT}")
for (val, fpn, mpn, dnp), refs in sorted(groups.items(),
                                         key=lambda kv: refkey(sorted(kv[1], key=refkey)[0])):
    tag = " [DNP]" if dnp else ""
    print(f"  {', '.join(sorted(refs, key=refkey)):28s} x{len(refs)}  {val}{tag}")
