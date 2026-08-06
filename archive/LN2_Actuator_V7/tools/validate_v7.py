#!/usr/bin/env python3
"""Validation V7 = mêmes contrôles géométriques que validate_pcb (connectivité,
clearances, angles H/V/45, keepout, bord, silk, courtyards, contour) MAIS la
parité est faite contre la netlist de référence tools/netlist_v7.py (PADNET),
et non reconstruite depuis un schéma."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import validate_pcb as V
import netlist_v7 as N

V.PCB = os.path.join(V.PRJ, "LN2_Actuator_V7.kicad_pcb")
V.sch_netlist = lambda: dict(N.PADNET)

if __name__ == "__main__":
    V.main()
