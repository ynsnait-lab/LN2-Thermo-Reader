# LN2 THERMO-READER

**Carte de lecture de thermocouple type K sur batterie, pour environnement échantillon cryogénique.**

Conçue à l'ESRF (European Synchrotron Radiation Facility, Grenoble) — groupe *Sample Environment* — dans le cadre d'une alternance d'ingénieur mécatronique. La carte lit un thermocouple type K, s'alimente sur batterie 18650 rechargeable par USB-C, et communique ses mesures à un ESP32.

![Rendu 3D de la carte V1.9.2](docs/img/LN2_Thermo_V1.9.2_rendu.jpg)

## État du projet

Version publiée : V1.9.2 (PCB du 2 septembre 2026). Version en cours : V1.9.3, sur la branche `v1.9.3`. Aucune carte n'a encore été fabriquée : rien de ce qui suit n'a été validé sur du matériel réel.

> **Ne pas fabriquer la V1.9.2.** L'empreinte de l'ESP32 (A1) est en miroir : le 5 V arrive sur la broche 3V3 du DevKit et le détruit à la mise sous tension. La V1.9.3 corrige ce défaut et les autres points de la revue de novembre, listés dans [`CHANGELOG.md`](CHANGELOG.md).

- **Fait :** schémas, routage, audit fonctionnel, revue externe (novembre 2026).
- **En cours :** V1.9.3, firmware ESP32.
- **À faire :** fabrication chez un fournisseur référencé ESRF, mise en service, étalonnage dans l'azote liquide.

---

## Ce que fait la carte

| Bloc | Composant | Rôle |
|---|---|---|
| Mesure | **MAX31856** (U1) | Convertisseur thermocouple type K → SPI, avec compensation de soudure froide intégrée |
| Élévateur | **TPS61023** (U2) | Boost 5 V à partir de la batterie |
| Charge | **MCP73833T-AMI/UN** (U3) | Chargeur Li-ion 4,20 V, avec entrée **THERM** de surveillance thermique |
| Partage de source | **AO3401A** (Q1) | PMOS de *load-sharing* : la carte fonctionne sur USB pendant la charge |
| Entrée | **USB-C** Würth 632723300011 (J4) | Alimentation et charge |
| Capteur | Embase thermocouple K, RS PRO 381-7564 (J_TC1) | Connexion du thermocouple |
| Sécurité thermique | **NTC 10 kΩ déportée** (RT1) | Collée sur la cellule, pas sur le PCB |

---

## Caractéristiques du circuit imprimé

| | |
|---|---|
| Dimensions | 53,8 × 56,5 mm |
| Empilage | 4 couches, 1,6 mm, HASL sans plomb |
| Empreintes / pastilles | 63 / 192 |
| Nets | 37 |
| Routage | 600 segments, 243 vias |
| Plans de masse | 4 (F.Cu, In1, In2, B.Cu) |
| Assemblage | 43 composants CMS montés (chiffres de la V1.9.3) |

---

## Trois décisions de conception qui expliquent le reste

### 1. La distance entre le chargeur et l'embase thermocouple

Un thermocouple type K produit **41 µV/°C**. Le MAX31856 corrige la soudure froide en mesurant sa propre température — donc **1 °C d'écart entre l'embase et la puce se traduit par 1 °C d'erreur de mesure**, directement.

Le chargeur U3 est la principale source de chaleur de la carte. Il est placé à **21,0 mm** des contacts du thermocouple, contre 17,95 mm en V1.9.1. Cette contrainte a piloté le placement de tout le bloc alimentation.

### 2. La NTC est collée sur la cellule, pas posée sur le PCB

Une NTC soudée sur le circuit imprimé mesure la température du circuit imprimé, pas celle de la batterie. Elle donne une fausse sécurité.

**RT1 est déportée et doit impérativement être collée sur la cellule 18650.** Elle se branche sur le connecteur dédié. C'est une contrainte de montage, pas une suggestion : voir le plan de mise en service.

### 3. Une NTC débranchée empêche la charge — volontairement

Si RT1 est absente ou débranchée, l'entrée THERM du MCP73833 lit une résistance infinie, interprétée comme « batterie trop froide », et **la charge ne démarre pas**.

C'est le comportement recherché. **Aucun pontage n'est prévu pour le contourner**, et il ne faut pas en ajouter : charger une cellule Li-ion sans surveillance thermique est précisément le scénario que cette carte doit rendre impossible.

---

## Le détail qui n'aurait pas été visible

Les broches d'état du chargeur (STAT1, STAT2) ne suffisent pas à détecter un défaut de température : la table 5-1 de Microchip donne, pour *Temperature Fault*, la combinaison (Hi-Z, Hi-Z, L) — **identique à celle de la mise en veille**. Les deux états sont indiscernables.

La broche **PG** (*Power Good*) est donc câblée en plus, sur IO19, et c'est elle qui lève l'ambiguïté. STAT1 et STAT2 vont sur IO17 et IO16 (brochage V1.9.3).

Ces trois sorties sont à drain ouvert : elles sont tirées au +3V3 par des résistances de 100 kΩ. Sans ces tirages, une LED en série ne suffit pas à établir un niveau haut valide — le nœud flotte à ~2,6 V, soit 120 mV au-dessus du seuil.

---

## Brochage de l'ESP32 (V1.9.3)

| Signal | GPIO | | Signal | GPIO |
|---|---|---|---|---|
| SPI SCK | IO4 | | LED verte (OK) | IO5 |
| SPI MOSI | IO15 | | LED rouge (défaut) | IO18 |
| SPI MISO | IO23 | | PG du chargeur | IO19 |
| CS du MAX31856 | IO13 | | STAT1 du chargeur | IO17 |
| FLT du MAX31856 | IO22 | | STAT2 du chargeur | IO16 |
| DRDY du MAX31856 | IO21 | | Tension batterie (VBAT/2) | IO35 |

Le détail (broches du DevKit, niveaux actifs, broches libres) est dans [`firmware/README.md`](firmware/README.md).

---

## Organisation du dépôt

```
.
├── hardware/
│   ├── LN2_Thermo/          Projet KiCad : schémas, PCB, bibliothèques du projet (LN2_libs/)
│   └── datasheets/          Datasheets des composants critiques, avec un index
├── firmware/                Code de l'ESP32 (à écrire)
├── docs/                    Conception, mise en service, mesure, audit, retour d'expérience
└── CHANGELOG.md             Historique des versions et corrections en cours
```

Les versions ne sont plus des dossiers : chaque version a un tag git (`v1.9.2`, `v1.9.3`…). Les fichiers de fabrication (gerbers, BOM, placement) sont joints à la Release GitHub de la version qui part en fabrication ; ils ne sont pas dans la branche principale. Les anciennes versions (V1.3 à V9) et les dossiers de fabrication d'août restent disponibles dans le tag `v1.9.2`.

### Par où commencer

| Document | Pour quoi |
|---|---|
| `docs/V1.9.2_Versioning_et_Conception.md` | Comment la carte est faite et pourquoi : généalogie V1 → V1.9.2, audit avant fabrication |
| `docs/V1.9.2_Note_Mesure_Thermocouple.md` | La chaîne de mesure et son budget d'erreur à −196 °C |
| `docs/V1.9.2_Plan_Mise_en_Service.md` | Première mise sous tension, point de mesure par point de mesure |
| `docs/V1.9.2_Audit_Fonctionnel.md` | Audit fonctionnel mené avant la fabrication |
| `docs/V1.9.2_REX_Retour_Experience.md` | Ce que ce projet m'a appris, erreurs comprises |
| `docs/Travailler_sur_deux_postes.md` | Travailler sur le Mac et le PC de l'ESRF avec git |
| `hardware/datasheets/00_INDEX_Datasheets.md` | Index des datasheets, avec les valeurs vérifiées à la source |

---

## Ouvrir le projet

Conçu sous **KiCad 10.0**. Les versions antérieures ne liront pas ces fichiers.

```bash
git clone https://github.com/ynsnait-lab/LN2-Thermo-Reader.git
open LN2-Thermo-Reader/hardware/LN2_Thermo/LN2_Thermo.kicad_pro     # macOS
```

Les bibliothèques du projet (`LN2_libs/`) sont déclarées dans les tables du projet (`sym-lib-table`, `fp-lib-table`) avec des chemins relatifs : rien à configurer sur un nouveau poste.

### Modèles 3D

Chaque pièce de la carte a son modèle 3D, avec des chemins qui marchent sur n'importe quel poste :

- les composants courants (résistances, condensateurs, diodes, boîtiers, borniers, barrettes) prennent les modèles de la bibliothèque installée avec KiCad (`${KICAD10_3DMODEL_DIR}`) ;
- les pièces propres au projet (ESP32 DevKit et module MAX31856 simplifiés, USB-C Würth, embase thermocouple RS PRO, supports) sont dans `hardware/LN2_Thermo/LN2_libs/3d/`, versionnées (4 Mo). Les gros fichiers STEP y sont compressés (`.stpZ`), KiCad les lit tels quels.

L'ESP32, le module MAX31856 et l'embase J_TC1 sont marqués « non montés » (DNP) : le fournisseur ne les pose pas. La vue 3D de KiCad peut les masquer ; il faut alors activer l'affichage des modèles DNP dans les options d'apparence de la vue 3D. Le modèle de l'accu 18650 est attaché à J6 mais masqué par défaut.

Les autres fichiers de CAO mécanique (assemblages complets, STL) ne sont pas versionnés.

---

## Fabrication

Les fichiers de fabrication sont générés depuis le projet (plugin Fabrication Toolkit) et joints à la Release GitHub de la version. La commande passe par un fournisseur référencé ESRF ; la BOM de la V1.9.3 portera donc les références fabricant et distributeur, plus seulement les codes LCSC de JLCPCB.

Deux points à vérifier avant toute commande :

- **J4 (USB-C)** est traversant : à confirmer avec le fournisseur, certaines bases le décrivent en CMS.
- **Tension du boost** : R4 passe de 806 kΩ à 768 kΩ en V1.9.3, la sortie du boost descend à environ 5,16 V. Mesurer quand même le rail 5 V sur TP5 à la première mise sous tension de chaque carte.

Le plan de mise en service détaille la séquence complète.

---

## Suites

**Pistes pour une V2**

- Wi-Fi en boîtier métallique : passer à un WROOM-32U avec antenne SMA déportée
- Repères de polarité sérigraphiés pour les diodes et C4
- L1 est surdimensionnée — mais garder une inductance blindée
- Consommation de repos de l'AMS1117 à revoir

---

## Licence

Matériel et documentation sous **[CERN-OHL-P v2](LICENSE)** (permissive).

Vous pouvez utiliser, modifier, fabriquer et redistribuer cette conception. Elle est fournie **sans aucune garantie** : c'est une carte de laboratoire, non qualifiée, qui manipule une cellule lithium-ion. Si vous la fabriquez, la sécurité de l'assemblage vous incombe — à commencer par la NTC collée sur la cellule.

---

## Contexte

Premier projet de conception électronique mené de bout en bout, de l'idée au dossier de fabrication.

**Younes NAÏT BENALI** — alternant ingénieur mécatronique, ESRF *Sample Environment* (Grenoble) / YNOV Bordeaux.
