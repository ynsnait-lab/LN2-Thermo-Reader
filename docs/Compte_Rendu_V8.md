# LN2 THERMO-READER V8 — compte rendu de conception

**Projet** ESRF — Groupe Sample Environment — LN2-ACTUATOR
**Carte** lecteur de température thermocouple type K, ESP32 + MAX31856, 3 sources d'alimentation 5 V
**Auteur** Younes Naït Benali (M2, alternance ESRF / YNOV Bordeaux) — CAO KiCad 10
**Base** V7 (« lecteur » allégé) + éléments matériels de la V4 (embase thermocouple, protections d'entrée)
**Date** 26/07/2026 — révision 8.0

---

## 0. En une page

| | V7 | **V8** |
|---|---|---|
| Entrée thermocouple | bornier à vis Phoenix MKDS | **embase Omega PCC-SMP-K-5** (fiche plate miniature type K) |
| USB-C carte | gabarit 6 broches « à vérifier » | **CIE USBTC127 24 br** (RS 895-0556), empreinte tracée sur votre datasheet |
| Protection entrée 5 V | aucune | **polyfuse 1,1 A/33 V + TVS SMAJ5.0A** |
| Courant de charge | 500 mA (R14 = 2 k) | **249 mA** (R14 = 4,02 k) — thermique du SOT-23-5 |
| Réservoir 220 µF | sur V5BST (5,44 V = 86 % du calibre) | **sur +5V** (5,05 V = 80 %), au pied de l'ESP32 |
| Interrupteur | 3ᵉ voie en l'air | **3ᵉ voie à la masse** + R22 de 10 k (le RS 734-7066 est un ON-ON) |
| LED | bord gauche (invisibles, blindage) | **bandeau haut-droit**, visibles par l'ouverture |
| Carte | 76 × 88 mm | **76 × 100 mm**, 4 couches |
| Schéma | aucun (netlist Python) | **hiérarchique 3 feuilles**, ERC-able |

**État de validation — quatre contrôles indépendants, tous au vert** (`tools/verifier_tout.sh`) :
netlist du schéma conforme (128 broches, 33 nets, aucune broche flottante) ; PCB **0 violation** en
justesse (parité, connectivité, isolements, angles, bord) ; **0 violation de DRC** sur la réplique
des règles KiCad (couronnes, pistes en l'air, pastilles GND isolées, freins thermiques,
sérigraphie, courtyards) ; **qualité de routage conforme** (93,7 % d'orthogonalité, îlot analogique
étanche, aucun croisement, paire TC symétrique à 0,04 mm).

---

## 1. Revue de schéma et de composants

### 1.1 Architecture d'alimentation (inchangée sur le principe, validée)

```
bornier 5 V ─ F1 ─ D5(TVS) ─ V5EXT ─┐
                                     ├─D11/D12─► VCHG ─► MCP73831 ─► VBAT (accu 1S externe)
USB-C carte ──────── VBUS_USB ──────┘                │                      │
                                                      └─D13─► SYS ◄─Q2──────┘
                                                                │
                                          SW1 (ON-ON) ─► EN ─► boost TPS61023 (5,44 V)
                                                                │
                                                              D14 ─► rail +5V ─► VIN ESP32
                                                                                      │
                                                                              AMS1117 ─► +3V3 ─► MAX31856
```

Les trois sources sont **exclusives par OR-ing à diodes** et la bascule est **automatique et sans
coupure** : c'est ce que demandait le cahier des charges (« recharge pendant le fonctionnement »).

### 1.2 Le circuit de charge : ce qui va, et les deux corrections

**Ce qui est juste dans la V7 et que j'ai conservé :**

- **Orientation du PMOS de partage de charge (Q2, AO3401A) — correcte.** Source = SYS, drain = VBAT.
  La diode intrinsèque d'un canal P conduit du drain vers la source : elle laisse donc l'accu
  alimenter SYS, mais **interdit toute charge incontrôlée de l'accu par SYS**. C'est le sens que
  beaucoup de schémas se trompent ; le vôtre est bon.
- **MCP73831 : brochage 1=STAT 2=VSS 3=VBAT 4=VDD 5=PROG**, conforme datasheet.
- **Marge d'entrée du chargeur.** Le MCP73831 s'inhibe si VDD < VBAT + 50 mV. Avec un SS34
  (Vf ≈ 0,35 V à 250 mA), VCHG ≈ 4,65 V contre VBAT + 50 mV = 4,25 V au pire : **400 mV de marge**, OK.
- **D14 (SS34) entre V5BST et +5V** : indispensable, il empêche l'USB-C de l'ESP32 (mode
  flash/debug) de refouler dans le boost.
- **Diviseur de contre-réaction du boost R18/R19 = 806 k / 100 k** → Vout = 0,6 × (1 + 8,06) = **5,44 V**,
  donc ≈ 5,05 V sur le rail +5V après D14. R19 ≤ 300 kΩ comme l'exige la datasheet TI. Correct.

**Correction n° 1 — le courant de charge était intenable thermiquement.**

R14 = 2 kΩ programmait 500 mA (I = 1000/R_PROG). Or la dissipation du chargeur linéaire vaut

> P = (V_VCHG − V_BAT) × I_charge = (4,65 − 3,0) × 0,5 = **0,83 W**

dans un SOT-23-5 dont la résistance thermique est de l'ordre de 250 °C/W → +200 °C théoriques.
Le composant ne se détruit pas (il possède une régulation thermique qui replie le courant), mais
il passe sa vie en limitation, chauffe le voisinage — et sur cette carte le voisinage compte,
puisqu'un gradient thermique fausse la compensation de soudure froide.

→ **R14 = 4,02 kΩ (249 mA)**. Pire cas 0,41 W, et seulement ≈ 0,1 W en fin de charge.
Pour un accu de 2000 mAh cela fait C/8 : une charge complète en ≈ 9 h, ce qui est le régime
recommandé pour la longévité d'un élément Li-ion.
*Si vous voulez revenir à 500 mA :* remettre 2 kΩ **et** élargir le plan de cuivre sous U3, en
acceptant le repli thermique au début de charge.

**Correction n° 2 — le réservoir 220 µF était sur le mauvais nœud.**

C20 (220 µF polymère **6,3 V**) était sur V5BST, à 5,44 V, soit **86 % du calibre**. Les
condensateurs polymère aluminium se dératent typiquement à 80 % ; on était juste au-dessus.
En le déplaçant en aval de D14, sur le rail +5V à 5,05 V, on retombe à 80 % **et** le réservoir
se retrouve directement sur la broche VIN de l'ESP32 : les pointes de courant WiFi (jusqu'à
500 mA sur quelques centaines de µs) ne traversent plus la diode. Les 2 × 22 µF (C18/C19) restent
en sortie de boost, comme l'impose l'app note TI.

### 1.3 L'interrupteur : la datasheet dit ON-ON, pas ON-OFF

Votre datasheet RS 734-7066 (page 2, table *SWITCH FUNCTION*) identifie le modèle **1MS1 / Q1111 :
SPDT, POS.1 = ON (2-3), POS.3 = ON (2-1)**. Broche 2 = commun. **Il n'y a pas de position ouverte.**

En V7, la voie « arrêt » aboutissait à une broche 3 en l'air : le niveau bas de EN n'était tenu que
par R17 (100 kΩ), et la broche 3 se comportait en petite antenne. En V8 :

| broche | net | rôle |
|---|---|---|
| 1 | SW1_A | voie MARCHE, alimentée par SYS **via R22 = 10 kΩ** |
| 2 | EN_BOOST | commun |
| 3 | GND | voie ARRÊT — EN franchement à la masse |

R22 apporte deux choses : il **interdit tout court-circuit SYS→GND** pendant le basculement du
contact, et il rend la commande **insensible à la résistance de contact**. C'est important ici :
la datasheet spécifie la résistance de contact à 100 mA, alors que notre contact ne véhicule que
quelques µA (« circuit sec »), régime dans lequel les contacts argent finissent par se sulfurer.
Avec le diviseur 10 k / 100 k, même 10 kΩ de contact dégradé laisse EN ≥ 0,83 × SYS, très
au-dessus du seuil de 0,9 V du TPS61023. *Préférer néanmoins la version à contacts dorés.*

**Pourquoi l'interrupteur agit sur EN et non en coupure du rail SYS :** la datasheet TI du
TPS61023 annonce explicitement « *True disconnection between input and output during shutdown* ».
EN bas coupe donc réellement la sortie — pas besoin de faire passer 1 A de courant batterie par
un contact mécanique. Position ARRÊT + source branchée = **mode charge seule**, ce qui est le
comportement voulu.

### 1.4 Protections de l'entrée 5 V (retour d'un acquis V4)

La V4 protégeait son entrée rack 24 V (polyfuse + TVS) ; la V7 avait tout supprimé en passant en
5 V. Une entrée sur bornier à vis dans un labo finit toujours par recevoir la mauvaise alimentation.

| défaut | protection |
|---|---|
| polarité inversée | D11 (SS34 de l'OR-ing) bloque |
| surtension brève | D5, TVS SMAJ5.0A |
| surtension entretenue (12/24 V branchés par erreur) | D5 conduit → **F1 (PPTC 1,1 A / 33 V) déclenche** puis se réarme |
| court-circuit aval | F1 |

Dimensionnement de F1 : 249 mA de charge + ≈ 600 mA système = 0,85 A < 1,1 A de courant de maintien.
Tenue 33 V pour rester isolant une fois déclenché face à une alimentation 24 V.

*Limite assumée, à connaître :* la TVS écrête à 9,2 V au pic, alors que le VDD maximum absolu du
MCP73831 est de 7 V. Le couple TVS + fusible protège contre les transitoires et fait sauter le
fusible sur un défaut permanent, mais ne garantit pas la survie du chargeur face à 24 V appliqués
en continu. Si ce scénario est crédible dans votre rack, il faudra un vrai OVP (interrupteur de
charge à seuil, type TPS2596) — c'est une évolution V9, pas un correctif V8.

### 1.5 Connectique — ce qui change

- **J_TC = embase Omega PCC-SMP-K-5.** Empreinte SnapEDA vérifiée reprise de la V4, avec le modèle
  STEP correctement orienté (rotation Z +90°, offset −4,05 / +0,05). Pad 1 = P = T+ = TC_P,
  pad 2 = N = T− = TC_N ; S1/S2 sont les fixations métallisées, **sans net** (mécanique seule).
- **J11 = CIE USBTC127 (RS 895-0556), 24 broches.** Empreinte hybride 12 CMS + 12 traversants en
  quinconce + 4 fentes de blindage, tracée sur le plan que vous avez fourni.
  La datasheet donne **VBUS 5 A / GND 1,25 A par broche** : les 4 GND et le blindage sont câblés.
  **VBUS est pris sur les deux contacts traversants B4/B9 seulement** — les contacts CMS A4/A9 de
  la rangée avant sont au pas 0,5 mm et ne peuvent pas être dégagés à nos règles (0,2 mm de piste,
  0,2 mm d'isolement) sans couche signal interne, et 2 × 5 A suffisent très largement pour 1 A.
  Le connecteur mâle relie A4/A9 à B4/B9 en interne : **VBUS reste présent dans les deux sens
  d'insertion**. A5 (CC1) est en revanche câblé impérativement — CC1/CC2 sont précisément
  asymétriques, c'est ce qui permet la détection d'orientation.

---

## 2. Stratégie de placement — la contrainte de blindage

Le boîtier est blindé sur 3 faces ; **seule la tranche droite est ouverte**. Tout découle de là.

```
   x=14                                                                  x=90
 y=12 ┌────────────────────────────────────────────────────────────────────┐
      │ H1                                       TP  R20 D4 PWR    ┌─────┐ │
      │ R22 R17    L3                                R15 D3 CHG    │ SW1 │ │
      │      U4 C17    D14    H2                     R1  D1 OK     └─────┘ │
      │  C18 C19 R18                                 R2  D2 ERR            │
 y=27 │      R19  C20  C1 C2 ╔══════════════════════════════════╗          │
      │                      ║ ÎLOT ISOTHERME (sanctuaire de    ║ ┌──────┐ │
      │  U3 R14 C15 C16      ║  routage 43..79 x 27..57 mm)     ║ │ J_TC │◄── TC K
      │   ← CHARGE Li-ion    ║ U1 MAX31856 ═ paire TC 12,4 mm ► ║ └──────┘ │
 y=57 │                      ╚══════════════════════════════════╝          │
      │  Q2 R21 R16          ← PARTAGE DE CHARGE                 ┌──────┐  │
      │  D13   TP4 TP5                                           │ J13  │◄── 5 V
 y=66 │              couloir : D11 ─ D12 ─ C13 ─ D5 ─ F1  R12 R13└──────┘  │
      │                                                          ┌──────┐  │
      │  J12 (accu 1S)                                           │ J11  │◄── USB-C
 y=80 │                                    ┌─────────────────────┴──────┴──┐│
      │  titre serigraphie      [ANT keepout]│  A1  ESP32 DevKit V1        │◄── USB-C
      │  H3      H4                          │  (enfichable 2x15)          ││
y=112 └────────────────────────────────────────────────────────────────────┘

Bandeau haut (y 14..26) = « bus utilitaire » : c'est par lui que +5V, VCHG,
STAT_N, LED_OK/ERR, EN_BOOST et SW1_A rejoignent l'interrupteur et les LED,
en longeant le bord haut — donc SANS jamais entrer dans l'îlot analogique.
```

### 2.1 Isolation thermique du thermocouple — le point le plus important

**La soudure froide n'est pas dans la puce, elle est aux contacts de l'embase**, là où l'alliage
chromel/alumel rencontre le cuivre. Le MAX31856 mesure la température de *son propre boîtier* pour
compenser. Tout écart de température entre les contacts de l'embase et la puce se traduit
**directement en erreur de mesure** : pour un thermocouple K (≈ 41 µV/°C), 1 °C de gradient = 1 °C
d'erreur, quelle que soit la qualité du convertisseur 24 bits.

Trois décisions en découlent :

1. **Embase et module accolés.** La paire TC mesure **9,84 / 9,94 mm** (0,1 mm d'écart) : les deux
   contacts sont pratiquement à la même température, et à la même température que le module.
2. **Tous les convertisseurs dans la colonne gauche.** Le boost (U4) est à (27 ; 30) et le
   chargeur (U3) à (26 ; 50) ; les contacts de l'embase sont à (74,5 ; 35) et (74,5 ; 49).
   Distances respectives ≈ 48 mm et ≈ 49 mm, soit toute la largeur de la carte. Le boîtier du
   MAX31856, lui, est à ≈ 25 mm de la source chaude la plus proche.
3. **Les plans de masse internes restent PLEINS sous l'îlot.** On lit parfois qu'il faut fendre le
   plan pour isoler thermiquement la zone analogique. C'est un mauvais conseil ici : le plan est
   ce qui *égalise* la température entre l'embase et la puce (il est isotherme à quelques dixièmes
   de degré sur 10 mm), et le fendre casserait le retour de masse et le blindage de la paire TC.
   L'isolation thermique se fait **par la distance**, pas par une fente.

### 2.2 Sanctuaire de routage autour de la paire TC

Un rectangle **62 → 77 mm en X, 33 → 53 mm en Y** est interdit à tout net autre que TC_P, TC_N
et GND. Aucune ligne logique (SPI, LED, CS…) ne longe donc la paire qui porte 40 µV/°C.
La paire est par ailleurs prise en sandwich entre les deux plans de masse internes (In1/In2).

### 2.3 Connectique alignée sur la tranche droite

De haut en bas : **SW1 (21 mm) — embase TC (42 mm) — bornier 5 V (61 mm) — USB-C carte (74 mm) —
USB-C de l'ESP32 (95 mm)**. Aucun connecteur ne débouche sur une face blindée.

Deux remarques mécaniques honnêtes :

- **L'interrupteur RS 734-7066 est un modèle vertical** : son levier sort perpendiculairement à la
  carte, pas par la tranche. Il reste accessible au doigt par l'ouverture droite, mais si votre
  panneau droit est une tôle percée, il faudra soit la version **à sortie coudée** de la même
  famille, soit un inter déporté sur fil court. À trancher avec la mécanique.
- **Même remarque pour les LED** : les 0805 émettent vers le haut. Placées au ras de l'ouverture
  elles se voient en incidence rasante ; pour un vrai marquage en face avant, prévoir des LED
  coudées ou des guides de lumière.

### 2.4 WiFi

L'antenne imprimée de l'ESP32 est au centre-bas de la carte, dans un keepout cuivre 4 couches
(x 38,2 → 45,2 mm). Dans un capot blindé sur 3 faces, **elle ne rayonnera pas correctement, quoi
qu'on fasse au routage.** La recommandation de la V4 reste valable et je la maintiens :
**DevKit à module WROOM-32U + antenne SMA déportée** à travers le panneau droit.

---

## 3. Directives de routage

### 3.1 Empilage

| couche | rôle | épaisseur |
|---|---|---|
| F.Cu | signaux + alimentation | 35 µm |
| In1.Cu | **plan de masse plein** | 15 µm |
| In2.Cu | **plan de masse plein** | 15 µm |
| B.Cu | signaux + alimentation | 35 µm |

Total 1,6 mm, finition HAL sans plomb. Deux plans de masse : la paire TC est blindée dessus/dessous,
et chaque piste rapide dispose d'un plan de retour à 0,21 mm.

### 3.2 Largeurs de pistes — telles que routées

| classe | nets | largeur | isolement | via | justification |
|---|---|---|---|---|---|
| **Charge** | +5V, VBAT | **0,50 mm** | 0,20 | 0,8/0,4 | 0,6 A crête ; 1,5 A admissible à +10 °C |
| **Power** | SYS, VCHG, V5EXT(_RAW), VBUS_USB, V5BST, GND | **0,40 mm** | 0,20 | 0,8/0,4 | 1,1 A max ; 1,2 A admissible |
| | +3V3 | 0,35 mm | 0,20 | 0,8/0,4 | quelques mA (MAX31856 seul) |
| **TC_Diff** | TC_P, TC_N | **0,40 mm** | **0,25** | 0,7/0,35 | robustesse mécanique + isolement renforcé |
| **Boost_SW** | SW_BOOST | **0,25 mm** | 0,20 | — | *voir ci-dessous* |
| **Signal** | SPI_*, MAX_*, LED_*, EN, FB, CC, STAT | **0,20 mm** | 0,20 | 0,6/0,3 | ≤ 5 mA |

**Le cas SW_BOOST mérite une explication.** C'est le nœud de commutation du boost, celui qui porte
le courant crête de l'inductance (jusqu'à 3,7 A d'après la limite de courant du TPS61023). On
voudrait donc une piste large. Mais **la pastille du SOT-563 ne fait que 0,30 mm de large** :
c'est elle, et non la piste, qui est le goulot d'étranglement. La bonne réponse en boost n'est
d'ailleurs pas « large » mais « **courte** » — le nœud SW est l'agresseur dV/dt principal, et ce
qui compte est de minimiser sa *surface*.

L3 a donc été placée **dans l'axe de U4** : la liaison U4.5 → L3.2 est un segment droit, sans coude,
de **2,4 mm au total**. Résistance 4,7 mΩ, soit 4,7 mW à 1 A — négligeable.

> **Action manuelle recommandée dans KiCad (30 s)** : élargir ce segment à 0,4 mm au-delà du
> premier millimètre (garder 0,2 mm dans le dégagement de la pastille). Purement optionnel.

### 3.3 Vias et couture de masse

- **196 vias**, dont **140 vias GND** : couture du blindage sur les 3 faces fermées (pas de ≈ 7 mm),
  ancrage des plans en zone libre (grille 6 mm) et agrafage local sous U3, U4, Q2, L3 et sous
  l'îlot analogique.
- Via signal 0,6/0,3 mm ; via puissance 0,8/0,4 mm (couronne 0,2 mm).
- **Aucun via dans le keepout antenne** (vérifié).

### 3.4 Règles DRC appliquées (déjà écrites dans `LN2_Actuator_V8.kicad_pro`)

| règle | valeur | pourquoi |
|---|---|---|
| isolement minimal | **0,20 mm** | classe standard JLCPCB/PCBWay (capacité 0,127) |
| largeur de piste minimale | **0,20 mm** | idem |
| cuivre ↔ bord de carte | **0,30 mm** | fraisage |
| trou ↔ cuivre / trou ↔ trou | **0,25 mm** | idem |
| diamètre de via minimal | **0,60 mm** | perçage 0,30 |
| couronne de via minimale | **0,13 mm** | |
| perçage traversant minimal | **0,30 mm** | |
| hauteur de texte sérigraphie | **0,50 mm** | capacité fabricant 0,6/trait 0,1 respectée partout |
| `lib_footprint_mismatch` | **ignore** | les empreintes sont volontairement embarquées dans le PCB |

Réglages angulaires : **tout est en H / V / 45°**, aucun coude à angle droit sur une piste de signal.
La contrainte `track_angle` de KiCad n'est volontairement pas activée : elle mesure le même coude
tantôt 45° tantôt 135° selon le sens interne des segments (leçon de la V4). C'est
`tools/validate_v8.py` qui fait foi sur les angles.

### 3.5 Qualité de routage — ce que la DRC ne dit pas

Une DRC à zéro violation ne dit rien de la **lisibilité** d'un routage : la première itération de
cette V8 était DRC-propre et pourtant inexploitable (56 % du cuivre en diagonale d'un bout à
l'autre de la carte, 15 nets étrangers traversant l'îlot analogique). Trois causes, trois
corrections dans `tools/autoroute_v8.py` :

| cause | correction |
|---|---|
| l'A* minimisait la longueur → la diagonale gagne toujours | diagonale à 2,5 (contre 1,414) **+ pénalité de coude** de 0,4 mm : le routeur préfère de longs tronçons droits |
| angles droits partout une fois en Manhattan | **passe finale de chanfreins 45°**, vérifiée contre le cuivre réellement présent, et interdite aux sommets où aboutit une autre branche |
| sanctuaire limité à la paire TC | sanctuaire étendu à **tout l'îlot analogique** |

Résultat mesuré :

| indicateur | 1ʳᵉ itération | **V8 finale** |
|---|---|---|
| cuivre en H/V | 44 % | **93 %** |
| segments | 1869 | **260** |
| nets étrangers dans l'îlot | 15 | **0** |
| vias (dont masse) | 196 (140) | **130 (79)** |
| écart de longueur paire TC | 0,10 mm | **0,04 mm** |
| croisements de nets | 0 | 0 |

Ces six indicateurs sont désormais **contrôlés automatiquement** par
`tools/quality_v8.py`, qui échoue si un seuil est franchi. C'est le garde-fou qui manquait :
`validate_v8.py` répond à « est-ce juste ? », `quality_v8.py` à « est-ce bien routé ? ».

Détours résiduels assumés : **+5V (×1,9) et VCHG (×1,8)**. Ils viennent d'un choix délibéré —
les quatre LED sont au bandeau haut-droit pour être visibles par la seule ouverture du blindage,
alors que leurs sources sont dans la colonne d'alimentation. Ces deux rails n'y transportent que
2 mA (les témoins), le détour est donc sans conséquence électrique ; il est le prix de
l'ergonomie. Si vous préférez l'inverse, ramener D3/D4 et leurs résistances près de U3 et D14
supprime les deux détours et rend les témoins invisibles une fois la carte capotée.

### 3.6 Les 43 violations de la DRC KiCad — causes et corrections

Le premier PCB V8 sortait « 0 violation » de mes propres outils et **43 violations de la DRC de
KiCad**. Mes contrôles avaient six angles morts ; ils sont désormais tous couverts par
`tools/drc_v8.py`, qui reproduit les règles de pcbnew hors KiCad.

| règle KiCad | nb | cause | correction |
|---|---|---|---|
| `annular_width` | 12 | les 12 contacts traversants de l'USB-C : pastille 0,60 mm percée à 0,40 → couronne 0,10 < 0,13 | perçage ramené à **0,32 mm** (couronne 0,14). Élargir la pastille était impossible : le pas de 0,80 mm ne laisse que 0,20 mm entre contacts |
| `unconnected_items` | 11 | pastilles GND **CMS** que le remplissage de zone n'atteignait pas (cernées par d'autres pistes) | **un via de masse dédié par pastille GND CMS** (21 posés) : liaison franche vers les deux plans internes, au lieu de dépendre du remplissage |
| `silk_overlap` | 11 | mes étiquettes posées sur la sérigraphie des empreintes | étiquettes déplacées ; textes de gros gabarit (`MODULE MAX31856`) passés en F.Fab |
| `track_dangling` | 8 | **dégagements de pastille (fan-out) que l'autorouteur n'empruntait pas exactement** : il pouvait les aborder en leur milieu et laisser une queue en l'air | la **pointe du dégagement devient le seul point d'accroche** de l'A* (calée sur un nœud de grille) : la jonction se fait forcément dessus. Plus un filet de sécurité qui retire les dégagements inutilisés |
| `starved_thermal` | 6 | freins thermiques à 1 rayon au lieu de 2 | zones en **liaison pleine** pour les CMS, **frein thermique conservé sur les 7 empreintes traversantes** (`zone_connect 1`) pour rester soudables au fer |
| `silk_edge_clearance` | 5 | contours de sérigraphie de l'embase TC, du support ESP32 et de l'interrupteur qui débordaient de la carte | traits hors carte passés en F.Fab, cadre du support ESP32 rétréci |
| `courtyards_overlap` | 1 | R22 sur le trou M3 H1 | R22 déplacé — et surtout : mon analyseur **ignorait les courtyards circulaires** (les trous M3), il est corrigé |

Deux bogues de mon outillage corrigés au passage, qui expliquaient les angles bizarres que vous
aviez repérés :

- les vias de masse étaient placés avec des `cos/sin`, ce qui donnait un tronçon à **0,003 mm de
  la verticale** — ni horizontal, ni vertical, ni à 45°. Ils utilisent désormais des directions
  entières.
- une passe d'élagage itérative rognait **deux tronçons qui se soutenaient mutuellement**, cassant
  le net. Remplacée par une décision unique et sûre, qui ne touche jamais à un tronçon issu du
  routage.

Angles mesurés sur les 306 segments du PCB final : **0° (131), 45° (30), 90° (142), 135° (21)** —
aucun autre angle.

**Deuxième rapport DRC (26 violations) — la leçon.** Une seconde passe de KiCad a révélé que mon
contrôleur acceptait une piste **tangente** au contour d'une pastille comme connectée, alors que
pcbnew exige un vrai recouvrement ; et qu'il **exemptait les objets d'une même empreinte** en
sérigraphie, ce que KiCad ne fait pas. Les deux tolérances sont corrigées.
La cause matérielle, elle, était unique : l'A* s'arrêtait sur la première cellule de pastille
atteinte — souvent le bord, parfois le coin. Le but de l'A* est désormais **la cellule du centre
de la pastille**. J'avais d'abord tenté de rattraper cela en aval, en tirant un segment droit vers
le centre : cela a produit **88 segments à angle quelconque**. Corriger en aval ne remplace pas
corriger à la source.

### 3.7 Vérification automatique

```bash
cd 03_KiCad/LN2_Actuator_V8/tools
./verifier_tout.sh          # lance les quatre contrôles ci-dessous
```

| outil | question à laquelle il répond |
|---|---|
| `check_sch_v8.py` | le schéma dit-il la même chose que `netlist_v8.py` ? |
| `validate_v8.py` | le PCB est-il **juste** ? (parité, connectivité, isolements, angles, bord) |
| `drc_v8.py` | **les 12 règles que KiCad applique réellement** : couronnes, perçages, trou-à-trou, pistes et vias en l'air, pastilles GND isolées, freins thermiques, sérigraphie (chevauchement + débord), hauteur/épaisseur de texte, courtyards |
| `quality_v8.py` | le routage est-il **bien fait** ? (orthogonalité, sanctuaire, détours, symétrie TC) |

Résultat actuel :

```
OK NETLIST SCHEMA V8 CONFORME - 128 broches verifiees, 33 nets,
   aucune broche flottante ni net parasite

pads=173 segments=260 vias=130 nets attendus=33
✔ AUCUNE VIOLATION — parité, connectivité, clearances, angles,
  keepout, bord, silk, courtyards OK

OK QUALITE DE ROUTAGE CONFORME - 260 segments, 1441 mm de cuivre
```

---

## 4. Chaîne d'outils

| fichier | rôle |
|---|---|
| `tools/netlist_v8.py` | **source de vérité** : nets, pads, no-connect (+ tout le raisonnement en commentaires) |
| `tools/schgen.py` | place un symbole puis raccorde ses broches d'après leur position **réelle** en bibliothèque (plus aucune coordonnée de fil saisie à la main) |
| `tools/sheet_v8_mcu.py`, `sheet_v8_alim.py`, `gen_sch_v8.py` | génèrent le schéma hiérarchique 3 feuilles |
| `tools/check_sch_v8.py` | reconstruit la netlist depuis le `.kicad_sch` et la compare à la référence |
| `tools/gen_v8.py` | génère le PCB (placement, contour, zones, sérigraphie) |
| `tools/autoroute_v8.py` | autorouteur A* sur grille 0,1 mm, 2 couches signal, avec dégagements de pastilles à pas fin et sanctuaire thermocouple |
| `tools/quality_v8.py` | **juge de la qualité** : orthogonalité, sanctuaire analogique, détours, symétrie TC, vias, croisements |
| `tools/validate_v8.py` | juge de la justesse : parité, connectivité, isolements, angles, keepout, bord, sérigraphie, courtyards |
| `tools/gen_bom_v8.py` | BOM depuis le PCB réel |
| `tools/export_gerbers_v8.sh` | gerbers + perçages + positions + STEP + PDF du schéma (kicad-cli) |

**Deux bogues corrigés dans l'outillage hérité de la V7**, qui vous serviront aussi ailleurs :

1. `math.ceil((0.2 + 0.1) / 0.1)` renvoie **4** et non 3, parce que `0.2 + 0.1 = 0.30000000000000004`
   en virgule flottante. L'autorouteur gonflait donc **tous** les isolements de 0,1 mm, ce qui
   rendait mécaniquement indégageables les pastilles à pas fin. Corrigé par un `round(..., 6)`
   avant le `ceil`.
2. Le test de place des vias de masse était dimensionné pour un via de 0,6 mm alors que le
   générateur les émet en 0,8 mm — d'où un via trop près d'une pastille.

---

## 5. Checklist avant fabrication

**À faire dans KiCad (10 min)**

1. Ouvrir `LN2_Actuator_V8.kicad_pro` → pcbnew → touche **B** (remplir les zones) → **DRC**.
2. Éditeur de schéma → **ERC** (le schéma porte les PWR_FLAG nécessaires).
3. Vérifier en 3D l'orientation de l'embase J_TC (bouche vers +X, débordant du bord droit).
4. *Optionnel* : élargir le segment SW_BOOST à 0,4 mm au-delà du dégagement (§ 3.2).

**À vérifier physiquement — le seul vrai point ouvert**

5. **Imprimer l'empreinte de J11 (USB-C USBTC127) à l'échelle 1:1 et y poser le connecteur.**
   L'empreinte a été tracée d'après le plan CIE que vous avez fourni, mais l'entraxe des pattes de
   blindage relevé sur le dessin (12,28 / 12,47 mm) ne correspond pas exactement à l'empreinte
   héritée (±4,49 mm). **C'est le seul élément de la carte que je ne peux pas garantir sans avoir
   la pièce en main.** À recouper avant de lancer la fabrication.

**Commandes / mécanique**

6. Interrupteur : confirmer vertical ou coudé selon le panneau droit (§ 2.3) ; préférer les
   contacts dorés.
7. Accu 1S **avec PCM obligatoire** (c'est lui qui protège contre l'inversion et la sous-tension
   côté accu — la carte ne le fait pas).
8. Barrettes femelles : souder les 2 × 1x15 **avec l'ESP32 enfiché dessus** comme gabarit.
9. WiFi : décider WROOM-32U + SMA déportée (§ 2.4).
10. `tools/export_gerbers_v8.sh` → contrôle visuel des gerbers → commande.

---

## 6. Ce que je n'ai pas fait, et pourquoi

- **Pas d'OVP actif sur l'entrée 5 V.** Le couple TVS + polyfuse couvre les transitoires et les
  défauts francs ; un vrai OVP (TPS2596 ou équivalent) serait nécessaire pour survivre à 24 V
  appliqués en permanence. À arbitrer selon le risque réel dans votre rack (§ 1.4).
- **Pas de protection d'inversion côté accu.** Elle est déléguée au PCM du pack, ce qui est la
  pratique courante et évite une chute de tension supplémentaire dans le chemin de décharge.
- **Pas de fente dans les plans de masse** sous l'îlot analogique : contre-productif ici (§ 2.1).
- **Pas d'étage relais** : la V7/V8 est une carte « lecteur de température ». IO26 et IO27 restent
  libres et accessibles sur les barrettes si l'actionneur revient au programme.

---

## 7. Hiérarchie du schéma — le piège des feuilles « non affiliées »

Si KiCad n'associe pas les feuilles filles au projet, deux champs sont à vérifier — ce sont les
deux qui étaient faux dans la première livraison :

1. **`LN2_Actuator_V8.kicad_pro` → `schematic.top_level_sheets[0].uuid`** doit être **exactement**
   l'uuid déclaré en tête de `LN2_Actuator_V8.kicad_sch`. Le mien avait gardé l'uuid de racine
   hérité de la V7 : KiCad cherchait une racine inexistante. Le champ `sheets` doit lister la
   racine **et** chaque feuille fille (`[uuid, numéro de page]`).
2. **Une feuille FILLE ne doit pas contenir de bloc `(sheet_instances …)`.** Ce bloc est la
   signature d'une feuille racine ; en le laissant, KiCad traite chaque fille comme la racine
   d'une autre hiérarchie. Le numéro de page d'une fille vit dans le bloc
   `(sheet … (instances …))` de sa feuille **parente**.

`tools/gen_sch_v8.py` synchronise maintenant le `.kicad_pro` automatiquement après chaque
génération, et `tools/schlib.py` n'écrit plus de `sheet_instances` dans les feuilles filles.
