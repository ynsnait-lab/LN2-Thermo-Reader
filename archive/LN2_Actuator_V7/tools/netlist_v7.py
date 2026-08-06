#!/usr/bin/env python3
"""NETLIST V7 — « lecteur de thermocouple », ultra-simplifiée.

Dérivée directement de la V4 (netlist_v5), DÉBARRASSÉE de :
  - tout l'étage buck 24 V (U2, L2, C10-C12, C14, C_BST, R10, R11, D10, D_TVS, F1, J10) ;
  - tout l'étage relais/actionneur (J2, Q1, Rg, Rgpd, R_DIR, D_RLY + nets RLY_*).

Ajouts / changements :
  - l'entrée d'alimentation externe n'est plus 24 V mais 5 V : bornier J13 (V5EXT)
    avec condensateur de réservoir C13 (22 µF) et diode d'OR-ing D11 (V5EXT -> VCHG) ;
  - net V5DC (sortie buck) renommé V5EXT (entrée 5 V directe).

CONSERVÉ (base V4) :
  ESP32 (A1) + MAX31856 (U1) + jack thermocouple (J_TC) ;
  triple alim : USB-C (J11) / 5 V externe (J13) / batterie 1S (J12) ;
  charge Li-ion MCP73831 (U3) + partage de charge (Q2) + boost 5 V (U4/TPS61023) ;
  interrupteur (SW1) et sa logique EN, LEDs OK/ERR/CHG/PWR, points de test.

Architecture d'alim :  VCHG = OR(V5EXT, VBUS_USB)  ->  MCP73831 -> VBAT
                       SYS  = OR(VCHG via D13, VBAT via Q2)  ->  boost -> +5V
                       +3V3 : régulateur de la carte ESP32 (pour le MAX).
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
]

PADNET = {
    # ===== ESP32 =====
    ("A1", "1"): "+5V", ("A1", "2"): "GND",
    ("A1", "3"): "SPI_MOSI", ("A1", "4"): "SPI_MISO", ("A1", "5"): "SPI_SCK",
    ("A1", "8"): "LED_OK", ("A1", "9"): "LED_ERR",
    ("A1", "11"): "MAX_DRDY_N", ("A1", "12"): "MAX_FLT_N",
    ("A1", "16"): "+3V3", ("A1", "17"): "GND", ("A1", "18"): "MAX_CS_N",
    # ===== MAX31856 (module) =====
    ("U1", "1"): "+3V3", ("U1", "3"): "GND",
    ("U1", "4"): "SPI_SCK", ("U1", "5"): "SPI_MISO", ("U1", "6"): "SPI_MOSI",
    ("U1", "7"): "MAX_CS_N", ("U1", "8"): "MAX_FLT_N", ("U1", "9"): "MAX_DRDY_N",
    ("U1", "10"): "TC_P", ("U1", "11"): "TC_N",
    ("J_TC", "1"): "TC_P", ("J_TC", "2"): "TC_N",
    ("C1", "1"): "+3V3", ("C1", "2"): "GND",
    ("C2", "1"): "+3V3", ("C2", "2"): "GND",
    # ===== LEDs OK / ERR =====
    ("R1", "1"): "LED_OK", ("R1", "2"): "Net-(D1-A)",
    ("D1", "2"): "Net-(D1-A)", ("D1", "1"): "GND",
    ("R2", "1"): "LED_ERR", ("R2", "2"): "Net-(D2-A)",
    ("D2", "2"): "Net-(D2-A)", ("D2", "1"): "GND",
    ("TP1", "1"): "+3V3", ("TP2", "1"): "GND", ("TP3", "1"): "+5V",
    # ===== USB-C (6 br power-only : GND / CC1 / VBUS / CC2 / VBUS / GND) =====
    ("J11", "2"): "VBUS_USB", ("J11", "4"): "VBUS_USB",
    ("J11", "3"): "USB_CC1", ("J11", "5"): "USB_CC2",
    ("J11", "1"): "GND", ("J11", "6"): "GND", ("J11", "S"): "GND",
    ("R12", "1"): "USB_CC1", ("R12", "2"): "GND",
    ("R13", "1"): "USB_CC2", ("R13", "2"): "GND",
    # ===== entrée 5 V externe (bornier J13) =====
    ("J13", "1"): "V5EXT", ("J13", "2"): "GND",
    ("C13", "1"): "V5EXT", ("C13", "2"): "GND",
    # ===== OR-ing des sources vers VCHG =====
    ("D11", "1"): "VCHG", ("D11", "2"): "V5EXT",
    ("D12", "1"): "VCHG", ("D12", "2"): "VBUS_USB",
    # ===== charge Li-ion MCP73831 =====
    ("U3", "1"): "STAT_N", ("U3", "2"): "GND", ("U3", "3"): "VBAT",
    ("U3", "4"): "VCHG", ("U3", "5"): "Net-(R14-Pad1)",
    ("R14", "1"): "Net-(R14-Pad1)", ("R14", "2"): "GND",
    ("C15", "1"): "VCHG", ("C15", "2"): "GND",
    ("C16", "1"): "VBAT", ("C16", "2"): "GND",
    ("R15", "1"): "VCHG", ("R15", "2"): "Net-(D3-A)",
    ("D3", "2"): "Net-(D3-A)", ("D3", "1"): "STAT_N",
    ("J12", "1"): "VBAT", ("J12", "2"): "GND",
    # ===== partage de charge (PMOS) =====
    ("Q2", "1"): "VCHG_G", ("Q2", "2"): "SYS", ("Q2", "3"): "VBAT",
    ("R16", "1"): "VCHG_G", ("R16", "2"): "GND",
    ("R21", "1"): "VCHG_G", ("R21", "2"): "VCHG",
    ("D13", "1"): "SYS", ("D13", "2"): "VCHG",
    # ===== interrupteur + boost 5 V =====
    ("SW1", "1"): "SYS", ("SW1", "2"): "EN_BOOST",
    ("R17", "1"): "EN_BOOST", ("R17", "2"): "GND",
    ("U4", "1"): "FB_BOOST", ("U4", "2"): "EN_BOOST", ("U4", "3"): "SYS",
    ("U4", "4"): "GND", ("U4", "5"): "SW_BOOST", ("U4", "6"): "V5BST",
    ("L3", "1"): "SYS", ("L3", "2"): "SW_BOOST",
    ("C17", "1"): "SYS", ("C17", "2"): "GND",
    ("R18", "1"): "V5BST", ("R18", "2"): "FB_BOOST",
    ("R19", "1"): "FB_BOOST", ("R19", "2"): "GND",
    ("C18", "1"): "V5BST", ("C18", "2"): "GND",
    ("C19", "1"): "V5BST", ("C19", "2"): "GND",
    ("C20", "1"): "V5BST", ("C20", "2"): "GND",
    ("D14", "1"): "+5V", ("D14", "2"): "V5BST",
    ("R20", "1"): "+5V", ("R20", "2"): "Net-(D4-A)",
    ("D4", "2"): "Net-(D4-A)", ("D4", "1"): "GND",
    ("TP4", "1"): "SYS", ("TP5", "1"): "VBAT",
}

# broches volontairement non connectées (no_connect au schéma)
EXPECTED_NC = {
    ("A1", "6"), ("A1", "7"), ("A1", "10"), ("A1", "13"), ("A1", "14"), ("A1", "15"),
    ("A1", "19"), ("A1", "20"), ("A1", "21"), ("A1", "22"), ("A1", "23"),
    ("A1", "24"), ("A1", "25"), ("A1", "26"), ("A1", "27"), ("A1", "28"),
    ("A1", "29"), ("A1", "30"),
    ("U1", "2"),
    ("SW1", "3"),
}

if __name__ == "__main__":
    refs = sorted({r for r, _ in PADNET})
    print(f"{len(NETS)} nets, {len(refs)} composants nettés, {len(PADNET)} pads")
    print("composants:", ", ".join(refs))
