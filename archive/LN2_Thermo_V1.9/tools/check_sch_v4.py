#!/usr/bin/env python3
"""Vérifie que le schéma V4 généré reproduit EXACTEMENT la netlist de référence
(netlist_v4.py) : chaque broche dans le bon net, aucune broche flottante,
aucun net parasite. Réutilise le reconstructeur de netlist de validate_pcb.py."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import validate_pcb as V
from netlist_v4 import PADNET, EXPECTED_NC

got = V.sch_netlist()
fails = []

for key, net in sorted(PADNET.items()):
    g = got.get(key)
    if g != net:
        fails.append(f"{key[0]}.{key[1]} : attendu {net!r}, schéma dit {g!r}")

for key in sorted(got):
    if key not in PADNET and key not in EXPECTED_NC:
        fails.append(f"{key[0]}.{key[1]} : broche inattendue dans le net {got[key]!r}")

if V.ERRORS:
    for e in V.ERRORS:
        fails.append(f"(reconstruction) {e}")

if fails:
    print(f"{len(fails)} PROBLEME(S) :")
    for f in fails:
        print(" -", f)
    sys.exit(1)
print(f"✔ NETLIST SCHEMA V4 CONFORME — {len(PADNET)} broches vérifiées, "
      f"{len(set(PADNET.values()))} nets, aucune broche flottante ni net parasite")
