#!/usr/bin/env python3
"""Feuille 3 — ALIMENTATION V8 : 3 sources + charge batterie.

  BLOC A  bornier 5 V  -> F1 (polyfuse) -> [D5 TVS] -> V5EXT --D11-->
  BLOC B  USB-C 24 br  -> VBUS_USB --------------------------D12--> VCHG
  BLOC C  VCHG -> MCP73831 -> VBAT (accu 1S) ; partage de charge Q2 + D13 -> SYS
  BLOC D  SYS -> R22/SW1 (ON-ON) -> EN ; boost TPS61023 5,44 V -> D14 -> +5V

Toutes les broches sont raccordées par schgen.Builder, qui lit leur position
réelle dans LN2_Actuator.kicad_sym : aucune coordonnée de fil saisie à la main.
"""
from schgen import Builder

FP = "LN2_Actuator:"


def build_alim(s):
    b = Builder(s)

    s.frame(16.0, 20.0, 142.0, 66.0, "BLOC A - ENTREE 5 V EXTERNE (bornier) + PROTECTIONS")
    s.frame(16.0, 74.0, 142.0, 178.0, "BLOC B - USB-C DEDIE (ALIMENTATION / CHARGE)")
    s.frame(150.0, 20.0, 290.0, 122.0, "BLOC C - CHARGEUR Li-ion 1S + PARTAGE DE CHARGE")
    s.frame(150.0, 130.0, 290.0, 200.0, "BLOC D - INTERRUPTEUR ON-ON + BOOST -> RAIL +5V")

    # =================================================================
    # BLOC A — entrée 5 V externe protégée
    # =================================================================
    j13 = b.part("J13", "Screw_Terminal_01x02", "5V_IN", 48.0, 34.0,
                 footprint=FP + "TerminalBlock_Phoenix_MKDS-1,5-2_1x02_P5.00mm_Horizontal",
                 mpn="Phoenix MKDS 1,5/2-5,08 (1715022)",
                 note="Entree 5 V externe (alim de labo / bus 5 V du rack) : 1 = +5V, 2 = GND. "
                      "Sur la tranche droite, hors blindage.",
                 refdy=-8.0, valdy=8.0)
    b.label(j13, "1", "V5EXT_RAW", 6.0)
    b.gnd(j13, "2", 8.0)
    b.flag(30.0, 45.0, net="V5EXT_RAW")

    f1 = b.part("F1", "Fuse", "1.1A/33V", 72.0, 38.0,
                footprint=FP + "Fuse_1812",
                mpn="Littelfuse 1812L110/33MR (PPTC 1,1 A hold / 2,2 A trip / 33 V)",
                note="Polyfuse rearmable. Dimensionnement : 250 mA de charge + ~600 mA systeme "
                     "= 0,85 A < 1,1 A hold. Tenue 33 V : reste isolant si l'on branche par "
                     "erreur une alim 12/24 V (la TVS D5 conduit, F1 declenche).",
                refdx=4.0, refdy=-3.0, valdx=4.5, valdy=3.0)
    b.label(f1, "1", "V5EXT_RAW", 5.0)
    b.label(f1, "2", "V5EXT", 5.0)

    d5 = b.part("D5", "D", "SMAJ5.0A", 96.0, 38.0, angle=270,
                footprint=FP + "D_SMA",
                mpn="SMAJ5.0A (TVS unidirectionnelle, standoff 5,0 V, clamp 9,2 V)",
                note="Ecretage des transitoires + crowbar sur surtension entretenue. "
                     "K (pad 1) = V5EXT, A (pad 2) = GND. NB : protection transitoire ; "
                     "contre une erreur 24 V permanente c'est le couple TVS+F1 qui protege.",
                refdx=5.0, refdy=-2.0, valdx=5.5, valdy=2.0)
    b.label(d5, "1", "V5EXT", 5.0)
    b.gnd(d5, "2", 5.0)

    c13 = b.part("C13", "C", "22uF/25V", 120.0, 38.0,
                 footprint=FP + "C_1210_3225Metric",
                 mpn="X5R 25V 1210",
                 note="Reservoir d'entree 5 V (absorbe l'inrush du cordon et les creux "
                      "de l'alim de labo).",
                 refdx=3.5, refdy=-3.0, valdx=3.5, valdy=3.0)
    b.label(c13, "1", "V5EXT", 5.0)
    b.gnd(c13, "2", 5.0)

    s.text("Chaine de protection de l'entree bornier (acquis de la V4, absent en V7) :\n"
           "  polarite inversee  -> bloquee par D11 (OR-ing, bloc C)\n"
           "  surtension breve   -> ecretee par D5 (TVS)\n"
           "  surtension longue / court-circuit -> D5 conduit, F1 (PPTC) declenche puis se rearme",
           16.0, 62.0, 1.15)

    # =================================================================
    # BLOC B — USB-C 24 broches, alimentation seule
    # =================================================================
    j11 = b.part("J11", "USB_C_PWR_24P", "USB_C_PWR_24P", 62.0, 122.0,
                 footprint=FP + "USB_C_USBTC127",
                 mpn="CIE USBTC127 / USB C-1020-2493N (RS 895-0556)",
                 note="USB-C DEDIE a l'alimentation/charge de la carte (pas de data). "
                      "5,1k sur CC1/CC2 = sink 5 V. Datasheet : VBUS 5 A, GND 1,25 A PAR "
                      "BROCHE -> VBUS sur B4/B9 (traversants) et les 4 GND en parallele. "
                      "L'USB-C de l'ESP32 reste dedie au flash/debug.",
                 refdx=0.0, refdy=-30.0, valdx=0.0, valdy=30.0)
    # VBUS : contacts traversants B4/B9 (5 A chacun) ; A4/A9 (rangee CMS pas
    # 0,5 mm) laisses non cables, le connecteur males les relie en interne.
    for num in ("B4", "B9"):
        b.label(j11, num, "VBUS_USB", 8.0)
    b.label(j11, "A5", "USB_CC1", 8.0)
    b.label(j11, "B5", "USB_CC2", 8.0)
    # GND + blindage
    for num in ("A1", "A12", "B1", "B12", "S1", "S2", "S3", "S4"):
        b.gnd(j11, num, 5.08)
    # contacts inutilises (alimentation seule)
    b.nc(j11, "A2", "A3", "A4", "A6", "A7", "A8", "A9", "A10", "A11",
         "B2", "B3", "B6", "B7", "B8", "B10", "B11")
    b.flag(112.0, 86.0, net="VBUS_USB")

    for ref, net, x in (("R12", "USB_CC1", 108.0), ("R13", "USB_CC2", 124.0)):
        r = b.part(ref, "R", "5.1K", x, 108.0,
                   footprint=FP + "R_0805_2012Metric", mpn="5,1k 1% 0805",
                   note="Rp de sink USB-C : declare la carte comme consommateur 5 V "
                        "(sans ces 5,1k une source Type-C ne delivre rien).",
                   refdx=4.0, refdy=-2.5, valdx=4.5, valdy=2.5)
        b.label(r, "1", net, 5.0)
        b.gnd(r, "2", 5.0)

    s.text("Blindage du connecteur relie a GND (S1..S4). Si un ronflement 50 Hz apparaissait\n"
           "sur la mesure TC en configuration racks multiples, isoler le blindage par 1 MOhm // 4,7 nF.",
           16.0, 174.0, 1.15)

    # =================================================================
    # BLOC C — OR-ing, chargeur, partage de charge
    # =================================================================
    d11 = b.part("D11", "D", "SS34", 176.0, 30.0,
                 footprint=FP + "D_SMA", mpn="SS34 (40 V / 3 A, SMA)",
                 note="OR-ing : bornier 5 V -> VCHG. Assure aussi l'anti-inversion de "
                      "polarite de l'entree bornier. K (pad 1) = VCHG.",
                 refdy=-4.5, valdy=4.5)
    b.label(d11, "1", "VCHG", 6.0)
    b.label(d11, "2", "V5EXT", 6.0)

    d12 = b.part("D12", "D", "SS34", 176.0, 42.0,
                 footprint=FP + "D_SMA", mpn="SS34 (40 V / 3 A, SMA)",
                 note="OR-ing : VBUS de l'USB-C -> VCHG. K (pad 1) = VCHG. "
                      "Vf ~0,35 V a 250 mA -> VCHG ~4,65 V, soit > VBAT + 50 mV "
                      "(seuil d'inhibition du MCP73831).",
                 refdy=-4.5, valdy=4.5)
    b.label(d12, "1", "VCHG", 6.0)
    b.label(d12, "2", "VBUS_USB", 6.0)

    u3 = b.part("U3", "MCP73831", "MCP73831T-2ACI/OT", 205.0, 62.0,
                footprint=FP + "SOT-23-5", mpn="Microchip MCP73831T-2ACI/OT",
                note="Chargeur Li-ion 1S 4,2 V. Brochage VERIFIE : 1=STAT 2=VSS 3=VBAT "
                     "4=VDD 5=PROG. I_charge = 1000/R_PROG. R14 = 4,02k -> 249 mA "
                     "(cf. bilan thermique en commentaire de netlist_v8.py). "
                     "POSER UN PLAN DE CUIVRE SOUS L'EMPREINTE (dissipation).",
                refdx=-9.0, refdy=-12.0, valdx=-9.0, valdy=12.0)
    b.label(u3, "4", "VCHG", 6.0)
    b.label(u3, "3", "VBAT", 6.0)
    b.label(u3, "1", "STAT_N", 6.0)
    b.gnd(u3, "2", 5.0)
    b.label(u3, "5", "Net-(R14-Pad1)", 6.0)

    r14 = b.part("R14", "R", "4.02K/1%", 176.0, 76.0,
                 footprint=FP + "R_0805_2012Metric", mpn="4,02k 1% 0805",
                 note="R_PROG : fixe le courant de charge a 1000/4020 = 249 mA. "
                      "Mettre 2k (500 mA) uniquement si l'accu depasse 2500 mAh ET "
                      "que l'on accepte la regulation thermique du SOT-23-5.",
                 refdx=4.0, refdy=-2.5, valdx=4.5, valdy=2.5)
    b.label(r14, "1", "Net-(R14-Pad1)", 5.0)
    b.gnd(r14, "2", 5.0)

    for ref, net, x in (("C15", "VCHG", 232.0), ("C16", "VBAT", 248.0)):
        c = b.part(ref, "C", "4.7uF/16V", x, 42.0,
                   footprint=FP + "C_0805_2012Metric", mpn="X5R 16V 0805",
                   note=f"Decouplage {net} preconise par la datasheet MCP73831.",
                   refdx=3.5, refdy=-3.0, valdx=3.5, valdy=3.0)
        b.label(c, "1", net, 5.0)
        b.gnd(c, "2", 5.0)

    r15 = b.part("R15", "R", "1K", 266.0, 34.0,
                 footprint=FP + "R_0805_2012Metric", mpn="1k 0805",
                 note="Limitation de la LED CHARGE (~2 mA).",
                 refdx=4.0, refdy=-2.5, valdx=4.5, valdy=2.5)
    b.label(r15, "1", "VCHG", 5.0)
    d3 = b.part("D3", "LED", "ORANGE_CHG", 266.0, 46.0, angle=90,
                footprint=FP + "LED_0805_2012Metric", mpn="LTST-C170KFKT (ambre)",
                note="LED CHARGE : allumee pendant la charge (STAT en drain ouvert), "
                     "eteinte quand l'accu est plein ou en l'absence de source.",
                refdx=-6.0, refdy=-2.0, valdx=-6.0, valdy=2.5)
    b.series(r15, "2", d3, "2")
    b.label(d3, "1", "STAT_N", 5.0)

    j12 = b.part("J12", "Screw_Terminal_01x02", "BATT_1S_JST", 190.0, 100.0,
                 footprint=FP + "JST_PH_S2B",
                 mpn="JST S2B-PH-K-S + accu Li-ion 1S PROTEGE (PCM) >= 1000 mAh",
                 note="Batterie EXTERNE a la carte : 1 = BAT+, 2 = GND. "
                      "ACCU AVEC CIRCUIT DE PROTECTION (PCM) OBLIGATOIRE : c'est lui qui "
                      "assure la protection contre l'inversion, la sous-tension et le "
                      "court-circuit cote accu.",
                 refdy=-8.0, valdy=8.0)
    b.label(j12, "1", "VBAT", 6.0)
    b.gnd(j12, "2", 8.0)
    b.flag(172.0, 110.0, net="VBAT")

    q2 = b.part("Q2", "Q_PMOS_GSD", "AO3401A", 228.0, 100.0,
                footprint="Package_TO_SOT_SMD:SOT-23", mpn="AO3401A (P, -30 V / -4 A)",
                note="PARTAGE DE CHARGE. S = SYS, D = VBAT : la diode intrinseque "
                     "(D->S) laisse l'accu alimenter SYS mais interdit toute charge "
                     "incontrolee de l'accu par SYS. Source presente -> grille a VCHG "
                     "-> Q2 bloque (systeme sur VCHG via D13, l'accu charge tranquillement) ; "
                     "source absente -> grille a GND par R16 -> Q2 passant (accu -> SYS "
                     "sans chute de diode, bascule sans coupure).",
                refdx=7.0, refdy=-3.0, valdx=7.0, valdy=3.5)
    b.label(q2, "1", "VCHG_G", 6.0)
    b.label(q2, "2", "SYS", 6.0)
    b.label(q2, "3", "VBAT", 6.0)

    r16 = b.part("R16", "R", "100K", 248.0, 104.0,
                 footprint=FP + "R_0805_2012Metric", mpn="100k 0805",
                 note="Rappel de grille de Q2 vers GND : l'accu alimente SYS des que "
                      "VCHG disparait.",
                 refdx=4.0, refdy=-2.5, valdx=4.5, valdy=2.5)
    b.label(r16, "1", "VCHG_G", 5.0)
    b.gnd(r16, "2", 5.0)

    r21 = b.part("R21", "R", "0R", 264.0, 100.0, angle=90,
                 footprint=FP + "R_0805_2012Metric", mpn="0R 0805",
                 note="Liaison VCHG -> grille de Q2. Laissee en 0 Ohm montable : permet "
                      "d'isoler ou de temporiser la logique de partage sans retoucher le PCB.",
                 refdx=-1.5, refdy=-4.0, valdx=5.0, valdy=-4.0)
    b.label(r21, "1", "VCHG_G", 5.0)
    b.label(r21, "2", "VCHG", 5.0)

    d13 = b.part("D13", "D", "SS34", 214.0, 84.0,
                 footprint=FP + "D_SMA", mpn="SS34 (40 V / 3 A, SMA)",
                 note="VCHG -> SYS : le systeme reste alimente PENDANT la charge "
                      "(exigence du cahier des charges). K (pad 1) = SYS.",
                 refdy=-4.5, valdy=4.5)
    b.label(d13, "1", "SYS", 6.0)
    b.label(d13, "2", "VCHG", 6.0)
    b.flag(196.0, 76.0, net="SYS")

    tp4 = b.part("TP4", "TestPoint", "TP_SYS", 272.0, 76.0, hide_value=True, in_bom="no",
                 footprint=FP + "TestPoint_Pad_D1.5mm",
                 note="Point de test SYS (sortie du power-path).", refdy=-5.5, valdy=5.5)
    b.label(tp4, "1", "SYS", 4.0)
    tp5 = b.part("TP5", "TestPoint", "TP_VBAT", 282.0, 76.0, hide_value=True, in_bom="no",
                 footprint=FP + "TestPoint_Pad_D1.5mm",
                 note="Point de test VBAT (tension accu).", refdy=-5.5, valdy=5.5)
    b.label(tp5, "1", "VBAT", 4.0)

    s.text("Source presente (bornier OU USB-C) : le systeme tourne sur la source ET l'accu charge (249 mA).\n"
           "Source absente : bascule automatique et sans coupure sur l'accu (Q2).\n"
           "LED CHG allumee = charge en cours ; eteinte = accu plein ou aucune source.",
           150.0, 118.0, 1.15)

    # =================================================================
    # BLOC D — interrupteur ON-ON + boost
    # =================================================================
    r22 = b.part("R22", "R", "10K", 164.0, 146.0,
                 footprint=FP + "R_0805_2012Metric", mpn="10k 0805",
                 note="Limitation de la voie MARCHE de SW1 : interdit tout court-circuit "
                      "SYS -> GND pendant le basculement du contact, et rend la commande "
                      "insensible a la resistance de contact.",
                 refdx=4.0, refdy=-2.5, valdx=4.5, valdy=2.5)
    b.label(r22, "1", "SYS", 5.0)
    b.label(r22, "2", "SW1_A", 5.0)

    sw1 = b.part("SW1", "SW_SPDT", "ON/OFF", 190.0, 150.0,
                 footprint=FP + "SW_Toggle_SPDT_RS734-7066",
                 mpn="RS PRO 734-7066 (SPDT On-On 5 A, modele 1MS1/Q1111, pas 4,70)",
                 note="MARCHE/ARRET du systeme, agit sur EN du boost. ATTENTION datasheet : "
                      "modele 1MS1 = ON-ON, il n'existe PAS de position ouverte -> la 3e "
                      "voie (broche 3) est cablee A LA MASSE pour obtenir un ARRET franc. "
                      "Broche 2 = COMMUN. Contact en circuit sec (uA) -> preferer la version "
                      "a contacts dores. Arret + source branchee = charge de l'accu seule.",
                 refdy=-7.0, valdy=7.0)
    b.label(sw1, "1", "SW1_A", 5.0)
    b.label(sw1, "2", "EN_BOOST", 5.0)
    b.gnd(sw1, "3", 5.0)

    r17 = b.part("R17", "R", "100K", 212.0, 146.0,
                 footprint=FP + "R_0805_2012Metric", mpn="100k 0805",
                 note="Rappel de EN vers GND : boost a l'arret si SW1 n'est pas monte ou "
                      "pendant le temps mort du contact.",
                 refdx=4.0, refdy=-2.5, valdx=4.5, valdy=2.5)
    b.label(r17, "1", "EN_BOOST", 5.0)
    b.gnd(r17, "2", 5.0)

    u4 = b.part("U4", "TPS61023", "TPS61023DRLR", 200.0, 176.0,
                footprint=FP + "SOT-563", mpn="TI TPS61023DRLR",
                note="Boost synchrone SYS -> 5,44 V. Brochage VERIFIE : 1=FB 2=EN 3=VIN "
                     "4=GND 5=SW 6=VOUT. Datasheet : 'True disconnection between input and "
                     "output during shutdown' -> EN bas = sortie reellement isolee, d'ou "
                     "l'interrupteur sur EN plutot qu'en coupure du rail SYS.",
                refdx=-9.0, refdy=-12.0, valdx=-9.0, valdy=12.0)
    b.label(u4, "3", "SYS", 6.0)
    b.label(u4, "2", "EN_BOOST", 6.0)
    b.label(u4, "5", "SW_BOOST", 6.0)
    b.label(u4, "6", "V5BST", 6.0)
    b.label(u4, "1", "FB_BOOST", 6.0)
    b.gnd(u4, "4", 5.0)

    l3 = b.part("L3", "L", "1uH", 232.0, 140.0,
                footprint=FP + "L_4040", mpn="XGL4020-102ME (1 uH, Isat 5,5 A)",
                note="Inductance du boost (valeur datasheet/EVM TI). La boucle "
                     "SYS -> L3 -> SW -> C18/C19 doit etre la plus courte du PCB.",
                refdx=4.0, refdy=-3.0, valdx=4.5, valdy=3.0)
    b.label(l3, "1", "SYS", 5.0)
    b.label(l3, "2", "SW_BOOST", 5.0)

    c17 = b.part("C17", "C", "22uF/25V", 248.0, 140.0,
                 footprint=FP + "C_1210_3225Metric", mpn="X5R 25V 1210",
                 note="Decouplage d'entree du boost (broche VIN).",
                 refdx=3.5, refdy=-3.0, valdx=3.5, valdy=3.0)
    b.label(c17, "1", "SYS", 5.0)
    b.gnd(c17, "2", 5.0)

    r18 = b.part("R18", "R", "806K/1%", 232.0, 176.0,
                 footprint=FP + "R_0805_2012Metric", mpn="806k 1% 0805 (ERA-6AEB8063V)",
                 note="Diviseur FB, branche haute. Vout = 0,6 x (1 + 806/100) = 5,44 V, "
                      "soit ~5,05 V sur le rail +5V apres D14.",
                 refdx=4.0, refdy=-2.5, valdx=4.5, valdy=2.5)
    b.label(r18, "1", "V5BST", 5.0)
    b.label(r18, "2", "FB_BOOST", 5.0)
    r19 = b.part("R19", "R", "100K/1%", 248.0, 176.0,
                 footprint=FP + "R_0805_2012Metric", mpn="100k 1% 0805 (ERA-6AEB104V)",
                 note="Diviseur FB, branche basse (<= 300k impose par la datasheet TI).",
                 refdx=4.0, refdy=-2.5, valdx=4.5, valdy=2.5)
    b.label(r19, "1", "FB_BOOST", 5.0)
    b.gnd(r19, "2", 5.0)

    for ref, x in (("C18", 264.0), ("C19", 278.0)):
        c = b.part(ref, "C", "22uF/25V", x, 140.0,
                   footprint=FP + "C_1210_3225Metric", mpn="X5R 25V 1210",
                   note="Sortie du boost : 2 x 22 uF au plus pres de VOUT (app note TI).",
                   refdx=3.5, refdy=-3.0, valdx=3.5, valdy=3.0)
        b.label(c, "1", "V5BST", 5.0)
        b.gnd(c, "2", 5.0)

    d14 = b.part("D14", "D", "SS34", 200.0, 194.0,
                 footprint=FP + "D_SMA", mpn="SS34 (40 V / 3 A, SMA)",
                 note="V5BST -> rail +5V. Bloque le retour de courant quand l'ESP32 est "
                      "alimente par SON PROPRE USB-C (mode flash/debug). K (pad 1) = +5V.",
                 refdy=-4.5, valdy=4.5)
    b.label(d14, "2", "V5BST", 6.0)
    b.rail(d14, "1", "+5V", 6.0)
    b.flag(184.0, 188.0, rail="+5V")

    c20 = b.part("C20", "C", "220uF/6.3V", 232.0, 194.0,
                 footprint=FP + "CP_Poly_7343", mpn="Polymere alu 220 uF / 6,3 V, 7343 (pad 1 = +)",
                 note="RESERVOIR DU RAIL +5V, place EN AVAL de D14 (change par rapport a la "
                      "V7 ou il etait sur V5BST) : (a) 5,05 V = 80 % de la tenue 6,3 V, contre "
                      "86 % sur V5BST ; (b) il alimente directement les pics WiFi de l'ESP32 "
                      "sans traverser la diode.",
                 refdx=4.0, refdy=-3.5, valdx=4.5, valdy=3.5)
    b.rail(c20, "1", "+5V", 5.0)
    b.gnd(c20, "2", 5.0)

    r20 = b.part("R20", "R", "1K", 262.0, 188.0,
                 footprint=FP + "R_0805_2012Metric", mpn="1k 0805",
                 note="Limitation de la LED PWR (~2 mA).",
                 refdx=4.0, refdy=-2.5, valdx=4.5, valdy=2.5)
    b.rail(r20, "1", "+5V", 5.0)
    d4 = b.part("D4", "LED", "VERTE_PWR", 262.0, 196.0, angle=90,
                footprint=FP + "LED_0805_2012Metric", mpn="LTST-C170GKT (verte)",
                note="Temoin de presence du rail +5V.",
                refdx=-6.0, refdy=-2.0, valdx=-6.0, valdy=2.5)
    b.series(r20, "2", d4, "2")
    b.gnd(d4, "1", 5.0)

    s.text("TROIS MODES, BASCULE AUTOMATIQUE, SANS CONFIGURATION :\n"
           "  1. bornier 5 V : alimente le systeme ET charge l'accu      2. accu 1S : autonome (Q2 -> SYS -> boost)\n"
           "  3. USB-C carte : alimente le systeme ET charge l'accu\n"
           "USB-C de l'ESP32 (flash/debug) : alimente le DevKit seul, D14 bloque tout retour vers le boost.\n"
           "SW1 sur ARRET pendant les longues sessions USB de l'ESP32 (sinon le boost soutient le rail et tire sur l'accu).",
           150.0, 204.0, 1.2)
