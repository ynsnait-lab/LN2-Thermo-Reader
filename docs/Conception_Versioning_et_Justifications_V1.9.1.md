# LN2 THERMO-READER V1.9.1 — Conception, versioning et justification des choix

**Projet** ESRF — Groupe Sample Environment — LN2-ACTUATOR
**Carte** Lecteur de température thermocouple type K, ESP32 + MAX31856, 3 sources 5 V
**Auteur** Younes Naït Benali — Alternant ESRF / YNOV Bordeaux M2
**Version** 1.9.1 — 53,8 × 56,5 mm, 4 couches, montage double face
**État** ERC 0 erreur · DRC 0 violation · prête à commander
**Date** août 2026

---

## 1. Le projet en une page

Le groupe Sample Environment utilise un montage de mesure de température par thermocouple pour le
suivi de niveau d'azote liquide. Ce montage existait sous forme de **câblage volant** : un ESP32,
un module MAX31856, un thermocouple, et des fils.

Cette carte remplace ce câblage volant par un circuit imprimé.

**Ce qu'elle fait :** elle lit un thermocouple de type K, numérise la mesure via un MAX31856, et
met le résultat à disposition d'un ESP32 qui porte l'intelligence applicative. Elle s'alimente
indifféricamment par un bornier 5 V, un connecteur USB-C, ou un accu Li-ion — et bascule de l'une
à l'autre sans coupure.

**Ce qu'elle n'est pas :** ce n'est pas un actionneur. L'étage relais qui existait jusqu'à la V4 a
été supprimé. Les GPIO IO26 et IO27 sont restés libres en conséquence, et restent accessibles sur
les barrettes si la fonction revient un jour au programme.

**Ce qui la caractérise :** elle est **modulable**. L'ESP32 et le module MAX31856 sont enfichables,
le thermocouple se branche, l'alimentation et la batterie passent par des borniers à vis. Rien
n'est soudé de ce qui peut tomber en panne ou évoluer.

---

## 2. Le besoin, et pourquoi il est formulé ainsi

### 2.1 Le point de départ

Le cahier des charges initial n'était pas rédigé. Il tenait dans une intention :

> *« On veut nous simplifier la tâche et assainir tout ça avec un PCB. »*

C'est une formulation honnête d'un besoin réel, et c'est aussi la source de la plupart des
itérations de ce projet : chaque version a servi, en partie, à **découvrir la spécification**
plutôt qu'à l'appliquer.

### 2.2 Les exigences telles qu'elles se sont stabilisées

| # | exigence | origine |
|---|---|---|
| E1 | Mesurer une température par thermocouple type K | fonction principale |
| E2 | **Tout ce qui peut casser doit être démontable** | prototype, pas de confiance aveugle dans le montage |
| E3 | Trois sources d'alimentation : bornier 5 V, USB-C, batterie | usage en labo, en rack, et en autonome |
| E4 | Bascule entre sources **sans coupure**, recharge en fonctionnement | l'ESP32 ne doit jamais redémarrer |
| E5 | Protections d'entrée | un bornier à vis en labo finit toujours par recevoir la mauvaise alimentation |
| E6 | Encombrement réduit | demande du tuteur — intégration et coût |
| E7 | Petite série : 5 cartes d'abord, une vingtaine à terme | ordre de grandeur du besoin |

### 2.3 L'exigence E2, et ce qu'elle implique réellement

C'est celle qui structure toute la carte, et c'est celle qu'on comprend le moins de l'extérieur.

L'ESP32 et le module MAX31856 sont **enfichables sur barrettes**. Le thermocouple se branche sur
une embase. L'alimentation, la batterie et la liaison vers le module passent par des **borniers à
vis**.

Conséquence directe : le signal thermocouple traverse quatre contacts à vis entre l'embase et la
puce. On pourrait y voir un compromis subi — **c'en est un choix assumé.** Le module MAX31856 est
la pièce la plus susceptible d'évoluer ou de tomber en panne ; il doit pouvoir être remplacé sans
fer à souder. Le prix de cette liberté, ce sont ces contacts.

Ce qui reste vrai malgré tout : les deux vis d'un même bornier sont à 5 mm l'une de l'autre, donc
à la même température, et les FEM parasites cuivre/laiton qu'elles créent **s'annulent**. La
soudure froide reste bien aux contacts de l'embase, là où elle doit être.

---

## 3. Les contraintes de conception

### 3.1 Thermique — la contrainte maîtresse

> **La soudure froide du thermocouple se trouve aux contacts de l'embase J_TC1, pas dans la puce
> MAX31856.**

Le MAX31856 compense la soudure froide en mesurant **sa propre** température. Si l'embase et le
module ne sont pas à la même température, la compensation est fausse, et l'erreur se reporte
intégralement sur la mesure.

Un thermocouple de type K produit **41 µV/°C**. Donc :

> **1 °C d'écart entre l'embase et la puce = 1 °C d'erreur de mesure**, quelle que soit la qualité
> du convertisseur 24 bits qui suit.

Toute la stratégie de placement de cette carte découle de cette phrase. C'est elle qui a justifié
de descendre l'intégralité de l'étage de conversion dans le coin opposé de la carte.

### 3.2 Électrique

- Trois sources exclusives, bascule automatique **sans configuration et sans coupure**
- Recharge de l'accu **pendant** le fonctionnement
- Protection contre l'inversion de polarité et la surtension sur l'entrée bornier
- Accu Li-ion 1S **impérativement protégé (PCM)** — la carte ne protège ni contre l'inversion
  côté accu, ni contre la sous-tension

### 3.3 Mécanique

- Modules enfichables, connectique débranchable
- Encombrement minimal
- Perspective d'empilage en rack (voir §8.4)

---

## 4. Historique des versions — le chemin parcouru

| version | ce qu'elle était | pourquoi elle a évolué |
|---|---|---|
| **V1.0 / V1.1** | Module clip-on, ESP32 38 broches, thermocouple sur bornier à vis et straps | base de travail, revue d'ingénieur intégrée |
| **V1.3** | Module 100 % enfichable, diagnostic FLT/DRDY, étage relais universel | premier jet cohérent |
| **V2 / V2.1** | MAX31856 en **puce soudée** au lieu du module ; V2.1 ajoute l'embase thermocouple | **écartée** — le tuteur conserve le module enfichable |
| **V3** | Synthèse pour le matériel réel : ESP32 30 broches, module enfichable, embase, relais | version retenue à l'époque |
| **V4** | Version « complète » : entrée rack **24 V** protégée, étage relais, alimentation 3 sources, 115 × 95 mm | trop poussée et trop complexe pour le besoin réel |
| **V7** | Version « lecteur » allégée : passage en 5 V, **suppression du relais**, plus aucune protection d'entrée | trop dépouillée — les protections manquaient |
| **V8** | Base V7 **+** réintroduction des acquis V4 : embase dédiée, protections, triple alimentation, schéma hiérarchique. 76 × 100 mm | bonne, mais **composants en face avant uniquement** |
| **V1.9** | Refonte compacte : 53,8 × 56,5 mm, **double face**, superposition des modules, suppression de l'interrupteur | version de fabrication |
| **V1.9.1** | Corrections de placement, assainissement schéma↔PCB, BOM complète, SYS élargi à 0,50 mm | jalon validé — ERC 0, DRC 0 |
| **V1.9.2** | **Protection thermique de charge** (MCP73833 + NTC), polyfuse batterie, connecteur détrompé, sérigraphie de polarité | **version de fabrication — voir §13** |

### 4.1 Ce que chaque grand virage a coûté et rapporté

**V4 → V7 : la suppression du relais et du 24 V.**
Le besoin réel était la lecture de température, pas l'actionnement. Retirer l'étage relais et
l'entrée rack 24 V a supprimé un buck complet (LMR51430 + self 10 µH), un MOSFET, une roue libre,
un bornier et une TVS 26 V. Gain : environ 40 % de la complexité. Perte : les protections d'entrée
sont parties avec, ce qu'il a fallu réparer en V8.

**Leçon :** en simplifiant, on emporte parfois ce qu'on voulait garder. Une suppression se fait
composant par composant, pas par blocs.

**V8 → V1.9 : le passage en double face.**
Jusqu'à la V8, **tous les composants étaient en face avant**. C'était un choix délibéré : il
permettait un assemblage simple face, donc le tarif « Economic » chez JLCPCB.

Le passage en double face était la seule façon d'atteindre l'encombrement demandé. Il coûte le
passage en tarif « Standard » — deux passages de refusion, deux pochoirs. Il rapporte :

- **60 % de surface en moins** : 7 600 mm² → 3 040 mm²
- la possibilité de placer les LED **sur les deux faces**, donc de les rendre visibles quel que
  soit le sens de montage de la carte
- la place pour glisser des composants **sous les modules surélevés**

**Et il valide rétroactivement le choix des 4 couches.** Avec des composants des deux côtés et
deux plans de masse internes, l'empilage 4 couches n'est plus un confort : il devient la condition
pour garder une masse continue sous la zone de mesure.

**V1.9 : la suppression de l'interrupteur SW1.**
SW1 occupait 9,4 mm sur la tranche droite, dans une carte où la connectique était le facteur
limitant. Sa suppression a posé un problème immédiat : R17 (100 kΩ) tient la broche EN de
l'élévateur à la masse. Sans rien pour la remonter, **l'élévateur ne démarre jamais**.

La solution retenue est décrite au §5.6 : un diviseur permanent SYS → R22 → EN → R17 → GND.
Coût : 38 µA de consommation permanente. Gain : 9,4 mm de tranche, plus le volume du basculeur,
plus la disparition du problème mécanique du levier qui ne sortait pas par le panneau.

---

## 5. Justification composant par composant

Notation : **[F]** = face avant, **[B]** = face arrière (dos).

### 5.1 Chaîne de mesure

```
thermocouple K → J_TC1 (soudure froide) → J15 → 2 fils torsadés → module MAX31856 → SPI → ESP32
```

| réf | valeur / référence | rôle | pourquoi cette valeur et ce placement |
|---|---|---|---|
| **J_TC1** [F] | Omega **PCC-SMP-K-5-R** | Embase thermocouple type K | **C'est ici qu'est la soudure froide.** Embase à fiche plate miniature, standard IEC. Placée sur la tranche droite pour être accessible. Le suffixe **-R** n'ajoute qu'un clip plastique pour un TO-92 (inutilisé ici) — corps et broches identiques à la PCC-SMP-K-5, l'empreinte est la même |
| **U1** [F] | Module Adafruit **3263** sur barrette 1×9 | Amplification + CAN 24 bits + compensation | **Enfichable** (exigence E2). Alimenté en **+3V3 et jamais en 5 V** : les adaptateurs de niveau du module se référencent sur VIN — en 5 V, MISO renverrait du 5 V sur un GPIO de l'ESP32 et le détruirait |
| **J15** [B] | Phoenix MKDS 1,5/2-5,08 | Liaison vers le bornier du module | Permet de débrancher le module sans dessouder. Placé **dans l'îlot analogique**, à 10,8 et 11,7 mm des contacts de l'embase |
| **A1** [F] | Support ESP32 DevKit V1, 2 barrettes 1×15 | Intelligence applicative | Entraxe des rangées 22,86 mm. **Enfichable.** Les barrettes doivent être soudées **avec l'ESP32 en place comme gabarit** |

**Routage de la paire TC** — TC_P : 11,7 mm · TC_N : 10,8 mm · largeur 0,40 mm · isolement
renforcé à **0,25 mm** (netclasse dédiée `TC_Diff`, contre 0,20 mm partout ailleurs).

> **Pourquoi 0,40 mm pour un signal de quelques microvolts ?** Pas pour le courant — il n'y en a
> aucun. Pour la **robustesse mécanique** de la piste et pour maximiser la surface de couplage
> avec les plans de masse qui l'entourent. Une piste large et courte, entre deux plans, est le
> meilleur blindage disponible sans coût supplémentaire.

**Matrice de câblage ESP32 ↔ MAX31856** — validée par le tuteur, inchangée depuis la V3 :

| MAX31856 | ESP32 | net |
|---|---|---|
| SCK | IO14 | SPI_SCK |
| SDO (MISO) | IO12 | SPI_MISO |
| SDI (MOSI) | IO13 | SPI_MOSI |
| CS | IO15 | MAX_CS_N |
| FLT | IO34 | MAX_FLT_N |
| DRDY | IO35 | MAX_DRDY_N |
| VIN | 3V3 | +3V3 |

> IO12 est une broche de strapping de l'ESP32. Son usage en MISO est validé, mais c'est un point
> à connaître si l'ESP32 refuse un jour de démarrer.

---

### 5.2 Entrée 5 V et protections

| réf | valeur | rôle | justification |
|---|---|---|---|
| **J13** [B] | Phoenix MKDS 1,5/2-5,08 | Entrée bornier 5 V | Bornier à vis : robuste, pas de connecteur propriétaire, compatible avec un futur rail d'alimentation en rack |
| **F1** [F] | **Littelfuse 1812L110/33MR** — PPTC 1,1 A / 2,2 A / 33 V | Fusible réarmable | **Dimensionnement :** 249 mA de charge + ≈ 600 mA système = 0,85 A, sous les **1,1 A de courant de maintien**. Tenue **33 V** pour rester isolant une fois déclenché face à une alimentation 24 V branchée par erreur |
| **D5** [F] | **SMAJ5.0A** — TVS unidirectionnelle, standoff 5,0 V, clamp 9,2 V | Écrêtage des transitoires | Standoff à 5,0 V : transparente en fonctionnement normal, conduit dès qu'une surtension apparaît. Sur défaut entretenu, elle conduit assez pour **faire déclencher F1** |
| **C13** [F] | 22 µF X5R 25 V, 1210 | Réservoir d'entrée | Calibré **25 V** et non 6,3 V : une céramique X5R perd 20 à 40 % de sa capacité sous polarisation. Un 25 V à 5 V conserve l'essentiel de sa valeur |

**La limite assumée de cette protection.** La TVS écrête à **9,2 V** au pic, alors que le VDD
maximum absolu du MCP73831 est de **7 V**. Le couple TVS + polyfuse protège contre les transitoires
et fait sauter le fusible sur un défaut permanent, mais **ne garantit pas la survie du chargeur
face à 24 V appliqués en continu**. Un vrai OVP à seuil (type TPS2596) serait nécessaire pour ce
scénario. C'est un arbitrage, pas un oubli : il est documenté depuis la V8.

---

### 5.3 OR-ing des trois sources

```
bornier 5 V ─ F1 ─ D5 ─ V5EXT ─ D11 ─┐
                                      ├─► VCHG ─ D13 ─► SYS
USB-C carte ──────── VBUS_USB ─ D12 ─┘
```

| réf | valeur | rôle | justification |
|---|---|---|---|
| **D11** [F] | SS34 — Schottky 40 V / 3 A, SMA | OR-ing bornier + **anti-inversion** | Double fonction : elle empêche l'USB-C de refouler vers le bornier, **et** bloque une inversion de polarité sur J13 |
| **D12** [F] | SS34 | OR-ing USB-C | Symétrique de D11 |
| **D13** [F] | SS34 | VCHG → SYS | Alimente le système depuis la source externe |
| **D14** [F] | SS34 | V5BST → +5V | **Empêche l'USB de l'ESP32 de refouler dans l'élévateur** quand on flashe le DevKit |

> **Pourquoi des Schottky et pas des diodes classiques ?** Chute directe de 0,30 à 0,40 V au lieu
> de 0,7 V. Sur une chaîne qui en traverse deux (D11 puis D13), l'économie est de 0,6 V — ce qui
> compte pour laisser au chargeur sa marge de fonctionnement.

> **Pourquoi du 3 A alors qu'on n'en consomme que 0,8 ?** Parce que la chute directe d'une Schottky
> diminue quand on la surdimensionne. Une SS34 à 400 mA chute 0,32 V là où une SS14 (1 A) en
> chuterait 0,45. Le boîtier SMA coûte le même prix.

---

### 5.4 Charge de l'accu Li-ion

| réf | valeur | rôle | justification |
|---|---|---|---|
| **U3** [F] | **MCP73831T-2ACI/OT**, SOT-23-5 | Chargeur Li-ion 1S, 4,2 V | Chargeur linéaire complet en 5 broches. VDD 3,75 – 6 V, compatible avec VCHG ≈ 4,65 V |
| **R14** [F] | **4,02 kΩ ±1 %** | **Programme le courant de charge** | I = 1000/R = **249 mA**. Voir l'encadré ci-dessous |
| **C15** [F] | 4,7 µF 16 V, 0805 | Découplage VCHG | À **4,8 mm** de U3 |
| **C16** [F] | 4,7 µF 16 V, 0805 | Découplage VBAT | À **6,1 mm** de U3 |
| **J14** [B] | Phoenix MKDS 1,5/2-5,08 | Connecteur accu (V1.9.1) | Bornier à vis. **Sans détrompeur → risque d'inversion, voir §13.9** |
| **J12** [B] | JST S2B-PH-K-S | Connecteur accu | Non monté en V1.9.1. **Peuplé en V1.9.2 et devient le raccordement nominal** : détrompé, donc inversion impossible |

> ### ⚠ RÉFÉRENCE BATTERIE — UNE SEULE AUTORISÉE
>
> # **RS PRO `144-9406`** — 18650 Li-ion 3,7 V / 2,6 Ah, 69 × 19 mm, sortie sur fils
> ## **AVEC PROTECTION INTÉGRÉE (PCM)**
>
> **La carte ne protège PAS la batterie.** Ni contre l'inversion, ni contre la décharge profonde,
> ni contre le court-circuit. Toute la sécurité repose sur le circuit intégré au pack.
>
> Seuils garantis par sa datasheet — ils sont la **preuve documentaire** de la présence d'une
> protection :
>
> | protection | seuil |
> |---|---|
> | Surcharge | 4,25 V ±35 mV |
> | Décharge profonde | 2,50 V ±100 mV |
> | Surintensité | 3 à 6 A |
> | Court-circuit | coupure en 5 ms max |
>
> **❌ Ne jamais utiliser RS `206-036`** (18650, 64,9 × 18,3 mm) : c'est une **cellule nue**, sans
> aucune protection. Les dimensions le trahissent — une 18650 protégée mesure toujours 68 à 70 mm
> de long et 18,6 à 19 mm de diamètre.
>
> **Règle générale :** si la datasheet ne donne pas de seuils de protection, la cellule n'est pas
> protégée. Dans ce cas, ajouter un module BMS 1S externe **avant** tout branchement.

> ⚠ **J12 et J14 sont en parallèle sur VBAT.** Ne jamais brancher deux accus simultanément :
> deux éléments Li-ion en parallèle à des états de charge différents produisent un courant
> d'égalisation non maîtrisé.

#### Encadré — pourquoi 249 mA et pas 500 mA

C'est l'une des décisions les mieux justifiées de la carte, et elle vient directement de la
contrainte thermique du §3.1.

Avec R14 = 2 kΩ, le courant de charge serait de 500 mA. La dissipation dans le chargeur linéaire
vaut alors :

> P = (V_VCHG − V_BAT) × I = (4,65 − 3,0) × 0,5 = **0,83 W**

dans un SOT-23-5 dont la résistance thermique est de l'ordre de **250 °C/W**. Le composant ne se
détruit pas — il possède une régulation thermique qui replie le courant — mais il **passe sa vie
en limitation** et chauffe son voisinage.

Sur une carte ordinaire, ce serait acceptable. Ici, un gradient thermique fausse la compensation
de soudure froide. On ne peut donc pas se le permettre.

Avec **R14 = 4,02 kΩ → 249 mA** : pire cas **0,41 W**, et seulement ≈ 0,1 W en fin de charge.
Pour un accu de 2 000 mAh cela fait C/8, soit une charge complète en environ 9 heures — qui est
précisément le régime recommandé pour la longévité d'un élément Li-ion.

**On a donc échangé du temps de charge contre de la précision de mesure et de la durée de vie
de l'accu.** C'est un bon échange pour cette application.

---

### 5.5 Partage de charge — le power-path

C'est le circuit qui permet la bascule sans coupure exigée par E4.

| réf | valeur | rôle | justification |
|---|---|---|---|
| **Q2** [F] | **AO3401A** — PMOS −30 V / −4 A, SOT-23 | Interrupteur de décharge de l'accu | **Source = SYS, Drain = VBAT.** Voir l'encadré |
| **R16** [F] | 100 kΩ | Rappel de grille vers la masse | Rend Q2 passant quand la source externe disparaît |
| **R21** [F] | **0 Ω** | Pont VCHG → grille | Rend Q2 bloqué quand une source externe est présente. En 0 Ω et non en fil : **pont de configuration** permettant d'insérer une résistance si le comportement doit être ajusté |

#### Encadré — le sens de Q2, et pourquoi tant de schémas se trompent

La **diode intrinsèque** d'un MOSFET canal P conduit du **drain vers la source**.

En câblant **S = SYS** et **D = VBAT**, cette diode :

- **laisse** l'accu alimenter SYS dès que SYS descend sous VBAT — donc la bascule est instantanée,
  même avant que le MOSFET ne devienne franchement passant
- **interdit** toute charge incontrôlée de l'accu par SYS — seul U3 charge l'accu, et il le fait
  proprement

Câblé dans l'autre sens, le circuit chargerait l'accu à travers la diode intrinsèque, sans
limitation ni contrôle de tension. Sur un Li-ion, c'est dangereux.

**Chronologie réelle d'une bascule :**

| instant | événement |
|---|---|
| t = 0 | la source externe disparaît, VCHG s'effondre |
| t < 1 µs | SYS descend, la **diode intrinsèque de Q2** conduit, l'accu prend le relais avec 0,7 V de chute |
| t ≈ 0,5 s | la grille finit de descendre à travers R16, Q2 devient franchement passant, la chute tombe à 50 mV |

L'élévateur accepte une entrée de 0,5 à 5,5 V. Le rail +5 V ne bouge donc **à aucun moment**.
C'est exactement le comportement demandé.

---

### 5.6 Élévateur de tension

| réf | valeur | rôle | justification |
|---|---|---|---|
| **U4** [F] | **TI TPS61023DRLR**, SOT-563 | Élévateur synchrone SYS → 5,44 V | *True load disconnect* : la sortie est réellement coupée quand EN est bas. Limite de commutation 3,7 A, entrée 0,5 à 5,5 V |
| **L3** [F] | **XGL4020-102MEC** — 1 µH, 8,2 mΩ, **Isat 8,8 A**, blindée, 4×4 mm | Self de l'élévateur | Isat 8,8 A contre 3,7 A de limite de commutation : elle ne saturera jamais. Blindée pour ne pas rayonner vers l'îlot analogique. À **4,6 mm** de U4 |
| **C17** [F] | 22 µF 25 V, 1210 | Réservoir d'entrée | À **4,5 mm** de U4 |
| **C18** [F] | 22 µF 25 V, 1210 | Sortie de l'élévateur | À **3,5 mm** de U4 |
| **C19** [F] | 22 µF 25 V, 1210 | Sortie de l'élévateur | À **3,8 mm** de U4. Deux condensateurs en sortie, conformément à la note d'application TI |
| **R18** [B] | **806 kΩ ±1 %** | Contre-réaction, branche haute | À **2,0 mm** de U4 |
| **R19** [B] | **100 kΩ ±0,1 %** | Contre-réaction, branche basse | À **3,4 mm** de U4 |
| **R22** [B] | **10 kΩ** | Série sur la voie de validation | Voir l'encadré EN_BOOST |
| **R17** [B] | **100 kΩ** | Rappel de EN vers la masse | Idem |

#### Calcul de la tension de sortie

> V5BST = 0,6 × (1 + R18/R19) = 0,6 × (1 + 806/100) = **5,436 V**

Après la chute de D14 (≈ 0,35 V), le rail +5 V se retrouve à **5,09 V** — dans la fenêtre VIN
du DevKit ESP32.

**Pourquoi ±1 % suffit sur R18.** Avec R18 à ±1 %, la sortie varie de 5,39 à 5,48 V, soit
**5,04 à 5,13 V** après D14. Toute cette plage est confortable pour l'entrée VIN de l'ESP32. Un
±0,1 % aurait coûté quarante fois plus cher pour un bénéfice nul.

**R19 ≤ 300 kΩ** est une exigence explicite de la datasheet TI, respectée avec 100 kΩ.

#### Encadré — pourquoi R18 et R19 sont collées à U4

La broche FB est **l'entrée la plus sensible d'un convertisseur à découpage** : c'est elle qui
fixe la tension de sortie. Avec un diviseur 806 k / 100 k, l'impédance de ce nœud vaut
**806 k ∥ 100 k = 89 kΩ**. Une piste longue à cette impédance capte tout ce qui rayonne autour.

Dans une version intermédiaire de cette carte, R18 et R19 se trouvaient à **29 mm** de U4, avec
43 mm de piste de contre-réaction. Le symptôme attendu n'aurait pas été une panne, mais une
**tension de sortie qui dérive ou oscille sous charge** — c'est-à-dire un rail d'alimentation
instable pour l'ESP32.

Elles ont été ramenées à **2,0 et 3,4 mm**, au dos, juste sous le boîtier de U4. La contre-réaction
mesure moins de 5 mm. C'est la disposition demandée par la note d'application TI.

#### Encadré — le remplacement de l'interrupteur

SW1 a été supprimé en V1.9. Il pilotait la broche EN de l'élévateur. Sans remplacement,
R17 aurait maintenu EN à la masse et **la carte ne se serait jamais allumée**.

Le circuit retenu :

```
SYS ──R22 10k──┬── EN (U4 broche 2)
               │
             R17 100k
               │
              GND
```

> EN = SYS × R17/(R17 + R22) = SYS × 100/110 = **0,909 × SYS**

| condition | SYS | EN | seuil TPS61023 | marge |
|---|---|---|---|---|
| Accu à plat | 3,0 V | 2,73 V | 0,9 V | ×3,0 |
| Sur accu chargé | 4,2 V | 3,82 V | 0,9 V | ×4,2 |
| Sur source externe | 4,3 V | 3,91 V | 0,9 V | ×4,3 |

**Consommation permanente du diviseur :** 4,3 V / 110 kΩ = **39 µA**. Négligeable devant les
80 à 120 mA de l'ESP32.

**Ce qu'on a perdu :** il n'y a plus d'arrêt. La carte fonctionne dès qu'une source est présente.
Pour un stockage long sur accu, il faut débrancher le bornier batterie.

**Ce qu'on peut récupérer sans rien redessiner :** remplacer R22 par un cavalier 1×2 au même
emplacement rend l'arrêt possible. En position ouverte, EN retombe à la masse, l'élévateur coupe
réellement sa sortie, et si une source externe est présente on se retrouve en **mode charge seule**
— exactement le comportement de l'ancien SW1.

---

### 5.7 Rail +5 V

| réf | valeur | rôle | justification |
|---|---|---|---|
| **C20** [B] | **Panasonic EEFCX0J221YR** — 220 µF, **6,3 V**, polymère aluminium, 7343 | Réservoir du rail +5 V | Voir l'encadré |

#### Encadré — pourquoi C20 est sur +5V et non sur V5BST, et pourquoi polymère

**Sur le placement.** Dans une version antérieure, C20 était en sortie directe de l'élévateur, sur
V5BST à 5,44 V. Un polymère 6,3 V y travaillait à **86 % de son calibre**, alors que le dératage
usuel de cette famille est de 80 %.

En le déplaçant en aval de D14, sur le rail +5 V à 5,09 V, on retombe à **80 %** — et on gagne
quelque chose de plus important : le réservoir se retrouve **directement sur la broche VIN de
l'ESP32**. Les pointes de courant Wi-Fi, jusqu'à 500 mA sur quelques centaines de microsecondes,
sont fournies sur place et **ne traversent plus la diode**.

C20 est aujourd'hui à **3,6 mm** de la broche +5 V du support A1.

**Sur la technologie.** Ce qui compte pour un réservoir d'impulsions, c'est la **résistance série** :

| technologie | ESR typique | chute sur une pointe de 500 mA |
|---|---|---|
| **polymère aluminium** (retenu) | ~25 mΩ | **12 mV** |
| tantale | 100 à 500 mΩ | 50 à 250 mV |
| électrolytique aluminium ordinaire | 0,5 à 2 Ω | 250 à 1000 mV |

Le tantale a été explicitement écarté pour une seconde raison : il se dérate à **50 %** de sa
tension nominale, ce qui aurait imposé un 16 V, et il **claque en court-circuit** — parfois en
s'enflammant. Sur le condensateur qui alimente directement l'ESP32, c'est un risque inutile.

---

### 5.8 Signalisation

Les quatre LED sont **au dos**, rendues visibles par le montage double face.

| réf | couleur | résistance | source | courant | rôle |
|---|---|---|---|---|---|
| **D1** [B] | verte — LTST-C170GKT | **R1 = 330 Ω** [B] | GPIO IO25 (3,3 V) | **3,6 mA** | État applicatif OK |
| **D2** [B] | rouge — KT-0805R | **R2 = 330 Ω** [B] | GPIO IO33 (3,3 V) | **2,7 mA** | Défaut applicatif |
| **D3** [B] | orange — LTST-C170KFKT | **R15 = 1 kΩ** [B] | VCHG (4,65 V), cathode sur STAT_N | **2,6 mA** | **Charge en cours** |
| **D4** [B] | verte — LTST-C170GKT | **R20 = 1 kΩ** [B] | Rail +5V (5,09 V) | **3,0 mA** | Présence du rail |

**Pourquoi 330 Ω d'un côté et 1 kΩ de l'autre.** Ce n'est pas une inattention : les deux groupes
ne sont pas alimentés par la même tension.

- **D1 et D2** sont pilotées par des **GPIO de l'ESP32 à 3,3 V**. Avec une LED dont la chute
  directe est de 2,1 à 2,4 V, il ne reste que 0,9 à 1,2 V aux bornes de la résistance.
  330 Ω donne 2,7 à 3,6 mA.
- **D3 et D4** sont alimentées par les **rails de puissance à 4,65 et 5,09 V**. Il reste 2,6 à
  3,1 V. Il faut donc **1 kΩ** pour obtenir le même courant d'environ 3 mA.

**Pourquoi ~3 mA et pas 20 mA.** Les LED modernes en boîtier 0805 sont largement visibles à 2-3 mA.
Consommer 20 mA par témoin, soit 80 mA pour quatre, représenterait **les deux tiers de la
consommation de l'ESP32** — inacceptable sur une carte qui doit pouvoir fonctionner sur accu.

**Le cas particulier de D3.** Sa cathode est sur STAT_N, la sortie à drain ouvert du MCP73831.
Le chargeur tire cette broche à la masse pendant la charge, ce qui allume la LED. Le témoin est
donc piloté par le matériel, pas par le logiciel : il fonctionne même si l'ESP32 n'est pas enfiché.

---

### 5.9 Configuration USB-C

| réf | valeur | rôle | justification |
|---|---|---|---|
| **J11** [F] | **Würth 632723300011** — WR-COM USB 3.1 Type-C, 24 broches + blindage | Source USB-C de la carte | **Compatible carte 1,6 mm** — c'est la raison du choix de cette référence. Empreinte et modèle 3D publiés par Würth au format KiCad |
| **R12** [F] | **5,1 kΩ** | Rd sur **CC1** | |
| **R13** [F] | **5,1 kΩ** | Rd sur **CC2** | |

#### Encadré — une résistance par broche CC, jamais une seule

Une carte alimentée par USB-C est un **puits**. Elle doit signaler sa présence à la source en
présentant une résistance de 5,1 kΩ vers la masse sur la broche CC.

Le connecteur USB-C étant **réversible**, la broche qui joue le rôle de CC dépend du sens dans
lequel la fiche est insérée. Il faut donc **une résistance sur chacune des deux broches CC**,
non reliées entre elles.

> **Avec une seule Rd, la carte ne s'alimente que dans un sens d'insertion.** On retourne la
> fiche, plus rien. C'est un défaut classique et particulièrement pénible à diagnostiquer,
> parce qu'il ressemble à un faux contact.

Le test est prévu en phase 6 du plan de mise en service : brancher, mesurer, retourner la fiche,
remesurer.

**Les quatre VBUS et les quatre GND sont tous reliés.** C'est gratuit, et c'est la pratique
normale : chaque contact USB-C est calibré autour de 1,25 A ; n'en câbler que deux diviserait
la capacité par deux.

---

### 5.10 Points de test

| réf | net | face | utilité |
|---|---|---|---|
| **TP1** | +3V3 | [B] | Valide le régulateur embarqué du DevKit |
| **TP2** | GND | [B] | **Référence de toutes les mesures** |
| **TP3** | +5V | [B] | Valide l'élévateur — le point le plus utilisé |
| **TP4** | SYS | [B] | Valide l'OR-ing et le partage de charge |
| **TP5** | VBAT | [B] | État de l'accu |

Les cinq sont **alignés en bas de carte**, au dos, à 3 mm les uns des autres, avec **TP2 (GND)
dans le groupe** — de sorte qu'une pince de masse et une pointe de touche suffisent, sans chercher
un point de masse ailleurs sur la carte.

Chaque pastille de 1,5 mm comporte un **trou de guidage de 0,3 mm** pour caler la pointe de touche.
Ils apparaissent en avertissement `via_dangling` dans la DRC — c'est **volontaire et documenté**,
ce sont les deux seules violations restantes.

Les cinq sont exclus de la BOM et du fichier de position : ce sont des pastilles de cuivre nu,
pas des composants.

---

## 6. Placement — la logique d'ensemble

La carte se lit en deux zones, séparées par la contrainte thermique du §3.1.

```
   ┌──────────────────────────────────────────────────────┐
   │  ÎLOT ANALOGIQUE                      ┌────────────┐ │
   │  U1 (module MAX, surélevé)            │  J_TC1     │◄── thermocouple
   │  J15 · C1 · C2 · LED au dos           │  embase    │ │
   │                                       └────────────┘ │
   │ ─────────────────────────────────────────────────────│
   │  ÉTAGE D'ALIMENTATION                 ┌────────────┐ │
   │  U4 · L3 · C17/C18/C19 · R18/R19      │  J13  5 V  │◄── alimentation
   │  U3 · Q2 · D11-D14 · F1 · D5          └────────────┘ │
   │                                       ┌────────────┐ │
   │  A1 (ESP32, surélevé)                 │  J11 USB-C │◄── USB-C
   └───────────────────────────────────────┴────────────┴─┘
```

### 6.1 Distances aux contacts de soudure froide

Contacts de l'embase en (76,7 ; 68,0) et (76,7 ; 76,0).

| composant | dissipation | distance aux contacts | verdict |
|---|---|---|---|
| **U4** élévateur | ~0,3 W en continu | **44,0 / 39,3 mm** | conforme |
| **L3** self | pertes cuivre | **41,6 / 36,3 mm** | conforme |
| **C17/C18/C19** | négligeable | 38 à 48 mm | conforme |
| **Q2** partage de charge | ~20 mW | 34,2 / 30,3 mm | négligeable |
| **U3** chargeur | **0,41 W pire cas** | **27,1 / 20,3 mm** | **arbitrage assumé** |
| **C20** réservoir | ~0,3 mW | 12,9 / 6,3 mm | sans effet thermique |

**Le cas de U3, en toute transparence.** C'est le composant dissipant le plus proche de la zone de
mesure. Il aurait pu être descendu dans le coin bas-gauche avec l'élévateur.

Il ne l'a pas été, pour une raison assumée : **U3 ne dissipe que pendant la charge**. En
fonctionnement sur source externe avec accu chargé, ou sur accu seul, sa dissipation est nulle.
L'effet attendu est donc une **dérive de 1 à 2 °C pendant la charge**, qui disparaît ensuite.

La parade opérationnelle est simple et gratuite : **faire les mesures de précision hors charge**.
Elle est inscrite au plan de mise en service, phase 7.4.

### 6.2 Ce que la superposition des modules a changé

En V8, l'embase et le module étaient **tous deux posés sur la carte**. L'isothermie entre eux
était assurée par **conduction dans le cuivre** des plans de masse — un mécanisme prévisible et
serré, de l'ordre du dixième de degré sur 10 mm.

En V1.9, le module est **suspendu à 8,5 mm** sur ses barrettes. Il n'est plus couplé à l'embase
que par ses neuf broches et par l'air. Le mécanisme a changé de nature : **de la conduction vers
de la convection**, c'est-à-dire du lent et du dérivant.

C'est le prix de la compacité, et il faut le nommer comme tel. Le contre-argument est que le module
est physiquement **au-dessus** de l'embase : les deux partagent le même microclimat, et la distance
horizontale entre eux est de 10 mm seulement.

**Le test du souffle** (plan de mise en service, phase 8.3) est précisément conçu pour vérifier ce
point sur la carte réelle.

---

## 7. Choix de fabrication

### 7.1 Empilage

| couche | rôle | épaisseur cuivre |
|---|---|---|
| **F.Cu** | signaux et alimentation | 1 oz |
| **GND.Cu** (In1) | **plan de masse plein** | 0,5 oz |
| **GND2.Cu** (In2) | **plan de masse plein** | 0,5 oz |
| **B.Cu** | signaux et alimentation | 1 oz |

Total 1,6 mm, finition **HASL sans plomb** (conformité RoHS, institut européen).

**Pourquoi 1,6 mm et pas 1,2 :** c'est la raison du choix du connecteur USB-C Würth. La plupart
des USB-C traversants sont dessinés pour des cartes plus fines ; celui-ci est explicitement
compatible 1,6 mm.

**Pourquoi deux plans de masse pleins :** la paire thermocouple est prise en **sandwich** entre eux.
Chaque piste rapide dispose d'un plan de retour à 0,21 mm. Et avec des composants sur les deux
faces, ce sont ces plans qui garantissent la continuité de la masse là où les faces extérieures
sont interrompues.

### 7.2 Règles de conception

| règle | valeur | justification |
|---|---|---|
| Isolement minimal global | **0,15 mm** | JLCPCB tient 0,127 mm en procédé standard |
| Isolement des netclasses | **0,20 mm** | marge de confort par défaut |
| Isolement `TC_Diff` | **0,25 mm** | renforcé sur la paire thermocouple |
| Largeur de piste minimale | 0,20 mm | classe standard |
| Diamètre de via minimal | 0,60 mm, perçage 0,30 | |
| Couronne de via minimale | 0,125 mm | |
| Cuivre ↔ bord de carte | 0,30 mm | fraisage |
| Trou ↔ trou | 0,25 mm | |

### 7.3 Largeurs de piste par fonction

| netclasse | nets | largeur | courant maximal attendu |
|---|---|---|---|
| **Charge** | +5V, VBAT | **0,50 mm** | 0,6 A crête, 1,5 A admissible |
| **Power** | SYS, VCHG, V5BST, V5EXT, VBUS_USB, GND, +3V3 | **0,40 mm** | 1,1 A max, 1,2 A admissible |
| **TC_Diff** | TC_P, TC_N | **0,40 mm** | aucun courant — largeur pour la robustesse |
| **Signal** | SPI, LED, EN, FB, CC, STAT | **0,20 mm** | ≤ 5 mA |

### 7.4 Métriques de la carte

```
Dimensions           53,8 × 56,5 mm  (3 040 mm²)
Empreintes           55, dont 22 en face arrière
Pastilles            171
Segments de piste    440   —  angles strictement 0 / 45 / 90 / 135°
Vias                 270   —  dont l'essentiel en couture de masse
Cuivre routé         1 035 mm
Nets                 32, tous d'un seul tenant
Extrémités en l'air  0
ERC                  0 erreur
DRC                  0 violation (hors 2 avertissements volontaires)
```

---

## 8. Choix mécaniques

### 8.1 Les six trous

| trou | ⌀ | position (mm) | fonction |
|---|---|---|---|
| **H4** | 3,2 | 86,92 ; 108,90 | Fixation M3 |
| **H5** | 3,2 | 40,50 ; 59,50 | Fixation M3 |
| **H6** | 3,2 | 40,00 ; 108,20 | Fixation M3 |
| **H01** | 2,7 | 67,35 ; 74,67 | **Vis + entretoise du module MAX** — assure aussi un maintien de la carte |
| **H02** | 2,7 | 65,50 ; 79,00 | Passage de câble vers le bornier du module |
| **H03** | 2,7 | 69,00 ; 79,00 | Passage de câble vers le bornier du module |

**Trois points de fixation et non quatre.** Le quatrième appui n'est pas absent : il est fourni par
**H01**, la vis qui maintient l'entretoise du module MAX31856 et qui traverse la carte. La
répartition couvre donc bien les quatre zones, avec en prime un maintien du module lui-même.

**Les deux passages de câble sont espacés de 3,5 mm** — exactement le pas du bornier à vis du
module Adafruit. Les deux fils descendent ainsi côte à côte, **parallèles sur tout leur parcours**,
ce qui minimise la surface de boucle exposée au champ magnétique. Ce n'est pas un hasard de
placement.

**L'impact des trous sur les plans de masse a été chiffré :** deux trous de ⌀2,7 mm retirent
environ 11,5 mm² de cuivre par plan sur 3 040 mm², soit **0,4 %**. Sur une carte 4 couches avec
deux plans pleins, c'est sans effet mesurable.

### 8.2 Les courtyards, ou comment gagner de la place sans tricher

C'est l'une des optimisations les plus rentables de la V1.9, et elle n'a rien coûté.

Un courtyard décrit **l'encombrement physique au niveau de la carte**. Pour A1 et U1, KiCad
proposait par défaut le rectangle complet du module — 52 × 29 mm pour l'ESP32.

Or ces deux modules sont **surélevés sur barrettes**. Leur empreinte réelle au niveau de la carte,
ce ne sont pas leurs rectangles : ce sont **les bandes de leurs barrettes**.

| empreinte | courtyard avant | courtyard après |
|---|---|---|
| **A1** | rectangle 38 × 25 mm | **2 bandes**, une par rangée de broches |
| **U1** | rectangle 25 × 25 mm | **1 bande**, la barrette 1×9 |

**Résultat mesuré :**

```
courtyards_overlap        32  →  0
pth_inside_courtyard      31  →  0
npth_inside_courtyard      4  →  0
```

**67 violations DRC supprimées, et surtout tout l'espace sous les modules rendu utilisable.**
C'est ce qui permet de placer J11 (USB-C), F1, U3, D11, D5, L3, U4 et une douzaine de passifs
**sous le DevKit ESP32**.

Les hauteurs ont été validées sur les pièces réelles et en vue 3D : barrettes 8,5 mm, corps de
l'embase Omega 6,3 mm, soit **2,2 mm de dégagement** entre le module MAX et l'embase.

> **Ce qu'il faut retenir de cet épisode :** face à 67 violations, la réaction naturelle est de
> les exclure une par une. La bonne réaction était de corriger la **description du composant**.
> Corriger la cause, pas le symptôme.

### 8.3 La face arrière

Le passage en double face a permis de descendre au dos :

- **C20** (réservoir 220 µF), placé sous les broches d'alimentation du DevKit
- **les quatre LED et leurs résistances** — visibles quel que soit le sens de montage
- **R18, R19, R22, R17** — le réseau de contre-réaction et de validation de l'élévateur,
  directement sous le boîtier de U4
- **J12, J13, J14, J15** — les quatre borniers
- **les cinq points de test**

**Ce qui est resté impérativement en face avant :** U4, L3 et U3. Ce sont les trois sources de
chaleur de la carte, et les mettre au dos les aurait rapprochées du plan situé sous l'îlot
isotherme.

### 8.4 Perspective d'empilage en rack

L'usage envisagé est de **superposer plusieurs cartes sur glissières**, avec un rail d'entrée-sortie
commun en 5 V.

Le format actuel s'y prête : le bornier d'entrée **J13** est un Phoenix MKDS à vis, et un second
bornier au même pas permettrait de **chaîner** l'alimentation d'une carte à la suivante. Les trois
trous M3 fournissent le maintien.

Ce n'est pas encore une contrainte de conception — ça le deviendra si le rack se concrétise, et
il faudra alors reprendre le contour et la position des trous en fonction du pas des glissières.

---

## 9. Substitutions et coûts

### 9.1 L'embase thermocouple — la substitution la plus significative

| | référence d'origine | référence retenue |
|---|---|---|
| Pièce | Omega **PCC-SMP-K-5** | Omega **PCC-SMP-K-5-R** |
| Approvisionnement | catalogue Omega — **~60 € l'unité** | catalogue **JLCPCB, code C22399598** |
| Cause du prix | faible stock, référence spécialisée | référence disponible en catalogue d'assemblage |

Le suffixe **-R** n'ajoute qu'un clip plastique destiné à recevoir un transistor TO-92 pour une
compensation de soudure froide externe — inutilisé ici, le MAX31856 faisant sa propre compensation.
La documentation Omega donne les dimensions **hors clip** : 20,8 × 15,5 × 6,3 mm, **2 broches**.
Corps et brochage identiques, **l'empreinte est donc compatible**.

> **La contre-proposition écartée :** un connecteur **RS PRO 381-7564** à ~5 € avait été envisagé.
> Il a été écarté, non pour son prix, mais parce que c'est un produit **d'une autre marque**, dont
> rien ne garantit l'entraxe des broches ni la géométrie de bride. L'empreinte de la carte a ses
> contacts à 13,7 mm et ses pattes de bride à 15,7 mm. Un millimètre d'écart, et la carte est
> inutilisable. Le risque n'était pas proportionné à l'économie.

### 9.2 Politique de choix des composants

**Le projet n'est pas au centime près.** Pour une série de 5 à 20 cartes, quelques euros d'écart
sur l'ensemble du projet ne justifient pas d'arbitrages compliqués. La politique retenue est donc :

1. **La disponibilité prime sur le prix.** Toutes les références ont été choisies **en stock
   immédiat**, sans précommande, et **sans quantité minimale d'achat** prohibitive.
2. **La compatibilité d'empreinte n'est jamais négociable**, quel que soit l'écart de prix.
3. Le surdimensionnement est accepté quand il ne coûte rien — la self à Isat 8,8 A, les Schottky
   3 A, les céramiques 25 V.

Quelques références sont volontairement sur-spécifiées (les 5,1 kΩ à ±0,1 %, le 10 kΩ Panasonic à
±0,1 %). L'écart cumulé se compte en dizaines de centimes sur l'ensemble de la carte. Le
constater est utile pour une série de 1 000 pièces ; le corriger ici serait une perte de temps.

### 9.3 Ordre de grandeur des coûts

| poste | ordre de grandeur |
|---|---|
| PCB nu, 5 pièces, 4 couches | ~7 $ |
| Composants, 1 jeu | ~13 $ |
| Pièces les plus chères | J11 USB-C Würth 5,85 $ · L3 self 1,79 $ · U3 chargeur 0,85 $ |
| Assemblage double face | tarif « Standard » |

**Le prix du PCB nu n'a jamais été un argument valable pour réduire la surface.** À faible
quantité, ce sont les **frais fixes** qui dominent : sur un devis Beta Layout à 175 € pour une
carte, la deuxième ne coûtait que 37 €, soit **77 % du prix en mise en route**. La réduction de
surface se justifie par l'intégration mécanique et le poids, pas par le coût du substrat.

---

## 10. Ce qui a été écarté, et pourquoi

| option | verdict | raison |
|---|---|---|
| **Étage relais** | supprimé en V7 | le besoin réel est la lecture, pas l'actionnement. IO26 et IO27 restent libres si la fonction revient |
| **Entrée rack 24 V** | supprimée en V7 | l'alimentation est en 5 V. Le document `Spec_Rack_24V.md` ne s'applique plus |
| **MAX31856 en puce soudée** (V2) | écarté | le tuteur conserve le module enfichable. Voir §11 pour la suite |
| **Passage en 2 couches** | écarté | techniquement défendable, mais incompatible avec des composants sur les deux faces et avec la continuité de masse sous l'îlot |
| **OVP actif** (TPS2596) | non intégré | le couple TVS + polyfuse couvre les transitoires. Un vrai OVP serait nécessaire pour survivre à 24 V permanents — arbitrage documenté |
| **Fente dans les plans de masse** sous l'îlot | écarté | contre-productif. C'est le plan qui **égalise** la température entre l'embase et la puce. L'isolation se fait par la distance, pas par une fente |
| **Tantale pour C20** | écarté | dératage à 50 %, et défaillance en court-circuit |
| **Électrolytique aluminium pour C20** | écarté | boîtier incompatible, et ESR 20 à 80 fois supérieure |
| **Protection d'inversion côté accu** | déléguée au PCM du pack | pratique courante, évite une chute de tension supplémentaire dans le chemin de décharge |

---

## 11. Points ouverts et cap pour la suite

### 11.1 Ce qui reste ouvert sur la V1.9.1

| # | point | criticité |
|---|---|---|
| 1 | **U3 à 20 mm des contacts** — dérive de 1 à 2 °C pendant la charge | assumé, contournement opérationnel documenté |
| 2 | Pas d'OVP actif sur l'entrée 5 V | assumé, à revoir si le risque 24 V est réel |
| 3 | Wi-Fi dans un boîtier métallique | la variante **WROOM-32U + antenne SMA déportée** reste la solution propre |
| 4 | Cartouche et notes de schéma à réaligner sur la V1.9.1 | documentaire |
| 5 | H01/H02/H03 sans empreinte assignée | cosmétique, sans effet sur la fabrication |

### 11.2 Cap pour une V2

**Intégrer le MAX31856 directement sur la carte**, en puce soudée, au lieu du module enfichable.

C'est le sens de l'histoire de ce projet, et cela apporterait :

- la suppression des **quatre contacts à vis** dans le chemin du signal
- le retour à une **isothermie par conduction** entre l'embase et la puce, mécanisme bien plus
  prévisible que le couplage par l'air d'un module suspendu
- la disparition des deux fils volants, des deux trous de passage et du bornier J15
- un gain de hauteur significatif

**Ce que cela coûterait :** la modularité, précisément ce qui a justifié l'architecture actuelle.
Cette V2 n'a de sens que **lorsque le prototype aura fait ses preuves** — c'est-à-dire quand on
aura assez confiance dans la chaîne de mesure pour ne plus avoir besoin de pouvoir la remplacer
en trente secondes.

C'est la trajectoire naturelle : **on prototype modulaire, on industrialise intégré.**

Le front-end analogique de la puce nue existe déjà, dessiné et validé en V2 : résistances série
de 100 Ω, condensateur différentiel de 100 nF, condensateurs de mode commun de 10 nF, polarisation
sur T−. Il serait à reprendre tel quel.

---

## 12. Leçons de méthode retenues

Ce projet est le premier projet de CAO électronique de son auteur. Les enseignements les plus
utiles n'ont pas été techniques.

**La DRC de KiCad fait autorité.** Les outils de vérification maison ont produit à la fois des
faux négatifs et des faux positifs. Quand un outil maison et la DRC se contredisent, c'est la DRC
qui a raison. Corollaire : un « 0 violation » ne vaut que ce que vaut la géométrie du contrôleur
qui l'a produit.

**Corriger en amont, pas en aval.** Face à 67 violations de courtyard, la bonne réponse était de
corriger la description des empreintes, pas de poser 67 exclusions. Face à des extrémités de piste
en l'air, la bonne réponse était de changer le point de visée du routeur, pas de rattraper les
extrémités après coup — ce qui avait produit 88 segments à angle quelconque.

**Un fichier généré ne s'édite pas.** L'édition manuelle des CSV de production a coûté deux
corruptions de numéro de référence, puis un collage en bloc dans la table des champs qui a détruit
les valeurs de 45 symboles sur 54. La règle est sans exception : on modifie la source, on régénère.

**Vérifier après chaque modification, et pas seulement le résultat visé.** Presque toutes les
régressions de ce projet sont venues d'un correctif appliqué sans regarder ce qu'il déplaçait
autour de lui : le condensateur d'entrée orphelin quand l'élévateur a bougé, le rail +5 V coupé en
deux après un re-routage, des composants passés sous le corps de l'embase. Après chaque
déplacement de composant, la liste à vérifier est toujours la même : **son découplage, sa
contre-réaction, son chemin de retour.**

**La gestion de version n'est pas optionnelle.** L'historique OneDrive a servi de filet de sécurité,
mais ce n'est pas un outil de travail. Un dépôt git avec un commit avant chaque opération en masse
aurait transformé une reconstruction de 51 symboles en un `git checkout` de dix secondes.

---

---

# 13. Version 1.9.2 — protection thermique de charge

## 13.1 Pourquoi cette version existe

La lecture de la datasheet du pack batterie retenu a révélé une **asymétrie que rien sur la carte
ne prend en compte** :

```
Plage de DÉCHARGE   :  −20 °C  à  +60 °C
Plage de CHARGE     :    0 °C  à  +52 °C     ← plus restrictive
```

> **Charger une cellule Li-ion sous 0 °C provoque un dépôt de lithium métallique sur l'anode.**
> C'est irréversible : perte de capacité définitive, et formation de dendrites pouvant conduire
> à un court-circuit interne.

Et **aucune des protections en place ne couvre ce cas** :

| protection | surveille | couvre le froid ? |
|---|---|---|
| PCM du pack | tension, courant | **non** |
| MCP73831 (V1.9.1) | tension, courant, temps | **non** — il n'a pas d'entrée thermistance |
| Polyfuse F1 | courant d'entrée | non |

Le MCP73831 chargera à −10 °C sans se poser de question. Et l'auto-échauffement ne sauve rien :
à 249 mA dans 65 mΩ, la cellule dissipe **4 mW**. Elle ne se réchauffe pas.

Sur un projet **cryogénique**, où le matériel est susceptible d'être stocké ou transporté au froid
puis rebranché aussitôt, ce trou de protection n'est pas acceptable. C'est l'objet de la V1.9.2.

## 13.2 Ce qui change — récapitulatif

| # | action | référence | rôle |
|---|---|---|---|
| **1** | **SUBSTITUER U3** | MCP73831T-2ACI/OT → **MCP73833-AMI/UN** (MSOP-10) | chargeur avec **entrée THERM** native |
| **2** | **AJOUTER RT1** | NTC **10 kΩ, B ≈ 3435 K** | mesure la température de la **cellule** |
| **3** | **AJOUTER J16** | connecteur 2 points (JST-PH ou bornier) | raccordement de la NTC déportée |
| **4** | **AJOUTER F2** | **1812L110/33MR** — `C142747` | polyfuse en série sur VBAT, seconde barrière |
| **5** | **PEUPLER J12** | JST S2B-PH-K-S | connecteur batterie **détrompé** |
| **6** | **SÉRIGRAPHIER** | `+` et `−` sur J12, J13, J14 | supprime le risque d'inversion |
| **7** | **CÂBLER** STAT1 et STAT2 | vers **IO26 et IO27** (libres depuis la V7) | l'ESP32 sait distinguer les états de charge |

**Ce qui ne change pas :** toute la chaîne de mesure, l'élévateur, le partage de charge, l'OR-ing,
le placement thermique, le format de carte. La V1.9.2 est une évolution locale de l'étage de
charge, pas une refonte.

## 13.3 Le chargeur : MCP73833

**Référence retenue : `MCP73833-AMI/UN`, boîtier MSOP-10, code JLCPCB `C511281`.**

| | MCP73831 (V1.9.1) | MCP73833 (V1.9.2) |
|---|---|---|
| Boîtier | SOT-23-5 | **MSOP-10** (3,0 × 4,9 mm) |
| Entrée thermistance | **aucune** | **THERM, native** |
| Sorties d'état | STAT (1) | **STAT1 + STAT2** |
| Programmation du courant | PROG, I = 1000/R | **identique** — R14 = 4,02 kΩ conservée |
| Tension de charge | 4,20 V | 4,20 V *(à confirmer, voir ci-dessous)* |

> ⚠ **À vérifier impérativement avant de commander :** le suffixe du MCP73833 encode la **tension
> de régulation de charge**. Il faut la version **4,20 V** — la cellule RS 144-9406 est donnée pour
> 4,25 V max. Ouvrir la table de sélection (« Product Identification System ») en fin de datasheet
> Microchip et confirmer que `-AMI` correspond bien à 4,20 V avant de valider la BOM.
> **Une version 4,35 V ou 4,40 V endommagerait la cellule.**

> ⚠ **À vérifier également :** le brochage exact du MSOP-10 et la formule du courant de charge.
> Le MCP73833 utilise la même relation I = 1000/R_PROG que le MCP73831, mais cela doit être
> confirmé sur la datasheet avant de conserver R14 = 4,02 kΩ.

## 13.4 La thermistance : dimensionnement

Le MCP73833 polarise l'entrée THERM par une **source de courant interne de 50 µA**, et compare la
tension obtenue à deux seuils fixés en usine :

| seuil | tension THERM | résistance NTC correspondante |
|---|---|---|
| **Trop froid** — charge suspendue | **1,20 V** | 1,20 / 50 µA = **24 kΩ** |
| **Trop chaud** — charge suspendue | **0,25 V** | 0,25 / 50 µA = **5 kΩ** |

Avec une NTC standard de **10 kΩ à 25 °C, B₂₅/₈₅ = 3435 K**, la relation
R(T) = R₂₅ · exp[B · (1/T − 1/298,15)] donne :

| résistance | température |
|---|---|
| 24 kΩ | **+3,9 °C** |
| 5 kΩ | **+44,0 °C** |

> **Fenêtre de charge obtenue : environ +4 °C à +44 °C.**

Cette fenêtre est **entièrement contenue** dans la plage 0-52 °C exigée par le pack. La protection
est donc volontairement **plus prudente que le strict nécessaire** — ce qui est le bon compromis
sur une batterie lithium.

**Conséquence pratique : aucune résistance additionnelle n'est nécessaire.** La NTC se câble
directement entre THERM et VSS. Ajouter des résistances série ou parallèle ne servirait qu'à
élargir la fenêtre, ce qui irait dans le mauvais sens.

### Composant retenu — arbitré le 4 août 2026 sur datasheet

> **Vishay série NTCALUG01A** — NTC 10 kΩ ±1 % à **cosse annulaire isolée**, sur fils **PTFE
> AWG#24**, qualifiée AEC-Q200. Conçue pour la mesure de température **de surface** : elle se
> plaque sur le corps de la cellule, ce qui est exactement l'usage du §13.5.

Deux variantes conviennent, elles ne diffèrent que par le B :

| référence | B25/85 | fenêtre typique | fenêtre garantie au pire cas |
|---|---|---|---|
| **`NTCALUG01A103F165A`** | **3435 K ±1 %** | +3,4 à +44,1 °C | +1,5 / +47,6 °C |
| `NTCALUG01A103F161A` — RS `126-300` | 3984 K ±0,5 % | +6,2 à +41,3 °C | +4,0 / +44,8 °C |

**Les deux protègent la cellule** : aucune ne laisse charger hors des 0-52 °C du pack, même sur
l'exemplaire le plus défavorable. Le `F165A` correspond exactement au calcul ci-dessus et ne
demande aucune reprise de ce paragraphe ; le `F161A` resserre la fenêtre utile et refuserait de
charger dès ~38 °C au pire cas.

**➜ Privilégier le `NTCALUG01A103F165A`.** À défaut, le `F161A` (RS 126-300) convient, et il faut
alors relire ce §13.4 avec B = 3984 K.

> ⚠️ **Deux pièges de sourcing rencontrés, à ne pas refaire.**
> Le `NTCG203EH471JT1` (TDK, RS 202-5364) est annoncé **10 kΩ par RS** : c'est un **470 Ω**
> (`471` = 47 × 10¹). Monté, il aurait donné 23,5 mV sur THERM — lu comme « beaucoup trop chaud »
> — et **la charge n'aurait jamais démarré, sans aucune erreur visible.**
> Et le suffixe `A` de la série NTCALUG désigne la conformité **RoHS**, pas la valeur de B.
> **La table de commande de la datasheet fait foi, ni la fiche du distributeur ni un résumé
> trouvé en ligne.**

**Montage — arbitrage revu le 4 août.** Les fils de la NTCALUG sont en **AWG#24**, alors que les
contacts d'un JST-SH n'acceptent que du 32 au 28 AWG : le sertissage direct était impossible et
imposait une queue de cochon plus une jonction soudée à mi-faisceau.

**J5 est donc passé en bornier à vis Phoenix MKDS 1,5/2-5,08** (`C5183929`), identique à J1 et J3.
Les fils AWG#24 s'y vissent directement, sans sertissage, sans jonction, et le capteur reste
démontable sans outil — ce qui compte sur un instrument repris par d'autres.

> ⚠️ **Contrepartie assumée : le détrompage mécanique disparaît.** J5 est maintenant de la même
> famille que J1. Le §13.9 s'appuyait sur l'incompatibilité JST-SH / JST-PH pour rendre l'erreur
> physiquement impossible ; ce n'est plus le cas.
>
> Le risque reste faible, pour trois raisons : un bornier à vis se câble à la main **en regardant
> la sérigraphie**, jamais à l'aveugle comme un connecteur enfichable ; **la NTC n'est pas
> polarisée**, donc l'inverser ne casse rien ; et J5 est physiquement éloigné de J1 sur la carte.
>
> **Le seul cas dangereux subsiste : visser la cellule sur J5.** 3,7 V sur une entrée THERM
> polarisée à 50 µA détruirait U3. **Sérigraphier `NTC` en clair sur J5** est donc obligatoire,
> et c'est la seule barrière qui reste.

## 13.5 Le point crucial : la NTC doit être SUR LA CELLULE

C'est l'erreur à ne pas commettre, et elle est facile à commettre.

> **Une NTC en boîtier CMS posée sur le PCB mesurerait la température de la carte, pas celle de
> la batterie.** Elle ne servirait strictement à rien.

Le pack RS 144-9406 ne sort que **deux fils** (BAT+ et BAT−) : il n'embarque pas de thermistance.
La NTC doit donc être :

- une **NTC déportée sur fils**, collée ou scotchée sur le corps de la cellule
- raccordée à la carte par un **connecteur 2 points dédié (J16)**

C'est exactement le principe des packs de téléphonie, qui exposent trois contacts : +, −, et NTC.

**Placement de J16 :** à proximité immédiate de J12/J14, pour que le faisceau batterie
(2 fils de puissance + 2 fils de NTC) reste groupé et sorte d'un seul côté.

## 13.6 Le comportement en cas de NTC absente — défaillance en sécurité

Que se passe-t-il si la NTC n'est pas branchée, ou si son fil casse ?

La source de 50 µA porte alors THERM à VDD, donc **au-dessus du seuil de 1,20 V**. Le circuit
interprète cela comme « batterie beaucoup trop froide » et **suspend la charge**.

> **NTC absente ou coupée ⇒ pas de charge du tout.**

C'est une **défaillance en sécurité**, et c'est exactement ce qu'on veut sur une batterie lithium :
en cas de doute, le système refuse de charger plutôt que de charger à l'aveugle.

**Décision de conception assumée : aucun pontage n'est prévu pour contourner cette protection.**
Prévoir une résistance de 10 kΩ en parallèle « au cas où » rendrait trop facile de désactiver la
sécurité. Si la carte doit fonctionner sans NTC, elle fonctionne — mais sur batterie seule, sans
recharge.

Ce comportement est testé explicitement au plan de mise en service, phase 7.5.2.

## 13.7 Les sorties d'état : le gain fonctionnel

Le MCP73833 dispose de **deux sorties d'état** au lieu d'une, qui encodent conjointement les états
de charge — y compris le **défaut de température**.

Elles sont câblées sur **IO26 et IO27**, les deux GPIO restés libres depuis la suppression de
l'étage relais en V7. Ils trouvent enfin un usage.

> **Pourquoi c'est utile.** Sur la V1.9.1, une charge suspendue et une charge terminée produisent
> le même signal visible : la LED CHG est éteinte. Impossible de distinguer « l'accu est plein »
> de « le système refuse de charger ». Avec deux sorties, l'ESP32 peut le rapporter — et donc
> le remonter dans la supervision.

D3 (LED orange CHG) reste câblée sur l'une des deux sorties pour conserver l'indication visuelle
matérielle, indépendante du logiciel.

> ⚠ **À vérifier sur la datasheet :** la table de codage exacte des deux sorties (elles sont à
> drain ouvert et utilisent un codage à trois états). Le firmware doit être écrit d'après cette
> table, pas d'après une supposition.

## 13.8 Le polyfuse batterie F2

**Référence : `1812L110/33MR`, code `C142747` — la même que F1, donc aucune ligne supplémentaire
dans la BOM.**

| critère | valeur | vérification |
|---|---|---|
| Courant de maintien | 1,1 A | les pointes Wi-Fi de ~1 A durent quelques ms ; un PPTC réagit en I²t |
| Courant de déclenchement | 2,2 A | |
| Résistance série | 60 mΩ typ / 200 mΩ max | à 1 A : 60 à 200 mV sur SYS. L'élévateur accepte 0,5 V |

**Sa vraie utilité, révélée par la datasheet du pack :** le PCM ne coupe qu'entre **3 et 6 A**.
Le polyfuse déclenche à **2,2 A**, et couvre donc précisément la zone que la protection du pack
laisse passer — une surintensité modérée mais durable, typiquement un composant qui chauffe ou un
fil pincé.

Les deux barrières se complètent : le **PCM gagne sur un court franc** (5 ms), le **polyfuse gagne
sur une surintensité soutenue de 2 à 3 A**.

**Emplacement :** en série sur VBAT, immédiatement après J12 et J14, de sorte que Q2, U3, C16 et
TP5 soient tous protégés.

## 13.9 L'inversion de polarité — le risque le plus probable

Il ne s'agit pas d'un court-circuit exotique, mais du geste le plus banal : **brancher la batterie
à l'envers sur un bornier à vis sans détrompeur.**

Si VBAT reçoit le pôle négatif de la cellule :

- VBAT se retrouve à **−3,7 V** par rapport à GND
- la broche VBAT du chargeur a un minimum absolu de **−0,3 V**
- **U3 est très probablement détruit**, avec un fort courant dans ses diodes ESD internes

**Rien ne l'en protège.** D11 protège l'entrée 5 V, pas le chemin batterie. Un fusible ne protège
pas non plus : le courant circule dans le sens qu'il autorise.

**Deux parades, appliquées toutes les deux en V1.9.2 :**

1. **Sérigraphier `+` et `−`** à côté de chaque bornier — coût nul, à faire dans tous les cas
2. **Peupler J12, le connecteur JST-PH détrompé**, et l'utiliser comme raccordement batterie
   nominal. **Un JST-PH rend l'inversion physiquement impossible.**

Brochage à sérigraphier :

| bornier | borne 1 | borne 2 |
|---|---|---|
| **J12 (JST, batterie — recommandé)** | **VBAT → +** | **GND → −** |
| **J14 (bornier à vis, batterie — secours)** | **VBAT → +** | **GND → −** |
| **J13 (entrée 5 V)** | +5 V | GND |

> **Recommandation :** utiliser **J12 comme raccordement batterie nominal** et réserver J14 à un
> usage secondaire, ou le laisser vide. Un accu lithium sur un bornier à vis non détrompé est le
> genre de choix qu'on regrette le jour où quelqu'un d'autre branche la carte.
>
> ⚠ Et dans tous les cas : **ne jamais brancher deux accus simultanément** sur J12 et J14, qui
> sont en parallèle sur VBAT.

## 13.10 Impact sur la carte

| poste | surface ajoutée | remarque |
|---|---|---|
| U3 : SOT-23-5 → MSOP-10 | +10 mm² | re-routage local, 5 broches supplémentaires |
| F2 polyfuse 1812 | +15 mm² | |
| J16 connecteur NTC | +25 à 30 mm² | |
| 2 pistes STAT vers A1 | — | signaux 0,20 mm |
| **Total** | **≈ 55 à 70 mm²** | sur 3 040 mm², soit ~2 % |

La place existe **sous le support de l'ESP32**, qui a été précisément libéré en V1.9 par la
correction des courtyards (§8.2). C'est le retour sur investissement de ce travail.

**Ce qu'il faudra revérifier après modification :**

- distance de U3 aux contacts de soudure froide — elle était de 20,3 mm, le MSOP-10 étant plus
  gros, la surveiller
- découplage de U3 : C15 et C16 doivent rester à moins de 5 mm des broches VDD et VBAT
- DRC et ERC à zéro
- BOM et CPL régénérés

## 13.11 Faut-il fabriquer la V1.9.1 d'abord ?

La question mérite d'être posée honnêtement : commander 5 cartes en V1.9.1 permettrait de valider
toute la chaîne de mesure avant d'engager une modification.

**L'argument contraire l'emporte ici :** la V1.9.1 impose une **consigne d'exploitation** (« ne pas
charger si la carte a été au froid ») que personne n'appliquera de façon fiable sur la durée, sur
un projet destiné à un environnement cryogénique et à être repris par d'autres. Une protection
matérielle qui fonctionne toute seule vaut mieux qu'une règle écrite dans un document.

Et le coût d'un deuxième cycle — PCB, composants, assemblage, délai — dépasse celui d'une
modification faite maintenant, alors que la carte n'est pas encore lancée.

**Décision : la V1.9.2 devient la version de fabrication.**

---

# 14. Version 1.9.2 — réalisée

> **État au 4 août 2026.** La V1.9.2 décrite au §13 n'est plus une spécification : elle est
> implémentée, routée et vérifiée. Cette section consigne ce qui a réellement été fait.

## 14.1 Ce que la V1.9.2 apporte, en une phrase

> **La carte refuse désormais de charger la batterie hors de la plage +4 à +44 °C, et ce refus
> est câblé dans le silicium — il ne dépend d'aucune ligne de code.**

C'est la seule fonction ajoutée, et elle comble le trou identifié au §13.1 : le pack RS 144-9406
accepte la décharge jusqu'à −20 °C mais la charge seulement de 0 à 52 °C, et rien sur la
V1.9.1 — ni le PCM du pack, ni le MCP73831, ni le polyfuse — ne surveillait cette limite.

## 14.2 ⚠️ LA NTC SE COLLE SUR LA CELLULE

> # **RT1 ne se monte PAS sur le circuit imprimé.**
> ## Elle se **colle sur le corps de l'accu**, et se raccorde à la carte par **J5**.

C'est la condition sans laquelle toute la V1.9.2 ne sert à rien. Une thermistance posée sur le
PCB mesurerait la température de la carte — c'est-à-dire celle de l'élévateur, du chargeur et de
l'air ambiant du boîtier — et pas celle de la cellule. La protection serait présente, active,
conforme au DRC, et **totalement inopérante**.

Conséquences pratiques à ne jamais perdre de vue :

| | |
|---|---|
| **Fixation** | collée ou scotchée **au contact du corps de la cellule**, à mi-hauteur, sous la gaine |
| **Raccordement** | 2 fils souples jusqu'à **J5** (JST-SH 1,0 mm, en face arrière, près de J1/J6) |
| **Polarité** | aucune — une NTC n'est pas polarisée |
| **Si elle est débranchée** | **la charge est totalement inhibée.** C'est voulu. Aucun pontage n'est prévu |
| **Si elle est posée sur le PCB** | la carte charge, le DRC passe, et la protection ne protège rien |

Le faisceau batterie compte donc **quatre conducteurs** : deux de puissance vers J6 (ou J1) et
deux pour la NTC vers J5. J5 est volontairement d'une famille de connecteurs différente de J6
(SH 1,0 mm contre PH 2,0 mm) : brancher la cellule sur l'entrée THERM est **mécaniquement
impossible**.

## 14.3 Les sept actions du §13.2 : où elles en sont

| # | action | état | référence finale |
|---|---|---|---|
| 1 | Substituer U3 par le MCP73833 MSOP-10 | ✅ | **U3**, `MCP73833T-AMI/UN`, `C627668` |
| 2 | Ajouter la NTC 10 k B3435 déportée | ✅ au schéma, hors carte | **RT1** |
| 3 | Ajouter le connecteur NTC | ✅ | **J5**, bornier Phoenix MKDS 1,5/2-5,08, `C5183929` |
| 4 | Ajouter le polyfuse batterie | ✅ | **F2**, `1812L110/33MR`, `C142747` |
| 5 | Peupler le connecteur JST batterie | ✅ | **J6**, pose manuelle |
| 6 | Sérigraphier `+` et `−` sur les borniers | ✅ | J1, J3, J6 |
| 7 | Câbler les sorties d'état vers l'ESP32 | ✅ | STAT1→IO26, STAT2→IO27, **PG→IO32** |

**Écart assumé par rapport au §13.2 :** l'action 7 prévoyait deux lignes. Il en a fallu **trois**.
La table de codage du MCP73833 donne `STAT1=OFF, STAT2=OFF` pour le défaut de température — un
état strictement identique à celui du mode veille, c'est-à-dire au fonctionnement normal sur
batterie sans chargeur branché. Sans la broche PG, le firmware aurait été incapable de distinguer
« charge refusée pour cause de froid » de « pas de chargeur ». PG a donc été câblée sur IO32.

**Ajout non prévu au §13 :** les sorties d'état du MCP73833 sont à **drain ouvert**. Elles
imposent trois résistances de tirage vers +3V3 — **R7** (STAT1), **R8** (STAT2), **R12** (PG),
100 kΩ chacune. Sans elles, aucun niveau haut valide n'existe et les entrées de l'ESP32 flottent :
la LED D9 seule ne remonte pas le nœud au-dessus de son Vf.

## 14.4 Autres corrections apportées au passage

- **Nouveau net `VBAT_RAW`** : J1 et J6 sont désormais en **amont** de F2. Q1, U3, C6 et TP2 sont
  tous protégés en aval. Sans cette scission, le polyfuse n'aurait rien protégé du tout.
- **Réannotation complète** des références, contiguë et sans trou. Elle a résolu au passage la
  divergence TP schéma ↔ PCB signalée au §11.1. **Table de correspondance ancien → nouveau dans
  `V1.9.2_Correspondance_References.md`** — indispensable pour relire les §5 et §6 de ce document,
  dont tous les désignateurs ont changé.
- **Un 100 kΩ parasite supprimé** : un doublon en parallèle sur le diviseur EN, hérité d'une mise
  à jour depuis le schéma qui avait ajouté les composants en double. Il ramenait EN à 0,833 × SYS
  au lieu des 0,909 du §5, et la consommation de repos à 72 µA au lieu de 39.
- **H2, H4, H5** (trous ⌀2,7) ont enfin une empreinte — le point 4 du §11.1 est réglé.
- **J4** : le préfixe de bibliothèque `2:` est corrigé, côté symbole et côté empreinte.

## 14.5 Métriques de la carte V1.9.2

```
Format          53,8 × 56,5 mm  ·  4 couches  ·  1,6 mm  ·  HASL sans plomb
Empreintes      60, dont 26 en face arrière
Pastilles       188
Nets            36 réels
Segments        553   ·   Vias 240   ·   Cuivre routé ≈ 1 222 mm
Zones           4 plans de masse (F.Cu, In1, In2, B.Cu)
DRC             0 pastille non connectée
ERC             0 erreur
```

**Distance U3 ↔ contacts de soudure froide : 21,0 mm de bord de cuivre**, contre 17,95 mm en
V1.9.1. Le boîtier a grossi — SOT-23-5 vers MSOP-10 — et l'arbitrage thermique du §6.1 s'est
malgré tout **amélioré de 3 mm**, grâce au replacement de l'étage de charge. Découplages C5 et C6
à 2,05 mm des broches concernées.

## 14.6 Ce qui reste avant de lancer la fabrication

- [ ] Relancer **DRC** et **ERC** et archiver les deux rapports à zéro erreur
- [ ] Régénérer **BOM et CPL** — ils portent encore les anciennes références
- [ ] Vérifier les rotations JLCPCB, **U3 en particulier** : le boîtier a changé, l'ancienne
      entrée SOT-23-5 ne vaut plus rien
- [ ] Trancher le **blindage de J4** : les quatre pastilles de coque sont actuellement en l'air
- [x] ~~Sourcer la NTC~~ → **Vishay `NTCALUG01A103F165A`** (à défaut `F161A`, RS `126-300`), voir §13.4
- [x] ~~Queues de cochon JST-SH~~ → sans objet, **J5 est passé en bornier à vis** (§13.4)
- [ ] Commander l'embase **RS `381-7564`** — 5 € contre 60 € pour l'Omega, empreinte vérifiée conforme
- [ ] **Sérigraphier `NTC` sur J5** — seule barrière restante contre le câblage de la cellule dessus
- [x] ~~Trancher le blindage de J4~~ → **les quatre pastilles de coque sont sur GND**, schéma et PCB
- [ ] Relire les §5 et §6 avec la table de correspondance

---

*Document de référence des versions 1.9.1 et 1.9.2. Il remplace les comptes rendus des versions
V4 et V8 pour tout ce qui concerne la carte actuelle. À mettre à jour à chaque évolution
matérielle.*
*§14 ajouté le 4 août 2026 : la V1.9.2 est réalisée.*
