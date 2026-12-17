# BOM de production — LN2 THERMO-READER V1.9.2

**5 cartes** · assemblage JLCPCB en CMS · le reste posé à la main
Établi le 5 août 2026, à partir de l'appariement JLCPCB validé et des vérifications sur datasheet.

---

## 1. Assemblage JLCPCB

| Top | Bottom | Comment | Footprint | Matched Part Detail | LCSC | Lib | Qté /5 |
|---|---|---|---|---|---|---|---|
| C1 | | 100nF | 0805 | CC0805KRX7R9BB104 — 100nF 50V X7R ±10% | `C49678` | Basic | 5 |
| C2 | | 10uF | 0805 | GRM21BR61H106KE43L — 10µF **50V** X5R ±10% | `C440198` | Basic | 5 |
| C3,C7,C8,C9 | | 22uF/25V | 1210 | CL32A226KAJNNNE — 22µF 25V X5R ±10% | `C52306` | Ext. | 20 |
| | C4 | 220uF/6.3V | CP_Poly_7343 | EEFCX0J221YR — 220µF 6,3V polymère, ESR ~25 mΩ | `C141444` | Ext. | 5 |
| C5,C6 | | 4.7uF/16V | 0805 | CC0805KKX5R7BB475 — 4,7µF 16V X5R | `C132176` | Ext. | 10 |
| | D1 | ROUGE | 0805 | KT-0805R — LED rouge, Vf 2,4V | `C2295` | Ext. | 5 |
| | **D2,D5** | VERT | 0805 | KT-0805G — LED verte, Vf 2,6–3,1V | `C2297` | **Basic** | **10** |
| D3,D6,D7,D8 | | SS34 | D_SMA | SS34 — Schottky 40V/3A | `C8678` | Basic | 20 |
| D4 | | SMAJ5.0A | D_SMA | SMAJ5.0A — TVS 400W | `C10758` | Ext. | 5 |
| | D9 | ORANGE_CHG | 0805 | LTST-C170KFKT — LED orange | `C284931` | Ext. | 5 |
| F1,F2 | | 1.1A/33V | Fuse_1812 | 1812L110/33MR — PPTC 1,1A/33V | `C142747` | Ext. | 10 |
| J4 | | 632723300011 | 632723300011 | Würth WR-COM USB-C ⚠️ *Global Sourcing* | `C2830802` | Ext. | 5 |
| L1 | | 1uH | L_4040 | XGL4020-102MEC — 1µH, **blindée**, 8,2 mΩ | `C5357696` | Ext. | 5 |
| Q1 | | AO3401A | SOT-23 | AO3401A — PMOS 30V 47mΩ | `C15127` | Basic | 5 |
| | R1,R2 | 330R | 0805 | 0805W8F3300T5E — 330Ω ±1% | `C17630` | Basic | 10 |
| R3,R6 | | 5.1K | 0805 | 5,1kΩ ±1% — *voir §3, sur-spécifié* | `C2912598` | Ext. | 10 |
| | R4 | 806K/1% | 0805 | 0805W8F8063T5E — 806kΩ ±1% | `C63494` | Ext. | 5 |
| | R5 | 100K/1% | 0805 | ERA6AEB104V — 100kΩ ±0,1% couche mince | `C192074` | Ext. | 5 |
| | R7,R8,R11,R12 + R14 (top) | 100K | 0805 | 0805W8J0104T5E — 100kΩ ±5% | `C25611` | Ext. | 25 |
| R9 | | 4.02K/1% | 0805 | 0805W8F4021T5E — 4,02kΩ ±1% | `C17663` | Ext. | 5 |
| | R10 | 10K | 0805 | ERJPB6B1002V — 10kΩ | `C161788` | Ext. | 5 |
| | R13,R16 | 1K | 0805 | 0805W8F1001T5E — 1kΩ ±1% | `C17513` | Basic | 10 |
| R15 | | 0R | 0805 | ERJ6GEY0R00V — 0Ω | `C169855` | Ext. | 5 |
| U2 | | TPS61023DRLR | SOT-563 | TPS61023DRLR — élévateur 5,44V | `C919459` | Ext. | 5 |
| U3 | | MCP73833T-AMI/UN | MSOP-10_3x3mm_P0.5mm | MCP73833T-AMI/UN — chargeur 4,20V + THERM | `C627668` | Ext. | 5 |

**41 poses par carte, 205 au total.** Coût composants ≈ **69 $** pour 5 cartes.

> ⚠️ **La ligne `D2,D5` est la correction à faire.** D5 (VERTE_PWR) avait disparu du BOM alors
> qu'il est resté dans le CPL — même situation que J_TC1, JLCPCB refusera. C'est la même LED
> que D2, il suffit de les regrouper.

---

## 2. Posés à la main — hors assemblage

| Réf | Désignation | Source | Qté /5 |
|---|---|---|---|
| **RT1** | NTC 10 kΩ ±1 %, cosse annulaire, fils PTFE AWG#24 160 mm — **`NTCALUG01A103F165A`** (B = 3435 K, exact). À défaut `…F161A` = RS `126-300` (B = 3984 K) | Vishay / RS | 5 |
| **J_TC1** | Embase thermocouple K, miniature PCB — RS `381-7564` | RS | 5 |
| **J1, J2, J3** | Bornier Phoenix MKDS 1,5/2-5,08 | `C5183929` / RS | 15 |
| **J5** | Bornier Phoenix MKDS 1,5/2-5,08 — raccordement NTC | `C5183929` / RS | 5 |
| **J6** | JST S2B-PH-K-S — batterie détrompée | `C295747` *(à confirmer)* | 5 |
| **A1** | ESP32 DevKit V1 30 broches + 2 barrettes femelles 1×15 pas 2,54 | `C5371989` | 5 |
| **U1** | Module MAX31856 Adafruit + barrette femelle 1×9 | `C5224028` | 5 |
| — | Barrette mâle 1×9 — **à souder sur le module, pas sur la carte** | `C5360901` | 5 |
| — | Pack 18650 **protégé** — RS `144-9406`, **seule référence autorisée** | RS | 5 |

> **Souder A1 et U1 avec le module enfiché comme gabarit**, sinon l'alignement est perdu.

---

## 3. Optimisations possibles — aucune n'est bloquante

| Réf | Constat | Gain |
|---|---|---|
| **R3, R6** | `C2912598` est une résistance céramique **±0,1 %** à 1,63 $ les 14. Ce sont les Rd du CC de l'USB-C : la spec USB tolère **5,1 kΩ ±10 %**. N'importe quel 5,1 kΩ ±1 % Basic ferait l'affaire | ~1,6 $ |
| **R10, R15** | Panasonic anti-surge et 0 Ω de précision, là où un Basic suffit | ~0,7 $ |
| **L1** | 8,8 A de saturation pour **0,76 A crête réel**. Une 1 µH tenant 3 A coûterait dix fois moins — mais autre boîtier, donc **V2 uniquement**. ⚠️ **Toujours garder une version blindée** : elle commute à 1 MHz à côté d'un front-end thermocouple à 41 µV/°C | ~7 $ en V2 |

---

## 4. Points de vigilance avant de valider

**J4 — à vérifier avant de payer.** JLCPCB le classe en *Global Sourcing Parts* : ils ne le
stockent pas, ils l'achètent à la demande, avec un délai plus long. Il est décrit comme
« SMD Audio Connectors » avec un boîtier **SMD**, alors que ton empreinte est **traversante**.
À 5,85 $ pièce, ouvre la fiche et confirme le boîtier.

**D2 sera plus discrète qu'avant.** Vf 2,6–3,1 V contre ~2,1 V pour l'ancienne, sur un GPIO à
3,3 V à travers 330 Ω : **1,4 mA typique, 0,6 mA au pire cas** contre 3,6 mA avant. Elle
s'allumera, mais faiblement. Si c'est gênant sur le prototype, remplace R2 par **150 Ω** au fer.
D5, alimentée depuis le +5 V à travers 1 kΩ, garde 2,1 mA : aucun problème de ce côté.

**Au banc, mesure V5BST.** La référence réelle du TPS61023 est 595 mV et non 600, donc la sortie
vaut 5,39 V typique. La protection en surtension du convertisseur démarre à **5,5 V au minimum** :
si tu lis au-dessus de **5,45 V**, descends R4 de 806 k à 787 k.

---

*Établi le 5 août 2026. Les codes LCSC de la section 1 proviennent de l'appariement JLCPCB
effectivement validé ; ceux de la section 2 sont à confirmer à la commande.*
