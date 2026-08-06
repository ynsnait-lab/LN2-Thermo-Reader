# LN2 THERMO-READER

**Carte de lecture de thermocouple type K sur batterie, pour environnement échantillon cryogénique.**

Conçue à l'ESRF (European Synchrotron Radiation Facility, Grenoble) — groupe *Sample Environment* — dans le cadre d'une alternance d'ingénieur mécatronique. La carte lit un thermocouple type K, s'alimente sur batterie 18650 rechargeable par USB-C, et communique ses mesures à un ESP32.

> **Version courante : V1.9.2** — routage terminé, DRC propre, dossiers de fabrication générés.
> Cartes non encore fabriquées : rien de ce qui suit n'a été validé sur du matériel réel.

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
| Empreintes / pastilles | 60 / 188 |
| Nets | 36 |
| Routage | 568 segments, 238 vias |
| Plans de masse | 4 (F.Cu, In1, In2, B.Cu) |
| Assemblage | 41 composants CMS, 123 points de soudure par carte |
| Coût indicatif | ≈ 80–100 € l'unité pour une série de 5 |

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

La broche **PG** (*Power Good*) est donc câblée en plus, sur IO32, et c'est elle qui lève l'ambiguïté. STAT1 et STAT2 vont sur IO26 et IO27.

Ces trois sorties sont à drain ouvert : elles sont tirées au +3V3 par des résistances de 100 kΩ. Sans ces tirages, une LED en série ne suffit pas à établir un niveau haut valide — le nœud flotte à ~2,6 V, soit 120 mV au-dessus du seuil.

---

## Organisation du dépôt

```
.
├── docs/                        Conception, versioning, mise en service, retour d'expérience
├── hardware/
│   └── LN2_Thermo_V1.9.2/       Projet KiCad courant
│       ├── *.kicad_sch          Schémas (racine + 2 feuilles)
│       ├── *.kicad_pcb          Circuit imprimé
│       ├── LN2_libs/            Symboles et empreintes propres au projet
│       └── Datasheet/           Documentation constructeur des composants critiques
├── fabrication/                 Gerbers, BOM et CPL de la V1.9.2, tels qu'envoyés
└── archive/                     Versions antérieures, V1.3 → V9 puis V1.9
```

### Par où commencer

| Document | Pour quoi |
|---|---|
| `docs/V1.9.2_Versioning_et_Conception.md` | Ce qui a changé, et pourquoi, version après version |
| `docs/V1.9.2_Plan_Mise_en_Service.md` | Procédure de première mise sous tension, point de mesure par point de mesure |
| `docs/V1.9.2_REX_Retour_Experience.md` | Ce que ce projet m'a appris, erreurs comprises |
| `docs/Audit_Fonctionnel_V1.9.2_avant_fabrication.md` | Vérification broche par broche avant lancement en fabrication |
| `hardware/LN2_Thermo_V1.9.2/Datasheet/00_INDEX_Datasheets.md` | Index des datasheets, avec les valeurs vérifiées à la source |

---

## Ouvrir le projet

Conçu sous **KiCad 10.0**. Les versions antérieures ne liront pas ces fichiers.

```bash
cd hardware/LN2_Thermo_V1.9.2
open LN2_Thermo.V1.9.2.kicad_pro     # macOS
```

Les bibliothèques du projet (`LN2_libs/`) sont référencées en chemin relatif : rien à configurer.

### Modèles 3D

Les modèles 3D (`.step`, `.stl`) **ne sont pas versionnés** — ils représentaient 763 Mo, soit 82 % du projet, pour des fichiers qui se retéléchargent depuis les sites des fabricants. KiCad signalera leur absence dans la visionneuse 3D ; le reste fonctionne normalement.

---

## Fabrication

Les fichiers de `fabrication/` sont au format attendu par JLCPCB (gerbers, BOM, CPL). Deux points à vérifier avant toute commande :

- **J4 (USB-C)** est classé *Global Sourcing Part* chez JLCPCB, avec une description de boîtier « SMD » alors que l'empreinte est traversante. À confirmer auprès du fabricant.
- **La marge de protection en surtension du 5 V est de 110 mV.** Mesurer V5BST sur TP5 à la première mise sous tension de chaque carte. Au-delà de 5,45 V, remplacer R4 (806 kΩ) par 787 kΩ.

Le plan de mise en service détaille la séquence complète.

---

## État et suites

**Fait** — schémas, routage, DRC propre, dossiers de fabrication générés, audit fonctionnel effectué.

**À faire** — fabriquer, assembler, valider sur matériel réel. Rien de ce dépôt n'a encore rencontré un fer à souder.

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
