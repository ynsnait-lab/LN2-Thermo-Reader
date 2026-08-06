# Audit fonctionnel V1.9.2 — avant lancement en fabrication

> Le DRC ne vérifie que la **géométrie** : écarts, largeurs, pastilles reliées. Il ne dit rien du
> sens d'une diode, de l'orientation d'un MOSFET, de la justesse d'un diviseur, ni de la capacité
> en courant d'une piste. Ce document couvre ce que le DRC ne voit pas.
> Établi le 5 août 2026, broche par broche, sur le fichier PCB réel.

---

## 1. Topologie — série / dérivation, vérifiée broche par broche

### Chemin d'entrée 5 V

```
J3.1 ─ F1 (série) ─ V5EXT ─┬─ D4 TVS (dérivation vers GND)
                            ├─ C3 22 µF (dérivation)
                            └─ D6 ─► VCHG
J4 (USB-C) ─ VBUS_USB ─────── D7 ─► VCHG
```

| point | attendu | constaté | verdict |
|---|---|---|---|
| F1 polyfuse | **en série** sur l'entrée | `[1]V5EXT_RAW [2]V5EXT` | ✅ |
| D4 TVS | **en dérivation**, cathode au +, anode à GND | `[1]V5EXT [2]GND`, pad 1 = cathode | ✅ |
| D6, D7 | anode côté source, cathode côté VCHG | `[1]VCHG(K) [2]V5EXT / VBUS_USB(A)` | ✅ OR-ing correct |

Les deux sources ne peuvent pas se refouler l'une dans l'autre. ✅

### USB-C — le piège classique du §5

| | |
|---|---|
| R3 | `[1]USB_CC1 [2]GND` |
| R6 | `[1]USB_CC2 [2]GND` |

> **Deux 5,1 kΩ indépendants, un par broche CC, sur deux nets distincts.** C'est exactement ce
> qu'exige le §5 — les relier rendrait la carte alimentable dans un seul sens d'insertion.
> ✅ **Le piège est évité.**

Les quatre broches VBUS (A4, A9, B4, B9) et les six GND sont toutes câblées, coque comprise. ✅

### Partage de charge — le point le plus subtil de la carte

Q1 est un **AO3401A** en SOT-23 : broche 1 = grille, 2 = source, 3 = drain.

| | attendu §5 | constaté |
|---|---|---|
| Grille | VCHG_G | `[1]VCHG_G` ✅ |
| **Source** | **SYS** | `[2]SYS` ✅ |
| **Drain** | **VBAT** | `[3]VBAT` ✅ |

Commande : R15 (0 Ω) amène VCHG sur la grille, R14 (100 kΩ) la rappelle à la masse.

- **Source externe présente** — grille à 4,6 V, source à 4,25 V, donc V_GS = +0,35 V → **PMOS bloqué**.
  L'accu est déconnecté de SYS pendant la charge, et c'est D8 qui alimente le système.
- **Sur batterie seule** — grille tirée à 0 V par R14, source à 3,7 V, V_GS = −3,7 V → **PMOS passant**.
  L'accu alimente SYS.
- **La diode intrinsèque conduit D→S**, donc VBAT→SYS : l'accu peut alimenter même grille non
  commandée, mais **aucun courant ne peut remonter S→D vers la batterie**. Pas de charge
  incontrôlée.

> ✅ **Le sens est bon.** C'est l'erreur que le §5 signale comme fréquente, et elle n'est pas
> commise. Le basculement est sans coupure.

### Étage de charge

| élément | constaté | verdict |
|---|---|---|
| U3 VDD | **broches 1 ET 2** sur VCHG | ✅ les deux, comme l'exige la datasheet |
| U3 VBAT | **broches 9 ET 10** sur VBAT | ✅ |
| PROG (6) | → R9 4,02 kΩ → GND, **en série** | ✅ I = 1000/4,02k = 249 mA |
| THERM (8) | → J5.1, J5.2 = GND | ✅ NTC entre THERM et VSS, sans résistance additionnelle |
| STAT1/STAT2/PG | tirés à +3V3 par R7/R8/R12 (100 kΩ) | ✅ obligatoire, sorties à drain ouvert |
| D9 (LED CHG) | VCHG → R16 1 kΩ → **anode**, **cathode** sur STAT1 | ✅ sens correct, STAT1 tire le courant |
| C5 4,7 µF | dérivation sur VCHG | ✅ ≥ 4,7 µF exigés par la datasheet |
| C6 4,7 µF | dérivation sur VBAT | ✅ |

### Barrière batterie

```
J1 ──┬── VBAT_RAW ── F2 (série) ── VBAT ──┬── U3 (9,10)
J6 ──┘                                     ├── Q1 drain
                                           ├── C6
                                           └── TP2
```

J1 et J6 sont **en parallèle** sur VBAT_RAW — d'où l'avertissement « ne jamais brancher deux
accus ». F2 est **en série**, donc Q1, U3, C6 et TP2 sont tous protégés en aval. ✅ Conforme au §13.8.

### Élévateur

| | constaté | calcul |
|---|---|---|
| L1 | entre `SYS` et `SW_BOOST` | ✅ position correcte |
| Diviseur FB | R4 806 k de **V5BST vers FB**, R5 100 k de **FB vers GND** | V5BST = 0,595 × 9,06 = **5,39 V** ✅ |
| Diviseur EN | R10 10 k de **SYS vers EN**, R11 100 k de **EN vers GND** | EN = 0,909 × SYS ✅ |
| C7 22 µF | dérivation sur SYS (entrée) | ✅ |
| C8 + C9 | **en parallèle** sur V5BST (sortie), 44 µF | ✅ conforme à l'application type |
| D3 | anode sur V5BST, **cathode sur +5V** | ✅ bloque le refoulement de l'USB de l'ESP32 |
| C4 220 µF | dérivation sur +5V, à 5,1 mm de A1.VIN | ✅ réservoir au pied du module |

### LED

| | chaîne | verdict |
|---|---|---|
| D1 ROUGE | IO33 → R1 330 Ω → anode → cathode → GND | ✅ |
| D2 VERT | IO25 → R2 330 Ω → anode → cathode → GND | ✅ (voir §4, luminosité) |
| D5 PWR | +5V → R13 1 kΩ → anode → cathode → GND | ✅ |

Toutes en série avec leur résistance, cathode à la masse. Aucune inversion.

### Mesure thermocouple

`J_TC1` et `J2` sont **en parallèle** sur TC_P / TC_N. U1 n'a **aucune pastille TC** sur le PCB :
le signal part de J2 par deux fils torsadés vers le bornier du module. ✅ Conforme à l'architecture
du §3 — la soudure froide reste aux contacts de J_TC1.

---

## 2. Capacité en courant des pistes

IPC-2221, cuivre 35 µm, couche externe, échauffement 10 °C.

| net | largeur min | admissible | besoin réel | marge |
|---|---|---|---|---|
| VBAT | 0,50 mm | ~2,0 A | 1,0 A crête Wi-Fi | **2×** |
| VBAT_RAW | 0,50 mm | ~2,0 A | idem | **2×** |
| +5V | 0,50 mm | ~2,0 A | 0,105 A | 19× |
| SYS | 0,40 mm | ~1,6 A | 0,85 A max documenté | 1,9× |
| VCHG | 0,40 mm | ~1,6 A | 0,249 A + conso | ~5× |
| V5EXT, V5EXT_RAW, VBUS_USB | 0,40 mm | ~1,6 A | 0,85 A | 1,9× |
| V5BST | 0,40 mm | ~1,6 A | 0,105 A | 15× |
| +3V3 | 0,40 mm | ~1,6 A | ~0,05 A | 30× |
| SW_BOOST | 0,20 mm | ~0,9 A | 0,4 A efficace | 2,2× |

> **Aucune piste sous-dimensionnée.** Le cas le plus tendu est VBAT en défaut : F2 déclenche à
> 2,2 A, la piste tient 2,0 A en continu. Elle chaufferait quelques secondes le temps du
> déclenchement, sans se détruire. C'est le comportement voulu.

---

## 3. Qualité du routage

### Boucle de commutation de l'élévateur — le point le plus sensible

| | mesure | commentaire |
|---|---|---|
| U2.SW → L1 | **4,50 mm** | un peu long ; l'idéal serait 2–3 mm |
| U2.VOUT → C8 | 3,05 mm | bon |
| U2.GND → C8.GND | 3,02 mm | bon |
| U2.VIN → C7 | 2,35 mm | bon |

La boucle de sortie fait environ 6 mm de périmètre : correct. Le nœud SW à 4,5 mm est le point
perfectible, mais **les deux plans de masse internes réduisent fortement la surface de boucle**
— le retour circule directement sous la piste. À 1 MHz, ça passe.

### Isolement du front-end thermocouple

| | distance |
|---|---|
| TC_P / TC_N ↔ **SW_BOOST** | **30,7 à 36,3 mm** |
| TC_P / TC_N ↔ V5BST | 26,9 à 31,5 mm |
| TC_P / TC_N ↔ VCHG | 6,3 à 10,4 mm *(rail continu, sans commutation)* |

> ✅ **Le seul nœud vraiment bruyant de la carte est à plus de 30 mm de la paire thermocouple.**
> C'était mon inquiétude principale sur une carte qui mesure 41 µV par degré. Elle est levée.

L'écartement de la paire TC_P/TC_N varie de 3,5 à 11,5 mm — large pour une paire différentielle,
mais sans conséquence ici : le signal est continu, le MAX31856 filtre le 50 Hz, et le couplage
magnétique induit reste au niveau du nanovolt.

### Découplage

| | mesure | règle §13.10 |
|---|---|---|
| C5 → U3 VDD | **6,0 / 6,3 mm** | ⚠️ > 5 mm |
| C6 → U3 VBAT | **7,0 / 7,5 mm** | ⚠️ > 5 mm |
| C2 → U1 (+3V3) | 2,9 mm | ✅ |
| C1 → U1 (+3V3) | 5,7 mm | ✅ acceptable |
| C4 → A1 VIN | 5,1 mm | ✅ |

> **C5 et C6 sortent de la règle des 5 mm que tu t'étais fixée**, mais ce n'est pas dangereux :
> le MCP73833 est un chargeur **linéaire** à 249 mA, sans front de commutation rapide. Sur un
> 4 couches à plans pleins, 7 mm de piste représentent environ 5 nH — la résonance avec 4,7 µF
> tombe vers 1 MHz, très au-dessus de la bande passante de la boucle de régulation du chargeur.
> **Aucun effet attendu.** Si la règle avait porté sur un convertisseur à découpage, ce serait
> une autre affaire.

---

## 4. Ce que je considère comme les vrais risques restants

| # | sujet | gravité | traitement |
|---|---|---|---|
| 1 | **J4 USB-C** — JLCPCB le classe *Global Sourcing*, boîtier annoncé « SMD » alors que l'empreinte est traversante | 🔴 à vérifier | ouvrir la fiche avant de payer |
| 2 | **Marge OVP de l'élévateur** — V5BST typique 5,39 V, protection à 5,5 V **minimum**. 110 mV de marge nominale | 🟠 à mesurer | mesurer TP5 au banc ; si > 5,45 V, R4 806 k → 787 k |
| 3 | **LED verte D2** — Vf 2,6–3,1 V sur GPIO 3,3 V à travers 330 Ω → 1,4 mA typique | 🟡 cosmétique | si trop discrète, R2 → 150 Ω au fer |
| 4 | **Inversion batterie sur J5** — le bornier NTC est de la même famille que J1 | 🟠 procédural | **sérigraphier `NTC`** ; c'est la seule barrière |
| 5 | **Wi-Fi en boîtier métallique** — point ouvert depuis la V4, non tranché | 🟡 hors carte | conditionne le DevKit à acheter (WROOM-32U + antenne SMA) |

---

## 5. Verdict

> **Oui, je pense que cette carte va fonctionner.**

La topologie est **juste sur tous les blocs** : le OR-ing des sources, l'orientation du MOSFET de
partage de charge, le sens des quatre Schottky, les deux Rd indépendantes de l'USB-C, les deux
diviseurs, le câblage de la NTC, les tirages des sorties d'état, et la position de F2. J'ai
recoupé chaque point avec ta documentation et avec les datasheets — je n'ai trouvé **aucune
erreur de topologie**.

Les courants passent partout avec au minimum un facteur 2 de marge. Le routage est propre : la
boucle de commutation est correcte, et surtout le nœud de découpage est à plus de 30 mm du
front-end thermocouple, ce qui était le risque majeur d'une carte qui mesure des microvolts à
côté d'un convertisseur.

**Ce qui reste ne relève plus de la conception mais de la vérification** : confirmer le boîtier
de J4, mesurer V5BST au banc, et sérigraphier `NTC` sur J5.

Aucune première carte n'est garantie. Mais je ne vois rien, dans ce que je peux vérifier sur
fichier, qui l'empêcherait de démarrer.

---

*Audit établi le 5 août 2026 sur `LN2_Thermo.V1.9.2.kicad_pcb`. Il complète le DRC, il ne le
remplace pas.*
