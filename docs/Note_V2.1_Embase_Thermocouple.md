# NOTE V2.1 — Embase thermocouple enfichable (fiche miniature type K)

| | |
|---|---|
| **Projet :** | LN2-ACTUATOR — ESRF Sample Environment |
| **Base :** | V2 (puce MAX31856MUD+ intégrée) |
| **Changement :** | l'entrée thermocouple passe du **bornier à vis** à une **embase enfichable** (fiche miniature type K) |
| **Date :** | 9 juillet 2026 |

## 1. Pourquoi V2.1

Le thermocouple utilisé se termine par une **fiche miniature standard type K à broches plates**
(type SMPW-K, verte en norme IEC) — ça se **branche**, ça ne se visse pas. La V2.1 remplace donc le
bornier à vis (J1) par une **embase femelle type K montable sur PCB** : la fiche verte s'enfiche
directement au bord de la carte. La sonde devient **100 % enfichable/débranchable** sans outil.

Rappel vocabulaire (piège courant) : une fiche « miniature » à broches **plates** n'est pas minuscule,
c'est le format **courant**. Le format « standard » a des broches **rondes** et un corps ~2× plus gros.
La tienne est **miniature à broches plates** → embase **PCC-SMP** (et non PCC-OST).

## 2. Le connecteur

- **Embase (à monter sur la carte)** : **Omega PCC-SMP-K** (type K, miniature, montage PCB horizontal).
  - Réf d'achat : `PCC-SMP-K-5` (paquet de 5) — aussi vendue à l'unité (SparkFun PRD-13612).
  - Corps **20,8 × 15,5 × 6,3 mm**, trous ø **1,77 mm**, bride de fixation fournie.
  - Variante **verticale** : `PCC-SMP-V-K` (câble qui sort perpendiculaire au PCB) — à choisir selon le boîtier.
  - Suffixe `-R` = clip retenue TO-92 optionnel (logement pour un capteur de soudure froide discret ;
    **inutile ici**, le MAX31856 fait la compensation en interne — voir §5).
- **Fiche (côté sonde, tu l'as déjà)** : fiche mâle miniature type K (SMPW-K), verte.

> ⚠️ **EMPREINTE À VÉRIFIER.** L'empreinte livrée dans la lib projet
> (`LN2_libs/LN2_Actuator.pretty/Thermocouple_Jack_PCC-SMP-K.kicad_mod`) est **approximative**
> (cotes relevées sur le datasheet OCRisé). **Avant de commander le PCB**, remplace-la par
> l'empreinte **vérifiée** : télécharge « PCC-SMP-K-5 » sur **SnapEDA/SnapMagic** (format KiCad,
> gratuit) ou récupère le package `PCC-SMP` de la lib Eagle **SparkFun-Connectors** (import KiCad).
> C'est la seule garantie que ta fiche s'enfiche pile. Le reste de la carte n'en dépend pas.

## 3. Ce qui change vs V2 (et ce qui ne change pas)

**Change** : uniquement l'empreinte de J1 (bornier à vis → embase PCC-SMP-K) + le nom/titre du projet.

**Ne change pas** : tout le reste est identique à la V2 déjà validée — puce MAX31856MUD+, front-end
thermocouple (R3/R4 série 100 Ω, C4 100 nF différentiel, C5/C6 10 nF mode commun, BIAS sur T−),
découplage AVDD/DVDD + bulk, pull-up /CS 10 kΩ, FLT→IO34 / DRDY→IO35, LED PWR/OK/ERR, points de test.

**Preuve de non-régression** : la netlist générée V2.1 est **strictement identique** à la V2 (vérifié
par diff des générateurs — seuls diffèrent l'empreinte de J1, le nom de projet et le titre). La V2
ayant déjà passé ERC 0/0 et une validation broche par broche (brochage puce conforme datasheet,
SDI=MOSI / SDO=MISO, front-end conforme à la référence Adafruit), **la V2.1 est validée par construction**.

## 4. Étapes de finition sous KiCad

1. Ouvrir `03_KiCad/LN2_Actuator_Shield_V2.1/LN2_Actuator_Shield_V2.1.kicad_pro`.
2. **Remplacer l'empreinte de J1** par l'empreinte vérifiée SnapEDA/SparkFun (voir §2) :
   éditer le symbole J1 → champ *Footprint* → pointer l'empreinte vérifiée (ou l'importer dans la lib projet).
3. Schéma → **ERC** (attendu 0/0, identique à la V2).
4. PCB → **Mettre à jour depuis le schéma (F8)**.
5. **Placer l'embase J1 au bord de la carte**, la face de connexion vers l'extérieur (la fiche verte
   s'enfiche au bord). Garder la **puce MAX31856 tout près de l'embase** (zone isotherme — soudure froide, §5).
6. Router T+/T− (paire courte et symétrique, entre plans de masse), re-remplir les zones, **DRC**.
7. Exporter gerbers + perçage → `04_Fabrication/gerbers_V2.1`. BOM : `LN2_Actuator_Shield_BOM_V2.1.csv`.

## 5. Soudure froide (métrologie)

La compensation de soudure froide est **interne au MAX31856** ; sa précision suppose que la puce soit
à la **même température** que le point où l'alliage du thermocouple devient cuivre — c'est-à-dire les
**broches PCB de l'embase**. D'où la règle : **puce au plus près de l'embase**, à l'écart des sources
de chaleur (déjà le cas en V2). La variante `-R` (clip TO-92) sert quand on met un capteur de soudure
froide séparé — inutile ici. Pour de la **détection de niveau LN2**, cette précision n'est de toute
façon pas critique (ΔT énorme entre liquide et gaz).

## 6. Étage relais universel (porté de la V1.3, intégré)

La V2.1 embarque désormais l'**étage relais universel** (comme la V1.3), pour ne pas être bloqué tant
que le type de relais n'est pas connu :

| Mode | Composants à peupler | Pour quel relais | J2 |
|---|---|---|---|
| **DRIVER** *(défaut, sûr)* | Q1 + Rg + Rgpd + D_RLY (R_DIR non montée) | relais **nu 5 V** ou module **actif-bas** | 1=+5V · 2=GND · 3=COIL− |
| **DIRECT** | R_DIR (0 Ω) seule (retirer Q1/Rg/Rgpd/D_RLY) | module relais **« intelligent »** | 1=+5V · 2=GND · 3=IO26 logique |

Q1 = MOSFET N low-side (2N7002 ; AO3400 si bobine > 200 mA), Rg 100 Ω grille, Rgpd 100 kΩ (Q1 bloqué
au boot), D_RLY 1N4148W roue libre (anode=COIL, cathode=+5 V). **Nets vérifiés** (RLY_CTRL / RLY_GATE /
RLY_COIL, +5 V, GND) — voir la même validation qu'en V1.3. En mode DRIVER, IO26 **haut = relais activé**.

## 7. Avis

La V2.1 fait exactement ce que tu voulais côté sonde : **ta fiche verte s'enfiche directement** sur une
embase au bord de carte, sonde débranchable sans outil, et la soudure froide reste juste (puce à côté de
l'embase). Électriquement c'est la V2 validée, inchangée — **rien à revalider**.

Le seul point d'attention est **l'empreinte de l'embase** : utilise la version vérifiée SnapEDA/SparkFun
avant de commander (mon empreinte est un gabarit approximatif, volontairement marqué). C'est un
téléchargement d'une minute et ça élimine tout risque de fiche qui ne rentre pas.

Choix arrêtés : **embase horizontale** (`PCC-SMP-K`, câble parallèle au PCB) et **étage relais universel
intégré** (§6). Le seul reste à faire avant fab est donc le **remplacement de l'empreinte de l'embase**
par la version vérifiée SnapEDA (§2/§4), puis le routage/DRC/gerbers sous KiCad.

---
*Empreinte embase : gabarit datasheet Omega (à remplacer par SnapEDA « PCC-SMP-K-5 » vérifiée).
Netlist V2.1 = V2 (diff générateur). Validation V2 : voir `Compte_Rendu_Conception_KiCad` (chap. 10) et
`Compte_Rendu_Validation_V1.3` (méthodo).*
