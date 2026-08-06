#!/usr/bin/env python3
"""Validation V8 : parité schéma<->PCB (netlist reconstruite depuis le schéma
hiérarchique) + connectivité, clearances, angles H/V/45, keepout, bord,
sérigraphie, courtyards. Aucun KiCad requis."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import validate_pcb as V
import netlist_v8 as N

V.PCB = os.path.join(V.PRJ, "LN2_Actuator_V8.kicad_pcb")
V.SCH = os.path.join(V.PRJ, "LN2_Actuator_V8.kicad_sch")

# pads purement mécaniques (fixations métallisées de l'embase) : hors parité
_orig = V.sch_netlist
def sch_netlist():
    d = _orig()
    for key in N.MECHANICAL_PADS:
        d.setdefault(key, None)
    return {k: v for k, v in d.items() if v is not None}
V.sch_netlist = sch_netlist

if __name__ == "__main__":
    V.main()
