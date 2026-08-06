# COMPTE RENDU DE CONCEPTION TECHNIQUE
## Carte Add-On Clip-On : ESP32 ⇔ MAX31856 — Réalisation KiCad

| | | | |
|---|---|---|---|
| **Projet :** | LN2-ACTUATOR (Dewar Monitoring & Control) | **Date :** | 10 juin 2026 |
| **Concepteur :** | Younes Nait Benali | **Outil CAO :** | **KiCad 10.0.2** (retour depuis Altium) |
| **Organisme :** | ESRF — Groupe Sample Environment | **Révision :** | **v1.1** — prototype, revue d'ingénieur intégrée |

> Ce document fait suite au *Compte Rendu de Conception Altium* du 10/06/2026. La conception a été
> reprise et **menée à terme sous KiCad 10** : schéma validé (ERC : 0 erreur / 0 warning), PCB 4 couches
> routé et vérifié (DRC : 0 violation, parité schéma⇔PCB incluse), dossier de fabrication généré.
> La **rev 1.1** intègre l'ensemble des remarques de la revue d'ingénieur (§8) : second plan de masse,
> rail 3,3 V en piste visible, LED de supervision bicolore, points de test, corrections de routage.

---

## 1. Analyse du montage existant (photos du 23/04/2026)

L'examen des 24 photos du montage volant du tuteur a permis d'identifier l'intégralité du système,
au-delà du périmètre initial du compte rendu Altium :

| Élément identifié | Détail | Conséquence pour la carte |
|---|---|---|
| ESP32 **DevKitC V4** (WROOM-32E) | fils soudés directement sur les broches, MAC E8:31:CD:70:F4:A0 | socket 2 × 19 broches, pas 2,54 mm, entraxe 25,4 mm |
| Module **Adafruit MAX31856** (réf 3263) | brochage VIN/3Vo/GND/SCK/SDO/SDI/CS/FLT/DRDY + bornier à vis TC | support femelle 1×9 + 2 pads de liaison TC + trous M2.5 |
| **Thermocouple type K** | connecteur miniature vert (norme IEC : vert = type K) | bornier à vis dédié J1, paire routée symétrique |
| Électrovanne **Festo VUVG-L10A-P53C-T-M3-1P3** | bobine **24 V DC**, étiquette « 24V for valves » | hors carte (24 V distribué par Wago) |
| **Relais 5 V** de commande | étiquette « 5V for relay » sur le câblage ESP32 | **sortie dédiée J2 ajoutée** : +5V / GND / IO26 |
| « Extra sensor » | second couple ESP32+MAX31856 sur batterie (MAC …:FE:C8) | hors périmètre v1 (système autonome) |

**Décision de conception** : la sortie relais (J2) est une extension justifiée par le montage réel —
sans elle, le câblage volant subsisterait pour la commande de la vanne. Elle reste optionnelle
(connecteur non monté si non utilisée).

## 2. Architecture retenue (option A du CR Altium, validée)

Carte **« carrier » 76 × 52 mm** sur laquelle viennent s'enficher :
- le **DevKitC V4** sur 2 connecteurs femelles 1×19 (l'antenne WiFi déborde du bord de carte — voir §4) ;
- le **module Adafruit MAX31856** sur 1 connecteur femelle 1×9 + 2 entretoises M2.5.

**Les deux modules actifs sont donc remplaçables sans fer à souder** (voir vue de profil,
`05_Rendus/rendu_v1.1_profil_clipsable.png`) : en cas de panne, l'échange prend quelques secondes.

Le thermocouple se raccorde au bornier **J1** de la carte ; deux **straps courts (~15 mm)**
relient J1 au bornier à vis du module (pads T+/T− prévus sous celui-ci, paire symétrique).
Les signaux 3Vo, FLT et DRDY restent **non connectés** pour la validation du prototype v1,
conformément au compte rendu initial.

## 3. Schéma — matrice de câblage appliquée

| Signal | Module MAX31856 | ESP32 DevKitC V4 |
|---|---|---|
| Alimentation | VIN | **3V3** (J2.1) |
| Masse | GND | **GND** |
| Horloge SPI | SCK | **GPIO 14** |
| Données ← module | SDO (MISO) | **GPIO 12** |
| Données → module | SDI (MOSI) | **GPIO 13** |
| Sélection | CS | **GPIO 15** |
| *Extension* : commande relais | — | **GPIO 26** → J2.3 |
| *Rev 1.1* : LED verte « OK » | — | **GPIO 25** → R1 330 Ω → D1 |
| *Rev 1.1* : LED rouge « ERR/DEBUG » | — | **GPIO 33** → R2 330 Ω → D2 |

Découplage local du rail 3V3 : **C1 = 100 nF X7R** + **C2 = 10 µF X5R** (0805), au plus près du
module (le module Adafruit embarque en outre son propre découplage au pied de la puce).

**Vérification : ERC = 0 erreur, 0 warning** (`kicad-cli sch erc --severity-all`).

## 4. PCB 4 couches — choix CEM (cahier des charges respecté)

**Empilage (stackup JLC standard 1,6 mm) — rev 1.1 :**

| Couche | Usage |
|---|---|
| L1 — F.Cu | Signaux (SPI, paire thermocouple, **rail 3,3 V visible**) + zone GND |
| **L2 — In1.Cu** | **Plan de masse GND continu** (sous le MAX31856 notamment) |
| **L3 — In2.Cu** | **Second plan de masse GND** *(rev 1.1 — anciennement plan 3,3 V)* |
| L4 — B.Cu | Signaux secondaires (CS, commande relais, +5 V, fin du 3,3 V) + zone GND |

**Mesures CEM mises en œuvre :**
- **Antenne WiFi dégagée** : l'antenne du WROOM-32E déborde du bord supérieur de la carte ;
  la frange restante est couverte par une **zone d'exclusion cuivre sur les 4 couches**
  (ni piste, ni via, ni plan sous l'antenne) ;
- **Paire thermocouple différentielle** : J1 → pads T+/T− routée en **miroir strict**
  (longueurs identiques, 0,4 mm, espacement constant), désormais **prise en sandwich entre
  deux plans de masse continus** (L2 + L3), **4 vias de garde GND** encadrant la zone ;
- Bus SPI : pistes 0,3 mm courtes et directes en face avant, retour de masse plein sous tout le trajet ;
- Rails : +5 V routé en 0,7 mm (face arrière) ; **3,3 V routé en piste visible de 0,7 mm en face
  avant** (réserve > 10× le courant consommé), réduit à 0,4 mm uniquement aux deux passages
  entre broches du socket.

**Vérification : DRC = 0 violation, 0 pad non connecté, 0 erreur de parité schéma⇔PCB**
(`kicad-cli pcb drc --severity-all --schematic-parity`).

## 5. Dossier de fabrication livré (04_Fabrication / 05_Rendus)

- `LN2_Actuator_Shield_gerbers_v1.1.zip` — Gerbers (4 cuivres, sérigraphies, masques, contour)
  + perçage Excellon + plan de perçage. **Prêt pour JLCPCB / PCBWay** (4 couches, 1,6 mm, HAL sans plomb).
- `LN2_Actuator_Shield_BOM_v1.1.csv` — nomenclature avec références fabricant et notes de montage.
- `LN2_Actuator_Shield_Schema_v1.1.pdf` — schéma complet A4.
- `LN2_Actuator_Shield_PCB_Top_v1.1.pdf` / `_Bottom_v1.1.pdf` — plans des faces avant **et arrière**
  (la face arrière porte MAX_CS_N, RLY_CTRL, +5 V — voir §8).
- `LN2_Actuator_Shield_v1.1.step` — modèle 3D complet (pour l'étude du boîtier imprimé 3D).
- Rendus 3D : dessus / dessous / perspective / **profil montrant l'empilement clipsable**.

## 6. Nomenclature d'achat complète (prototype) — rev 1.1

| Qté | Désignation | Référence indicative |
|---|---|---|
| 1 | PCB 4 couches 76 × 52 mm (ce design) | JLCPCB / PCBWay |
| 2 | Connecteur femelle 1×19, pas 2,54 mm, H 8,5 mm | ex. Samtec SSW-119-01-T-S |
| 1 | Connecteur femelle 1×9, pas 2,54 mm, H 8,5 mm | ex. Samtec SSW-109-01-T-S |
| 1 | Bornier à vis 2 plots, pas 5 mm | Phoenix MKDS 1,5/2-5,08 (1715022) |
| 1 | Bornier à vis 3 plots, pas 5 mm | Phoenix MKDS 1,5/3-5,08 (1715035) |
| 1 | Condensateur 100 nF X7R 50 V, 0805 | — |
| 1 | Condensateur 10 µF X5R 16 V, 0805 | — |
| 1 | **LED verte 0805** *(rev 1.1)* | LiteOn LTST-C170GKT |
| 1 | **LED rouge 0805** *(rev 1.1)* | LiteOn LTST-C170KRKT |
| 2 | **Résistance 330 Ω 0805** *(rev 1.1)* | ex. Panasonic ERJ-6GEYJ331V |
| 2 | Entretoise M2.5 nylon H 8 mm + visserie | fixation du module |
| 4 | Entretoise/vis M3 | fixation carte dans le boîtier |
| — | ESP32-DEVKITC-32E + module Adafruit 3263 | déjà en possession (montage actuel) |

*(Les points de test TP1–TP3 sont de simples pastilles cuivre : aucun composant à acheter.)*

## 7. Instructions d'assemblage

1. Souder les **CMS face avant** : C1, C2 (0805), **R1, R2 (330 Ω), D1 (verte), D2 (rouge)** —
   cathode des LED repérée par le point sérigraphié, étiquettes « OK » / « ERR » sur la carte.
2. Souder les **3 connecteurs femelles** (2×19 + 1×9) et les **2 borniers** (J1 entrée câble vers
   le bord haut, J2 vers le bord bas).
3. Visser les **entretoises M2.5** ; enficher le **module MAX31856** (bornier TC orienté vers J1).
4. Couper 2 straps rigides ~15 mm (fil 0,5 mm² étamé) : pads **T+ / T−** de la carte → bornier à vis
   du module (**+ → +**, **− → −**, sérigraphie des deux côtés).
5. Enficher le **DevKitC** (antenne côté bord, USB côté bord bas — détrompage par la sérigraphie).
6. Raccorder le thermocouple type K sur **J1** (norme IEC : **vert = +, blanc = −**),
   le module relais externe sur **J2** (1 = +5 V, 2 = GND, 3 = commande IO26).
7. **Mise en service** : contrôler **+3,3 V (TP1 / TP2)** et **+5 V (TP3 / TP2)** au multimètre
   avant d'enficher le module MAX31856.

## 8. Revue d'ingénieur — réponses et actions (rev 1.1)

Chaque remarque de la revue a été traitée ; le tableau ci-dessous trace la décision et sa justification.

| # | Remarque | Analyse | Action en rev 1.1 |
|---|---|---|---|
| 1 | « Piste 3V3 vers capteur ≠ plan de masse » | Fondée. Le plan 3,3 V dédié (hérité du CR Altium) était surdimensionné pour ~2 mA de charge, et privait la paire thermocouple d'une seconde référence de masse. | **L3 convertie en 2e plan GND** ; le 3,3 V devient une **piste visible 0,7 mm** en face avant. La paire TC est désormais blindée **entre deux plans de masse**. |
| 2 | « ESP32 clipsable au cas où ça grille » | **Déjà le cas depuis la v1.0** : le DevKitC s'enfiche sur 2 connecteurs femelles 1×19 (et le module MAX31856 sur une femelle 1×9) — c'est le concept même de la carte. Le rendu 3D initial n'affichait pas les connecteurs (bug d'affichage du modèle STEP), d'où la confusion légitime. | Rendu 3D corrigé ; **vue de profil ajoutée** au dossier (empilement socket → DevKitC visible). Échange d'un module : < 10 s, sans fer. |
| 3 | « Angle droit piste » | Un angle droit existait (RLY_CTRL, face arrière). À 5 MHz, l'effet électrique d'un angle droit est négligeable (il devient mesurable au-delà du GHz) ; en revanche c'est une non-conformité aux règles de l'art (risque d'« acid trap » en gravure, lisibilité). | Coude remplacé par **deux segments à 45°**. Revue exhaustive du routage : plus aucun angle droit. |
| 4 | « Voir chemin 3V3 » | Lié au point 1 : un plan interne n'est ni visible ni sondable. | Chemin 3,3 V **traçable à l'œil** en face avant : broche 3V3 du DevKit → bord gauche (TP1) → condensateurs C2/C1 → via → VIN du module. |
| 5 | « Piste MAX_CS, c'est où ? » | Elle a toujours existé : routée **en face arrière (L4)**, de IO15 (broche 35 du socket) à la broche CS du module — utiliser plusieurs couches est précisément l'intérêt d'un 4 couches. Elle est invisible sur une vue de dessus. | **Plan de la face arrière ajouté au dossier** (`PCB_Bottom_v1.1.pdf`) : trajets CS, RLY_CTRL et +5 V documentés. |
| 6 | « Test points à côté de l'alim » | Fondée — indispensable pour la mise en service et le dépannage. | **TP1 (+3,3 V)** et **TP2 (GND)** au pied de l'arrivée d'alimentation du DevKit ; **TP3 (+5 V)** au point d'usage (bornier relais). Pastilles Ø 1,5 mm étiquetées. |
| 7 | « Comprendre PWR_FLAG, pourquoi ? » | Élément de vérification ERC propre à KiCad — pas un composant. Voir encadré ci-dessous. | Encadré pédagogique ci-dessous ; aucun impact matériel. |
| 8 | « LED bicolore : vert = OK, rouge = souci/debug » | Fondée — supervision visuelle de l'état du système. Réalisée par **2 LED 0805 accolées** (équivalent fonctionnel d'une bicolore mono-boîtier, plus simple à sourcer et à souder à la main ; 2 GPIO ⇒ 4 états : éteint / vert / rouge / les deux). | **D1 verte (GPIO 25, « OK »)** et **D2 rouge (GPIO 33, « ERR »)** + R1/R2 330 Ω (~3 mA), bord gauche de la carte. Firmware : vert fixe = fonctionnement nominal ; rouge fixe ou codes de clignotement = défaut (TC ouvert, perte WiFi, vanne bloquée…). |

> **PWR_FLAG, à quoi ça sert ?** L'ERC de KiCad vérifie que chaque net d'alimentation est « piloté »
> par au moins une broche de type *power output*. Les nets +3V3 et +5V le sont (broches de sortie du
> DevKitC). La masse **GND**, elle, n'est pilotée par personne : toutes les broches GND du design sont
> passives. Sans indication, KiCad lèverait l'erreur *« Input Power pin not driven by any Output Power
> pins »*. Le symbole **PWR_FLAG est un drapeau purement logique** — aucune existence physique, absent
> de la nomenclature et du PCB — qui déclare à l'outil : « ce net est alimenté, par construction ».
> C'est la convention officielle KiCad, présente sur la quasi-totalité des schémas professionnels.

## 9. Prochaines étapes proposées

- **Firmware** : valider la lecture SPI (driver Adafruit MAX31856, CS = GPIO15) puis la commande
  vanne (GPIO26) — le brochage est inchangé par rapport au montage volant : le code actuel
  fonctionne sans modification. Ajouter la gestion des LED (GPIO25 = OK, GPIO33 = défaut).
- **v2 industrielle (option B du CR Altium)** : intégration de la puce **MAX31856MUD+ (TSSOP-14)**
  directement sur la carte (bibliothèque SamacSys déjà archivée dans `02_Libs_Sources`),
  raccordement de FLT/DRDY sur GPIO avec straps de configuration.
- Étude du **boîtier imprimé 3D** à partir du fichier STEP livré — prévoir un évent ou un guide de
  lumière pour les LED OK/ERR.


## 10. V2 industrielle — puce MAX31856MUD+ intégrée (option B)

La **V2** (`03_KiCad/LN2_Actuator_Shield_V2/`, projet distinct — la v1.1 reste intacte) remplace le
module Adafruit par la **puce nue MAX31856MUD+ (TSSOP-14)** soudée sur la carte, conformément à
l'option B du compte rendu Altium d'origine.

**Choix de conception :**
- **Front-end reproduit du design de référence Adafruit** (schéma open-source relevé) : résistances
  série 100 Ω (R3/R4), filtre **100 nF différentiel** (C4) + **2 × 10 nF mode commun** (C5/C6),
  **BIAS raccordé à la branche T−** côté bornier — la fonction du module à 17,50 $ est désormais
  sur la carte pour ~1 € de composants.
- **Simplifications légitimes** : pas de régulateur (3,3 V fourni par le DevKitC), pas de
  level-shifters à diodes (ESP32 natif 3,3 V). Conservé : **pull-up 10 kΩ sur /CS** (R5),
  qui maintient la puce désélectionnée pendant le boot de l'ESP32.
- **/FAULT → GPIO34 et /DRDY → GPIO35** : les deux entrées *input-only* de l'ESP32, inutilisables
  autrement, reçoivent les drapeaux de la puce — diagnostic complet sans sacrifier de GPIO utile.
- **Supervision 3 LED** (demande de la revue) : **PWR verte câblée en dur sur le 3,3 V**
  (éteinte = pas d'alimentation), **OK verte (GPIO25)**, **ERR rouge (GPIO33)**.
  Logique : tout éteint = rien ne passe ; PWR seule = alim OK mais firmware muet ;
  PWR+OK = fonctionnement nominal ; PWR+ERR = défaut (codes de clignotement possibles).
- **Zone isotherme** : puce placée à côté du bornier TC, à l'écart des sources de chaleur
  (compensation de soudure froide), paire T+/T− courte et symétrique entre deux plans de masse.
- Découplage : 100 nF sur AVDD (C2) et DVDD (C1) au plus près des broches + 10 µF bulk (C3).

**Vérifications V2 : ERC 0/0 — DRC 0 violation, 0 pad non connecté, parité schéma⇔PCB OK.**
Livrables : `LN2_Actuator_Shield_gerbers_V2.zip`, `BOM_V2.csv`, schéma + faces PDF, STEP, rendus.

**Nomenclature additionnelle V2** (remplace le module Adafruit) : 1× MAX31856MUD+ (TSSOP-14,
~11–13 $ chez DigiKey/Newark), 2× 100 Ω 0805, 1× 10 kΩ 0805, 1× 1 kΩ 0805, 2× 100 nF X7R,
2× 10 nF X7R, 1× 10 µF X5R, 1× LED verte 0805 supplémentaire (PWR).

---
*Conception assistée par Claude (Anthropic) sous KiCad 10.0.2 — projet : `03_KiCad/LN2_Actuator_Shield/`*
*Sources de cotes : empreinte officielle UltraLibrarian ESP32-DEVKITC-32E ; fichier Eagle open-source Adafruit MAX31856 (GitHub).*
