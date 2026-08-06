# LN2 THERMO-READER V1.9.1 — Plan de mise en service

**Projet** ESRF — Groupe Sample Environment — LN2-ACTUATOR
**Carte** Lecteur de température thermocouple type K, ESP32 + MAX31856, 3 sources 5 V
**Auteur** Younes Naït Benali — ESRF / YNOV Bordeaux M2
**Version carte** 1.9.1 — carte 53,8 × 56,5 mm, 4 couches, double face
**Date** août 2026

---

## 0. À quoi sert ce document

Ce document décrit **l'ordre exact** dans lequel mettre la carte sous tension pour la première fois,
et **les valeurs attendues à chaque étape**.

L'ordre n'est pas arbitraire. Il est construit sur un principe unique :

> **On ne branche jamais un composant coûteux ou fragile sur un rail qu'on n'a pas encore mesuré.**

L'ESP32, le module MAX31856 et l'accu Li-ion sont les trois éléments les plus chers et les plus
sensibles de l'ensemble. Ils arrivent donc en dernier, après que les rails qui les alimentent ont
été vérifiés à vide.

À lire **avant** d'ouvrir le colis, pas pendant.

---

## 1. Matériel nécessaire

| élément | précision requise | pourquoi |
|---|---|---|
| Multimètre | 3½ digits suffisent, mode continuité obligatoire | mesures de tension et recherche de courts-circuits |
| Alimentation de labo 5 V | **limitation de courant réglable** | c'est elle qui sauve la carte si un court est passé au travers des contrôles |
| Câble USB-C | données + puissance | test de la source USB-C |
| Accu Li-ion 1S **protégé (PCM)** — voir l'encadré ci-dessous | 2600 mAh | test de la source batterie |
| Thermocouple type K à fiche plate miniature | — | validation finale |
| Bain de référence : eau + glace fondante | 0 °C à ±0,1 °C | étalon métrologique gratuit et fiable |
| Loupe ou binoculaire | ×5 minimum | contrôle visuel du SOT-563 |
| Fer à souder pointe fine + tresse à dessouder | — | pose des traversants |
| 2 fils souples ~0,25 mm², torsadés | longueur ~25 mm | liaison J15 ↔ bornier du module MAX |

> **Le point non négociable : l'alimentation à limitation de courant.**
> Réglez la limite à **300 mA** pour le premier essai. Un court-circuit non détecté
> fera simplement décrocher l'alimentation au lieu de vaporiser une piste ou de détruire U4.

---

## ⚠⚠ LA BATTERIE — UNE SEULE RÉFÉRENCE AUTORISÉE ⚠⚠

> # **RS PRO — code commande RS `144-9406`**
> ## 18650 Li-ion 3,7 V — 2,6 Ah — 69 × 19 mm — sortie sur fils
> ## **AVEC CIRCUIT DE PROTECTION INTÉGRÉ (PCM)**

**C'est la seule référence validée pour cette carte. Il est INTERDIT d'en utiliser une autre
sans une nouvelle validation écrite.**

### Pourquoi c'est primordial

La carte **ne protège PAS la batterie**. Ni contre l'inversion, ni contre la décharge profonde,
ni contre le court-circuit. Toute la sécurité repose sur le circuit de protection **intégré au
pack**. Une cellule nue transforme cette carte en danger.

Les seuils garantis par la datasheet du pack 144-9406 :

| protection | seuil |
|---|---|
| Surcharge — détection | 4,25 V ±35 mV |
| Surcharge — récupération | 4,05 V ±100 mV |
| **Décharge profonde — détection** | **2,50 V ±100 mV** |
| Décharge profonde — récupération | > 3,00 V |
| **Surintensité** | **3 à 6 A** |
| **Court-circuit — temps de coupure** | **5 ms max** |

Ces paramètres **n'existent que s'il y a un circuit de protection**. Ils sont la preuve
documentaire que ce pack est protégé.

### ❌ Ce qu'il ne faut SURTOUT PAS acheter

**RS `206-036`** — 18650, 3,65 V, 2600 mAh, **64,9 mm × 18,3 mm**.

Cette référence est une **cellule NUE, sans aucune protection**. Les dimensions le trahissent :
une 18650 protégée mesure toujours **68 à 70 mm** (le circuit de protection ajoute 3 à 5 mm au
pôle négatif) et **18,6 à 19 mm** de diamètre (la bandelette de nickel latérale). À 64,9 mm, il
n'y a physiquement la place pour rien.

**Branchée sur cette carte, elle n'a aucune protection contre la décharge profonde, la surcharge
ou le court-circuit.**

### Comment reconnaître une cellule protégée, en général

| indice | cellule nue | cellule protégée |
|---|---|---|
| **Longueur** | 65,0 mm | **68 à 70 mm** |
| **Diamètre** | 18,2 à 18,4 mm | **18,6 à 19 mm** |
| Raccordement | aucun, ou languettes | souvent **fils** |
| Sous la gaine, pôle − | rien | petit circuit imprimé + bandelette latérale |
| Datasheet | pas de seuils | **seuils de surcharge / décharge / surintensité spécifiés** |

**Le critère décisif reste la datasheet :** si elle ne donne pas de seuils de protection,
la cellule n'est pas protégée.

### Si vous n'avez qu'une cellule nue sous la main

**Ne la branchez pas.** Ajoutez d'abord un module BMS 1S externe (environ 1 €, base DW01A +
FS8205A), soudé entre la cellule et les fils. Sans cela, le montage est dangereux.

---

## 2. Tensions attendues — table de référence

Chaînage complet, avec les chutes réelles des composants.

```
J13 (5,00 V) ─ F1 ─ V5EXT ─ D11 ─ VCHG ─ D13 ─ SYS ─ L3/U4 ─ V5BST ─ D14 ─ +5V ─ A1 ─ +3V3
```

| point | net | sur alimentation externe 5 V | sur accu seul (3,7 V) | où mesurer |
|---|---|---|---|---|
| Entrée | V5EXT_RAW | 5,00 V | — | J13 borne 1 |
| Après polyfuse | V5EXT | 4,97 – 5,00 V | — | F1 côté D11 |
| Après OR-ing | VCHG | **4,60 – 4,70 V** | 0 V | pastille de C15 |
| Rail système | SYS | **4,25 – 4,35 V** | **3,60 – 3,70 V** | **TP4** |
| Sortie élévateur | V5BST | **5,38 – 5,50 V** | 5,38 – 5,50 V | pastille de C18 |
| Rail carte | +5V | **5,05 – 5,15 V** | 5,05 – 5,15 V | **TP3** |
| Rail logique | +3V3 | **3,25 – 3,35 V** | 3,25 – 3,35 V | **TP1** (ESP32 requis) |
| Accu | VBAT | 4,20 V en fin de charge | 3,0 – 4,2 V | **TP5** |
| Masse | GND | 0 V | 0 V | **TP2** |
| Validation élévateur | EN_BOOST | **3,85 – 3,95 V** | 3,30 – 3,40 V | pastille R22/R17 |

**Origine des valeurs :**
- chute d'une SS34 à ces courants : **0,30 à 0,40 V** (D11, D13, D14)
- résistance de F1 : 60 mΩ typique, 200 mΩ max → 25 à 80 mV
- V5BST = 0,6 × (1 + R18/R19) = 0,6 × (1 + 806/100) = **5,436 V**
- EN_BOOST = SYS × R17/(R17+R22) = SYS × 100/110 = **0,909 × SYS**

**Emplacement des points de test** — tous au **dos**, en bas de carte, alignés :

| repère | net | position (mm) |
|---|---|---|
| TP2 | GND | 58,50 ; 110,10 |
| TP4 | SYS | 61,40 ; 110,33 |
| TP3 | +5V | 64,50 ; 110,10 |
| TP5 | VBAT | 67,50 ; 110,10 |
| TP1 | +3V3 | 70,53 ; 110,35 |

Chaque pastille comporte un trou de guidage de 0,3 mm pour caler la pointe de touche.
**TP2 (GND) est le point de référence de toutes les mesures.**

---

## PHASE 0 — Réception et contrôle visuel

*Durée ~15 min. Aucune alimentation branchée.*

### 0.1 Conformité de la livraison

- [ ] 5 cartes reçues, dimensions **53,8 × 56,5 mm**, épaisseur **1,6 mm**, 4 couches
- [ ] Sérigraphie lisible des deux côtés, référence de version correcte
- [ ] Aucune carte voilée, aucun éclat sur les bords fraisés

### 0.2 Contrôle des composants posés

Sous loupe, sur **une carte témoin** que vous garderez comme référence :

- [ ] **U4 (TPS61023, SOT-563)** — 6 broches au pas de 0,5 mm. Vérifier l'absence de pont de
      soudure entre broches, et l'**orientation** : le repère de broche 1 doit correspondre à la
      sérigraphie. *C'est le composant le plus critique de la carte.*
- [ ] **U3 (MCP73831, SOT-23-5)** — même contrôle, orientation comprise
- [ ] **Q2 (AO3401A, SOT-23)** — orientation. Un PMOS retourné conduit en permanence
- [ ] **D5, D11 à D14 (SMA)** — sens de la bande de cathode conforme à la sérigraphie
- [ ] **D1 à D4 (LED, au dos)** — polarité, et surtout **couleurs** :
      D1 verte, D2 rouge, D3 orange, D4 verte
- [ ] **C20 (polymère 7343, au dos)** — repère « + » côté pastille 1

> **Pourquoi cette insistance sur l'orientation ?** Les machines de JLCPCB utilisent une référence
> 0° différente de celle de KiCad pour les boîtiers polarisés. La correction automatique du plugin
> et l'option « confirmer le placement » couvrent le risque, mais rien ne remplace un coup d'œil.
> Un Q2, U3 ou U4 retourné, c'est la carte perdue au premier allumage.

### 0.3 Ce qui n'est PAS posé (à souder soi-même)

| réf | pièce | remarque de montage |
|---|---|---|
| **A1** | 2 barrettes femelles 1×15, pas 2,54 | **souder avec l'ESP32 enfiché dessus** comme gabarit |
| **U1** | 1 barrette femelle 1×9, pas 2,54 | **souder avec le module enfiché dessus** |
| **J_TC1** | Embase Omega PCC-SMP-K-5-R | 2 traversants + 2 pattes de bride |
| **J12** | Connecteur JST (optionnel) | non monté sur cette série |

---

## PHASE 1 — Contrôles hors tension

*Durée ~10 min. Multimètre en mode ohmmètre / continuité. **Rien n'est branché.***

C'est la phase la plus rentable du plan : elle coûte dix minutes et évite de détruire la carte.

### 1.1 Recherche de courts-circuits sur les rails

Pointe noire sur **TP2 (GND)**, pointe rouge successivement sur :

| point | résistance attendue | interprétation |
|---|---|---|
| TP3 (+5V) | **> 10 kΩ** | un rail franchement à 0 Ω = court-circuit |
| TP1 (+3V3) | **> 10 kΩ** | idem |
| TP4 (SYS) | **> 1 kΩ** | R22+R17 = 110 kΩ en parallèle du reste |
| TP5 (VBAT) | **> 10 kΩ** | |
| J13 borne 1 | **> 10 kΩ** | |

> **Note :** en mode diode, certaines mesures montreront une chute de 0,3 à 0,7 V à cause des
> Schottky et des diodes intrinsèques. C'est normal. Seule une valeur **proche de zéro ohm**
> dans les deux sens signale un vrai court-circuit.

### 1.2 Continuité de la chaîne d'alimentation

En mode continuité, vérifier que ces liaisons sont franches :

- [ ] J13 borne 1 → entrée de F1
- [ ] Sortie de F1 → anode de D11
- [ ] TP4 (SYS) → broche 3 de U4
- [ ] TP3 (+5V) → broche 1 du support A1 (VIN de l'ESP32)
- [ ] TP2 (GND) → toutes les pastilles de masse testées

### 1.3 Contrôle du diviseur de validation

C'est la fonction qui a remplacé l'interrupteur : sans elle, l'élévateur ne démarre jamais.

- [ ] R22 (10 k) présente et soudée entre **SYS** et **EN_BOOST**
- [ ] R17 (100 k) présente et soudée entre **EN_BOOST** et **GND**
- [ ] Résistance mesurée TP4 (SYS) → TP2 (GND) ≈ **110 kΩ**

> Si vous lisez 110 kΩ, le diviseur est complet et l'élévateur démarrera.
> Si vous lisez l'infini, R22 ou R17 manque et **la carte ne s'allumera pas**.

---

## PHASE 2 — Première mise sous tension, sans aucun module

*Durée ~15 min. **Ni ESP32, ni module MAX, ni accu.***

C'est le moment de vérité. La carte doit produire son rail +5 V toute seule.

### 2.1 Préparation

1. Alimentation de labo réglée sur **5,00 V**, limitation de courant à **300 mA**
2. Sortie **éteinte**
3. Câbler sur **J13** : borne 1 = **+5 V**, borne 2 = **GND**
4. Multimètre pointe noire sur **TP2**

> **Vérifiez deux fois la polarité sur J13.** D11 protège contre l'inversion, mais il n'y a aucune
> raison de tester cette protection le premier jour.

### 2.2 Allumage

Allumer la sortie de l'alimentation et **regarder d'abord le courant consommé**.

| courant lu | interprétation | action |
|---|---|---|
| **10 à 40 mA** | normal — élévateur au repos + LED PWR | continuer |
| **0 mA** | rien ne démarre | couper, revoir §1.3 |
| **> 250 mA, limitation atteinte** | court-circuit | **couper immédiatement**, §1.1 |

### 2.3 Mesures

| # | point | attendu | signification |
|---|---|---|---|
| 1 | **TP4 (SYS)** | 4,25 – 4,35 V | les deux Schottky d'entrée conduisent |
| 2 | EN_BOOST | 3,85 – 3,95 V | le diviseur valide l'élévateur |
| 3 | V5BST (pastille C18) | 5,38 – 5,50 V | l'élévateur régule |
| 4 | **TP3 (+5V)** | 5,05 – 5,15 V | rail carte disponible |
| 5 | VCHG (pastille C15) | 4,60 – 4,70 V | le chargeur est alimenté |
| 6 | **TP1 (+3V3)** | **0 V** | **normal** — le 3V3 vient du régulateur de l'ESP32 |

### 2.4 Contrôle visuel

- [ ] **D4 (LED verte PWR, au dos)** allumée → le rail +5 V est présent
- [ ] Aucun composant tiède au toucher après 2 minutes
- [ ] En particulier **U4 et L3 doivent rester froids** à vide

> **Si TP3 reste à 0 V alors que TP4 est bon :** l'élévateur ne démarre pas. Mesurez EN_BOOST.
> S'il est à 0 V, le diviseur R22/R17 est en cause. S'il est correct, suspectez U4 —
> orientation, pont de soudure entre broches, ou soudure froide sur le SOT-563.

**Ne passez à la phase 3 que si TP3 est dans la fenêtre 5,05 – 5,15 V.**

---

## PHASE 3 — Insertion de l'ESP32

*Durée ~10 min.*

### 3.1 Insertion

1. **Couper l'alimentation** et attendre que D4 s'éteigne
2. Enficher l'ESP32 DevKit dans A1, **broche 1 côté repère de sérigraphie**
3. Vérifier qu'aucune broche n'est pliée ni hors du support
4. Vérifier le dégagement sous la carte fille : **J11 (USB-C) passe sous le DevKit**

### 3.2 Remise sous tension

Limitation de courant relevée à **500 mA** — l'ESP32 consomme davantage.

| # | point | attendu |
|---|---|---|
| 1 | courant total | 60 – 150 mA selon l'activité Wi-Fi |
| 2 | **TP1 (+3V3)** | **3,25 – 3,35 V** |
| 3 | TP3 (+5V) | 5,05 – 5,15 V, stable |
| 4 | LED de l'ESP32 | allumée |

> **TP1 est maintenant à 3,3 V** parce que le régulateur AMS1117 embarqué sur le DevKit produit
> ce rail à partir de VIN. C'est lui qui alimentera le module MAX31856.

### 3.3 Premier flash

Brancher un câble USB-C sur **l'USB de l'ESP32** (pas J11) et téléverser un programme minimal.

> **D14 empêche l'USB du DevKit de refouler dans l'élévateur.** Vous pouvez donc laisser
> l'alimentation de labo branchée en même temps sans risque de conflit entre les deux sources.

---

## PHASE 4 — Module MAX31856 et liaison thermocouple

*Durée ~20 min.*

### 4.1 Préparation du module

1. Souder la barrette mâle 1×9 sur le module Adafruit 3263
2. **Couper l'alimentation de la carte**
3. Enficher le module dans U1
4. Vérifier le dégagement au-dessus de l'embase J_TC1 : les barrettes font 8,5 mm,
   le corps de l'embase 6,3 mm → **il doit rester ~2,2 mm**

> Si le module touche l'embase, remplacez les barrettes par un modèle « stacking » de 11 mm.
> N'insistez jamais mécaniquement.

### 4.2 Liaison J15 ↔ bornier du module

Deux fils souples **torsadés ensemble**, passant par les trous H02 et H03 :

| départ | arrivée | net |
|---|---|---|
| J15 borne 2 | borne **+** (T+) du module MAX31856 | TC_P |
| J15 borne 1 | borne **−** (T−) du module MAX31856 | TC_N |

> **Pourquoi torsader ?** Le signal utile est de 41 µV/°C. Torsader la paire annule la surface
> de boucle exposée au champ magnétique. C'est la mesure la plus efficace et elle est gratuite.

> **Pourquoi ce bornier plutôt qu'une liaison directe ?** C'est une exigence du projet :
> le module doit rester débranchable sans dessouder quoi que ce soit. Voir le document de
> conception, §5.1.

### 4.3 Vérification de la polarité

**Avant** de brancher le thermocouple, contrôler à l'ohmmètre :

- [ ] Continuité entre **J_TC1 broche 1** et **J15 borne 2** (TC_P)
- [ ] Continuité entre **J_TC1 broche 2** et **J15 borne 1** (TC_N)
- [ ] **Aucune continuité** entre TC_P et TC_N

> Une inversion TC_P / TC_N ne détruit rien, mais donne une température qui **descend**
> quand la sonde chauffe. C'est le premier symptôme à suspecter si les mesures sont aberrantes.

---

## PHASE 5 — Communication SPI

*Durée ~15 min. Carte sous tension, modules en place.*

### 5.1 Rappel du câblage

| MAX31856 | ESP32 | net |
|---|---|---|
| SCK | IO14 | SPI_SCK |
| SDO (MISO) | IO12 | SPI_MISO |
| SDI (MOSI) | IO13 | SPI_MOSI |
| CS | IO15 | MAX_CS_N |
| FLT | IO34 | MAX_FLT_N |
| DRDY | IO35 | MAX_DRDY_N |
| VIN | 3V3 | +3V3 |
| GND | GND | GND |

### 5.2 Test de dialogue

Avant toute lecture de température, **prouver que le bus fonctionne** :

1. Écrire une valeur reconnaissable dans un registre inscriptible du MAX31856
   (par exemple le registre de seuil haut de faute)
2. Relire ce registre
3. La valeur relue doit être identique

> **Ne cherchez pas à lire une température tant que ce test n'est pas passé.** Un bus muet
> renvoie 0x00 ou 0xFF, ce qui se traduit par une température apparemment plausible et vous fera
> perdre des heures.

### 5.3 Diagnostic si le dialogue échoue

| symptôme | cause probable |
|---|---|
| lecture toujours 0x00 | MISO non connecté, ou module non alimenté |
| lecture toujours 0xFF | CS non piloté, ou module absent du support |
| valeurs erratiques | mauvais mode SPI — le MAX31856 exige le **mode 1** ou **3** |
| rien du tout | vérifier TP1 = 3,3 V, puis les broches du support |

> **IO12 est une broche de strapping de l'ESP32.** Elle est utilisée ici en MISO, ce qui est
> conforme au câblage validé par le tuteur depuis la V3, mais gardez-le en tête si un jour
> l'ESP32 refuse de démarrer.

---

## PHASE 6 — Source USB-C de la carte

*Durée ~10 min.*

1. **Débrancher l'alimentation de labo** de J13
2. Brancher un câble USB-C sur **J11** (le connecteur de la carte, pas celui de l'ESP32)

| # | point | attendu |
|---|---|---|
| 1 | VBUS_USB | 4,90 – 5,10 V |
| 2 | TP4 (SYS) | 4,25 – 4,35 V |
| 3 | TP3 (+5V) | 5,05 – 5,15 V |
| 4 | D4 (LED PWR) | allumée |

### Le test qui compte : **retourner le câble**

Débranchez, retournez la fiche de 180°, rebranchez. **Tout doit fonctionner à l'identique.**

> **Pourquoi ce test ?** Un USB-C se branche dans les deux sens, et la source ne délivre du
> courant que si elle détecte une résistance de 5,1 kΩ sur la broche CC correspondant à
> l'orientation. La carte porte **une résistance par broche CC** — R12 sur CC1, R13 sur CC2.
> Si une seule était posée, la carte ne s'alimenterait que dans un sens. C'est un défaut
> classique, pénible à diagnostiquer, et ce test de dix secondes l'élimine définitivement.

---

## PHASE 7 — Batterie et charge

*Durée ~30 min, plus le temps de charge.*

> ⚠ **Accu autorisé : RS 144-9406, et lui seul.** Voir l'encadré du §1. La carte n'assure ni la
> protection contre l'inversion, ni celle contre la sous-tension : c'est le rôle du circuit de
> protection du pack.

### ⚠ Règle de température — à appliquer avant toute charge

La datasheet du pack donne deux plages **différentes** :

```
Décharge   :  −20 °C  à  +60 °C
CHARGE     :    0 °C  à  +52 °C     ← plus restrictive
```

> **Charger une cellule Li-ion sous 0 °C provoque un dépôt de lithium métallique sur l'anode.**
> C'est irréversible : perte de capacité définitive, et risque de court-circuit interne à terme.

**Le PCM du pack ne surveille PAS la température** — il ne regarde que la tension et le courant.
Sur la V1.9.1, rien n'empêche donc de charger à froid.

**Consigne obligatoire sur V1.9.1 :**

> **Ne jamais mettre la carte en charge si elle a été stockée ou transportée sous 0 °C.**
> Laisser revenir à température ambiante **au moins une heure** avant de brancher une source.
> La décharge, elle, reste autorisée jusqu'à −20 °C.

Et ne comptez pas sur l'auto-échauffement : à 249 mA dans 65 mΩ de résistance interne, la cellule
dissipe **4 mW**. Elle ne se réchauffe pas.

> **Sur V1.9.2, cette consigne devient inutile** : la protection thermique est assurée par le
> matériel (chargeur MCP73833 + thermistance NTC collée sur la cellule). Voir la phase 7.5.

### 7.1 Fonctionnement sur batterie seule

1. Couper toutes les sources externes
2. Brancher l'accu sur **J14** — **borne 1 = BAT+, borne 2 = GND**
3. Mesurer

| # | point | attendu |
|---|---|---|
| 1 | TP5 (VBAT) | tension réelle de l'accu, 3,0 – 4,2 V |
| 2 | TP4 (SYS) | **VBAT − 50 mV environ** |
| 3 | TP3 (+5V) | 5,05 – 5,15 V |
| 4 | D4 (LED PWR) | allumée |

> **Pourquoi SYS ≈ VBAT et non VBAT − 0,35 V ?** Parce que Q2, le MOSFET de partage de charge,
> est passant : la chute est celle de sa résistance à l'état passant (60 à 85 mΩ), pas celle
> d'une diode. C'est tout l'intérêt d'utiliser un MOSFET plutôt qu'une simple Schottky sur
> le chemin de décharge.

### 7.2 Bascule sans coupure — le test principal

**Ce test valide le cœur du cahier des charges.**

1. Accu branché, carte en fonctionnement
2. Multimètre sur **TP3 (+5V)**, si possible un oscilloscope
3. **Brancher** l'alimentation externe sur J13 → +5V ne doit pas broncher
4. **Débrancher** l'alimentation externe → +5V ne doit pas broncher non plus

| observation | verdict |
|---|---|
| +5V reste dans 5,05 – 5,15 V | conforme |
| creux bref de quelques dizaines de mV | normal |
| **coupure franche, ESP32 qui redémarre** | anomalie — vérifier Q2 et son réseau R16/R21 |

> **Ce qui se passe pendant la bascule.** Quand la source externe disparaît, la grille de Q2 met
> environ une demi-seconde à descendre à travers R16 (100 kΩ). Mais la **diode intrinsèque** de Q2
> conduit instantanément du drain vers la source : l'accu soutient SYS dès la première
> microseconde, avec 0,7 V de chute, jusqu'à ce que le MOSFET devienne franchement passant.
> L'élévateur accepte une entrée de 0,5 à 5,5 V, donc le rail +5 V ne bouge pas. C'est
> exactement le comportement recherché.

### 7.3 Charge

1. Accu partiellement déchargé branché sur J14
2. Brancher l'alimentation externe sur J13

| # | observation | attendu |
|---|---|---|
| 1 | **D3 (LED orange CHG)** | **allumée** pendant la charge |
| 2 | courant total consommé | courant système + **≈ 250 mA** de charge |
| 3 | TP5 (VBAT) | monte progressivement vers 4,20 V |
| 4 | température de U3 | tiède, jamais brûlant |
| 5 | D3 en fin de charge | s'éteint |

> **Le courant de charge vaut 249 mA**, fixé par R14 = 4,02 kΩ (I = 1000/R). Ce n'est pas une
> valeur arbitraire : à 500 mA, le MCP73831 en SOT-23-5 dissiperait 0,83 W et vivrait en
> limitation thermique permanente — voir le document de conception, §5.4.

### 7.4 Contrôle thermique pendant la charge

C'est le seul régime où U3 chauffe réellement, et il est à 20 mm des contacts de soudure froide.

- [ ] Après 10 minutes de charge, relever la température lue par le thermocouple
- [ ] Comparer à la même mesure **charge terminée**
- [ ] Noter l'écart

> Un écart de 1 à 2 °C est attendu et documenté. S'il vous gêne pour votre application,
> la parade est simple : **faire les mesures de précision hors charge**.

---

## PHASE 7.5 — Protection thermique de charge *(V1.9.2 uniquement)*

*Durée ~20 min. À sauter sur une carte V1.9.1, qui n'a pas cette fonction.*

La V1.9.2 remplace le chargeur par un **MCP73833** doté d'une entrée THERM, et ajoute une
**thermistance NTC 10 kΩ collée sur la cellule**. La charge est alors inhibée automatiquement
hors de la plage sûre, sans intervention logicielle.

### 7.5.1 Contrôle de câblage, avant toute mise sous tension

- [ ] La NTC est **physiquement collée ou scotchée sur le corps de la cellule**, pas posée sur
      la carte. Elle doit mesurer la température de l'accu, pas celle du PCB
- [ ] Résistance mesurée à l'ambiante (20-25 °C) : **9 à 11 kΩ**
- [ ] Connecteur NTC (J16) correctement enfiché

### 7.5.2 Test du mode dégradé — NTC débranchée

**Débrancher volontairement la NTC**, puis brancher une source d'alimentation.

| observation | verdict |
|---|---|
| **La charge ne démarre pas**, D3 (LED CHG) reste éteinte | **conforme — c'est le comportement voulu** |
| La charge démarre quand même | **anomalie grave** : la protection ne fonctionne pas |

> **Pourquoi c'est le bon comportement.** La source de courant interne de 50 µA du MCP73833 porte
> l'entrée THERM à VDD quand rien n'est connecté. Le circuit interprète cela comme « batterie
> beaucoup trop froide » et suspend la charge. **Une NTC absente ou coupée = pas de charge.**
> C'est une défaillance en sécurité, exactement ce qu'on veut sur une batterie lithium.

Rebrancher la NTC : la charge doit reprendre.

### 7.5.3 Test du seuil froid

1. Cellule + NTC à température ambiante, charge en cours, D3 allumée
2. Refroidir **la NTC** (pas la cellule) avec une bombe à froid ou un glaçon dans un sachet
3. Observer

| observation | verdict |
|---|---|
| La charge **s'interrompt** vers +4 °C, D3 s'éteint | conforme |
| Elle **reprend** au réchauffement | conforme — le circuit est auto-récupérant |

### 7.5.4 Lecture de l'état par l'ESP32

Sur V1.9.2, les deux sorties d'état STAT1 et STAT2 du MCP73833 sont câblées sur **IO26 et IO27**,
restés libres depuis la V7.

- [ ] Vérifier en firmware qu'on distingue bien **« charge en cours »**, **« charge terminée »**
      et **« défaut de température »**

> **C'est le vrai gain fonctionnel de la V1.9.2.** Sur V1.9.1, une charge suspendue et une charge
> terminée donnent le même signal : LED éteinte. Impossible de savoir si l'accu est plein ou si
> le système refuse de charger. Avec les deux sorties d'état, l'ESP32 peut le dire.

### 7.5.5 Fenêtre de protection obtenue

| seuil MCP73833 | tension THERM | résistance NTC | température (NTC 10 k, B = 3435 K) |
|---|---|---|---|
| Trop froid | 1,20 V | 24 kΩ | **≈ +4 °C** |
| Trop chaud | 0,25 V | 5 kΩ | **≈ +44 °C** |

La fenêtre de charge autorisée est donc d'environ **+4 °C à +44 °C**, **à l'intérieur** de la
plage 0-52 °C exigée par le pack. La protection est volontairement plus prudente que le minimum
requis — sur une batterie lithium, c'est le bon sens du compromis.

---

## PHASE 8 — Validation métrologique

*Durée ~30 min. C'est la validation finale de la fonction de la carte.*

### 8.1 Point zéro — bain de glace fondante

L'étalon le plus fiable et le moins cher qui soit : un mélange eau + glace fondante en équilibre
est à **0 °C à ±0,1 °C près**, quelle que soit l'altitude ou la pression.

1. Remplir un récipient isolé de glace pilée, ajouter juste assez d'eau pour saturer
2. Attendre 5 minutes que l'équilibre s'établisse
3. Plonger la sonde d'au moins 5 cm, sans toucher le fond ni les parois
4. Attendre la stabilisation (1 à 2 min)

| lecture | verdict |
|---|---|
| **−1,0 à +1,0 °C** | conforme — la compensation de soudure froide fonctionne |
| écart constant de 2 à 5 °C | gradient thermique sur l'îlot, voir §8.3 |
| **valeur négative qui augmente quand on chauffe** | **TC_P et TC_N inversés** |
| valeur erratique | mauvais contact, ou boucle de masse |

### 8.2 Point chaud — eau bouillante

À pression atmosphérique normale, l'eau bout à **100 °C** (98,5 °C à 500 m d'altitude, ce qui est
le cas à Grenoble — en tenir compte).

| lecture | verdict |
|---|---|
| écart < 2 °C par rapport à la valeur théorique | conforme |
| erreur qui **croît** avec la température | erreur de gain — vérifier le type de thermocouple configuré (K) |

### 8.3 Contrôle du gradient sur l'îlot isotherme

C'est la vérification qui valide toute la stratégie de placement de la carte.

1. Carte en régime établi depuis 15 min, **sans charge en cours**
2. Sonde dans le bain de glace, lecture stabilisée
3. Souffler doucement sur l'embase J_TC1 pendant 10 secondes
4. Observer la lecture

| observation | interprétation |
|---|---|
| variation < 0,5 °C, retour rapide | l'embase et le module suivent ensemble — **conforme** |
| variation de plusieurs °C | découplage thermique entre l'embase et le module |

> **Pourquoi ce test est le plus important du document.** La soudure froide du thermocouple se
> trouve aux **contacts de l'embase**, pas dans la puce. Le MAX31856 compense en mesurant sa
> **propre** température. Si les deux ne sont pas à la même température, l'erreur se reporte
> intégralement sur la mesure : pour un type K, **1 °C d'écart = 1 °C d'erreur**.
>
> Tout le placement de la carte découle de cette contrainte : l'élévateur à 40 mm, la self à 36 mm,
> le chargeur à 20 mm des contacts. Ce test vérifie que ça a marché.

### 8.4 Répétabilité

Répéter le point zéro **trois fois**, en laissant la sonde revenir à l'ambiante entre chaque.

- Écart type des trois lectures attendu : **< 0,3 °C**
- Un écart supérieur signale un mauvais contact dans la chaîne à vis

---

## 9. Tableau de dépannage

| symptôme | cause la plus probable | vérification |
|---|---|---|
| Rien ne s'allume, 0 mA consommé | pas d'alimentation, ou F1 déclenché | tension sur J13, continuité de F1 |
| TP4 (SYS) bon mais TP3 (+5V) à 0 | **l'élévateur ne démarre pas** | mesurer EN_BOOST : 0 V → R22/R17 ; correct → U4 |
| Consommation forte immédiate | court-circuit, ou composant retourné | §1.1, puis orientation de Q2, U3, U4 |
| TP3 correct mais ESP32 muet | insertion dans le support, ou firmware | continuité des broches d'alimentation du support |
| SPI muet (0x00 ou 0xFF) | mode SPI, ou module mal enfiché | §5.2 |
| Température négative qui monte en chauffant | **TC_P / TC_N inversés** | §4.3 |
| Erreur constante de quelques °C | gradient sur l'îlot | §8.3 |
| Erreur croissante avec la température | mauvais type de thermocouple configuré | firmware : type K |
| Carte alimentée mais D4 éteinte | LED montée à l'envers, ou R20 absente | contrôle visuel au dos |
| USB-C fonctionne dans un seul sens | une des Rd manquante | présence de R12 **et** R13 |
| L'accu ne charge pas, D3 éteinte | source absente, ou U3 | VCHG ≈ 4,65 V ? |
| Mesure qui dérive pendant la charge | échauffement de U3 | **comportement connu et documenté** |

---

## 10. Fiche de relevé

À remplir pour **chaque carte**, à conserver.

```
Carte n° ____    Date ____________    Opérateur ________________

PHASE 0  Contrôle visuel                          [ ] OK   [ ] défaut : ____________
PHASE 1  Isolement TP3/GND        ______ kΩ       [ ] OK
         Isolement TP1/GND        ______ kΩ       [ ] OK
         Diviseur SYS/GND         ______ kΩ       (attendu ≈ 110 kΩ)
PHASE 2  Courant à vide           ______ mA       (attendu 10-40)
         TP4  SYS                 ______ V        (attendu 4,25-4,35)
         EN_BOOST                 ______ V        (attendu 3,85-3,95)
         V5BST                    ______ V        (attendu 5,38-5,50)
         TP3  +5V                 ______ V        (attendu 5,05-5,15)
         D4 LED PWR allumée                       [ ] OK
PHASE 3  TP1  +3V3                ______ V        (attendu 3,25-3,35)
         Courant avec ESP32       ______ mA
PHASE 4  Dégagement module/embase ______ mm       (attendu ≈ 2,2)
         Polarité TC vérifiée                     [ ] OK
PHASE 5  Dialogue SPI                             [ ] OK
PHASE 6  USB-C sens 1             ______ V        [ ] OK
         USB-C sens 2 (retourné)  ______ V        [ ] OK
PHASE 7  VBAT                     ______ V
         SYS sur accu             ______ V
         Bascule sans coupure                     [ ] OK
         Courant de charge        ______ mA       (attendu ≈ 250)
         D3 LED CHG allumée                       [ ] OK
PHASE 8  Bain de glace, essai 1   ______ °C
         Bain de glace, essai 2   ______ °C
         Bain de glace, essai 3   ______ °C
         Écart type               ______ °C       (attendu < 0,3)
         Eau bouillante           ______ °C
         Test du souffle          ______ °C       (attendu < 0,5)

VERDICT  [ ] Conforme    [ ] Conforme avec réserve    [ ] Non conforme
Observations : ______________________________________________________
```

---

## 11. Ordre de priorité si le temps manque

Si vous ne pouvez faire que trois choses avant d'utiliser la carte :

1. **Phase 1.1** — recherche de courts-circuits. Dix minutes qui évitent de détruire la carte.
2. **Phase 2** — mise sous tension sans module. Valide l'alimentation avant d'y brancher 30 € de matériel.
3. **Phase 8.1** — bain de glace. C'est le seul test qui prouve que la carte fait ce pour quoi elle existe.

Le reste peut attendre. Ces trois-là, non.

---

*Document rédigé pour la version 1.9.1. À mettre à jour à chaque évolution matérielle.*
