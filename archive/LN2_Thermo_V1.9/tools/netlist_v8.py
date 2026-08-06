#!/usr/bin/env python3
"""NETLIST V8 — « lecteur de thermocouple » ESRF Sample Environment.

Base = V7 (tools/netlist_v7.py), avec les évolutions demandées et les
corrections issues de la revue de schéma / des datasheets fournies.

=====================================================================
DELTA V7 -> V8
=====================================================================
1. EMBASE THERMOCOUPLE (demande n°3 du cahier des charges)
   J_TC : bornier à vis Phoenix MKDS-1,5-2  ->  EMBASE Omega PCC-SMP-K-5
   (empreinte SnapEDA vérifiée, reprise de la V4, modèle STEP inclus).
   pad 1 = P = T+ = TC_P ; pad 2 = N = T- = TC_N ; S1/S2 = fixations
   métallisées SANS net (mécanique seule).

2. USB-C DÉDIÉ CONFORME À LA PIÈCE ACHETÉE
   J11 : gabarit 6 br "power only"  ->  USB_C_USBTC127 (24 br, CIE
   USBTC127 / RS 895-0556, empreinte tracée sur la datasheet fournie).
   Datasheet : VBUS 5 A / GND 1,25 A PAR BROCHE  -> les 4 VBUS et les
   4 GND sont câblés en parallèle (et non 2 comme en V7).
   Paires SuperSpeed et D+/D- volontairement non connectées (alim seule).

3. PROTECTION DE L'ENTRÉE 5 V EXTERNE (retour d'un acquis V4)
   La V4 protégeait son entrée rack (F1 polyfuse + D_TVS) ; la V7 avait
   tout supprimé. V8 rétablit sur le bornier 5 V :
     J13.1 = V5EXT_RAW -> F1 (polyfuse 1,1 A / 33 V) -> V5EXT
     D5 = TVS SMAJ5.0A de V5EXT vers GND (écrêtage + crowbar : sur
     surtension entretenue la TVS conduit et F1 déclenche).
   D11 assure déjà l'anti-inversion de polarité.

4. COURANT DE CHARGE RAMENÉ À 250 mA (thermique du SOT-23-5)
   R14 : 2k (500 mA) -> 4,02k (249 mA).  I_REG = 1000/R_PROG.
   Justification : P_U3 = (V_VCHG - V_BAT) x I_chg. Avec VCHG = 5 - 0,4
   (D12) = 4,6 V et un accu à plat (3,0 V) : 0,5 A -> 0,8 W dans un
   SOT-23-5 (theta_JA ~ 250 °C/W) = intenable, l'IC part en régulation
   thermique. À 250 mA -> 0,4 W au pire, 0,1 W en fin de charge.

5. RÉSERVOIR +5 V DÉPLACÉ EN AVAL DE D14
   C20 (220 µF polymère 6,3 V) : V5BST -> +5V.
   Deux raisons : (a) dérating polymère (5,44 V = 86 % de 6,3 V, contre
   5,04 V = 80 % sur le rail +5V) ; (b) le réservoir des pics WiFi est
   ainsi directement sur la broche 5V de l'ESP32, sans traverser D14.
   Les 2 x 22 µF (C18/C19) restent en sortie de boost comme l'exige
   l'app note TI.

6. INTERRUPTEUR : 3e VOIE CÂBLÉE À LA MASSE  <-- datasheet RS 734-7066
   La datasheet fournie donne le modèle 1MS1 / Q1111 : SPDT **ON-ON**,
   sans position OFF, broche 2 = COMMUN. En V7 la voie « arrêt »
   n'aboutissait à rien (broche 3 en l'air) : EN n'était défini que par
   R17. En V8 :
     SW1.1 = SW1_A  (voie MARCHE, alimentée par SYS via R22 = 10k)
     SW1.2 = EN_BOOST (commun)
     SW1.3 = GND    (voie ARRÊT : EN franchement à la masse)
   R22 (10k) interdit tout court-circuit SYS->GND pendant le basculement
   (contact « break before make ») et rend la commande insensible à la
   résistance de contact : même à 10 kOhm de contact dégradé,
   EN = SYS x 100/(100+10+10) >= 0,83 x SYS, très au-dessus du seuil
   0,9 V du TPS61023. R17 (100k) reste le rappel de sécurité.
   NB datasheet : R_contact spécifiée à 100 mA ; ici le contact ne
   véhicule que des µA (circuit sec) -> préférer la version à contacts
   dorés. Le diviseur ci-dessus rend le défaut sans conséquence.

CONSERVÉ DE LA V7 (validé)
   ESP32 DevKit V1 30 br (A1) + module Adafruit MAX31856 (U1), tous deux
   ENFICHABLES ; triple alim USB-C (J11) / 5 V bornier (J13) / accu 1S
   (J12) ; OR-ing D11/D12 -> VCHG ; chargeur MCP73831 (U3) ; partage de
   charge PMOS AO3401A (Q2) + D13 ; boost TPS61023 (U4) -> D14 -> +5V ;
   LED OK/ERR/CHG/PWR ; TP1..TP5.
   SW1 reste sur EN (et non en coupure de SYS) : la datasheet TI du
   TPS61023 garantit « True disconnection between input and output during
   shutdown », donc EN bas = sortie réellement isolée, sans faire passer
   le courant batterie par le contact.

Architecture d'alim :
   VCHG = OR(V5EXT via D11, VBUS_USB via D12)  ->  MCP73831 -> VBAT
   SYS  = OR(VCHG via D13, VBAT via Q2)  ->  [SW1/EN] boost -> V5BST
   +5V  = V5BST via D14   (D14 bloque le retour de l'USB de l'ESP32)
   +3V3 = régulateur embarqué de la carte ESP32 (alimente le MAX31856)
"""

NETS = [
    (1, "GND"), (2, "+3V3"), (3, "+5V"),
    (4, "SPI_SCK"), (5, "SPI_MISO"), (6, "SPI_MOSI"),
    (7, "MAX_CS_N"), (8, "MAX_FLT_N"), (9, "MAX_DRDY_N"),
    (10, "TC_P"), (11, "TC_N"),
    (12, "LED_OK"), (13, "LED_ERR"),
    (14, "Net-(D1-A)"), (15, "Net-(D2-A)"),
    # --- alim ---
    (16, "V5EXT"), (17, "VBUS_USB"), (18, "USB_CC1"), (19, "USB_CC2"),
    (20, "VCHG"), (21, "VCHG_G"), (22, "VBAT"), (23, "STAT_N"),
    (24, "SYS"), (25, "EN_BOOST"), (26, "SW_BOOST"), (27, "V5BST"), (28, "FB_BOOST"),
    (29, "Net-(R14-Pad1)"), (30, "Net-(D3-A)"), (31, "Net-(D4-A)"),
    # --- nouveaux nets V8 ---
    (32, "V5EXT_RAW"),   # amont du polyfuse F1
    (33, "SW1_A"),       # voie MARCHE de l'interrupteur (SYS via R22)
]

PADNET = {
    # ===================== ESP32 DevKit V1 30 broches =====================
    ("A1", "1"): "+5V", ("A1", "2"): "GND",
    ("A1", "3"): "SPI_MOSI", ("A1", "4"): "SPI_MISO", ("A1", "5"): "SPI_SCK",
    ("A1", "8"): "LED_OK", ("A1", "9"): "LED_ERR",
    ("A1", "11"): "MAX_DRDY_N", ("A1", "12"): "MAX_FLT_N",
    ("A1", "16"): "+3V3", ("A1", "17"): "GND", ("A1", "18"): "MAX_CS_N",
    # ===================== module MAX31856 + embase TC =====================
    ("U1", "1"): "+3V3", ("U1", "3"): "GND",
    ("U1", "4"): "SPI_SCK", ("U1", "5"): "SPI_MISO", ("U1", "6"): "SPI_MOSI",
    ("U1", "7"): "MAX_CS_N", ("U1", "8"): "MAX_FLT_N", ("U1", "9"): "MAX_DRDY_N",
    ("U1", "10"): "TC_P", ("U1", "11"): "TC_N",
    # embase Omega PCC-SMP-K-5 : 1 = T+ , 2 = T-  (S1/S2 = fixations, sans net)
    ("J_TC", "1"): "TC_P", ("J_TC", "2"): "TC_N",
    ("C1", "1"): "+3V3", ("C1", "2"): "GND",
    ("C2", "1"): "+3V3", ("C2", "2"): "GND",
    # ===================== LEDs OK / ERR + points de test =====================
    ("R1", "1"): "LED_OK", ("R1", "2"): "Net-(D1-A)",
    ("D1", "2"): "Net-(D1-A)", ("D1", "1"): "GND",
    ("R2", "1"): "LED_ERR", ("R2", "2"): "Net-(D2-A)",
    ("D2", "2"): "Net-(D2-A)", ("D2", "1"): "GND",
    ("TP1", "1"): "+3V3", ("TP2", "1"): "GND", ("TP3", "1"): "+5V",
    # ===================== USB-C 24 br CIE USBTC127 =====================
    # VBUS : 4 contacts en // (5 A admissible) ; GND : 4 contacts (1,25 A/br)
    # VBUS pris sur les 2 contacts TRAVERSANTS B4/B9 (5 A chacun d'apres la
    # datasheet CIE) : les contacts CMS A4/A9 de la rangee avant sont au pas
    # 0,5 mm et ne peuvent pas etre degages a nos regles (0,2 mm de piste /
    # 0,2 mm d'isolement) sans couche signal interne. Le connecteur males
    # relie A4/A9 a B4/B9 en interne : VBUS est donc bien present dans les
    # DEUX sens d'insertion. A5 (CC1) reste cable : lui est indispensable
    # car CC1/CC2 sont precisement asymetriques.
    ("J11", "B4"): "VBUS_USB", ("J11", "B9"): "VBUS_USB",
    ("J11", "A1"): "GND", ("J11", "A12"): "GND",
    ("J11", "B1"): "GND", ("J11", "B12"): "GND",
    ("J11", "A5"): "USB_CC1", ("J11", "B5"): "USB_CC2",
    ("J11", "S1"): "GND", ("J11", "S2"): "GND",
    ("J11", "S3"): "GND", ("J11", "S4"): "GND",
    ("R12", "1"): "USB_CC1", ("R12", "2"): "GND",
    ("R13", "1"): "USB_CC2", ("R13", "2"): "GND",
    # ===================== entrée 5 V externe protégée =====================
    ("J13", "1"): "V5EXT_RAW", ("J13", "2"): "GND",
    ("F1", "1"): "V5EXT_RAW", ("F1", "2"): "V5EXT",
    ("D5", "1"): "V5EXT", ("D5", "2"): "GND",          # TVS : K=+ , A=GND
    ("C13", "1"): "V5EXT", ("C13", "2"): "GND",
    # ===================== OR-ing des sources vers VCHG =====================
    ("D11", "1"): "VCHG", ("D11", "2"): "V5EXT",
    ("D12", "1"): "VCHG", ("D12", "2"): "VBUS_USB",
    # ===================== charge Li-ion 1S MCP73831 =====================
    ("U3", "1"): "STAT_N", ("U3", "2"): "GND", ("U3", "3"): "VBAT",
    ("U3", "4"): "VCHG", ("U3", "5"): "Net-(R14-Pad1)",
    ("R14", "1"): "Net-(R14-Pad1)", ("R14", "2"): "GND",
    ("C15", "1"): "VCHG", ("C15", "2"): "GND",
    ("C16", "1"): "VBAT", ("C16", "2"): "GND",
    ("R15", "1"): "VCHG", ("R15", "2"): "Net-(D3-A)",
    ("D3", "2"): "Net-(D3-A)", ("D3", "1"): "STAT_N",
    ("J12", "1"): "VBAT", ("J12", "2"): "GND",
    # ===================== partage de charge (PMOS) =====================
    ("Q2", "1"): "VCHG_G", ("Q2", "2"): "SYS", ("Q2", "3"): "VBAT",
    ("R16", "1"): "VCHG_G", ("R16", "2"): "GND",
    ("R21", "1"): "VCHG_G", ("R21", "2"): "VCHG",
    ("D13", "1"): "SYS", ("D13", "2"): "VCHG",
    # ===================== interrupteur ON-ON + boost 5 V =====================
    ("R22", "1"): "SYS", ("R22", "2"): "SW1_A",
    ("SW1", "1"): "SW1_A", ("SW1", "2"): "EN_BOOST", ("SW1", "3"): "GND",
    ("R17", "1"): "EN_BOOST", ("R17", "2"): "GND",
    ("U4", "1"): "FB_BOOST", ("U4", "2"): "EN_BOOST", ("U4", "3"): "SYS",
    ("U4", "4"): "GND", ("U4", "5"): "SW_BOOST", ("U4", "6"): "V5BST",
    ("L3", "1"): "SYS", ("L3", "2"): "SW_BOOST",
    ("C17", "1"): "SYS", ("C17", "2"): "GND",
    ("R18", "1"): "V5BST", ("R18", "2"): "FB_BOOST",
    ("R19", "1"): "FB_BOOST", ("R19", "2"): "GND",
    ("C18", "1"): "V5BST", ("C18", "2"): "GND",
    ("C19", "1"): "V5BST", ("C19", "2"): "GND",
    ("D14", "1"): "+5V", ("D14", "2"): "V5BST",
    ("C20", "1"): "+5V", ("C20", "2"): "GND",          # réservoir déplacé en aval de D14
    ("R20", "1"): "+5V", ("R20", "2"): "Net-(D4-A)",
    ("D4", "2"): "Net-(D4-A)", ("D4", "1"): "GND",
    ("TP4", "1"): "SYS", ("TP5", "1"): "VBAT",
}

# ---------------------------------------------------------------------
# Broches volontairement non connectées (no_connect au schéma)
# ---------------------------------------------------------------------
EXPECTED_NC = {
    # ESP32 : GPIO non utilisés
    ("A1", "6"), ("A1", "7"), ("A1", "10"), ("A1", "13"), ("A1", "14"), ("A1", "15"),
    ("A1", "19"), ("A1", "20"), ("A1", "21"), ("A1", "22"), ("A1", "23"),
    ("A1", "24"), ("A1", "25"), ("A1", "26"), ("A1", "27"), ("A1", "28"),
    ("A1", "29"), ("A1", "30"),
    # module MAX31856 : sortie 3Vo non utilisée
    ("U1", "2"),
    # USB-C : paires SuperSpeed + USB2 + SBU inutilisées (alimentation seule)
    ("J11", "A2"), ("J11", "A3"), ("J11", "A4"), ("J11", "A6"), ("J11", "A7"),
    ("J11", "A8"), ("J11", "A9"), ("J11", "A10"), ("J11", "A11"),
    ("J11", "B2"), ("J11", "B3"), ("J11", "B6"), ("J11", "B7"), ("J11", "B8"),
    ("J11", "B10"), ("J11", "B11"),
}

# Pads purement mécaniques : présents sur l'empreinte, absents du symbole.
# Le validateur ne doit pas les compter comme « pad non connecté ».
MECHANICAL_PADS = {
    ("J_TC", "S1"), ("J_TC", "S2"),     # fixations métallisées de l'embase
}

if __name__ == "__main__":
    refs = sorted({r for r, _ in PADNET})
    print(f"{len(NETS)} nets, {len(refs)} composants nettés, {len(PADNET)} pads")
    print("composants :", ", ".join(refs))
