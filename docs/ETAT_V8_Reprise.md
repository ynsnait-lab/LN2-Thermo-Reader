# LN2 THERMO-READER V8 — état du projet et points de reprise

**Mis à jour** 28/07/2026
**Auteur** Younes Naït Benali — ESRF, Groupe Sample Environment / YNOV Bordeaux M2
**Projet** `03_KiCad/LN2_Actuator_V8` — **la version de travail vivante est celle du OneDrive**
(`OneDrive-Ynov/02 - Alternance ESRF/LN2_Actuator_ESP32_Shield/03_KiCad/LN2_Actuator_V8`).
La copie du dossier ESRF est une archive, elle n'est plus à jour.

> **À lire en premier dans une nouvelle conversation.** Ce fichier dit où en est la carte,
> ce qui reste à faire, et renvoie vers les trois autres documents pour le détail.

---

## 1. Ce qui reste à faire — par ordre de priorité

| # | action | criticité | où |
|---|---|---|---|
| 1 | **Relier J11.B4 et J11.B9 à `VBUS_USB`** | électrique, non bloquant | schéma `02_Alimentation` |
| 2 | Nettoyer la sérigraphie de J11 (doublon « B1 », textes 0,32 mm) | 6 avertissements DRC | éditeur d'empreintes |
| 3 | Décider du sort des 7 sérigraphies débordant du bord droit | cosmétique | exclure ou basculer en F.Fab |
| 4 | Créer le champ `LCSC` sur les 25 références CMS | **bloque toute commande PCBA** | schéma, *Outils → Éditer les champs des symboles* |
| 5 | Réexporter Gerber + BOM + CPL après tout ça | — | plugin Fabrication Toolkit |
| 6 | Vérifier les Gerber dans GerbView avant d'envoyer | — | — |

**Détail du point 1.** Les pastilles B4 et B9 du connecteur USB-C n'ont **aucun net**. La DRC ne
le signale pas : une pastille sans net n'a pas de chevelu, elle ne compte donc pas dans
« Unrouted ». La carte fonctionnera quand même — la fiche USB-C porte VBUS sur ses deux
rangées, donc A4/A9 reçoivent la tension dans les deux sens d'insertion — mais seuls 2 des
4 contacts VBUS travaillent. Correction gratuite, à faire.

---

## 2. Métriques vérifiées de la carte (état au 28/07/2026)

| | |
|---|---|
| Dimensions | **76 × 100 mm**, 4 couches, 1,6 mm |
| Empilage | F.Cu / GND.Cu / GND2.Cu / B.Cu (couches internes renommées) |
| Empreintes | **53, toutes en face avant** → assemblage simple face possible |
| Pastilles / segments / vias | 175 / ~410 / ~177 |
| Nets | 33, **0 non routé** |
| Plans de masse | 4 zones GND, liaison pleine, ~121 vias de couture |
| Angles de piste | strictement 0 / 45 / 90 / 135° |
| Orthogonalité | 79,7 % (était 93,7 % avant reprise manuelle — sans impact fonctionnel) |

### Règles de conception (`.kicad_pro`)

```
min_clearance                0,15 mm
min_track_width              0,20 mm
min_through_hole_diameter    0,30 mm
min_via_diameter             0,60 mm
min_via_annular_width        0,125 mm
min_copper_edge_clearance    0,30 mm
min_hole_to_hole             0,25 mm
min_text_height              0,50 mm
```

### Largeurs de piste par net

| net | largeur |
|---|---|
| +5V, VBAT | 0,50 mm |
| SYS, V5BST, VCHG, V5EXT | 0,40 mm |
| +3V3 | 0,35 mm |
| signaux, VBUS_USB | 0,20 mm |

*Note : `VBUS_USB` a 3 mm de piste en 0,20 mm. Elle ne transporte que ~250 mA (R14 limite la
charge), c'est tenable, mais 0,30 mm ne coûterait rien.*

### Vias et perçages

| | |
|---|---|
| vias | Ø0,6 / perçage 0,3 (×23) et Ø0,8 / perçage 0,4 (×153) |
| perçage de pastille le plus petit | 0,40 mm |
| fentes métallisées (blindage J11) | 0,6 × 1,2 mm |

**Toutes ces valeurs sont dans le procédé standard 4 couches de JLCPCB, sans supplément.**

---

## 3. Contraintes de conception à ne jamais perdre de vue

**Mécanique.** Le boîtier est **blindé sur 3 côtés**. Seule la **tranche droite** est libre et
doit porter toute la connectique extérieure. D'où l'ordre imposé, de haut en bas :
SW1 → J_TC → J13 (5 V) → J11 (USB-C) → A1 (ESP32, son USB-C affleure la tranche).

**Thermique — le point le plus important de cette carte.** La **soudure froide du
thermocouple se trouve aux contacts de l'embase J_TC**, pas dans la puce MAX31856. L'embase
et le module doivent donc rester sur un **même îlot isotherme**, loin de tout ce qui chauffe.

État vérifié :

| | |
|---|---|
| embase J_TC → module MAX31856 | 11,5 mm |
| convertisseurs (U3, U4, L3) → embase | 47 à 49 mm |
| paire TC_P / TC_N | 12,39 / 12,35 mm — **écart 0,041 mm** |

**Pas de 24 V sur cette carte.** L'alimentation est en 5 V. Les mentions de 24 V viennent de la
V4 (entrée rack) et de `Spec_Rack_24V.md`, qui ne s'appliquent pas ici.

**Modules 100 % enfichables.** L'ESP32 DevKit V1 et le module MAX31856 se montent sur
barrettes femelles. **Souder les supports AVEC les modules enfichés dessus**, qui servent de
gabarit — sinon les entraxes ne tombent pas juste.

---

## 4. Architecture d'alimentation (rappel)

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

Trois sources exclusives par OR-ing à diodes, bascule automatique sans coupure.

### Valeurs critiques et leur justification

| réf | valeur | pourquoi |
|---|---|---|
| R14 | **4,02 kΩ** | courant de charge 249 mA. À 2 kΩ (500 mA) le SOT-23-5 dissipait 0,83 W → repli thermique permanent, et un gradient thermique fausse la compensation de soudure froide |
| R18 / R19 | 806 k / 100 k 1 % | Vout = 0,6 × (1 + 8,06) = **5,44 V**, soit ≈5,05 V après D14 |
| C20 | 220 µF **sur +5V**, pas sur V5BST | à 5,44 V un polymère 6,3 V est à 86 % du calibre ; sur +5V (5,05 V) on retombe à 80 % |
| R22 | 10 kΩ | interdit le court-circuit SYS→GND pendant le basculement de SW1, et rend EN insensible à la résistance de contact |
| R12, R13 | **5,1 kΩ chacune** | Rd USB-C. **Une par broche CC, jamais reliées entre elles** — sinon la carte ne s'alimente que dans un sens d'insertion |
| D14 | SS34 | empêche l'USB-C de l'ESP32 (mode flash) de refouler dans le boost |

**SW1 est un ON-ON, pas un ON-OFF** (RS 734-7066, modèle 1MS1/Q1111). Il n'y a pas de position
ouverte : broche 1 = SYS via R22, broche 2 = commun = EN_BOOST, broche 3 = GND.
Position ARRÊT + source branchée = **mode charge seule**, comportement voulu.

---

## 5. Les autres documents

| fichier | contenu |
|---|---|
| `USB-C_Cablage_et_Pieges.md` | les 3 changements de connecteur, la table de câblage définitive, les pièges d'empreinte |
| `Fabrication_Devis_et_PCBA.md` | devis Beta Layout vs JLCPCB, procédure BOM/CPL, liste de sourcing |
| `Verifications_et_Outils.md` | les scripts de validation, ce qu'ils valent, leurs bugs connus |
| `BOM_JLCPCB_a_completer.csv` | les 25 références CMS, colonne LCSC à remplir |
| `Compte_Rendu_V8.md` | le compte rendu de conception complet (schéma, placement, routage) |
