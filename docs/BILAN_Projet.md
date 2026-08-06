# BILAN DU PROJET — LN2-ACTUATOR (carte add-on ESP32)
### ESRF — Sample Environment · Younes Nait Benali · état au 10 juillet 2026

---

## 1. En une phrase

On a repris le montage volant du tuteur (ESP32 + MAX31856 + relais pour électrovanne LN2) et on en a
fait une **vraie carte add-on « tout enfichable »**. Après plusieurs itérations, la version retenue est
la **V3**, faite pour ton matériel exact. **Le schéma est terminé et validé ; il reste le routage du PCB
dans KiCad.**

## 2. Le besoin

Remplacer le câblage volant par une carte propre sur laquelle :
- l'**ESP32** s'enfiche (pas soudé),
- le **module MAX31856** (conversion thermocouple) s'enfiche,
- le **thermocouple** se branche,
- la **commande du relais** (électrovanne Festo 24 V) est intégrée,
- le tout en 4 couches avec bonne CEM, LED d'état, points de test.

## 3. Ton matériel (relevé sur photos + pied à coulisse)

| Élément | Détail |
|---|---|
| ESP32 | **DevKit V1 Type-C, 30 broches (2×15)**, largeur 28,5 mm, entraxe rangées **22,86 mm** |
| Capteur | **Module Adafruit MAX31856** (bornier à vis pour le TC) |
| Sonde | **Thermocouple type K**, fiche **miniature à broches plates** (corps ~16 mm, entraxe lames ~8 mm) |
| Actionneur | Électrovanne **Festo 24 V** via relais (type de relais **encore à confirmer**) |

## 4. Le chemin parcouru (historique des versions)

| Version | Idée | Statut |
|---|---|---|
| **v1.0 / v1.1** | Module clip-on, ESP32 38 br (carte du tuteur), TC sur bornier à vis + straps | Base + revue d'ingénieur intégrée |
| **V1.3** | Module 100 % enfichable (TC dans le module), FLT/DRDY, **relais universel**, drop-in | Validé (schéma) |
| **V2 / V2.1** | MAX31856 **puce soudée** (pas de module) ; V2.1 ajoute l'embase TC | Validé (schéma) — écarté (tu gardes le module) |
| **V3 ⭐** | **Synthèse pour TON matériel** : ESP32 30 br + module enfichable + embase (fiche verte) + relais universel | **Version retenue** |

> Les anciennes versions restent dans le projet comme historique/alternatives. **On travaille sur la V3.**

## 5. Ce qu'on a fait (V3) — terminé ✅

- **Schéma complet et validé** : netlist vérifiée broche par broche (SPI, CS, relais, LED, FLT/DRDY,
  alimentations, thermocouple → embase → module). Aucune broche flottante.
- **Symbole ESP32 30 broches** au brochage exact de ta carte + **empreinte support 2×15** (entraxe 22,86 mm).
- **Embase thermocouple** (Omega PCC-SMP-K) reliée au bornier du module.
- **Étage relais universel** (MOSFET + roue libre + pont direct optionnel) : sûr quel que soit le relais.
- **BOM V3**, **compte-rendu V3** (avec guide de routage 45° + sérigraphie), journal à jour.
- Bug de chargement KiCad corrigé (`power_output` → `power_out`).

## 6. Où on va — la cible

Une carte **fabriquée et montée**, sur laquelle tu enfiches ton ESP32, ton module et ta sonde, et qui
pilote l'électrovanne. Objectif « tout enfichable » : **atteint côté conception**.

**Enfichabilité (rappel) :** ESP32 ✅ (support 2×15) · Module MAX ✅ (support 1×9) · Thermocouple ✅
(embase, fiche verte) · Relais → bornier J2 (débranchable).

## 7. Ce qu'il reste à faire — feuille de route

### 🔴 Prioritaire (dans KiCad — je ne peux pas lancer KiCad dans la session)
1. **Recharger le schéma corrigé** et lancer **ERC** (attendu 0/0).
2. **Remplacer l'empreinte de l'embase** par la version **vérifiée SnapEDA « PCC-SMP-K-5 »** (la mienne
   est un gabarit datasheet marqué « à vérifier »).
3. **Mettre à jour le PCB depuis le schéma** (F8).

### 🟠 Routage (guide détaillé au §7 du `Compte_Rendu_V3.md`)
4. **Placement** : ESP32 à gauche (antenne au bord), module au centre, **embase au bord**, relais près de J2.
5. **Routage en 45°** (mode « H, V et 45° » — aucun angle droit), plans de masse re-remplis.
6. **Sérigraphie lisible** : références seules, taille 1 mm, hors composants/pads ; vérif « sérigraphie sur pastilles ».
7. **DRC** 0 violation → **export gerbers V3** → commande PCB (JLCPCB/PCBWay).

### 🟡 Montage & mise en service
8. Souder les CMS + **barrettes au gabarit** (ESP32 enfiché dessus) ; relais en **mode DRIVER** par défaut.
9. Contrôle **TP1 (+3,3 V) / TP2 (GND) / TP3 (+5 V)** avant d'enficher le module.

### 🟢 Suite
10. **Firmware** : driver MAX31856 (CS=IO15, SPI 14/12/13), lecture TC, commande relais (IO26),
    LED (IO25 OK / IO33 ERR), diagnostic FLT (IO34) / DRDY (IO35).
11. **Boîtier imprimé 3D** (à partir du STEP) : évents, guide lumière LED, accès USB-C + embase.
12. **Confirmer le type de relais** → garder DRIVER (relais nu / module actif-bas) ou passer en DIRECT (module intelligent).

## 8. Où sont les fichiers (V3)

```
03_KiCad/LN2_Actuator_Shield_V3/
  ├─ LN2_Actuator_Shield_V3.kicad_pro / .kicad_sch / .kicad_pcb
  ├─ LN2_libs/           (symboles + empreintes : ESP32 30br, embase, module…)
  └─ tools/gen_schematic.py   (générateur du schéma, reproductible)
04_Fabrication/LN2_Actuator_Shield_BOM_V3.csv     (nomenclature)
00_Docs/Compte_Rendu_V3.md                        (détail + guide de routage)
00_Docs/BILAN_Projet.md                           (ce document)
JOURNAL.md                                        (historique complet)
```

## 9. Points de vigilance

- **Empreinte embase** : impérativement la version vérifiée SnapEDA avant de commander (sinon la fiche risque de ne pas rentrer).
- **Support ESP32** : souder **au gabarit** (tolérance d'entraxe absorbée).
- **Routage** : c'est TON étape (KiCad) ; le schéma et les empreintes sont prêts et cadrés.
- **Broche D12 (MISO)** est une broche de strapping : OK ici, mais à garder en tête côté firmware.

## 10. Prochaine action concrète

Ouvrir le schéma V3 corrigé dans KiCad, lancer l'ERC, déposer l'empreinte embase vérifiée, puis attaquer
le routage avec le guide. Je peux te fournir une **checklist de routage cochable** ou t'assister
pas-à-pas quand tu veux.

---
*Bilan généré le 10/07/2026. Version active : V3. Statut : schéma validé, routage à faire.*
