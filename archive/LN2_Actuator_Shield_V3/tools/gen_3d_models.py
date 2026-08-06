#!/usr/bin/env python3
"""Génère les modèles 3D simplifiés (VRML) manquants pour la Visu 3D de la V3 :
- Femelle_1x15_H8.5.wrl              (2 barrettes du support ESP32)
- ESP32_DevKitV1_30_simplifie.wrl    (carte DevKit posée sur les supports : PCB + blindage + USB-C + antenne)
- MAX31856_Module_simplifie.wrl      (carte bleue Adafruit + bornier à vis, posée sur la barrette 1x9)
- PCC-SMP-K_simplifie.wrl            (corps de l'embase thermocouple)
Convention identique aux .wrl existants du projet : 1 unité VRML = 2.54 mm, Z vers le haut,
Y modèle = -Y empreinte (convention KiCad).
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
D3 = os.path.normpath(os.path.join(HERE, "..", "LN2_libs", "3d"))

U = 2.54
def u(mm): return round(mm / U, 4)

def box(cx, cy, cz, sx, sy, sz, color, shin=0.1):
    return (f'    Transform {{ translation {u(cx)} {u(cy)} {u(cz)}\n'
            f'      children Shape {{\n'
            f'        appearance Appearance {{ material Material {{ diffuseColor {color} shininess {shin} }} }}\n'
            f'        geometry Box {{ size {u(sx)} {u(sy)} {u(sz)} }}\n'
            f'      }}\n    }}\n')

def wrl(name, comment, parts):
    body = f'#VRML V2.0 utf8\n# {comment} — projet LN2 (modèle simplifié)\nGroup {{ children [\n'
    body += "".join(parts)
    body += ']\n}\n'
    open(os.path.join(D3, name), "w").write(body)
    print("écrit :", os.path.join(D3, name))

NOIR = "0.08 0.08 0.08"; OR = "0.85 0.7 0.3"; ALU = "0.75 0.76 0.78"
BLEU = "0.05 0.15 0.45"; BLANC = "0.92 0.92 0.88"; VERTF = "0.05 0.35 0.15"

# --- Barrette femelle 1x15 (comme la 1x09 existante : bar le long de Y, centrée) ---
parts = [box(0, 0, 2.125, 2.34, 15 * U, 4.25, NOIR)]
for i in range(15):
    y = (i - 7) * U
    parts.append(box(0, y, 4.25, 1.14, 1.14, 0.05, OR))
wrl("Femelle_1x15_H8.5.wrl", "Connecteur femelle 1x15 pas 2.54mm H8.5mm, centre sur l'origine", parts)

# --- ESP32 DevKit V1 30 br (posé à 8.5 mm ; X = axe empreinte, symétrique en Y) ---
# Empreinte : pad1 x=0, antenne vers +X (37.5..43.56), USB vers -X (-8).
parts = [
    box(17.78, 0, 8.5 + 0.8, 51.56, 28.5, 1.6, NOIR),          # PCB DevKit
    box(26.0, 0, 10.1 + 1.55, 18.0, 16.0, 3.1, ALU, 0.6),      # blindage métallique ESP32-WROOM
    box(40.5, 0, 10.1 + 0.05, 6.0, 15.0, 0.1, OR),             # zone antenne (au bord)
    box(-5.3, 0, 10.1 + 1.6, 7.2, 9.0, 3.2, ALU, 0.6),         # USB-C
    box(9.0, 8.5, 10.1 + 0.9, 3.0, 3.0, 1.8, NOIR),            # boutons EN/BOOT (repères)
    box(9.0, -8.5, 10.1 + 0.9, 3.0, 3.0, 1.8, NOIR),
]
wrl("ESP32_DevKitV1_30_simplifie.wrl", "ESP32 DevKit V1 Type-C 30 broches pose sur supports H8.5", parts)

# --- Module Adafruit MAX31856 (posé à 8.5 mm sur la 1x9 ; Y modèle = -Y empreinte) ---
# Empreinte : corps y -19.05..2.54 (-> modèle +19.05..-2.54), bornier y -21.6..-14.5 (deborde en haut).
parts = [
    box(0, 8.255, 8.5 + 0.8, 24.13, 21.59, 1.6, BLEU),         # PCB module (centre fp y=-8.255)
    box(0, 18.05, 10.1 + 4.6, 7.0, 7.1, 9.2, BLEU),            # bornier à vis (fp y -21.6..-14.5)
    box(-1.75, 18.05, 10.1 + 9.25, 2.4, 2.4, 0.1, ALU, 0.7),   # têtes de vis
    box(1.75, 18.05, 10.1 + 9.25, 2.4, 2.4, 0.1, ALU, 0.7),
    box(0, 6.0, 10.1 + 0.55, 5.0, 5.0, 1.1, NOIR),             # puce MAX31856
]
wrl("MAX31856_Module_simplifie.wrl", "Module Adafruit MAX31856 (3263) pose sur barrette 1x9 H8.5", parts)

# --- Embase thermocouple Omega PCC-SMP-K (corps blanc, fentes côté fiche = fp +Y -> modèle -Y) ---
parts = [
    box(0, 0.75, 3.15, 20.8, 14.0, 6.3, BLANC),                # corps (recule de la face avant)
    box(0, -6.9, 3.15, 20.8, 1.7, 6.3, VERTF),                 # face avant (code couleur K)
    box(-3.15, -7.8, 3.4, 1.2, 0.3, 3.4, NOIR),                # fente lame T+
    box(3.15, -7.8, 3.4, 1.6, 0.3, 4.2, NOIR),                 # fente lame T- (plus large : détrompage)
]
wrl("PCC-SMP-K_simplifie.wrl", "Embase thermocouple miniature type K Omega PCC-SMP-K (gabarit)", parts)
