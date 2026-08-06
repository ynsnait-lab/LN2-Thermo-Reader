#!/usr/bin/env python3
"""Post-traitement du PCB (à lancer avec le python embarqué de KiCad) :
1. remplit les zones de cuivre, 2. sauvegarde au format natif,
3. resynchronise dans la lib la copie dé-tournée de J1 (évite le faux positif
   lib_footprint_mismatch du DRC sur les empreintes tournées à 180°)."""
import pcbnew, os

BOARD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "LN2_Actuator_Shield_V2.kicad_pcb")
BOARD = os.path.normpath(BOARD)
LIB = os.path.normpath(os.path.join(os.path.dirname(BOARD), "LN2_libs", "LN2_Actuator.pretty"))

b = pcbnew.LoadBoard(BOARD)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(BOARD, b)

# recharge la version sauvée (représentation canonique) puis synchronise J1
b = pcbnew.LoadBoard(BOARD)
io = pcbnew.PCB_IO_KICAD_SEXPR()
for fp in b.GetFootprints():
    if fp.GetReference() != "J1":
        continue
    clone = pcbnew.FOOTPRINT(fp)
    clone.SetOrientationDegrees(0)
    clone.SetPosition(pcbnew.VECTOR2I(0, 0))
    clone.SetReference("REF**")
    clone.SetValue(str(fp.GetFPID().GetLibItemName()))
    for field in list(clone.GetFields()):
        if field.GetName() in ("MPN", "Note_Montage"):
            clone.RemoveNative(field)
    io.FootprintSave(LIB, clone)
print("zones remplies, board sauvé, lib J1 synchronisée")
