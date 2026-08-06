# LN2 THERMO-READER — description du projet, nomenclature, et cap V9

**Mis à jour** 28/07/2026
**Auteur** Younes Naït Benali — ESRF, Groupe Sample Environment / YNOV Bordeaux M2
**Projet** LN2-ACTUATOR — carte de lecture de température thermocouple

---

## 1. Le projet

Carte électronique de **lecture de température par thermocouple de type K**, développée pour
le groupe Sample Environment de l'ESRF dans le cadre du projet LN2-ACTUATOR (actionneur azote
liquide). Elle lit une sonde, numérise la mesure et la met à disposition via un ESP32.

La carte est un **lecteur** : elle ne pilote rien. L'étage relais qui existait en V4 a été
supprimé à partir de la V7, et les GPIO IO26/IO27 sont restés libres en conséquence.

### Historique des versions

| version | ce qu'elle était |
|---|---|
| V1.3 → V6 | itérations successives du shield, avec étage relais et entrée rack 24 V |
| **V4** | version « complète » : entrée rack 24 V protégée (polyfuse + TVS), embase thermocouple Omega, étage relais |
| **V7** | version « lecteur » allégée : passage en 5 V, suppression du relais, bornier à vis en entrée thermocouple, plus aucune protection d'entrée |
| **V8** | base V7 **+** réintroduction des acquis matériels de la V4 : embase thermocouple dédiée, protections d'entrée, triple alimentation, schéma hiérarchique |
| **V9** | en préparation — voir §5 |

> ⚠ **Il n'y a pas de 24 V sur cette carte.** L'alimentation est en 5 V. Les mentions de 24 V
> viennent de la V4 et de `Spec_Rack_24V.md`, qui ne s'appliquent plus.

---

## 2. Architecture fonctionnelle

### Chaîne de mesure

```
thermocouple type K
   │  (fiche plate miniature)
   ▼
J_TC  embase Omega PCC-SMP-K-5     ← LA SOUDURE FROIDE EST ICI
   │  paire TC_P / TC_N, 12,4 mm, symétrique à 0,04 mm
   ▼
U1    module Adafruit MAX31856 (enfichable)
   │  amplification + CAN + compensation de soudure froide, sur le module
   ▼  SPI
A1    ESP32 DevKit V1 (enfichable)
```

### Chaîne d'alimentation — trois sources, OR-ing à diodes, bascule sans coupure

```
bornier 5 V ─ F1 ─ D5(TVS) ─ V5EXT ─┐
                                     ├─D11/D12─► VCHG ─► MCP73831 ─► VBAT (accu 1S)
USB-C carte ──────── VBUS_USB ──────┘                │                      │
                                                      └─D13─► SYS ◄─Q2──────┘
                                                                │
                                          SW1 (ON-ON) ─► EN ─► boost TPS61023 (5,44 V)
                                                                │
                                                              D14 ─► rail +5V ─► VIN ESP32
                                                                                      │
                                                                              AMS1117 ─► +3V3 ─► MAX31856
```

L'ESP32 possède en outre son **propre USB-C**, utilisé pour la programmation et le débogage.
D14 empêche ce port de refouler dans le boost.

### Matrice de câblage ESP32 ↔ MAX31856 — validée par le tuteur, inchangée depuis la V3

```
VIN → 3V3      GND → GND      SCK → IO14     SDO/MISO → IO12    SDI/MOSI → IO13
CS  → IO15     FLT → IO34     DRDY → IO35
LED : OK = IO25   |   ERR = IO33
```

IO26 et IO27 restent libres.

---

## 3. Nomenclature — les composants retenus

### Modules et connectique (traversants — soudure manuelle)

| réf | composant | référence trouvée | note |
|---|---|---|---|
| **A1** | ESP32 DevKit V1, 30 broches, USB-C | ESP32-DevKitV1-TypeC-30P | support 2×15 pas 2,54, entraxe 22,86 mm |
| **U1** | module MAX31856 | **Adafruit 3263** | support 1×9 + 2 entretoises M2,5 |
| **J_TC** | embase thermocouple type K | **Omega PCC-SMP-K-5** | embase panneau, fiche plate miniature. Empreinte SnapEDA vérifiée, STEP inclus |
| **J11** | USB-C carte | **Würth 632723300011** | WR-COM USB 3.1 Type-C, 24 br + blindage, **compatible carte 1,6 mm** |
| **J13** | bornier 5 V | **Phoenix MKDS 1,5/2-5,08** (1715022) | bornier à vis 2 points, horizontal |
| **J12** | connecteur accu | **JST S2B-PH-K-S** | accu Li-ion 1S **protégé (PCM)** ≥ 1000 mAh |
| **J14** | connecteur batterie secondaire | — | |
| **SW1** | interrupteur marche/arrêt | **RS PRO 734-7066** | SPDT **ON-ON** 5 A, modèle 1MS1/Q1111, pas 4,70 mm. *Préférer la version à contacts dorés.* |
| H1..H4 | trous de fixation M3 | — | entretoises vers le capot de blindage |

### Actifs CMS

| réf | composant | référence | boîtier | rôle |
|---|---|---|---|---|
| **U3** | chargeur Li-ion 1S | **Microchip MCP73831T-2ACI/OT** | SOT-23-5 | 249 mA (R14 = 4,02 k) |
| **U4** | boost synchrone | **TI TPS61023DRLR** | SOT-563 | 5,44 V, *true load disconnect* |
| **Q2** | PMOS de partage de charge | **AO3401A** (−30 V / −4 A) | SOT-23 | S = SYS, D = VBAT |
| D11-D14 | diodes Schottky | **SS34** (40 V / 3 A) | SMA | OR-ing + blocage retour |
| **D5** | TVS unidirectionnelle | **SMAJ5.0A** | SMA | standoff 5,0 V, clamp 9,2 V |
| **F1** | fusible réarmable | **Littelfuse 1812L110/33MR** | 1812 | PPTC 1,1 A hold / 2,2 A trip / 33 V |
| **L3** | self de boost | **XGL4020-102ME** | 4040 | 1 µH, Isat 5,5 A |
| D1 | LED verte OK | LTST-C170GKT | 0805 | IO25 |
| D2 | LED rouge défaut | LTST-C170KRKT | 0805 | IO33 |
| D3 | LED ambre charge | LTST-C170KFKT | 0805 | STAT du MCP73831 |
| D4 | LED verte PWR | LTST-C170GKT | 0805 | présence du rail |

### Passifs

| réf | valeur | boîtier | rôle |
|---|---|---|---|
| C1 | 100 nF X7R 50 V | 0805 | découplage 3V3 du module |
| C2 | 10 µF X5R 16 V | 0805 | réservoir local 3V3 |
| C13, C17 | 22 µF X5R 25 V | 1210 | entrée V5EXT / entrée boost |
| C18, C19 | 22 µF X5R 25 V | 1210 | **sortie du boost** — app note TI |
| C15, C16 | 4,7 µF 16 V | 0805 | VCHG / VBAT |
| **C20** | **220 µF / 6,3 V polymère alu** | 7343 | réservoir sur le rail **+5V** (pad 1 = +) |
| R1, R2 | 330 R (ERJ-6GEYJ331V) | 0805 | limitation LED |
| **R12, R13** | **5,1 kΩ** | 0805 | **Rd USB-C — une par broche CC** |
| R14 | 4,02 k 1 % | 0805 | programme le courant de charge |
| R15, R20 | 1 k | 0805 | LED de charge / présence |
| R16, R17 | 100 k | 0805 | R17 = rappel de sécurité de EN_BOOST |
| R18 | 806 k 1 % (ERA-6AEB8063V) | 0805 | contre-réaction boost |
| R19 | 100 k 1 % (ERA-6AEB104V) | 0805 | contre-réaction boost |
| R21 | 0 R | 0805 | pont de configuration |
| R22 | 10 k | 0805 | série sur la voie MARCHE de SW1 |
| TP1..TP5 | points de test | pastille D1,5 mm | 3V3, GND, 5V, SYS, VBAT |

### Dimensionnement — pourquoi ces valeurs

| choix | justification |
|---|---|
| **R14 = 4,02 kΩ** (249 mA) | à 2 kΩ (500 mA), le SOT-23-5 dissipait 0,83 W → repli thermique permanent. Et un gradient thermique fausse la compensation de soudure froide. C/8 pour un accu 2000 mAh = charge complète en ~9 h, régime recommandé pour la longévité d'un Li-ion |
| **R18/R19 = 806 k / 100 k** | Vout = 0,6 × (1 + 8,06) = **5,44 V**, soit ≈5,05 V après D14. R19 ≤ 300 kΩ comme l'exige la datasheet TI |
| **C20 sur +5V, pas sur V5BST** | à 5,44 V un polymère 6,3 V est à 86 % du calibre (dératage typique 80 %). Sur +5V à 5,05 V on retombe à 80 %, **et** le réservoir se retrouve directement sur VIN de l'ESP32 : les pointes Wi-Fi (jusqu'à 500 mA sur quelques centaines de µs) ne traversent plus la diode |
| **Q2 : S = SYS, D = VBAT** | la diode intrinsèque d'un canal P conduit du drain vers la source : elle laisse l'accu alimenter SYS mais **interdit toute charge incontrôlée de l'accu par SYS**. Beaucoup de schémas se trompent de sens |
| **SW1 agit sur EN, pas en coupure de SYS** | le TPS61023 annonce *« true disconnection between input and output during shutdown »*. EN bas coupe réellement la sortie — inutile de faire passer 1 A de courant batterie par un contact mécanique. Position ARRÊT + source branchée = **mode charge seule** |
| **R22 = 10 kΩ** | interdit tout court-circuit SYS→GND pendant le basculement du contact, et rend la commande insensible à la résistance de contact (le contact travaille en « circuit sec », quelques µA, régime où l'argent se sulfure) |

---

## 4. Les contraintes du projet

### 4.1 Mécanique — non négociable

Le boîtier est **blindé sur 3 côtés**. Seule la **tranche droite** est libre, et elle doit porter
**toute** la connectivité extérieure : interrupteur, embase thermocouple, bornier 5 V, USB-C
carte, et l'USB-C de l'ESP32 qui doit affleurer la tranche.

**Encombrement mesuré le long de cette tranche (V8) :**

| pièce | étendue en Y | hauteur occupée |
|---|---|---|
| SW1 | 16,3 → 25,7 | 9,4 mm |
| J_TC | 34,2 → 49,9 | **15,7 mm** |
| J13 | 56,0 → 61,0 | 5,0 mm |
| J11 | 69,3 → 77,9 | 8,5 mm |
| A1 (ESP32) | 83,6 → 106,4 | **22,9 mm** |
| **total** | | **61,5 mm** sur une tranche de 100 mm |
| **total sans SW1** | | **52,1 mm** |

*Conséquence pour la V9 : cette somme est le plancher dur de la hauteur de carte. Avec des jeux
de 3 mm entre pièces et 3 mm de marge haut et bas, on ne descend pas sous ~67 mm sans SW1,
~80 mm avec.*

Note : le Wi-Fi est étouffé par le capot de blindage. Une zone d'exclusion `ANTENNE_KEEPOUT`
est prévue, et la variante **WROOM-32U + antenne SMA déportée** à travers le panneau droit
reste la solution propre.

### 4.2 Thermique — **la contrainte maîtresse**

> **La soudure froide du thermocouple se trouve aux contacts de l'embase J_TC, pas dans la puce
> MAX31856.**

Le module compense la soudure froide en mesurant **sa propre** température. Si l'embase et le
module ne sont pas à la même température, la compensation est fausse — et l'erreur se reporte
intégralement sur la mesure. Le Type K produit ~41 µV/°C : **1 °C d'écart = 1 °C d'erreur.**

D'où la règle : **embase et module côte à côte sur un même îlot isotherme, loin de tout ce qui
dissipe.**

État vérifié en V8 : embase → module **11,5 mm**, convertisseurs (U3, U4, L3) à **47-49 mm**.
Un sanctuaire analogique est défini dans `quality_v8.py` — rectangle (43, 27) → (79, 57) —
interdit à tout net étranger.

### 4.3 Montage

**Les deux modules sont 100 % enfichables.** Les supports de barrettes **doivent être soudés
avec l'ESP32 et le module MAX31856 enfichés dessus**, qui servent de gabarit — sinon les
entraxes ne tombent pas juste. Ce travail ne peut pas être sous-traité.

### 4.4 Électrique

- trois sources exclusives, bascule automatique **sans coupure** (recharge pendant le
  fonctionnement, exigence du cahier des charges)
- une entrée sur bornier à vis dans un labo finit toujours par recevoir la mauvaise
  alimentation → F1 + D5 + D11 obligatoires
- accu Li-ion 1S **impérativement protégé (PCM)**

### 4.5 Fabrication

Carte 4 couches, 1,6 mm. Géométrie entièrement dans le procédé standard 4 couches de JLCPCB
(voir `Fabrication_Devis_et_PCBA.md`).

---

## 5. Cap V9 — les intentions

| # | changement voulu | motif annoncé |
|---|---|---|
| 1 | **Carte plus petite** | compacité |
| 2 | **Composants sur les deux faces** | gagner de la surface |
| 3 | **Rapprocher tous les composants** | densification |
| 4 | **Superposer le module MAX31856 en hauteur**, par-dessus d'autres composants | exploiter le volume vertical |
| 5 | **Supprimer l'interrupteur SW1** | libérer la tranche droite et de la place |

---

## 6. Ce que chaque changement implique

### 6.1 Supprimer SW1 — **il faut décider ce qui pilote EN_BOOST**

**Conséquence immédiate et bloquante :** R17 (100 kΩ) est le rappel de sécurité qui tient
EN_BOOST à la masse. Si SW1 disparaît sans rien mettre à la place, **EN reste bas et le boost ne
démarre jamais. La carte ne s'allume pas.**

Quatre options :

| option | principe | avantage | inconvénient |
|---|---|---|---|
| **a. EN relié en dur à SYS** via R22 | la carte est toujours allumée | zéro composant, zéro place | l'accu se vide en permanence. Acceptable si la carte est alimentée en continu par le 5 V, rédhibitoire sur batterie seule |
| **b. Poussoir + bascule à verrouillage** | le poussoir tire EN haut, l'ESP32 maintient EN par un GPIO et le relâche pour s'éteindre | extinction propre, l'ESP32 peut s'éteindre lui-même | 1 poussoir + 1 transistor + 2 résistances, et du logiciel |
| **c. Cavalier 2 points** | coupe EN | gratuit, minuscule | il faut ouvrir le boîtier |
| **d. Deep sleep de l'ESP32**, boost toujours actif | tout se fait en logiciel | rien à câbler | le boost et l'AMS1117 continuent de consommer |

**À trancher avant de dessiner.** Si la carte est alimentée en permanence par le rack, (a) est
le bon choix et il simplifie beaucoup. Sinon (b) est la seule solution vraiment satisfaisante.

*Gain de place réel :* 9,4 mm sur la tranche droite, plus l'encombrement du basculeur en
volume. C'est significatif.

### 6.2 Composants sur les deux faces

**Ce que ça coûte en fabrication.** Chez JLCPCB l'assemblage double face passe de « Economic » à
**« Standard »** : deux passages de refusion, deux pochoirs, un tarif plus élevé. Le PCB nu, lui,
ne change pas de prix.

**Ce que ça coûte électriquement.** Les plans de masse en face arrière perdent leur continuité
s'il faut router au dos. Or c'est précisément ce plan qui protège la mesure et qui referme la
boucle du boost.

**Ce que ça coûte mécaniquement.** Le boîtier est blindé : il faut vérifier le dégagement sous
la carte. Les entretoises M3 doivent laisser passer la hauteur des composants du dessous.

**Recommandation :** ne mettre en face arrière que les **passifs de découplage et les petites
résistances**. Garder en face avant tout ce qui est actif, et **ne rien placer au dos sous
l'îlot thermique**.

### 6.3 Superposer le module MAX31856 — le point le plus délicat

Mécaniquement c'est faisable : barrettes femelles hautes ou entretoises, ~11 mm de dégagement.

**Mais c'est en tension directe avec la contrainte maîtresse de la carte.** Placer le module
au-dessus de composants qui dissipent crée un **gradient thermique vertical** entre le module et
l'embase J_TC, et fausse la compensation de soudure froide.

| sous le module | verdict |
|---|---|
| condensateurs de découplage, résistances de rappel, pistes | **oui** — ne dissipent rien |
| LED | non — elles chauffent un peu, et surtout on ne les verrait plus |
| **U3 (chargeur, jusqu'à 0,41 W), U4 (boost), L3, C20, D11-D14** | **jamais** — c'est toute la chaîne d'alimentation |

**Règle à conserver :** le module et l'embase J_TC restent **côte à côte, sur le même îlot**, avec
un dégagement thermique franc vis-à-vis du reste — idéalement une saignée dans les plans, ou à
défaut une distance conservée.

Si la superposition sert à gagner de la place **au-dessus de la zone d'alimentation**, l'idée est
à abandonner. Si elle sert à empiler le module au-dessus de passifs de l'îlot analogique, elle
est bonne.

### 6.4 Réduire la carte — attention, le motif a changé

Le motif initial de la réduction était **le prix**. Or on a établi que :

- chez JLCPCB, **la carte nue coûte 7 $ les 5 pièces** ;
- à faible quantité, ce sont les **frais fixes** qui dominent, pas la surface.

**Le prix n'est donc plus un argument pour réduire.** Les bons motifs restants sont
l'intégration mécanique dans le boîtier, le poids et la propreté du montage. C'est légitime,
mais à assumer comme tel — pas à justifier par le coût.

**Plancher géométrique, d'après les mesures du §4.1 :**

- **hauteur** : ~67 mm sans SW1 (52,1 mm de connectique + jeux + marges), ~80 mm avec
- **largeur** : le support ESP32 occupe à lui seul ~36 mm ; il faut y ajouter l'étage
  d'alimentation et l'îlot analogique

Une cible réaliste se situe autour de **55-60 × 70-75 mm**, soit environ 40 % de surface en
moins qu'aujourd'hui. En dessous, on se bat contre la connectique, pas contre le routage.

### 6.5 Rapprocher tous les composants

Deux zones à traiter séparément :

- **l'étage d'alimentation** : à densifier sans réserve. La boucle SYS → L3 → SW → C18/C19 doit
  être la plus courte du PCB. C18 est déjà passé de 8,1 à **2,50 mm** de U4 ; C19 reste à
  3,94 mm et peut encore gagner.
- **l'îlot analogique** : à densifier **entre lui-même**, jamais en le rapprochant des
  convertisseurs. Les 47-49 mm actuels sont un acquis, pas une réserve d'espace.

---

## 7. Questions à trancher avant de dessiner la V9

1. **La carte est-elle alimentée en permanence par le 5 V du rack, ou fonctionne-t-elle sur
   batterie seule ?** C'est cette réponse qui décide du remplacement de SW1.
2. **Combien de temps doit-elle tenir sur batterie ?** Détermine s'il faut un vrai arrêt ou si
   le deep sleep suffit.
3. **Quelle est la hauteur intérieure disponible dans le boîtier ?** Conditionne la
   superposition du module et les composants en face arrière.
4. **Reste-t-on sur 4 couches ?** Le passage en 2 couches est techniquement défendable (le
   MAX31856 amplifie sur son module, à 12 mm des contacts ; mesure continue, pas de RF ;
   boîtier blindé). Décision à prendre **avant** de router, pas après.
5. **Garde-t-on les deux connecteurs batterie (J12 et J14) ?** Un seul suffirait probablement.
6. **Garde-t-on les 5 points de test ?** Ils ne coûtent rien en argent mais consomment de la
   place.

---

## 8. Ce qu'il faut absolument reporter de la V8

Sans discussion :

- l'embase **Omega PCC-SMP-K-5** et la règle d'îlot isotherme
- le connecteur **Würth 632723300011** (compatible 1,6 mm, empreinte KiCad officielle) —
  **avec les quatre VBUS et les quatre GND reliés**, et **une Rd de 5,1 k par broche CC**
- le dimensionnement d'alimentation du §3 (R14, R18/R19, C20 sur +5V, sens de Q2)
- les protections d'entrée F1 + D5 + D11
- la contrainte de la tranche droite
- les modules enfichables et la règle de soudure des supports avec gabarit
- la matrice de câblage ESP32 validée par le tuteur

Et les leçons de méthode consignées dans `Verifications_et_Outils.md` — en particulier :
**changer un symbole déplace les broches mais pas les fils**, et **la DRC de KiCad fait autorité
sur tout script maison**.
