#!/usr/bin/env python3
"""NETLIST DE RÉFÉRENCE V4 — source de vérité partagée :
- check_sch_v4.py vérifie que le schéma généré la reproduit exactement ;
- gen_pcb.py l'injecte dans les pads du PCB (la parité est ensuite re-vérifiée par validate_pcb.py).
Nets alim : VRACK_IN -> F1 -> VRACK_F -> D10 -> VBUCK_IN -> buck -> V5DC ==D11==> VCHG
            VBUS_USB ==D12==> VCHG -> MCP73831 -> VBAT ; Q2/D13 -> SYS -> boost -> V5BST ==D14==> +5V
"""

NETS = [
    (1, "GND"), (2, "+3V3"), (3, "+5V"),
    (4, "SPI_SCK"), (5, "SPI_MISO"), (6, "SPI_MOSI"),
    (7, "MAX_CS_N"), (8, "MAX_FLT_N"), (9, "MAX_DRDY_N"),
    (10, "RLY_CTRL"), (11, "RLY_GATE"), (12, "RLY_COIL"),
    (13, "TC_P"), (14, "TC_N"),
    (15, "LED_OK"), (16, "LED_ERR"),
    (17, "Net-(D1-A)"), (18, "Net-(D2-A)"),
    # --- V4 alimentation ---
    (19, "VRACK_IN"), (20, "VRACK_F"), (21, "VBUCK_IN"),
    (22, "SW_BUCK"), (23, "FB_BUCK"), (24, "V5DC"),
    (25, "VBUS_USB"), (26, "USB_CC1"), (27, "USB_CC2"),
    (28, "VCHG"), (29, "VCHG_G"), (30, "VBAT"), (31, "STAT_N"),
    (32, "SYS"), (33, "EN_BOOST"), (34, "SW_BOOST"), (35, "V5BST"), (36, "FB_BOOST"),
    (37, "Net-(C_BST-Pad1)"), (38, "Net-(R14-Pad1)"),
    (39, "Net-(D3-A)"), (40, "Net-(D4-A)"),
]

PADNET = {
    # ===== base V3 inchangée =====
    ("A1", "1"): "+5V", ("A1", "2"): "GND",
    ("A1", "3"): "SPI_MOSI", ("A1", "4"): "SPI_MISO", ("A1", "5"): "SPI_SCK",
    ("A1", "7"): "RLY_CTRL", ("A1", "8"): "LED_OK", ("A1", "9"): "LED_ERR",
    ("A1", "11"): "MAX_DRDY_N", ("A1", "12"): "MAX_FLT_N",
    ("A1", "16"): "+3V3", ("A1", "17"): "GND", ("A1", "18"): "MAX_CS_N",
    ("U1", "1"): "+3V3", ("U1", "3"): "GND",
    ("U1", "4"): "SPI_SCK", ("U1", "5"): "SPI_MISO", ("U1", "6"): "SPI_MOSI",
    ("U1", "7"): "MAX_CS_N", ("U1", "8"): "MAX_FLT_N", ("U1", "9"): "MAX_DRDY_N",
    ("U1", "10"): "TC_P", ("U1", "11"): "TC_N",
    ("J_TC", "1"): "TC_P", ("J_TC", "2"): "TC_N",
    ("J2", "1"): "+5V", ("J2", "2"): "GND", ("J2", "3"): "RLY_COIL",
    ("Q1", "1"): "RLY_GATE", ("Q1", "2"): "GND", ("Q1", "3"): "RLY_COIL",
    ("Rg", "1"): "RLY_CTRL", ("Rg", "2"): "RLY_GATE",
    ("Rgpd", "1"): "RLY_GATE", ("Rgpd", "2"): "GND",
    ("D_RLY", "1"): "+5V", ("D_RLY", "2"): "RLY_COIL",
    ("R_DIR", "1"): "RLY_CTRL", ("R_DIR", "2"): "RLY_COIL",
    ("C1", "1"): "+3V3", ("C1", "2"): "GND",
    ("C2", "1"): "+3V3", ("C2", "2"): "GND",
    ("R1", "1"): "LED_OK", ("R1", "2"): "Net-(D1-A)",
    ("D1", "2"): "Net-(D1-A)", ("D1", "1"): "GND",
    ("R2", "1"): "LED_ERR", ("R2", "2"): "Net-(D2-A)",
    ("D2", "2"): "Net-(D2-A)", ("D2", "1"): "GND",
    ("TP1", "1"): "+3V3", ("TP2", "1"): "GND", ("TP3", "1"): "+5V",
    # ===== V4 : bloc A — rack 24V + buck =====
    ("J10", "1"): "VRACK_IN", ("J10", "2"): "GND",
    ("F1", "1"): "VRACK_IN", ("F1", "2"): "VRACK_F",
    ("D10", "1"): "VBUCK_IN", ("D10", "2"): "VRACK_F",
    ("D_TVS", "1"): "VBUCK_IN", ("D_TVS", "2"): "GND",
    ("C10", "1"): "VBUCK_IN", ("C10", "2"): "GND",
    ("C11", "1"): "VBUCK_IN", ("C11", "2"): "GND",
    ("C12", "1"): "VBUCK_IN", ("C12", "2"): "GND",
    ("U2", "1"): "GND", ("U2", "2"): "SW_BUCK", ("U2", "3"): "VBUCK_IN",
    ("U2", "4"): "FB_BUCK", ("U2", "5"): "VBUCK_IN", ("U2", "6"): "Net-(C_BST-Pad1)",
    ("C_BST", "1"): "Net-(C_BST-Pad1)", ("C_BST", "2"): "SW_BUCK",
    ("L2", "1"): "SW_BUCK", ("L2", "2"): "V5DC",
    ("R10", "1"): "V5DC", ("R10", "2"): "FB_BUCK",
    ("R11", "1"): "FB_BUCK", ("R11", "2"): "GND",
    ("C13", "1"): "V5DC", ("C13", "2"): "GND",
    ("C14", "1"): "V5DC", ("C14", "2"): "GND",
    # ===== V4 : bloc B — USB-C dédié =====
    ("J11", "2"): "VBUS_USB", ("J11", "5"): "VBUS_USB",
    ("J11", "3"): "USB_CC1", ("J11", "4"): "USB_CC2",
    ("J11", "1"): "GND", ("J11", "6"): "GND", ("J11", "S"): "GND",
    ("R12", "1"): "USB_CC1", ("R12", "2"): "GND",
    ("R13", "1"): "USB_CC2", ("R13", "2"): "GND",
    # ===== V4 : bloc C — OR + chargeur + partage de charge =====
    ("D11", "1"): "VCHG", ("D11", "2"): "V5DC",
    ("D12", "1"): "VCHG", ("D12", "2"): "VBUS_USB",
    ("U3", "1"): "STAT_N", ("U3", "2"): "GND", ("U3", "3"): "VBAT",
    ("U3", "4"): "VCHG", ("U3", "5"): "Net-(R14-Pad1)",
    ("R14", "1"): "Net-(R14-Pad1)", ("R14", "2"): "GND",
    ("C15", "1"): "VCHG", ("C15", "2"): "GND",
    ("C16", "1"): "VBAT", ("C16", "2"): "GND",
    ("R15", "1"): "VCHG", ("R15", "2"): "Net-(D3-A)",
    ("D3", "2"): "Net-(D3-A)", ("D3", "1"): "STAT_N",
    ("J12", "1"): "VBAT", ("J12", "2"): "GND",
    ("Q2", "1"): "VCHG_G", ("Q2", "2"): "SYS", ("Q2", "3"): "VBAT",
    ("R16", "1"): "VCHG_G", ("R16", "2"): "GND",
    ("R21", "1"): "VCHG_G", ("R21", "2"): "VCHG",
    ("D13", "1"): "SYS", ("D13", "2"): "VCHG",
    # ===== V4 : bloc D — interrupteur + boost =====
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

# broches volontairement non connectées (marquées no_connect au schéma)
EXPECTED_NC = {
    ("A1", "6"), ("A1", "10"), ("A1", "13"), ("A1", "14"), ("A1", "15"),
    ("A1", "19"), ("A1", "20"), ("A1", "21"), ("A1", "22"), ("A1", "23"),
    ("A1", "24"), ("A1", "25"), ("A1", "26"), ("A1", "27"), ("A1", "28"),
    ("A1", "29"), ("A1", "30"),
    ("U1", "2"),          # 3Vo du module (non utilisé)
    ("SW1", "3"),         # 2e position de l'inverseur
}
