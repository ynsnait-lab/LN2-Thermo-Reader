#!/usr/bin/env python3
"""Feuille 2 — MCU & MESURE THERMOCOUPLE (V8).

ESP32 DevKit V1 30 broches (enfichable) + module Adafruit MAX31856 (enfichable)
+ EMBASE thermocouple miniature type K Omega PCC-SMP-K-5 (et non plus un
bornier à vis : c'est le changement n°3 du cahier des charges V8)
+ découplage 3V3, LED OK/ERR, points de test, trous de fixation.

Matrice de câblage validée par le tuteur (inchangée depuis la V3) :
   VIN->3V3   GND->GND   SCK->IO14   SDO/MISO->IO12   SDI/MOSI->IO13
   CS->IO15   FLT->IO34  DRDY->IO35  |  LED : OK=IO25 / ERR=IO33
"""
from schgen import Builder

FP = "LN2_Actuator:"


def build_mcu(s):
    b = Builder(s)

    s.frame(38.0, 66.0, 104.0, 146.0, "MCU - ESP32 DEVKIT V1 (30 br, USB-C)")
    s.frame(152.0, 60.0, 274.0, 116.0, "MESURE - MAX31856 + EMBASE TC TYPE K (zone isotherme)")
    s.frame(10.0, 80.0, 34.0, 120.0, "SUPERVISION", size=1.2)
    s.frame(150.0, 130.0, 214.0, 156.0, "POINTS DE TEST", size=1.2)
    s.frame(226.0, 130.0, 274.0, 156.0, "FIXATIONS", size=1.2)

    # =================================================================
    # A1 — ESP32 DevKit V1, 30 broches, USB-C
    # =================================================================
    a1 = b.part("A1", "ESP32_DevKitV1_30", "ESP32_DevKitV1_30", 71.0, 100.0,
                footprint=FP + "ESP32_DevKitV1_30_Socket_2x15",
                mpn="ESP32-DevKitV1-TypeC-30P",
                note="Souder les 2 barrettes femelles 1x15 pas 2,54 (entraxe 22,86 mm) AVEC "
                     "l'ESP32 enfiche dessus, qui sert de gabarit. Son USB-C affleure la "
                     "tranche droite. WiFi : preferer la variante WROOM-32U + antenne SMA "
                     "deportee a travers le panneau droit (le capot de blindage etouffe "
                     "l'antenne imprimee).",
                refdy=-24.0, valdy=24.0)
    b.rail(a1, "1", "+5V", 6.35)          # 1  VIN / 5V
    b.gnd(a1, "2", 6.35)                  # 2  GND
    b.label(a1, "3", "SPI_MOSI", 7.77)    # 3  IO13
    b.label(a1, "4", "SPI_MISO", 7.77)    # 4  IO12
    b.label(a1, "5", "SPI_SCK", 7.77)     # 5  IO14
    b.label(a1, "8", "LED_OK", 7.77)      # 8  IO25
    b.label(a1, "9", "LED_ERR", 7.77)     # 9  IO33
    b.label(a1, "11", "MAX_DRDY_N", 7.77)  # 11 IO35 (entree seule)
    b.label(a1, "12", "MAX_FLT_N", 7.77)   # 12 IO34 (entree seule)
    b.rail(a1, "16", "+3V3", 6.35)        # 16 3V3
    b.gnd(a1, "17", 6.35)                 # 17 GND
    b.label(a1, "18", "MAX_CS_N", 7.77)   # 18 IO15
    # GPIO non utilises (IO27, IO26 - l'etage relais de la V4 n'existe plus en V7/V8)
    b.nc(a1, "6", "7", "10", "13", "14", "15",
         "19", "20", "21", "22", "23", "24", "25", "26", "27", "28", "29", "30")
    s.text("IO26 / IO27 restent libres : l'etage relais de la V4 n'existe pas\n"
           "sur cette carte « lecteur de temperature ».", 38.0, 142.0, 1.1)

    # =================================================================
    # U1 — module Adafruit MAX31856 (enfichable)
    # =================================================================
    u1 = b.part("U1", "MAX31856_Module", "MAX31856_Module", 196.0, 80.0,
                footprint=FP + "MAX31856_Adafruit_Module_1x09",
                mpn="Adafruit 3263 (MAX31856)",
                note="Souder 1 barrette femelle 1x9 pas 2,54 + 2 entretoises M2,5 ; le module "
                     "s'enfiche dessus, son bornier a vis tourne vers l'embase TC (droite). "
                     "Le module porte deja le filtre RC differentiel et la polarisation.",
                refdy=-16.0, valdy=18.0)
    b.rail(u1, "1", "+3V3", 7.62)
    b.gnd(u1, "3", 7.62)
    b.label(u1, "4", "SPI_SCK", 7.62)
    b.label(u1, "5", "SPI_MISO", 7.62)
    b.label(u1, "6", "SPI_MOSI", 7.62)
    b.label(u1, "7", "MAX_CS_N", 7.62)
    b.label(u1, "8", "MAX_FLT_N", 7.62)
    b.label(u1, "9", "MAX_DRDY_N", 7.62)
    b.label(u1, "10", "TC_P", 6.0)
    b.label(u1, "11", "TC_N", 6.0)
    b.nc(u1, "2")                          # sortie 3Vo non utilisee

    # =================================================================
    # J_TC — EMBASE thermocouple miniature type K (changement V8)
    # =================================================================
    j_tc = b.part("J_TC", "Screw_Terminal_01x02", "TC_TYPE_K", 250.0, 74.0,
                  footprint=FP + "OMEGA_PCC-SMP-K-5",
                  mpn="Omega PCC-SMP-K-5 (embase panneau, fiche plate miniature type K)",
                  note="EMBASE THERMOCOUPLE DEDIEE (remplace le bornier a vis de la V7) - "
                       "empreinte SnapEDA VERIFIEE, modele STEP inclus. pad 1 = P = T+ = TC_P, "
                       "pad 2 = N = T- = TC_N ; S1/S2 = fixations metallisees sans net. "
                       "Montee au ras de la TRANCHE DROITE, face avant debordant de ~2,8 mm. "
                       "SOUDURE FROIDE : c'est ICI qu'elle se trouve, pas dans la puce -> "
                       "garder l'embase et le MAX31856 sur le meme ilot isotherme.",
                  refdy=-8.0, valdy=8.0)
    b.label(j_tc, "1", "TC_P", 6.0)
    b.label(j_tc, "2", "TC_N", 6.0)

    # ---------------- decouplage 3V3 du module ----------------
    c1 = b.part("C1", "C", "100nF", 168.0, 100.0,
                footprint=FP + "C_0805_2012Metric", mpn="X7R 50V 0805",
                note="Au plus pres du pad VIN du support du module.",
                refdx=-4.5, refdy=-3.0, valdx=-5.0, valdy=3.0)
    b.rail(c1, "1", "+3V3", 5.0)
    b.gnd(c1, "2", 5.0)
    c2 = b.part("C2", "C", "10uF", 180.0, 100.0,
                footprint=FP + "C_0805_2012Metric", mpn="X5R 16V 0805",
                note="Reservoir local du rail 3V3 (l'AMS1117 du DevKit est loin).",
                refdx=3.5, refdy=-3.0, valdx=3.5, valdy=3.0)
    b.rail(c2, "1", "+3V3", 5.0)
    b.gnd(c2, "2", 5.0)

    s.text("Thermocouple type K a fiche plate miniature enfichee dans l'embase PCC-SMP-K.\n"
           "FLT -> IO34 et DRDY -> IO35 : diagnostic defaut / donnee prete.\n"
           "ZONE ISOTHERME : embase et module cote a cote, loin des convertisseurs.",
           152.0, 124.0, 1.2)

    # =================================================================
    # Supervision : LED OK (IO25) / ERR (IO33)
    # =================================================================
    r1 = b.part("R1", "R", "330R", 26.0, 90.0,
                footprint=FP + "R_0805_2012Metric", mpn="ERJ-6GEYJ331V",
                note="Limitation de la LED verte (~3 mA).",
                refdx=3.5, refdy=-2.5, valdx=4.0, valdy=2.5)
    b.label(r1, "1", "LED_OK", 5.0)
    d1 = b.part("D1", "LED", "VERT", 26.0, 100.0, angle=90,
                footprint=FP + "LED_0805_2012Metric", mpn="LTST-C170GKT",
                note="LED OK (verte) - cathode vers GND.",
                refdx=4.0, refdy=-2.0, valdx=4.5, valdy=2.5)
    b.series(r1, "2", d1, "2")
    b.gnd(d1, "1", 5.0)

    r2 = b.part("R2", "R", "330R", 16.0, 90.0,
                footprint=FP + "R_0805_2012Metric", mpn="ERJ-6GEYJ331V",
                note="Limitation de la LED rouge (~3 mA).",
                refdx=-4.0, refdy=-2.5, valdx=-4.5, valdy=2.5)
    b.label(r2, "1", "LED_ERR", 5.0)
    d2 = b.part("D2", "LED", "ROUGE", 16.0, 100.0, angle=90,
                footprint=FP + "LED_0805_2012Metric", mpn="LTST-C170KRKT",
                note="LED DEFAUT / DEBUG (rouge) - cathode vers GND.",
                refdx=-6.0, refdy=-2.0, valdx=-6.5, valdy=2.5)
    b.series(r2, "2", d2, "2")
    b.gnd(d2, "1", 5.0)
    s.text("verte IO25 = OK\nrouge IO33 = DEFAUT", 11.0, 118.0, 1.1)

    # =================================================================
    # Points de test
    # =================================================================
    for ref, val, kind, x, note in (
            ("TP1", "TP_3V3", "+3V3", 160.0, "Point de test +3V3 (sonde / multimetre)"),
            ("TP2", "TP_GND", "GND", 174.0, "Point de test GND (reference de sonde)"),
            ("TP3", "TP_5V", "+5V", 188.0, "Point de test du rail +5V")):
        tp = b.part(ref, "TestPoint", val, x, 142.0, hide_value=True, in_bom="no",
                    footprint=FP + "TestPoint_Pad_D1.5mm", note=note,
                    refdy=-5.5, valdy=5.5)
        if kind == "GND":
            b.gnd(tp, "1", 3.81)
        else:
            b.rail(tp, "1", kind, 3.81)
    # PWR_FLAG obligatoire sur GND (aucune sortie ne « produit » la masse)
    b.gnd_flag(204.0, 138.0)

    # =================================================================
    # Fixations
    # =================================================================
    for i, x in enumerate((234.0, 246.0, 258.0, 270.0), start=1):
        b.part(f"H{i}", "MountingHole", "M3", x, 142.0, hide_value=True,
               footprint=FP + "MountingHole_3.2mm_M3",
               note="Trou de fixation M3 (entretoise vers le capot de blindage).",
               refdy=-5.0, valdy=5.0)

    s.text("Le rail +5V (broche VIN) et le +3V3 (regulateur AMS1117 du DevKit) alimentent aussi le module.\n"
           "Le rail +5V est produit par la feuille ALIMENTATION (bornier 5 V / accu 1S / USB-C).",
           38.0, 156.0, 1.2)
    s.text("MATRICE DE CABLAGE VALIDEE (tuteur) :\n"
           "VIN->3V3   GND->GND   SCK->IO14   SDO/MISO->IO12   SDI/MOSI->IO13   CS->IO15\n"
           "FLT->IO34   DRDY->IO35   |   LED : OK=IO25 / ERR=IO33",
           38.0, 172.0, 1.3)
