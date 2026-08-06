# LN2 THERMO-READER — Fiche de reprise de contexte

> **À lire en premier dans une nouvelle conversation.**
> Ce fichier contient tout ce qu'il faut savoir pour reprendre le projet sans rien perdre.
> Dernière mise à jour : **4 août 2026**.

> ## ⚠️ CE QUI A CHANGÉ LE 4 AOÛT — À LIRE AVANT TOUT LE RESTE
>
> **1. La V1.9.2 est RÉALISÉE**, plus seulement spécifiée. Schéma, placement, routage : faits.
> Voir le **§14 du document maître**. La carte refuse maintenant de charger hors de +4 à +44 °C,
> par le matériel, sans firmware.
>
> **2. 🔺 LA NTC (RT1) SE COLLE SUR LA CELLULE, PAS SUR LE PCB.** Elle se raccorde par **J5**
> (JST-SH). Posée sur la carte, elle mesurerait la température de la carte et la protection ne
> servirait à rien. Débranchée, la charge est totalement inhibée — c'est voulu, aucun pontage.
>
> **3. TOUTES LES RÉFÉRENCES ONT CHANGÉ.** Réannotation complète. `R14` (4,02 kΩ) est devenu
> **R9**, `R18/R19` sont **R4/R5**, `J12/J14` sont **J6/J1**, `J16` est **J5**, les TP ont tourné.
> **Les §5 et §6 ci-dessous portent les ANCIENS noms.** Table de correspondance complète dans
> `V1.9.2_Correspondance_References.md`.
>
> **4. Le projet KiCad vivant est `LN2_Thermo.V1.9.2/`**, pas `LN2_Thermo.V1.9/`.
>
> **5. La documentation vivante est dans `Dossier Bis/00_Docs/`**, pas dans le `00_Docs/` de
> premier niveau qui est une copie figée au 22 juillet.
>
> **6. Les datasheets sont dans `LN2_Thermo.V1.9.2/Datasheet/`**, avec un index
> `00_INDEX_Datasheets.md` qui consigne chaque vérification faite sur pièce.
>
> **7. 🔺 NE JAMAIS FAIRE CONFIANCE À UNE FICHE DE DISTRIBUTEUR.** Deux erreurs relevées le
> 4 août : RS annonce le TDK `NTCG203EH471JT1` à 10 kΩ alors qu'il fait **470 Ω** — monté, la
> carte n'aurait jamais chargé, sans aucune erreur visible. Et une recherche en ligne attribuait
> au suffixe `A` de la série NTCALUG une valeur de B qui n'est pas la sienne.
> **Seule la table de commande de la datasheet fait foi.**

---

## 1. Qui, quoi, où

**Projet** LN2-ACTUATOR / LN2 THERMO-READER — ESRF, Groupe Sample Environment (Grenoble)
**Auteur** Younes Naït Benali — alternant ESRF, M2 mécatronique/robotique YNOV Bordeaux
**Contexte** Premier projet de CAO électronique. Outil : KiCad 10.0.2 sur MacBook Pro M4.
**Fonction** Carte de lecture de température par thermocouple type K, pour le suivi de niveau
d'azote liquide. Remplace un montage volant (ESP32 + module MAX31856 + fils).

**Ce que la carte fait** : lit un thermocouple K, numérise via un MAX31856, met à disposition
d'un ESP32. S'alimente par bornier 5 V, USB-C ou accu Li-ion, avec bascule sans coupure.

**Ce qu'elle n'est pas** : un actionneur. L'étage relais a été supprimé en V7. IO26 et IO27
restent libres.

### Chemins de travail

| quoi | où |
|---|---|
| **Projet KiCad vivant** | OneDrive → `LN2_Actuator_ESP32_Shield/03_KiCad/LN2_Thermo_V1.9/LN2.Vf/LN2_Thermo.V1.9/` |
| **Documentation** | Dossier ESRF local → `LN2_Actuator_ESP32_Shield/00_Docs/` |
| Gerbers exportés | `.../LN2_Thermo.V1.9/Fabrication/V1.9/` |
| Sorties Fabrication Toolkit | `.../LN2_Thermo.V1.9/production/` |

> OneDrive sert à synchroniser entre le Mac perso et le PC du travail. **Pas de gestion de
> version git** — à mettre en place (accord du tuteur en attente).

### Documents de référence dans `00_Docs/`

| fichier | contenu |
|---|---|
| `Conception_Versioning_et_Justifications_V1.9.1.md` | **le document maître** : historique, justification composant par composant, §13 = spécification V1.9.2 |
| `Plan_Mise_en_Service_V1.9.1.md` | procédure de bring-up en 8 phases, tensions attendues, dépannage, fiche de relevé |
| `REPRISE_Contexte_Complet.md` | ce fichier |
| `BOM_V9_a_completer.csv` | feuille de saisie BOM (historique) |

---

## 2. État exact du projet

### V1.9.1 — validée

```
Format          53,8 × 56,5 mm  (3 040 mm²)  ·  4 couches  ·  1,6 mm  ·  HASL sans plomb
Empilage        F.Cu / GND.Cu / GND2.Cu / B.Cu   (2 plans de masse pleins)
Empreintes      55, dont 22 en face arrière
Pastilles       171
Segments        440   — angles strictement 0 / 45 / 90 / 135°
Vias            270   — dont ~245 en couture de masse
Cuivre routé    ~1 035 mm
Nets            32, tous d'un seul tenant, 0 extrémité en l'air
ERC             0 erreur
DRC             0 violation  (2 avertissements via_dangling volontaires — trous de guidage des TP)
```

### V1.9.2 — RÉALISÉE (4 août 2026)

Protection thermique de charge. Spécification au §13 du document de conception, **réalisation
consignée au §14**.

```
Format          53,8 × 56,5 mm  ·  4 couches  ·  1,6 mm  ·  HASL sans plomb
Empreintes      60, dont 26 en face arrière      Pastilles 188
Nets            36 réels
Segments        553   ·   Vias 240   ·   Cuivre routé ≈ 1 222 mm
DRC             0 pastille non connectée        ERC  0 erreur
U3 ↔ contacts TC   21,0 mm de bord de cuivre  (17,95 mm en V1.9.1)
```

Composants ajoutés : **U3** MCP73833T-AMI/UN (`C627668`) · **RT1** NTC 10 k B3435 *hors carte* ·
**J5** JST-SH (`C160402`) · **F2** polyfuse (`C142747`) · **R7/R8/R12** tirages 100 kΩ vers +3V3.
Nouveau net **`VBAT_RAW`** : J1 et J6 sont en amont de F2.

Sorties d'état : **STAT1→IO26, STAT2→IO27, PG→IO32**. Trois lignes et non deux — sans PG, le
défaut de température est indiscernable du fonctionnement normal sur batterie.

**Approvisionnement tranché le 4 août :**

| pièce | référence | source |
|---|---|---|
| RT1, la NTC | **`NTCALUG01A103F165A`** (à défaut `F161A` = RS `126-300`) | Vishay / RS |
| J_TC1, embase K | **RS `381-7564`** — 5 € contre 60 € pour l'Omega | RS |
| U3, chargeur | `MCP73833T-AMI/UN` | LCSC `C627668` |
| F2, polyfuse | `1812L110/33MR` | LCSC `C142747` |
| J5, connecteur NTC | **bornier Phoenix MKDS 1,5/2-5,08** — les fils AWG#24 s'y vissent sans sertissage | LCSC `C5183929` |

Les six datasheets sont vérifiées point par point dans
`LN2_Thermo.V1.9.2/Datasheet/00_INDEX_Datasheets.md`.

---

## 3. Architecture

```
thermocouple K → J_TC1 (SOUDURE FROIDE ICI) → J15 → 2 fils torsadés → module MAX31856 → SPI → ESP32

J13 (5 V) ─ F1 ─ D5(TVS) ─ V5EXT ─ D11 ─┐
                                         ├─► VCHG ─► U3 (charge) ─► VBAT ─► J12/J14
J11 (USB-C) ──── VBUS_USB ──────── D12 ─┘         │                  │
                                                   └─ D13 ─► SYS ◄─ Q2 ┘
                                                              │
                                          R22/R17 ─► EN ─► U4 (boost 5,44 V)
                                                              │
                                                            D14 ─► +5V ─► A1 (ESP32) ─► +3V3 ─► U1
```

### Matrice de câblage — validée par le tuteur, inchangée depuis la V3

| MAX31856 | ESP32 | net |
|---|---|---|
| SCK | IO14 | SPI_SCK |
| SDO (MISO) | IO12 | SPI_MISO |
| SDI (MOSI) | IO13 | SPI_MOSI |
| CS | IO15 | MAX_CS_N |
| FLT | IO34 | MAX_FLT_N |
| DRDY | IO35 | MAX_DRDY_N |
| VIN | **3V3** | +3V3 |

LED : **OK sur IO25** (A1.8) · **ERR sur IO33** (A1.9)
**IO26 et IO27 libres** → destinés à STAT1/STAT2 du chargeur en V1.9.2

> ⚠ **U1 s'alimente en 3V3, JAMAIS en 5 V.** Les adaptateurs de niveau du module Adafruit se
> référencent sur VIN : en 5 V, MISO renverrait du 5 V sur un GPIO de l'ESP32 et le détruirait.

---

## 4. La contrainte maîtresse — à ne jamais perdre de vue

> **La soudure froide du thermocouple est aux contacts de l'embase J_TC1, PAS dans la puce
> MAX31856.**

Le MAX31856 compense en mesurant **sa propre** température. Type K = **41 µV/°C**, donc :

> **1 °C d'écart entre l'embase et la puce = 1 °C d'erreur de mesure.**

Tout le placement de la carte découle de cette phrase.

### Distances mesurées — contacts TC en (76,7 ; 68,0) et (76,7 ; 76,0)

| composant | dissipation | distance aux contacts |
|---|---|---|
| U4 élévateur | ~0,3 W continu | **44,0 / 39,3 mm** |
| L3 self | pertes cuivre | 41,6 / 36,3 mm |
| Q2 partage de charge | ~20 mW | 34,2 / 30,3 mm |
| **U3 chargeur** | **0,41 W pire cas** | **27,1 / 20,3 mm** ← le plus proche, arbitrage assumé |
| C20 réservoir | ~0,3 mW | 12,9 / 6,3 mm — aucun effet thermique |

**Arbitrage U3 :** il ne dissipe que **pendant la charge**. Effet attendu : dérive de 1 à 2 °C en
charge, qui disparaît ensuite. Parade opérationnelle : **faire les mesures de précision hors
charge**.

**Autre conséquence à connaître :** le module MAX31856 étant surélevé sur barrettes (8,5 mm),
l'isothermie avec l'embase n'est plus assurée par **conduction dans le cuivre** (V8) mais par
**convection dans l'air**. Mécanisme plus lent et moins prévisible. Le « test du souffle »
(plan de mise en service, phase 8.3) vérifie ce point sur la carte réelle.

---

## 5. Valeurs critiques et leur justification

| réf | valeur | pourquoi |
|---|---|---|
| **R14** | **4,02 kΩ ±1 %** | I_charge = 1000/R = **249 mA**. À 500 mA le SOT-23-5 dissiperait 0,83 W (250 °C/W) → repli thermique permanent, et un gradient fausse la compensation |
| **R18 / R19** | 806 k / 100 k | V5BST = 0,6 × (1 + 8,06) = **5,436 V** → 5,09 V après D14. ±1 % suffit (5,04-5,13 V) |
| **R22 / R17** | 10 k / 100 k | Remplace l'interrupteur supprimé. EN = **0,909 × SYS**. Consommation 39 µA |
| **C20** | 220 µF **polymère** 6,3 V, 7343 | Sur **+5V** et non V5BST : 80 % de dératage au lieu de 86 %, **et** réservoir directement au pied de VIN (3,6 mm de A1.1). ESR ~25 mΩ contre 0,5-2 Ω pour un électrolytique |
| **R12 / R13** | 5,1 kΩ chacune | Rd USB-C, **une par broche CC, jamais reliées**. Sinon la carte ne s'alimente que dans un sens d'insertion |
| **Q2** | AO3401A, **S = SYS, D = VBAT** | La diode intrinsèque conduit D→S : elle laisse l'accu alimenter SYS mais **interdit toute charge incontrôlée**. Beaucoup de schémas se trompent de sens |
| **D14** | SS34 | Empêche l'USB-C de l'ESP32 de refouler dans l'élévateur en mode flash |
| **F1** | PPTC 1,1 A / 33 V | 0,85 A consommés < 1,1 A de maintien. 33 V pour rester isolant face à 24 V branchés par erreur |

### Tensions attendues

| point | sur source externe 5 V | sur accu 3,7 V |
|---|---|---|
| VCHG | 4,60 – 4,70 V | 0 V |
| **SYS (TP4)** | **4,25 – 4,35 V** | 3,60 – 3,70 V |
| EN_BOOST | 3,85 – 3,95 V | 3,30 – 3,40 V |
| V5BST | 5,38 – 5,50 V | 5,38 – 5,50 V |
| **+5V (TP3)** | **5,05 – 5,15 V** | 5,05 – 5,15 V |
| **+3V3 (TP1)** | 3,25 – 3,35 V *(ESP32 requis)* | idem |

### Points de test — tous au dos, alignés en bas de carte

| repère | net | position (mm) |
|---|---|---|
| TP2 | **GND** — référence | 58,50 ; 110,10 |
| TP4 | SYS | 61,40 ; 110,33 |
| TP3 | +5V | 64,50 ; 110,10 |
| TP5 | VBAT | 67,50 ; 110,10 |
| TP1 | +3V3 | 70,53 ; 110,35 |

Chaque pastille a un trou de guidage de 0,3 mm → d'où les 2 avertissements `via_dangling`,
volontaires.

### Netclasses

| classe | nets | largeur | isolement |
|---|---|---|---|
| Charge | +5V, VBAT | 0,50 mm | 0,20 |
| Power | **SYS** (élargi à 0,50), VCHG, V5BST, V5EXT, VBUS_USB, GND, +3V3 | 0,40 mm | 0,20 |
| TC_Diff | TC_P, TC_N | 0,40 mm | **0,25** |
| Signal | SPI, LED, EN, FB, CC, STAT | 0,20 mm | 0,20 |

Règles globales : clearance min 0,15 · piste min 0,20 · via min 0,60/0,30 · couronne 0,125 ·
cuivre-bord 0,30 · trou-trou 0,25.

---

## 6. BOM V1.9.1 — codes LCSC validés un par un

| réf | valeur | LCSC | vérifié |
|---|---|---|---|
| C1 | 100 nF X7R 50 V 0805 | `C49678` | ✓ |
| C2 | 10 µF X5R 16 V 0805 | `C380332` | ✓ |
| C13, C17, C18, C19 | 22 µF X5R 25 V 1210 | `C54916866` | ✓ décodé CC1210X5R25V226KN |
| C15, C16 | 4,7 µF X5R 16 V 0805 | `C132176` | ✓ |
| **C20** | 220 µF **6,3 V polymère** 7343 | `C141444` | ✓ Panasonic EEFCX0J221YR |
| **D1, D4** | LED **verte** 0805 | `C125090` | ✓ LTST-C170GKT |
| **D2** | LED **rouge** 0805 | `C2295` | ✓ KT-0805R |
| **D3** | LED **orange** 0805 | `C284931` | ✓ LTST-C170KFKT |
| D5 | SMAJ5.0A TVS, SMA | `C10758` | ✓ |
| D11-D14 | SS34 Schottky 40 V/3 A, SMA | `C8678` | ✓ |
| F1 | PPTC 1,1 A/33 V, 1812 | `C142747` | ✓ Littelfuse 1812L110/33MR |
| **J11** | USB-C Würth 632723300011 | `C2830802` | ✓ **compatible carte 1,6 mm** |
| J13, J14, J15 | Phoenix MKDS 1,5/2-5,08 | `C5183929` | ✓ |
| **J_TC1** | Omega **PCC-SMP-K-5-R** | `C22399598` | ✓ le `-R` n'ajoute qu'un clip TO-92, empreinte identique |
| L3 | 1 µH, Isat 8,8 A, 4×4 mm | `C5357696` | ✓ XGL4020-102MEC |
| Q2 | AO3401A PMOS, SOT-23 | `C15127` | ✓ |
| R1, R2 | 330 Ω 0805 | `C413175` | ✓ |
| R12, R13 | 5,1 kΩ 0805 | `C2912598` | ✓ (sur-spécifié ±0,1 %, sans importance) |
| R14 | 4,02 kΩ ±1 % 0805 | `C17663` | ✓ |
| R15, R20 | 1 kΩ 0805 | `C17513` | ✓ |
| R16, R17 | 100 kΩ 0805 | `C25611` | ✓ |
| R18 | 806 kΩ ±1 % 0805 | `C63494` | ✓ |
| R19 | 100 kΩ ±0,1 % 0805 | `C192074` | ✓ |
| R21 | 0 Ω 0805 | `C169855` | ✓ |
| R22 | 10 kΩ 0805 | `C161788` | ✓ |
| U3 | MCP73831T-2ACI/OT, SOT-23-5 | `C424093` | ✓ **remplacé en V1.9.2** |
| U4 | TPS61023DRLR, SOT-563 | `C919459` | ✓ |

### Pièces posées à la main (exclues BOM + CPL)

| réf | pièce | note |
|---|---|---|
| **A1** | 2 × barrette femelle 1×15 pas 2,54 (`C5371989`) | **souder avec l'ESP32 enfiché comme gabarit** |
| **U1** | barrette femelle 1×9 (`C5224028`) | **souder avec le module enfiché** |
| — | barrette mâle 1×9 (`C5360901`) | à souder sur le module Adafruit, **pas sur la carte** |
| J12 | JST S2B-PH-K-S | non peuplé en V1.9.1, **peuplé en V1.9.2** |
| H4, H5, H6 | trous M3 | mécanique |
| H01, H02, H03 | trous ⌀2,7 (entretoise module + 2 passages de câble) | mécanique |
| TP1-TP5 | points de test | pastilles nues |

### Réglages de commande JLCPCB

Épaisseur **1,6 mm** (critique — raison du choix de l'USB-C) · 4 couches · HASL sans plomb ·
assemblage **double face → tarif Standard** · **Confirm Production file = Oui** ·
**Confirmer le placement des pièces = Oui**.
Export par **Fabrication Toolkit** avec **Apply automatic component translations** coché
(correction des rotations — sans elle, Q2/U3/U4 posés de travers = carte morte).

---

## 7. ⚠⚠ BATTERIE — UNE SEULE RÉFÉRENCE AUTORISÉE ⚠⚠

> # **RS PRO — code commande RS `144-9406`**
> ## 18650 Li-ion 3,7 V · 2,6 Ah · 69 × 19 mm · sortie sur fils
> ## **AVEC PROTECTION INTÉGRÉE (PCM)**

**La carte ne protège PAS la batterie.** Ni inversion, ni décharge profonde, ni court-circuit.
Toute la sécurité repose sur le circuit intégré au pack.

Seuils garantis par sa datasheet — **preuve documentaire de la présence d'une protection** :

| protection | seuil |
|---|---|
| Surcharge | 4,25 V ±35 mV |
| Décharge profonde | 2,50 V ±100 mV |
| Surintensité | **3 à 6 A** |
| Court-circuit | coupure en **5 ms** max |

Autres données : décharge max 2,5 A · IR ≤ 65 mΩ · 9,62 Wh · charge standard 0,5 C
(on charge à **C/10**, très doux) · **plage de CHARGE 0 à 52 °C**, décharge −20 à +60 °C.

### ❌ INTERDIT : RS `206-036`

18650 **64,9 × 18,3 mm** → **cellule NUE, sans protection**. Les dimensions le trahissent : une
18650 protégée mesure toujours **68-70 mm** de long et **18,6-19 mm** de diamètre.

### Règle générale de reconnaissance

| indice | nue | protégée |
|---|---|---|
| Longueur | 65,0 mm | **68 à 70 mm** |
| Diamètre | 18,2-18,4 mm | **18,6 à 19 mm** |
| Datasheet | pas de seuils | **seuils de protection spécifiés** |

**Si la datasheet ne donne pas de seuils, la cellule n'est pas protégée** → ajouter un module
BMS 1S externe (~1 €, base DW01A + FS8205A) avant tout branchement.

### ⚠ Règle de température sur V1.9.1

> **Ne jamais charger si la carte a été stockée ou transportée sous 0 °C.** Laisser revenir à
> l'ambiante au moins 1 h. La décharge reste autorisée jusqu'à −20 °C.

Charger sous 0 °C provoque un dépôt de lithium métallique — irréversible, avec risque de
court-circuit interne. **Le PCM ne surveille pas la température.** Et l'auto-échauffement ne sauve
rien : 4 mW dissipés à 249 mA.

**C'est précisément la raison d'être de la V1.9.2.**

### ⚠ J12 et J14 sont en parallèle sur VBAT

**Ne jamais brancher deux accus simultanément.**

---

## 8. V1.9.2 — ce qui reste à faire

**Spécification complète : §13 du document de conception.** Résumé :

| # | action | référence | code |
|---|---|---|---|
| **1** | **Substituer U3** : MCP73831 → **MCP73833T-AMI/UN**, MSOP-10 | 4,2 V **confirmé** par la fiche JLCPCB | **`C627668`** |
| **2** | Ajouter **RT1** : NTC **10 kΩ, B ≈ 3435 K**, **déportée sur fils** | à sourcer | — |
| **3** | Ajouter **J16** : connecteur 2 points pour la NTC | JST-PH ou bornier | — |
| **4** | Ajouter **F2** : polyfuse sur VBAT — **même réf que F1** | 1812L110/33MR | `C142747` |
| **5** | **Peupler J12** (JST détrompé) → raccordement batterie nominal | déjà en BOM | — |
| **6** | **Sérigraphier `+` et `−`** sur J12, J13, J14 | gratuit | — |
| **7** | Câbler **STAT1 et STAT2 → IO26 et IO27** | GPIO libres depuis la V7 | — |

### Pourquoi le MCP73833 et pas un montage autour du MCP73831

Le MCP73833 **inhibe la charge en interne** dès que la NTC sort de la plage. Pas de comparateur,
pas de MOSFET de coupure, **pas une ligne de firmware**.

> **Une protection lithium ne doit jamais dépendre du logiciel.** Si l'ESP32 plante ou n'a pas
> encore démarré, la charge continuerait. Le MCP73833 protège même carte éteinte.

### Dimensionnement de la NTC — aucun calcul à refaire

Source interne **50 µA**, seuils fixes **1,20 V** et **0,25 V** :

```
1,20 V → 24 kΩ → +3,9 °C    (trop froid → charge suspendue)
0,25 V →  5 kΩ → +44,0 °C   (trop chaud → charge suspendue)
```

Avec une NTC **10 kΩ B3435 branchée directement entre THERM et VSS** : fenêtre **+4 à +44 °C**,
entièrement contenue dans les 0-52 °C du pack. **Aucune résistance additionnelle.**

### ⚠ Le piège : la NTC va SUR LA CELLULE

Le pack RS 144-9406 ne sort que 2 fils, sans thermistance. Une NTC en CMS sur le PCB mesurerait
la température de la carte — **inutile**. Il faut une **NTC déportée sur fils, collée sur le corps
de l'accu**, ramenée par J16 placé à côté de J12/J14.

### Défaillance en sécurité — comportement voulu

NTC absente ou fil coupé → la source de 50 µA porte THERM à VDD → au-dessus de 1,20 V → le circuit
lit « beaucoup trop froid » → **charge suspendue**.

> **NTC débranchée = pas de charge du tout.** C'est voulu, et **aucun pontage n'est prévu** pour
> le contourner. Testé explicitement en phase 7.5.2 du plan de mise en service.

### Gain fonctionnel des deux sorties d'état

Sur V1.9.1, « charge terminée » et « charge suspendue » donnent le même signal : LED éteinte.
Avec STAT1 + STAT2 sur IO26/IO27, l'ESP32 distingue les deux — et peut remonter un **défaut de
température**.

### Encore à vérifier sur la datasheet MCP73833

- [ ] **Brochage exact du MSOP-10**
- [ ] **Formule du courant de charge** — devrait rester I = 1000/R_PROG, donc R14 = 4,02 kΩ conservée
- [ ] **Table de codage de STAT1/STAT2** (sorties à drain ouvert, codage 3 états) pour le firmware

### Impact carte

≈ 55 à 70 mm² ajoutés sur 3 040, soit ~2 %. **La place existe sous le support de l'ESP32**,
libérée en V1.9 par la correction des courtyards.

**À revérifier après modification :** distance U3 ↔ contacts TC (était 20,3 mm, le MSOP-10 est
plus gros) · découplage C15/C16 à moins de 5 mm des broches · ERC · DRC · BOM et CPL régénérés.

---

## 9. Points ouverts, hors V1.9.2

| # | point | statut |
|---|---|---|
| 1 | **Wi-Fi dans un boîtier blindé** — variante **WROOM-32U + antenne SMA déportée** recommandée depuis la V4 | **jamais tranché — conditionne quel DevKit acheter** |
| 2 | Pas d'OVP actif (TVS écrête à 9,2 V, VDD max du chargeur = 7 V) | assumé, à revoir si le risque 24 V devient réel |
| 3 | Cartouche et notes de schéma à réaligner sur la version courante | documentaire |
| 4 | H01/H02/H03 sans empreinte assignée | cosmétique |
| 5 | TP6/TP7 (schéma) ↔ TP4/TP5 (PCB) — divergence d'annotation | cosmétique |
| 6 | Autonomie plafonnée par l'AMS1117 du DevKit (~10 mA en deep sleep) | sujet de V2 |
| 7 | **Gestion de version git** | accord du tuteur en attente |

### Autonomie sur batterie — méthode et résultats

Méthode : ① inventaire par mode → ② pondération par rapport cyclique → ③ **passage du courant
charge au courant batterie via la puissance** (l'étape oubliée) → ④ énergie utilisable → ⑤ division.

> P_entrée = (V_rail × I_rail) / η, avec η ≈ 0,90 · Facteur ≈ **×1,53** à 3,7 V
> Énergie utilisable ≈ **8,0 Wh** (85 % de 9,36 Wh)

| mode | rail +5 V | P absorbée | autonomie |
|---|---|---|---|
| Actif Wi-Fi permanent | 105 mA | 0,59 W | **≈ 13 h** |
| Modem sleep | 30 mA | 0,17 W | ≈ 2 jours |
| Réveil 5 s / minute | 22,5 mA | 0,13 W | ≈ 2,6 jours |
| Deep sleep | 15 mA | 0,085 W | ≈ 3,5 jours |

**Le DevKit coûte 90 % de l'autonomie** (AMS1117 + pont USB ≈ 10 mA de plancher). Un WROOM nu
avec un LDO à faible Iq donnerait ~35 jours. Argument fort pour la V2 intégrée.

### Cap V2 — MAX31856 en puce soudée

Supprimerait les 4 contacts à vis du chemin signal, rétablirait l'isothermie **par conduction**,
supprimerait fils volants, trous de passage et J15. Coût : la modularité. À faire **quand le
prototype aura fait ses preuves**. Le front-end analogique de la puce nue existe déjà, validé en
V2 (R série 100 Ω, C différentiel 100 nF, C mode commun 10 nF, polarisation sur T−).

---

## 10. Pièges rencontrés — à ne pas refaire

| piège | ce qui s'est passé | règle à retenir |
|---|---|---|
| **Édition de fichiers générés** | CSV ouverts dans Excel → `632723300011` converti en `6.33E+11`, deux fois | **Un fichier généré ne s'édite pas. On modifie la source et on régénère.** |
| **Collage en bloc dans la table des champs** | Un collage dans *Edit Symbol Fields* alors que la table était triée différemment → **45 symboles sur 54 corrompus** (Value, Footprint, MPN décalés) | **Saisir cellule par cellule.** Jamais de collage en bloc. |
| **Syntaxe des propriétés** | Une propriété de schéma n'accepte que `at`, `hide`, `show_name`, `do_not_autoplace`, `effects`. Y mettre `unlocked`/`layer`/`uuid` (syntaxe d'empreinte) empêche KiCad de charger le fichier | Ne pas confondre syntaxe `.kicad_sch` et `.kicad_pcb` |
| **Rotation des pastilles** | Un contrôleur maison ignorant la rotation a signalé un faux court-circuit → composant déplacé pour rien | **La DRC de KiCad fait autorité.** Un « 0 violation » ne vaut que ce que vaut la géométrie de l'outil |
| **67 violations de courtyard** | Réflexe : les exclure une par une. Bonne réponse : **redéfinir les courtyards de A1 et U1 en bandes** (les barrettes, pas le rectangle du module) → 67 → 0, et l'espace sous les modules devient utilisable | **Corriger la cause, pas le symptôme** |
| **Corriger en aval** | Rattraper les extrémités de piste après coup a produit 88 segments à angle quelconque | Corriger à la source |
| **Régressions en chaîne** | Chaque correctif en cassait un voisin : C17 orphelin, +5V coupé en deux, C1 sous le corps de l'embase, R18/R19 à 29 mm de U4 | **Après chaque déplacement : vérifier son découplage, sa contre-réaction, son chemin de retour** |
| **Mise à jour depuis la bibliothèque** | Modifier une empreinte ou un symbole en bibliothèque ne change rien tant qu'on ne fait pas *Mettre à jour depuis la bibliothèque* | Étape systématiquement oubliée |
| **Format KiCad 10** | Les nets s'écrivent `(net "GND")` et non `(net 5 "GND")`. Un parseur ancien renvoie « aucun net » **sans planter** | — |
| **Bibliothèque `2:` de J11** | Le préfixe `2` n'existe pas dans `fp-lib-table` → avertissement ERC. Sans effet sur les gerbers (l'empreinte est recopiée dans le PCB) | à assainir |

---

## 11. Comment reprendre

1. Ouvrir `Conception_Versioning_et_Justifications_V1.9.1.md` — **le document maître**, §13 = spec V1.9.2
2. Ouvrir le projet KiCad depuis OneDrive (chemin au §1)
3. Vérifier que ERC et DRC sont toujours à zéro **avant** toute modification
4. Attaquer la V1.9.2 par la datasheet du MCP73833 (les 3 points à vérifier, §8)

**Ce qui est figé et ne se rediscute pas :** la matrice de câblage ESP32↔MAX31856, l'architecture
3 sources, le sens de Q2, les valeurs R14/R18/R19/R22/R17, l'embase Omega, l'USB-C Würth,
la référence batterie RS 144-9406, la modularité par barrettes et borniers.

---

*Fiche de reprise — LN2 THERMO-READER V1.9.1 → V1.9.2. Août 2026.*
