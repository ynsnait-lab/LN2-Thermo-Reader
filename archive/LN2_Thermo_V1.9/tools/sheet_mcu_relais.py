#!/usr/bin/env python3
"""Feuille 2 (MCU + mesure thermocouple) et feuille 4 (sortie relais + fixations).
Contenu ÉLECTRIQUEMENT IDENTIQUE à la V3 validée (netlist inchangée) — seule
l'organisation change : transplanté via Off() par groupes reliés uniquement
par labels globaux / rails d'alim, donc sans risque de re-câblage."""
from schlib import Off


def build_mcu(s):
    """ESP32 + module MAX31856 + embase TC + découplage + LED OK/ERR + TP1/TP2."""
    o = Off(s, 0, 0)
    wire, junction, no_connect = o.wire, o.junction, o.no_connect
    glabel, text, symbol, power = o.glabel, o.text, o.symbol, o.power

    # cadres d'organisation
    s.frame(38.0, 71.0, 100.0, 148.0, "MCU - ESP32 DEVKIT V1 (30 br, USB-C)")
    s.frame(155.0, 71.0, 268.0, 148.0, "MESURE - MAX31856 + EMBASE TC TYPE K")
    s.frame(10.0, 85.0, 35.0, 118.0, "SUPERVISION", size=1.2)
    s.frame(45.0, 155.0, 85.0, 175.0, "TESTS", size=1.2)

    # ---------- A1 : ESP32 DevKit V1 30 broches (USB-C) ----------
    AX, AY = 70.0, 100.0
    symbol("LN2_Actuator:ESP32_DevKitV1_30", "A1", "ESP32_DevKitV1_30", AX, AY,
           props={"refpos": (AX, 77.5), "valpos": (AX, 123.0)},
           footprint="LN2_Actuator:ESP32_DevKitV1_30_Socket_2x15",
           extra_fields={"MPN": "ESP32-DevKitV1-TypeC-30P",
                         "Note_Montage": "Souder 2 barrettes femelles 1x15 pas 2.54 (entraxe 22.86mm) AVEC l ESP32 enfiche dessus (gabarit). V4 : USB-C affleure la tranche droite ; WiFi -> preferer variante WROOM-32U + antenne SMA deportee (voir CR)."})
    wire(53.49, 82.22, 47.14, 82.22); power("LN2_power:+5V", "#PWR01", 47.14, 82.22)      # 1 VIN
    wire(53.49, 84.76, 47.14, 84.76); power("LN2_power:GND", "#PWR02", 47.14, 84.76)      # 2 GND
    wire(53.49, 87.3, 45.72, 87.3); glabel("SPI_MOSI", 45.72, 87.3, 180)                  # 3 IO13
    wire(53.49, 89.84, 45.72, 89.84); glabel("SPI_MISO", 45.72, 89.84, 180)               # 4 IO12
    wire(53.49, 92.38, 45.72, 92.38); glabel("SPI_SCK", 45.72, 92.38, 180)                # 5 IO14
    no_connect(53.49, 94.92)                                                              # 6 IO27
    wire(53.49, 97.46, 45.72, 97.46); glabel("RLY_CTRL", 45.72, 97.46, 180)               # 7 IO26
    wire(53.49, 100.0, 45.72, 100.0); glabel("LED_OK", 45.72, 100.0, 180)                 # 8 IO25
    wire(53.49, 102.54, 45.72, 102.54); glabel("LED_ERR", 45.72, 102.54, 180)             # 9 IO33
    no_connect(53.49, 105.08)                                                             # 10 IO32
    wire(53.49, 107.62, 45.72, 107.62); glabel("MAX_DRDY_N", 45.72, 107.62, 180)          # 11 IO35
    wire(53.49, 110.16, 45.72, 110.16); glabel("MAX_FLT_N", 45.72, 110.16, 180)           # 12 IO34
    no_connect(53.49, 112.7)                                                              # 13 IO39
    no_connect(53.49, 115.24)                                                             # 14 IO36
    no_connect(53.49, 117.78)                                                             # 15 EN
    wire(86.51, 82.22, 92.86, 82.22); power("LN2_power:+3V3", "#PWR03", 92.86, 82.22)     # 16 3V3
    wire(86.51, 84.76, 92.86, 84.76); power("LN2_power:GND", "#PWR04", 92.86, 84.76)      # 17 GND
    wire(86.51, 87.3, 94.28, 87.3); glabel("MAX_CS_N", 94.28, 87.3, 0)                    # 18 IO15
    for _y in [89.84, 92.38, 94.92, 97.46, 100.0, 102.54, 105.08, 107.62, 110.16, 112.7, 115.24, 117.78]:
        no_connect(86.51, _y)   # 19-30

    # ---------- U1 : module MAX31856 ----------
    MX, MY = 203.2, 88.9
    symbol("LN2_Actuator:MAX31856_Module", "U1", "MAX31856_Module", MX, MY,
           props={"refpos": (MX, 74.0), "valpos": (MX, 106.0)},
           footprint="LN2_Actuator:MAX31856_Adafruit_Module_1x09",
           extra_fields={"MPN": "Adafruit 3263",
                         "Note_Montage": "Souder 1 connecteur femelle 1x9 pas 2.54mm + 2 entretoises M2.5 ; module enfiche dessus, bornier TC vers l embase (droite)"})
    wire(177.8, 76.2, 185.42, 76.2); power("LN2_power:+3V3", "#PWR05", 177.8, 76.2)
    wire(163.83, 81.28, 185.42, 81.28); wire(163.83, 81.28, 163.83, 107.95)
    power("LN2_power:GND", "#PWR06", 163.83, 107.95)
    wire(177.8, 86.36, 185.42, 86.36); glabel("SPI_SCK", 177.8, 86.36, 180)
    wire(177.8, 88.9, 185.42, 88.9); glabel("SPI_MISO", 177.8, 88.9, 180)
    wire(177.8, 91.44, 185.42, 91.44); glabel("SPI_MOSI", 177.8, 91.44, 180)
    wire(177.8, 93.98, 185.42, 93.98); glabel("MAX_CS_N", 177.8, 93.98, 180)
    no_connect(185.42, 78.74)  # 3Vo NC
    wire(177.8, 99.06, 185.42, 99.06); glabel("MAX_FLT_N", 177.8, 99.06, 180)
    wire(177.8, 101.6, 185.42, 101.6); glabel("MAX_DRDY_N", 177.8, 101.6, 180)
    wire(220.98, 78.74, 226.06, 78.74); glabel("TC_P", 226.06, 78.74, 0)
    wire(220.98, 81.28, 226.06, 81.28); glabel("TC_N", 226.06, 81.28, 0)

    # ---------- Embase thermocouple miniature type K (Omega PCC-SMP-K) ----------
    symbol("LN2_Actuator:Screw_Terminal_01x02", "J_TC", "TC_TYPE_K", 250.19, 80.01,
           props={"refpos": (250.19, 73.66), "valpos": (250.19, 87.63)},
           footprint="LN2_Actuator:OMEGA_PCC-SMP-K-5",
           extra_fields={"MPN": "Omega PCC-SMP-K-5",
                         "Note_Montage": "Embase TC miniature type K sur la TRANCHE DROITE (hors blindage). Empreinte VERIFIEE SnapEDA. pin1 (T+) = TC_P."})
    wire(242.57, 78.74, 236.86, 78.74); glabel("TC_P", 236.86, 78.74, 180)
    wire(242.57, 81.28, 236.86, 81.28); glabel("TC_N", 236.86, 81.28, 180)

    # ---------- C1 / C2 : découplage 3V3 module ----------
    symbol("LN2_Actuator:C", "C1", "100nF", 172.72, 132.08,
           props={"refpos": (168.91, 129.54), "valpos": (167.64, 134.62)},
           footprint="LN2_Actuator:C_0805_2012Metric",
           extra_fields={"MPN": "X7R 50V 0805", "Note_Montage": "Au plus pres du pad VIN du module"})
    symbol("LN2_Actuator:C", "C2", "10uF", 180.34, 132.08,
           props={"refpos": (181.61, 129.54), "valpos": (181.61, 134.62)},
           footprint="LN2_Actuator:C_0805_2012Metric",
           extra_fields={"MPN": "X5R 16V 0805", "Note_Montage": "Reservoir local rail 3V3"})
    wire(172.72, 125.73, 172.72, 128.27); wire(180.34, 125.73, 180.34, 128.27)
    wire(172.72, 125.73, 180.34, 125.73)
    power("LN2_power:+3V3", "#PWR09", 172.72, 125.73); junction(172.72, 125.73)
    wire(172.72, 135.89, 172.72, 138.43); wire(180.34, 135.89, 180.34, 138.43)
    wire(172.72, 138.43, 180.34, 138.43)
    power("LN2_power:GND", "#PWR10", 176.53, 138.43); junction(176.53, 138.43)

    # ---------- Supervision : LED verte (OK) IO25, LED rouge (DEFAUT) IO33 ----------
    wire(20.32, 93.98, 31.0, 93.98); glabel("LED_ERR", 31.0, 93.98, 0)
    symbol("LN2_Actuator:R", "R2", "330R", 20.32, 97.79,
           props={"refpos": (17.78, 96.52), "valpos": (16.51, 99.06)},
           footprint="LN2_Actuator:R_0805_2012Metric",
           extra_fields={"MPN": "ERJ-6GEYJ331V", "Note_Montage": "Limitation courant LED rouge (~3mA)"})
    symbol("LN2_Actuator:LED", "D2", "ROUGE", 20.32, 105.41, angle=90,
           props={"refpos": (15.9, 103.51), "valpos": (15.24, 107.95)},
           footprint="LN2_Actuator:LED_0805_2012Metric",
           extra_fields={"MPN": "LTST-C170KRKT", "Note_Montage": "LED DEFAUT/DEBUG (rouge) - K vers GND"})
    power("LN2_power:GND", "#PWR12", 20.32, 109.22)
    wire(25.4, 96.52, 31.0, 96.52); glabel("LED_OK", 31.0, 96.52, 0)
    symbol("LN2_Actuator:R", "R1", "330R", 25.4, 100.33,
           props={"refpos": (27.94, 99.06), "valpos": (29.21, 101.6)},
           footprint="LN2_Actuator:R_0805_2012Metric",
           extra_fields={"MPN": "ERJ-6GEYJ331V", "Note_Montage": "Limitation courant LED verte (~3mA)"})
    symbol("LN2_Actuator:LED", "D1", "VERT", 25.4, 107.95, angle=90,
           props={"refpos": (28.7, 106.05), "valpos": (29.85, 110.49)},
           footprint="LN2_Actuator:LED_0805_2012Metric",
           extra_fields={"MPN": "LTST-C170GKT", "Note_Montage": "LED OK (verte) - K vers GND"})
    power("LN2_power:GND", "#PWR13", 25.4, 111.76)
    text("verte IO25 = OK\nrouge IO33 = DEFAUT", 12.0, 116.5, 1.1)

    # ---------- Points de test ----------
    symbol("LN2_Actuator:TestPoint", "TP1", "TP_3V3", 53.34, 165.1,
           props={"refpos": (53.34, 160.02), "valpos": (53.34, 170.18)}, hide_value=True, in_bom="no",
           footprint="LN2_Actuator:TestPoint_Pad_D1.5mm",
           extra_fields={"Note_Montage": "Point de test +3V3 (sonde/multimetre)"})
    power("LN2_power:+3V3", "#PWR14", 53.34, 167.64)
    symbol("LN2_Actuator:TestPoint", "TP2", "TP_GND", 63.5, 165.1,
           props={"refpos": (63.5, 160.02), "valpos": (63.5, 170.18)}, hide_value=True, in_bom="no",
           footprint="LN2_Actuator:TestPoint_Pad_D1.5mm",
           extra_fields={"Note_Montage": "Point de test GND (reference sonde)"})
    power("LN2_power:GND", "#PWR15", 63.5, 167.64)

    # ---------- PWR_FLAG sur GND ----------
    power("LN2_power:PWR_FLAG", "#FLG01", 75.0, 165.1)
    wire(75.0, 165.1, 75.0, 167.64)
    power("LN2_power:GND", "#PWR11", 75.0, 167.64)

    # ---------- Textes ----------
    text("Le +5V (VIN) et la +3V3 (AMS1117 du DevKit) alimentent aussi le module (VIN=3V3).\nRail +5V produit par la feuille ALIMENTATION (rack 24V / batterie / USB-C).", 38.0, 155.0, 1.2)
    text("Thermocouple type K : fiche plate miniature dans l'embase PCC-SMP-K.\nFLT->IO34 et DRDY->IO35 : diagnostic defaut/data-ready.\nZone isotherme : garder l'embase et le module proches (soudure froide).", 155.0, 158.0, 1.2)
    text("MATRICE DE CABLAGE VALIDEE (tuteur) :\nVIN->3V3  GND->GND  SCK->IO14  SDO/MISO->IO12  SDI/MOSI->IO13  CS->IO15\nFLT->IO34  DRDY->IO35  |  relais->IO26  |  LED : OK=IO25 / ERR=IO33", 38.0, 185.0, 1.3)


def build_relais(s):
    """Bornier J2 + étage relais universel (DRIVER/DIRECT) + TP3 + fixations M3."""
    s.frame(93.0, 33.0, 133.0, 62.0, "SORTIE RELAIS J2 (tranche droite)")
    s.frame(58.0, 76.0, 125.0, 106.0, "ETAGE UNIVERSEL - DRIVER (defaut) / DIRECT (R_DIR)")
    s.frame(40.0, 112.0, 80.0, 128.0, "FIXATIONS", size=1.2)

    # ---------- J2 : bornier sortie relais (offset -120, -90 depuis V3) ----------
    o = Off(s, -120.0, -90.0)
    wire, glabel, symbol, power = o.wire, o.glabel, o.symbol, o.power
    symbol("LN2_Actuator:Screw_Terminal_01x03", "J2", "RELAY_5V_OUT", 243.84, 137.16,
           props={"refpos": (243.84, 129.54), "valpos": (243.84, 144.78)},
           footprint="LN2_Actuator:TerminalBlock_Phoenix_MKDS-1,5-3_1x03_P5.00mm_Horizontal",
           extra_fields={"MPN": "Phoenix MKDS 1,5/3-5,08 (1715035)",
                         "Note_Montage": "1=+5V 2=GND 3=COIL-/CTRL. DEFAUT mode DRIVER (relais NU 5V ou module actif-bas). Mode DIRECT (peupler R_DIR) : 3=IO26 logique. V4 : le +5V vient du rail alim 3 sources (plus de l USB de l ESP32)."})
    wire(228.6, 134.62, 236.22, 134.62); power("LN2_power:+5V", "#PWR07", 228.6, 134.62)
    wire(224.79, 137.16, 236.22, 137.16); wire(224.79, 137.16, 224.79, 147.32)
    power("LN2_power:GND", "#PWR08", 224.79, 147.32)
    wire(220.98, 139.7, 236.22, 139.7); glabel("RLY_COIL", 220.98, 139.7, 180)

    # ---------- Étage de commande relais UNIVERSEL (offset -120, -70 depuis V3) ----------
    o = Off(s, -120.0, -70.0)
    wire, glabel, symbol, power = o.wire, o.glabel, o.symbol, o.power
    symbol("LN2_Actuator:R", "Rg", "100R", 190.5, 165.1,
           props={"refpos": (187.96, 163.83), "valpos": (186.69, 166.37)},
           footprint="LN2_Actuator:R_0805_2012Metric",
           extra_fields={"MPN": "ERJ-6GEYJ101V", "Note_Montage": "Grille MOSFET relais (mode DRIVER)"})
    wire(190.5, 161.29, 190.5, 158.75); wire(190.5, 158.75, 185.42, 158.75); glabel("RLY_CTRL", 185.42, 158.75, 180)
    wire(190.5, 168.91, 185.42, 168.91); glabel("RLY_GATE", 185.42, 168.91, 180)
    symbol("LN2_Actuator:R", "Rgpd", "100K", 200.66, 165.1,
           props={"refpos": (198.12, 163.83), "valpos": (196.85, 166.37)},
           footprint="LN2_Actuator:R_0805_2012Metric",
           extra_fields={"MPN": "ERJ-6GEYJ104V", "Note_Montage": "Pull-down grille (Q1 bloque au boot/reset)"})
    wire(200.66, 161.29, 200.66, 158.75); wire(200.66, 158.75, 207.01, 158.75); glabel("RLY_GATE", 207.01, 158.75, 0)
    wire(200.66, 168.91, 200.66, 172.72); power("LN2_power:GND", "#PWR30", 200.66, 172.72)
    symbol("LN2_Actuator:Q_NMOS_GSD", "Q1", "2N7002", 213.36, 165.1,
           props={"refpos": (219.71, 162.56), "valpos": (219.71, 168.91)},
           footprint="Package_TO_SOT_SMD:SOT-23",
           extra_fields={"MPN": "2N7002 (AO3400 si I>200mA)", "Note_Montage": "MOSFET N low-side (mode DRIVER)"})
    wire(208.28, 165.1, 203.2, 165.1); glabel("RLY_GATE", 203.2, 165.1, 180)
    wire(215.9, 160.02, 209.55, 160.02); glabel("RLY_COIL", 209.55, 160.02, 180)
    wire(215.9, 170.18, 215.9, 172.72); power("LN2_power:GND", "#PWR31", 215.9, 172.72)
    symbol("LN2_Actuator:D", "D_RLY", "1N4148W", 222.25, 156.21,
           props={"refpos": (222.25, 151.13), "valpos": (222.25, 161.29)},
           footprint="Diode_SMD:D_SOD-123",
           extra_fields={"MPN": "1N4148W (SS14 si I>200mA)", "Note_Montage": "Roue libre : K(pin1)=+5V, A(pin2)=COIL (mode DRIVER)"})
    wire(218.44, 156.21, 214.63, 156.21); power("LN2_power:+5V", "#PWR32", 214.63, 156.21)
    wire(226.06, 156.21, 231.14, 156.21); glabel("RLY_COIL", 231.14, 156.21, 0)
    symbol("LN2_Actuator:R", "R_DIR", "0R", 231.14, 165.1, dnp="yes", in_bom="no",
           props={"refpos": (228.6, 163.83), "valpos": (227.33, 166.37)},
           footprint="LN2_Actuator:R_0805_2012Metric",
           extra_fields={"MPN": "0R 0805 (DNP par defaut)", "Note_Montage": "Pont DIRECT IO26->J2.3 : peupler SEUL en mode module intelligent (retirer Q1/Rg/Rgpd/D_RLY)"})
    wire(231.14, 161.29, 231.14, 158.75); glabel("RLY_CTRL", 231.14, 158.75, 0)
    wire(231.14, 168.91, 231.14, 171.45); wire(231.14, 171.45, 224.79, 171.45); glabel("RLY_COIL", 224.79, 171.45, 180)

    # ---------- TP3 (+5V près de J2) ----------
    o = Off(s, -25.0, -95.0)
    o.symbol("LN2_Actuator:TestPoint", "TP3", "TP_5V", 73.66, 165.1,
             props={"refpos": (73.66, 160.02), "valpos": (73.66, 170.18)}, hide_value=True, in_bom="no",
             footprint="LN2_Actuator:TestPoint_Pad_D1.5mm",
             extra_fields={"Note_Montage": "Point de test +5V (sonde/multimetre)"})
    o.power("LN2_power:+5V", "#PWR16", 73.66, 167.64)

    # ---------- Trous de fixation ----------
    o = Off(s, -205.0, -45.0)
    for i, hx in enumerate([251.46, 259.08, 266.7, 274.32]):
        o.symbol("LN2_Actuator:MountingHole", f"H{i+1}", "MountingHole", hx, 165.1,
                 props={"refpos": (hx, 161.29), "valpos": (hx, 168.91)}, hide_value=True,
                 footprint="LN2_Actuator:MountingHole_3.2mm_M3", in_bom="no")
    o.text("Trous M3 (capot blindage + chassis)", 246.0, 174.625, 1.1)

    # ---------- Textes ----------
    s.text("DEFAUT = DRIVER (sur si relais inconnu) : Q1+Rg+Rgpd+D_RLY peuples, R_DIR en DNP.\n-> pilote un relais NU 5V (bobine entre J2.1=+5V et J2.3=COIL-) ou un module actif-bas. Roue libre embarquee.\nDIRECT (module intelligent a driver integre) : peupler R_DIR (0R), retirer Q1/Rg/Rgpd/D_RLY -> J2.3 = IO26 logique.", 30.0, 140.0, 1.2)
    s.text("Le relais commande l'electrovanne Festo 24V (contact sec cote 24V, bobine 5V cote carte).", 30.0, 146.0, 1.2)
