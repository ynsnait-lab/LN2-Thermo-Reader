#!/usr/bin/env python3
"""Feuille 3 : ALIMENTATION 3 SOURCES (rack 24V / batterie 1S / USB-C).
Chaîne : J10 24V -> F1 -> D10 -> [TVS] -> buck LMR51430 (5,2V) ==D11==> VCHG
         J11 USB-C ==========================================D12==> VCHG
         VCHG -> MCP73831 -> VBAT (J12) ; partage de charge Q2 + D13 -> SYS
         SYS -> (SW1 -> EN) boost TPS61023 (5,44V) -> D14 -> rail +5V
Brochages CI vérifiés datasheets TI/Microchip (voir en-têtes Note_Montage)."""
from schlib import Off


def build_alim(s):
    # cadres d'organisation
    s.frame(18.0, 26.0, 133.0, 126.0, "BLOC A - ENTREE RACK 24V -> BUCK 5,2V")
    s.frame(18.0, 136.0, 80.0, 181.0, "BLOC B - USB-C ALIM/CHARGE")
    s.frame(148.0, 23.0, 272.0, 110.0, "BLOC C - CHARGEUR 1S + PARTAGE DE CHARGE")
    s.frame(148.0, 140.0, 272.0, 192.0, "BLOC D - INTERRUPTEUR + BOOST -> RAIL +5V")

    # ================= BLOC A : rack 24V + protections + buck =================
    o = Off(s, -267.0, 7.0)
    wire, junction, glabel = o.wire, o.junction, o.glabel
    symbol, power = o.symbol, o.power
    symbol("LN2_Actuator:Screw_Terminal_01x02", "J10", "RACK_24V_IN", 300.0, 40.0,
           props={"refpos": (300.0, 33.02), "valpos": (300.0, 47.63)},
           footprint="LN2_Actuator:TerminalBlock_Phoenix_MKDS-1,5-2_1x02_P5.00mm_Horizontal",
           extra_fields={"MPN": "Phoenix MKDS 1,5/2-5,08 (1715022)",
                         "Note_Montage": "Entree alimentation generale du rack : 1=+24V 2=GND (bus 24V commun aux 6 modules)"})
    wire(292.38, 38.73, 287.0, 38.73); glabel("VRACK_IN", 287.0, 38.73, 180)
    wire(292.38, 41.27, 288.0, 41.27); wire(288.0, 41.27, 288.0, 45.0)
    power("LN2_power:GND", "#PWR40", 288.0, 45.0)
    power("LN2_power:PWR_FLAG", "#FLG02", 293.5, 36.5); wire(293.5, 36.5, 293.5, 38.73); junction(293.5, 38.73)

    symbol("LN2_Actuator:Fuse", "F1", "0.75A/33V", 300.0, 58.0,
           props={"refpos": (303.0, 56.0), "valpos": (303.5, 60.0)},
           footprint="LN2_Actuator:Fuse_1812",
           extra_fields={"MPN": "Littelfuse 1812L075/33MR", "Note_Montage": "Polyfuse 0,75A hold / 33V - protege la carte ET le bus rack"})
    wire(300.0, 52.92, 295.0, 52.92); glabel("VRACK_IN", 295.0, 52.92, 180)
    wire(300.0, 63.08, 295.0, 63.08); glabel("VRACK_F", 295.0, 63.08, 180)

    symbol("LN2_Actuator:D", "D10", "SS36", 320.0, 58.0,
           props={"refpos": (320.0, 53.5), "valpos": (320.0, 62.5)},
           footprint="LN2_Actuator:D_SMA",
           extra_fields={"MPN": "SS36 (60V/3A SMA)", "Note_Montage": "Anti-inversion de polarite du bus 24V. K(pin1)=vers buck"})
    wire(323.81, 58.0, 328.0, 58.0); glabel("VRACK_F", 328.0, 58.0, 0)
    wire(316.19, 58.0, 311.0, 58.0); glabel("VBUCK_IN", 311.0, 58.0, 180)

    symbol("LN2_Actuator:D", "D_TVS", "SMAJ26A", 345.0, 58.0,
           props={"refpos": (345.0, 53.5), "valpos": (345.0, 62.5)},
           footprint="LN2_Actuator:D_SMA",
           extra_fields={"MPN": "SMAJ26A (TVS unidir. 26V standoff)", "Note_Montage": "Ecretage transitoires bus 24V. K(pin1)=+, A(pin2)=GND"})
    wire(341.19, 58.0, 337.0, 58.0); glabel("VBUCK_IN", 337.0, 58.0, 180)
    wire(348.81, 58.0, 352.0, 58.0); wire(352.0, 58.0, 352.0, 61.0)
    power("LN2_power:GND", "#PWR41", 352.0, 61.0)

    for _ref, _val, _mpn, _x in [("C10", "2.2uF/50V", "X7R 50V 0805 (GRM21BR71H225)", 362.0),
                                 ("C11", "2.2uF/50V", "X7R 50V 0805 (GRM21BR71H225)", 370.0),
                                 ("C12", "100nF/50V", "X7R 50V 0805", 378.0)]:
        symbol("LN2_Actuator:C", _ref, _val, _x, 58.0,
               props={"refpos": (_x + 1.2, 55.0), "valpos": (_x + 1.2, 61.0)},
               footprint="LN2_Actuator:C_0805_2012Metric",
               extra_fields={"MPN": _mpn, "Note_Montage": "Decouplage entree buck, au plus pres de VIN U2"})
        wire(_x, 54.19, _x, 52.0); glabel("VBUCK_IN", _x, 52.0, 0)
        wire(_x, 61.81, _x, 64.0)
        power("LN2_power:GND", f"#PWR4{2 + ['C10','C11','C12'].index(_ref)}", _x, 64.0)

    symbol("LN2_Actuator:LMR51430", "U2", "LMR51430XDDCR", 315.0, 95.0,
           props={"refpos": (306.11, 84.0), "valpos": (306.11, 106.5)},
           footprint="LN2_Actuator:SOT-23-6",
           extra_fields={"MPN": "TI LMR51430XDDCR (500kHz PFM)",
                         "Note_Montage": "Buck 24V->5,2V. Pinout VERIFIE : 1=GND 2=SW 3=VIN 4=FB 5=EN 6=BST"})
    wire(302.3, 89.92, 297.0, 89.92); glabel("VBUCK_IN", 297.0, 89.92, 180)
    wire(302.3, 95.0, 299.0, 95.0); wire(299.0, 95.0, 299.0, 89.92); junction(299.0, 89.92)  # EN=VIN
    wire(315.0, 106.43, 315.0, 109.0); power("LN2_power:GND", "#PWR45", 315.0, 109.0)
    wire(327.7, 89.92, 340.0, 89.92); wire(340.0, 89.92, 340.0, 91.19)
    symbol("LN2_Actuator:C", "C_BST", "100nF/25V", 340.0, 95.0,
           props={"refpos": (342.5, 93.0), "valpos": (343.0, 97.0)},
           footprint="LN2_Actuator:C_0805_2012Metric",
           extra_fields={"MPN": "X7R 25V 0805", "Note_Montage": "Bootstrap BST->SW (obligatoire)"})
    wire(340.0, 98.81, 340.0, 101.0); glabel("SW_BUCK", 340.0, 101.0, 0)
    wire(327.7, 92.46, 333.0, 92.46); glabel("SW_BUCK", 333.0, 92.46, 0)
    wire(327.7, 100.08, 331.0, 100.08); glabel("FB_BUCK", 331.0, 100.08, 0)

    symbol("LN2_Actuator:L", "L2", "10uH", 352.0, 110.0,
           props={"refpos": (355.0, 108.0), "valpos": (355.0, 112.0)},
           footprint="LN2_Actuator:L_5050",
           extra_fields={"MPN": "SRN5040-100M (10uH/2,1A) ou XAL5030-103", "Note_Montage": "Inductance buck - saturation >= 2A"})
    wire(352.0, 104.92, 352.0, 102.5); glabel("SW_BUCK", 352.0, 102.5, 0)
    wire(352.0, 115.08, 352.0, 117.5); glabel("V5DC", 352.0, 117.5, 0)

    symbol("LN2_Actuator:R", "R10", "100K/1%", 362.0, 110.0,
           props={"refpos": (364.5, 108.0), "valpos": (365.0, 112.0)},
           footprint="LN2_Actuator:R_0805_2012Metric",
           extra_fields={"MPN": "ERA-6AEB104V", "Note_Montage": "FB haut : V5DC->FB"})
    wire(362.0, 106.19, 362.0, 104.0); glabel("V5DC", 362.0, 104.0, 0)
    wire(362.0, 113.81, 362.0, 116.0); glabel("FB_BUCK", 362.0, 116.0, 0)
    symbol("LN2_Actuator:R", "R11", "13K/1%", 371.0, 110.0,
           props={"refpos": (373.5, 108.0), "valpos": (374.0, 112.0)},
           footprint="LN2_Actuator:R_0805_2012Metric",
           extra_fields={"MPN": "ERA-6AEB1302V", "Note_Montage": "FB bas : FB->GND. Vout = 0,6 x (1+100/13) = 5,215V"})
    wire(371.0, 106.19, 371.0, 104.0); glabel("FB_BUCK", 371.0, 104.0, 0)
    wire(371.0, 113.81, 371.0, 116.0); power("LN2_power:GND", "#PWR46", 371.0, 116.0)

    for _ref, _x in [("C13", 381.0), ("C14", 389.0)]:
        symbol("LN2_Actuator:C", _ref, "22uF/25V", _x, 110.0,
               props={"refpos": (_x + 1.2, 107.0), "valpos": (_x + 1.2, 113.0)},
               footprint="LN2_Actuator:C_1210_3225Metric",
               extra_fields={"MPN": "X5R 25V 1210", "Note_Montage": "Sortie buck (2 x 22uF selon datasheet)"})
        wire(_x, 106.19, _x, 104.0); glabel("V5DC", _x, 104.0, 0)
        wire(_x, 113.81, _x, 116.0)
        power("LN2_power:GND", f"#PWR4{7 + ['C13','C14'].index(_ref)}", _x, 116.0)
    s.text("Polyfuse + anti-inversion + TVS puis buck LMR51430 : EN=VIN (demarre des que le bus est present).\nL=10uH / 2x22uF 25V / FB 100k-13k (valeurs datasheet TI). V5DC = 5,2V.", 18.0, 132.5, 1.15)

    # ================= BLOC B : USB-C dédié =================
    o = Off(s, -267.0, 14.0)
    wire, junction, glabel = o.wire, o.junction, o.glabel
    symbol, power = o.symbol, o.power
    symbol("LN2_Actuator:USB_C_PWR", "J11", "USB_C_PWR", 300.0, 145.0,
           props={"refpos": (290.0, 133.0), "valpos": (290.0, 158.5)},
           footprint="LN2_Actuator:USB_C_6P_PowerOnly",
           extra_fields={"MPN": "GCT USB4135 ou TYPE-C 6P (empreinte A VERIFIER via SnapEDA)",
                         "Note_Montage": "USB-C ALIMENTATION (pas de data) : 5,1k sur CC1/CC2 = sink 5V. L'USB-C de l'ESP32 reste pour flash/debug."})
    wire(311.43, 138.65, 316.0, 138.65); glabel("VBUS_USB", 316.0, 138.65, 0)
    wire(311.43, 141.19, 314.0, 141.19); wire(314.0, 141.19, 314.0, 138.65); junction(314.0, 138.65)
    wire(311.43, 145.0, 316.0, 145.0); glabel("USB_CC1", 316.0, 145.0, 0)
    wire(311.43, 147.54, 316.0, 147.54); glabel("USB_CC2", 316.0, 147.54, 0)
    wire(297.46, 157.7, 297.46, 159.0); wire(300.0, 157.7, 300.0, 159.0); wire(302.54, 157.7, 302.54, 159.0)
    wire(297.46, 159.0, 302.54, 159.0); junction(300.0, 159.0)
    power("LN2_power:GND", "#PWR50", 300.0, 161.5); wire(300.0, 159.0, 300.0, 161.5)
    power("LN2_power:PWR_FLAG", "#FLG03", 322.0, 136.0); wire(322.0, 136.0, 322.0, 138.65); junction(322.0, 138.65)

    for _ref, _net, _y in [("R12", "USB_CC1", 145.0), ("R13", "USB_CC2", 147.54)]:
        _x = 330.0 if _ref == "R12" else 340.0
        symbol("LN2_Actuator:R", _ref, "5.1K", _x, _y + 6.0,
               props={"refpos": (_x + 2.5, _y + 4.0), "valpos": (_x + 2.7, _y + 8.0)},
               footprint="LN2_Actuator:R_0805_2012Metric",
               extra_fields={"MPN": "5,1k 0805", "Note_Montage": "Rp sink USB-C : demande 5V a la source"})
        wire(_x, _y + 2.19, _x, _y); glabel(_net, _x, _y, 0)
        wire(_x, _y + 9.81, _x, _y + 12.0)
        power("LN2_power:GND", f"#PWR5{1 + ['R12','R13'].index(_ref)}", _x, _y + 12.0)
    s.text("Mode Standalone/Dev : cet USB-C charge la batterie ET alimente le systeme.\n(Charger par l'USB-C de l'ESP32 = boucle interdite via la broche VIN.)", 18.0, 188.0, 1.15)

    # ================= BLOC C : OR + chargeur + partage de charge =================
    o = Off(s, -137.0, -137.0)
    wire, junction, glabel = o.wire, o.junction, o.glabel
    symbol, power = o.symbol, o.power
    symbol("LN2_Actuator:D", "D11", "SS34", 300.0, 172.0,
           props={"refpos": (300.0, 167.5), "valpos": (300.0, 176.5)},
           footprint="LN2_Actuator:D_SMA",
           extra_fields={"MPN": "SS34 (40V/3A SMA)", "Note_Montage": "OR : V5DC (rack) -> VCHG. K(pin1)=VCHG"})
    wire(303.81, 172.0, 308.0, 172.0); glabel("V5DC", 308.0, 172.0, 0)
    wire(296.19, 172.0, 292.0, 172.0); glabel("VCHG", 292.0, 172.0, 180)
    symbol("LN2_Actuator:D", "D12", "SS34", 300.0, 179.0,
           props={"refpos": (300.0, 175.2), "valpos": (300.0, 183.2)},
           footprint="LN2_Actuator:D_SMA",
           extra_fields={"MPN": "SS34 (40V/3A SMA)", "Note_Montage": "OR : VBUS USB-C -> VCHG. K(pin1)=VCHG"})
    wire(303.81, 179.0, 308.0, 179.0); glabel("VBUS_USB", 308.0, 179.0, 0)
    wire(296.19, 179.0, 292.0, 179.0); glabel("VCHG", 292.0, 179.0, 180)

    symbol("LN2_Actuator:MCP73831", "U3", "MCP73831T-2ACI/OT", 315.0, 205.0,
           props={"refpos": (306.11, 194.0), "valpos": (306.11, 216.5)},
           footprint="LN2_Actuator:SOT-23-5",
           extra_fields={"MPN": "Microchip MCP73831T-2ACI/OT",
                         "Note_Montage": "Chargeur 1S 4,2V. Pinout VERIFIE : 1=STAT 2=VSS 3=VBAT 4=VDD 5=PROG. Icharge=1000/Rprog=500mA"})
    wire(302.3, 202.46, 297.0, 202.46); glabel("VCHG", 297.0, 202.46, 180)
    wire(302.3, 207.54, 299.0, 207.54); wire(299.0, 207.54, 299.0, 211.0)
    symbol("LN2_Actuator:R", "R14", "2K", 299.0, 214.81,
           props={"refpos": (301.5, 212.8), "valpos": (302.0, 216.8)},
           footprint="LN2_Actuator:R_0805_2012Metric",
           extra_fields={"MPN": "2k 1% 0805", "Note_Montage": "PROG : 500mA de charge (10k=100mA si petit accu)"})
    wire(299.0, 218.62, 299.0, 221.0); power("LN2_power:GND", "#PWR53", 299.0, 221.0)
    wire(315.0, 216.43, 315.0, 219.0); power("LN2_power:GND", "#PWR54", 315.0, 219.0)
    wire(327.7, 202.46, 332.0, 202.46); glabel("VBAT", 332.0, 202.46, 0)
    wire(327.7, 207.54, 332.0, 207.54); glabel("STAT_N", 332.0, 207.54, 0)

    for _ref, _net, _x in [("C15", "VCHG", 288.0), ("C16", "VBAT", 345.0)]:
        symbol("LN2_Actuator:C", _ref, "4.7uF/16V", _x, 205.0,
               props={"refpos": (_x + 1.2, 202.0), "valpos": (_x + 1.2, 208.0)},
               footprint="LN2_Actuator:C_0805_2012Metric",
               extra_fields={"MPN": "X5R 16V 0805", "Note_Montage": f"Decouplage {_net} (datasheet MCP73831)"})
        wire(_x, 201.19, _x, 199.0); glabel(_net, _x, 199.0, 0)
        wire(_x, 208.81, _x, 211.0)
        power("LN2_power:GND", f"#PWR5{5 + ['C15','C16'].index(_ref)}", _x, 211.0)

    symbol("LN2_Actuator:R", "R15", "1K", 355.0, 200.0,
           props={"refpos": (357.5, 198.0), "valpos": (358.0, 202.0)},
           footprint="LN2_Actuator:R_0805_2012Metric",
           extra_fields={"MPN": "1k 0805", "Note_Montage": "Limitation LED CHG"})
    wire(355.0, 196.19, 355.0, 194.0); glabel("VCHG", 355.0, 194.0, 0)
    symbol("LN2_Actuator:LED", "D3", "ORANGE_CHG", 355.0, 207.62, angle=90,
           props={"refpos": (350.3, 205.7), "valpos": (349.5, 209.6)},
           footprint="LN2_Actuator:LED_0805_2012Metric",
           extra_fields={"MPN": "LTST-C170KFKT (ambre)", "Note_Montage": "LED CHARGE : allumee pendant la charge, eteinte batterie pleine"})
    wire(355.0, 211.43, 355.0, 214.0); glabel("STAT_N", 355.0, 214.0, 0)

    symbol("LN2_Actuator:Screw_Terminal_01x02", "J12", "BATT_1S_JST", 300.0, 232.0,
           props={"refpos": (300.0, 225.02), "valpos": (300.0, 239.63)},
           footprint="LN2_Actuator:JST_PH_S2B",
           extra_fields={"MPN": "JST S2B-PH-K-S + accu 1S protege (PCM) >= 1000mAh",
                         "Note_Montage": "Batterie Li-ion 1S : 1=BAT+ 2=GND. ACCU AVEC PROTECTION (PCM) OBLIGATOIRE."})
    wire(292.38, 230.73, 287.0, 230.73); glabel("VBAT", 287.0, 230.73, 180)
    wire(292.38, 233.27, 289.0, 233.27); wire(289.0, 233.27, 289.0, 236.5)
    power("LN2_power:GND", "#PWR57", 289.0, 236.5)
    power("LN2_power:PWR_FLAG", "#FLG04", 290.5, 228.0); wire(290.5, 228.0, 290.5, 230.73); junction(290.5, 230.73)

    symbol("LN2_Actuator:Q_PMOS_GSD", "Q2", "AO3401A", 330.0, 232.0,
           props={"refpos": (336.5, 229.5), "valpos": (336.5, 235.8)},
           footprint="Package_TO_SOT_SMD:SOT-23",
           extra_fields={"MPN": "AO3401A (P, -30V/-4A)",
                         "Note_Montage": "Partage de charge : source presente (VCHG haut) -> Q2 bloque (systeme sur VCHG via D13, batterie charge sereinement) ; source absente -> Q2 passant (batterie -> SYS sans chute de diode)."})
    wire(324.92, 232.0, 320.0, 232.0); glabel("VCHG_G", 320.0, 232.0, 180)
    wire(332.54, 226.92, 332.54, 224.5); glabel("SYS", 332.54, 224.5, 0)
    wire(332.54, 237.08, 332.54, 239.5); glabel("VBAT", 332.54, 239.5, 0)
    symbol("LN2_Actuator:R", "R16", "100K", 345.0, 238.0,
           props={"refpos": (347.5, 236.0), "valpos": (348.0, 240.0)},
           footprint="LN2_Actuator:R_0805_2012Metric",
           extra_fields={"MPN": "100k 0805", "Note_Montage": "Pulldown grille Q2 : batterie -> SYS quand VCHG absent"})
    wire(345.0, 234.19, 345.0, 232.0); glabel("VCHG_G", 345.0, 232.0, 0)
    wire(345.0, 241.81, 345.0, 244.0); power("LN2_power:GND", "#PWR58", 345.0, 244.0)
    symbol("LN2_Actuator:R", "R21", "0R", 352.0, 232.0, angle=90,
           props={"refpos": (350.0, 228.9), "valpos": (356.5, 228.9)},
           footprint="LN2_Actuator:R_0805_2012Metric",
           extra_fields={"MPN": "0R 0805", "Note_Montage": "Lien VCHG -> grille Q2 (permet d'isoler/adapter la logique de partage)"})
    wire(348.19, 232.0, 347.5, 232.0); glabel("VCHG_G", 347.5, 232.0, 180)
    wire(355.81, 232.0, 358.0, 232.0); glabel("VCHG", 358.0, 232.0, 0)

    symbol("LN2_Actuator:D", "D13", "SS34", 368.0, 224.5,
           props={"refpos": (368.0, 220.0), "valpos": (368.0, 229.0)},
           footprint="LN2_Actuator:D_SMA",
           extra_fields={"MPN": "SS34 (40V/3A SMA)", "Note_Montage": "VCHG -> SYS (le systeme reste alimente pendant la charge). K(pin1)=SYS"})
    wire(371.81, 224.5, 375.0, 224.5); glabel("VCHG", 375.0, 224.5, 0)
    wire(364.19, 224.5, 361.0, 224.5); glabel("SYS", 361.0, 224.5, 180)
    power("LN2_power:PWR_FLAG", "#FLG05", 361.5, 221.5); wire(361.5, 221.5, 361.5, 224.5); junction(361.5, 224.5)

    # points de test alim
    o.symbol("LN2_Actuator:TestPoint", "TP4", "TP_SYS", 397.0, 230.0,
             props={"refpos": (397.0, 224.92), "valpos": (397.0, 235.08)}, hide_value=True, in_bom="no",
             footprint="LN2_Actuator:TestPoint_Pad_D1.5mm",
             extra_fields={"Note_Montage": "Point de test SYS (sortie power-path / batterie)"})
    o.wire(397.0, 232.54, 397.0, 235.0); o.glabel("SYS", 397.0, 235.0, 0)
    o.symbol("LN2_Actuator:TestPoint", "TP5", "TP_VBAT", 406.0, 230.0,
             props={"refpos": (406.0, 224.92), "valpos": (406.0, 235.08)}, hide_value=True, in_bom="no",
             footprint="LN2_Actuator:TestPoint_Pad_D1.5mm",
             extra_fields={"Note_Montage": "Point de test VBAT (tension batterie)"})
    o.wire(406.0, 232.54, 406.0, 235.0); o.glabel("VBAT", 406.0, 235.0, 0)
    s.text("Rack OU USB-C present : le systeme tourne sur la source ET la batterie charge (500mA).\nSource absente : bascule automatique et sans coupure sur batterie (Q2).\nLED CHG allumee = charge en cours ; eteinte = batterie pleine (ou pas de source).", 148.0, 117.0, 1.15)

    # ================= BLOC D : interrupteur + boost -> +5V =================
    o = Off(s, -137.0, -104.0)
    wire, junction, glabel = o.wire, o.junction, o.glabel
    symbol, power, no_connect = o.symbol, o.power, o.no_connect
    symbol("LN2_Actuator:SW_SPDT", "SW1", "ON/OFF", 297.0, 260.0,
           props={"refpos": (297.0, 254.0), "valpos": (297.0, 266.5)},
           footprint="LN2_Actuator:SW_SPDT_TH",
           extra_fields={"MPN": "SS-12D00 (pas 2,54 A VERIFIER) ou header 1x3 + cavalier",
                         "Note_Montage": "MARCHE/ARRET du systeme (EN boost). OFF + rack branche = la batterie charge quand meme (mode charge seule)."})
    wire(291.92, 258.73, 288.0, 258.73); glabel("SYS", 288.0, 258.73, 180)
    wire(302.08, 260.0, 306.0, 260.0); glabel("EN_BOOST", 306.0, 260.0, 0)
    no_connect(291.92, 261.27)
    symbol("LN2_Actuator:R", "R17", "100K", 310.0, 267.0,
           props={"refpos": (312.5, 265.0), "valpos": (313.0, 269.0)},
           footprint="LN2_Actuator:R_0805_2012Metric",
           extra_fields={"MPN": "100k 0805", "Note_Montage": "Pulldown EN : boost OFF si interrupteur ouvert"})
    wire(310.0, 263.19, 310.0, 261.0); glabel("EN_BOOST", 310.0, 261.0, 0)
    wire(310.0, 270.81, 310.0, 273.0); power("LN2_power:GND", "#PWR60", 310.0, 273.0)

    symbol("LN2_Actuator:TPS61023", "U4", "TPS61023DRLR", 330.0, 262.0,
           props={"refpos": (321.11, 251.0), "valpos": (321.11, 273.5)},
           footprint="LN2_Actuator:SOT-563",
           extra_fields={"MPN": "TI TPS61023DRLR",
                         "Note_Montage": "Boost SYS->5,44V. Pinout VERIFIE : 1=FB 2=EN 3=VIN 4=GND 5=SW 6=VOUT. True shutdown (sortie isolee a l'arret)."})
    wire(317.3, 259.46, 313.0, 259.46); glabel("SYS", 313.0, 259.46, 180)
    wire(317.3, 264.54, 313.5, 264.54); glabel("EN_BOOST", 313.5, 264.54, 180)
    wire(330.0, 273.43, 330.0, 276.0); power("LN2_power:GND", "#PWR61", 330.0, 276.0)
    wire(342.7, 256.92, 347.0, 256.92); glabel("SW_BOOST", 347.0, 256.92, 0)
    wire(342.7, 262.0, 347.0, 262.0); glabel("V5BST", 347.0, 262.0, 0)
    wire(342.7, 267.08, 347.0, 267.08); glabel("FB_BOOST", 347.0, 267.08, 0)

    symbol("LN2_Actuator:L", "L3", "1uH", 356.0, 250.0,
           props={"refpos": (359.0, 248.0), "valpos": (359.0, 252.0)},
           footprint="LN2_Actuator:L_4040",
           extra_fields={"MPN": "XGL4020-102ME (1uH sat 5,5A)", "Note_Montage": "Inductance boost (datasheet/EVM TI : 1uH)"})
    wire(356.0, 244.92, 356.0, 242.5); glabel("SYS", 356.0, 242.5, 0)
    wire(356.0, 255.08, 356.0, 257.5); glabel("SW_BOOST", 356.0, 257.5, 0)

    symbol("LN2_Actuator:C", "C17", "22uF/25V", 364.0, 250.0,
           props={"refpos": (365.2, 247.0), "valpos": (365.2, 253.0)},
           footprint="LN2_Actuator:C_1210_3225Metric",
           extra_fields={"MPN": "X5R 25V 1210", "Note_Montage": "Entree boost (SYS)"})
    wire(364.0, 246.19, 364.0, 244.0); glabel("SYS", 364.0, 244.0, 0)
    wire(364.0, 253.81, 364.0, 256.0); power("LN2_power:GND", "#PWR62", 364.0, 256.0)

    symbol("LN2_Actuator:R", "R18", "806K/1%", 372.0, 262.0,
           props={"refpos": (374.5, 260.0), "valpos": (375.0, 264.0)},
           footprint="LN2_Actuator:R_0805_2012Metric",
           extra_fields={"MPN": "ERA-6AEB8063V", "Note_Montage": "FB haut boost. Vout = 0,6 x (1+806/100) = 5,44V (=> ~5,1V apres D14)"})
    wire(372.0, 258.19, 372.0, 256.0); glabel("V5BST", 372.0, 256.0, 0)
    wire(372.0, 265.81, 372.0, 268.0); glabel("FB_BOOST", 372.0, 268.0, 0)
    symbol("LN2_Actuator:R", "R19", "100K/1%", 381.0, 262.0,
           props={"refpos": (383.5, 260.0), "valpos": (384.0, 264.0)},
           footprint="LN2_Actuator:R_0805_2012Metric",
           extra_fields={"MPN": "ERA-6AEB104V", "Note_Montage": "FB bas boost"})
    wire(381.0, 258.19, 381.0, 256.0); glabel("FB_BOOST", 381.0, 256.0, 0)
    wire(381.0, 265.81, 381.0, 268.0); power("LN2_power:GND", "#PWR63", 381.0, 268.0)

    for _ref, _val, _fp, _mpn, _x in [("C18", "22uF/25V", "LN2_Actuator:C_1210_3225Metric", "X5R 25V 1210", 390.0),
                                      ("C19", "22uF/25V", "LN2_Actuator:C_1210_3225Metric", "X5R 25V 1210", 398.0),
                                      ("C20", "220uF/6.3V", "LN2_Actuator:CP_Poly_7343", "Polymere 6,3V 7343 (pin1=+)", 407.0)]:
        symbol("LN2_Actuator:C", _ref, _val, _x, 250.0,
               props={"refpos": (_x + 1.2, 247.0), "valpos": (_x + 1.2, 253.0)},
               footprint=_fp,
               extra_fields={"MPN": _mpn, "Note_Montage": "Sortie boost (reservoir pics WiFi + relais)"})
        wire(_x, 246.19, _x, 244.0); glabel("V5BST", _x, 244.0, 0)
        wire(_x, 253.81, _x, 256.0)
        power("LN2_power:GND", f"#PWR6{4 + ['C18','C19','C20'].index(_ref)}", _x, 256.0)

    symbol("LN2_Actuator:D", "D14", "SS34", 368.0, 278.0,
           props={"refpos": (368.0, 273.5), "valpos": (368.0, 282.5)},
           footprint="LN2_Actuator:D_SMA",
           extra_fields={"MPN": "SS34 (40V/3A SMA)",
                         "Note_Montage": "V5BST -> rail +5V. Bloque le retour quand l'ESP32 est alimente par SON USB-C (mode dev). K(pin1)=+5V"})
    wire(371.81, 278.0, 375.0, 278.0); glabel("V5BST", 375.0, 278.0, 0)
    wire(364.19, 278.0, 360.0, 278.0); wire(360.0, 278.0, 360.0, 275.5)
    power("LN2_power:+5V", "#PWR67", 360.0, 275.5)
    power("LN2_power:PWR_FLAG", "#FLG06", 356.5, 278.0); wire(356.5, 278.0, 360.0, 278.0); junction(360.0, 278.0)

    symbol("LN2_Actuator:R", "R20", "1K", 390.0, 271.0,
           props={"refpos": (392.5, 269.0), "valpos": (393.0, 273.0)},
           footprint="LN2_Actuator:R_0805_2012Metric",
           extra_fields={"MPN": "1k 0805", "Note_Montage": "Limitation LED PWR"})
    wire(390.0, 267.19, 390.0, 265.0); power("LN2_power:+5V", "#PWR68", 390.0, 265.0)
    symbol("LN2_Actuator:LED", "D4", "VERTE_PWR", 390.0, 278.62, angle=90,
           props={"refpos": (385.6, 276.7), "valpos": (384.8, 280.6)},
           footprint="LN2_Actuator:LED_0805_2012Metric",
           extra_fields={"MPN": "LTST-C170GKT", "Note_Montage": "LED rail +5V present"})
    wire(390.0, 282.43, 390.0, 284.5); power("LN2_power:GND", "#PWR69", 390.0, 284.5)

    s.text("MODES : 1) RACK : buck -> charge + systeme    2) BATTERIE : Q2 -> SYS -> boost    3) USB-C carte : charge + systeme\nUSB-C ESP32 (flash/debug) : alimente le DevKit en direct, D14 bloque tout retour vers le boost.\nNB : SW1 sur OFF pendant les longues sessions USB ESP32 (sinon le boost soutient le rail et tire sur la batterie).", 18.0, 205.0, 1.25)
