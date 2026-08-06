# COMPTE RENDU — V3 « ultime » (tout enfichable)
## Carte Add-On LN2-ACTUATOR — ESRF Sample Environment

| | |
|---|---|
| **Projet :** | LN2-ACTUATOR (Dewar Monitoring & Control) |
| **Révision :** | **V3** — la synthèse : reprend le meilleur de v1.1 / V1.3 / V2.1 |
| **Concepteur :** | Younes Nait Benali · **Date :** 10 juillet 2026 |
| **Matériel ciblé (le tien, mesuré) :** | ESP32 DevKit V1 **Type-C 30 broches** · module Adafruit MAX31856 · thermocouple K à fiche miniature |

> La V3 est construite **pour ton matériel exact** (relevé sur photos + pied à coulisse) et regroupe
> toutes les décisions validées : **tout ce qui peut s'enficher s'enfiche**, relais universel, 4 couches
> à 2 plans de masse, diagnostic complet, points de test.

---

## 1. Ce que contient la V3

| Élément | Solution | Enfichable ? |
|---|---|---|
| **ESP32 DevKit V1 30 br (USB-C)** | 2 supports femelles 1×15, entraxe 22,86 mm | ✅ s'enfiche |
| **Module MAX31856 (le tien)** | 1 support femelle 1×9 + 2 entretoises M2.5 | ✅ s'enfiche |
| **Thermocouple K (fiche plate)** | **embase Omega PCC-SMP-K** au bord → reliée au bornier du module | ✅ se branche |
| **Relais** | étage **universel** (MOSFET low-side + roue libre + pont direct optionnel) | J2 (bornier) |
| **Supervision** | LED verte OK (IO25) + rouge ERR (IO33) | — |
| **Diagnostic** | FLT→IO34, DRDY→IO35 (entrées input-only) | — |
| **Mise en service** | TP1 +3V3 / TP2 GND / TP3 +5V | — |
| **CEM** | 4 couches, 2 plans de masse, antenne dégagée | — |

## 2. Ton ESP32 — brochage relevé et mapping

Carte **ESP32 DevKit V1 Type-C, 30 broches**, largeur **28,5 mm**, entraxe entre rangées **22,86 mm
(0,9")** (mesure 20,36 mm = écart intérieur entre les 2 barrettes + 2,54 mm de largeur de barrette).

| Rangée A (côté USB → antenne) | Rangée B (côté USB → antenne) |
|---|---|
| VIN · GND · **D13** · **D12** · **D14** · D27 · **D26** · **D25** · **D33** · D32 · **D35** · **D34** · VN · VP · EN | 3V3 · GND · **D15** · D2 · D4 · D16 · D17 · D5 · D18 · D19 · D21 · RX0 · TX0 · D22 · D23 |

**Mapping appliqué (identique à la matrice validée du tuteur)** : MOSI=**D13**, MISO=**D12**, SCK=**D14**,
CS=**D15**, relais=**D26**, LED OK=**D25**, LED ERR=**D33**, FLT=**D34**, DRDY=**D35**, +5V=**VIN**, 3,3 V=**3V3**.

> **Broches de strapping** (rappel, non bloquant) : D12 (MISO) doit être bas au boot — c'est le cas
> (SDO du module en haute-Z tant que /CS non actif) ; D15 (CS) tiré haut — normal. Le montage volant
> démarre déjà avec ce mapping.

### Astuce de soudure critique (garantit l'alignement)
Souder les 2 barrettes femelles **avec l'ESP32 déjà enfiché dessus, comme gabarit** : on pose
l'ensemble ESP32+barrettes sur la carte, on soude les barrettes par en dessous. L'alignement est alors
parfait, **même si l'entraxe réel diffère de 0,1 mm**. Idem pour le module (1×9).

## 3. Thermocouple — embase enfichable

Ta fiche est un **connecteur K miniature standard** (corps ≈ 16 mm, entraxe des lames ≈ 8 mm, lames
plates ≈ 1 mm — mesuré). Elle se branche sur une **embase Omega PCC-SMP-K** (jack PCB horizontal),
placée au **bord de la carte**. L'embase est reliée en interne au **bornier à vis du module** (courte
liaison T+/T−). Donc : tu branches la fiche verte au bord, le signal file vers le module.

> ⚠️ **Empreinte embase à vérifier avant fab.** Le fichier
> `LN2_libs/.../Thermocouple_Jack_PCC-SMP-K.kicad_mod` est un gabarit (cotes datasheet). Remplace-le par
> l'empreinte **vérifiée SnapEDA « PCC-SMP-K-5 »** (KiCad, gratuit) — c'est la seule garantie que ta
> fiche s'enfiche pile. Le reste de la carte n'en dépend pas.

## 4. Relais universel (tu ne connais pas encore le type)

| Mode | Peupler | Pour | J2 |
|---|---|---|---|
| **DRIVER** *(défaut, sûr)* | Q1 + Rg + Rgpd + D_RLY | relais **nu 5 V** ou module **actif-bas** | 1=+5V · 2=GND · 3=COIL− |
| **DIRECT** | R_DIR (0 Ω) seule | module **intelligent** | 1=+5V · 2=GND · 3=IO26 |

## 5. Validation de la netlist V3 (indépendante)

Netlist reconstruite depuis le `.kicad_sch` et vérifiée broche par broche : **toutes les liaisons
critiques correctes, aucune broche flottante.**

```
ESP32 D14->SPI_SCK  D12->SPI_MISO  D13->SPI_MOSI  D15->MAX_CS_N   (= broches module correspondantes)
ESP32 D34->MAX_FLT_N  D35->MAX_DRDY_N  D26->RLY_CTRL  VIN->+5V  3V3->+3V3  GND->GND
Module SCK/SDO/SDI/CS/FLT/DRDY OK ; VIN->+3V3 ; T+/T- -> TC_P/TC_N -> Embase
Relais RLY_CTRL/GATE/COIL OK ; LED_OK<->R1, LED_ERR<->R2
```

## 6. Notice de montage

1. CMS face avant : C1, C2, R1/R2 (330 Ω), D1 verte « OK », D2 rouge « ERR ».
2. Étage relais — mode **DRIVER** par défaut : Q1, Rg, Rgpd, D_RLY (laisser R_DIR nue).
3. Barrettes femelles **au gabarit** (§2) : 2×(1×15) pour l'ESP32, 1×9 pour le module. Bornier J2. Embase J_TC.
4. Entretoises M2.5 ; enficher le **module** (bornier TC vers le bord).
5. Enficher l'**ESP32** (antenne au bord, USB-C accessible).
6. Brancher le **thermocouple** sur l'embase ; le **relais** sur J2.
7. Mise en service : contrôler **+3,3 V (TP1/TP2)** et **+5 V (TP3/TP2)** avant d'enficher le module.

## 7. GUIDE DE ROUTAGE (à faire dans KiCad — voir §8 pour le pourquoi)

Tes exigences (aucun angle droit, texte lisible) sont des étapes de **routage/sérigraphie** ; voici la
recette précise pour les tenir.

**Empilage 4 couches (1,6 mm)** : L1 signaux + rail 3,3 V visible · L2 plan **GND** · L3 plan **GND** ·
L4 signaux secondaires. Paire thermocouple entre les 2 plans de masse.

**Règle « aucun angle droit »**
- Dans KiCad, mode de pose : **« H, V et 45° »** (barre du haut, pas « n'importe quel angle » ni « 90° »).
- Aucune piste ne tourne à 90° : chaque coude = **deux segments à 45°**.
- Éviter aussi les **angles aigus** (acid traps) : jonctions à 45° minimum.
- Option : activer les **teardrops** (gouttes) sur les pastilles pour la robustesse.

**Largeurs de piste** : signaux SPI/LED 0,25–0,3 mm ; rail 3,3 V et 5 V 0,6–0,8 mm ; paire TC 0,4 mm,
symétrique, courte, encadrée de vias GND.

**Sérigraphie lisible, sans superposition (ta demande)**
- Afficher **uniquement les références** (R1, D1, J2…) ; **masquer les valeurs** (déjà le cas).
- Taille texte **1,0 mm**, épaisseur 0,15 mm.
- Déplacer chaque référence **hors du contour** du composant et **jamais sur une pastille/via** ni sur une piste.
- Lancer **Inspecter ▸ Vérif. sérigraphie sur pastilles** et corriger tout chevauchement signalé.
- Repères clairs au bord : « USB-C », « ANTENNE », « TC type K », « +5V / GND / CTRL » près de J2, « OK / ERR » près des LED.

**Placement conseillé**
- ESP32 à gauche, **antenne débordant du bord** (keepout cuivre 4 couches sous l'antenne), USB-C au bord opposé.
- Module au centre-droit ; **embase au bord droit**, bornier vers l'extérieur ; puce du module au plus près de l'embase.
- Groupe relais (Q1/Rg/Rgpd/D_RLY) autour de J2 ; **D_RLY au plus près** des plots de bobine (boucle courte).
- LED + TP accessibles au bord gauche. 4 trous M3 aux angles.

## 7 bis. ROUTAGE RÉALISÉ (mise à jour du 15/07/2026)

Le PCB V3 est désormais **entièrement placé et routé** (`LN2_Actuator_Shield_V3.kicad_pcb`,
généré par `tools/gen_pcb.py`, validé par `tools/validate_pcb.py` : **0 violation** — parité
schéma⇔PCB pad à pad, connectivité de chaque net, clearances 0,2/0,25 mm, bord 0,3 mm,
100 % H/V/45°, keepout antenne, sérigraphie, courtyards).

| Choix de routage | Détail |
|---|---|
| Carte | **86 × 55 mm**, 4 couches (F.Cu / **GND** / **GND** / B.Cu), coins r=3 mm |
| SPI + CS + FLT/DRDY | B.Cu 0,3/0,25 mm (pads traversants → pas de via, sauf saut DRDY×2) |
| Rail 3V3 | F.Cu **0,7 mm visible** (sondable), TP1 au passage |
| +5V | 0,7 mm B.Cu → J2, roue libre D_RLY au plus près de la bobine |
| Paire TC | F.Cu 0,4 mm, courte, quasi symétrique, **6 vias de garde GND**, blindée entre 2 plans |
| Antenne | keepout cuivre 4 couches au bord haut |
| Sérigraphie | références utiles + repères fonctionnels (5V/GND/CTRL, OK/ERR, +/−, TC TYPE K, modes relais) |

⚠️ **Correctif important intégré** : le symbole de l'embase J_TC était posé en miroir dans le
schéma, ce qui **inversait T+/T−**. Corrigé (pin 1 = T+ = TC_P) et vérifié par reconstruction
indépendante de la netlist. Aperçu : `05_Rendus/rendu_V3_routage.png`.

## 8. Étapes de finition sous KiCad (indispensable)

Le placement et le routage sont **faits** (§7 bis). Il reste la finition dans KiCad (~5 min) :

1. **Fermer le projet s'il est ouvert** dans KiCad SANS enregistrer (les fichiers ont été
   régénérés en dehors de KiCad), puis rouvrir
   `03_KiCad/LN2_Actuator_Shield_V3/LN2_Actuator_Shield_V3.kicad_pro`.
2. Schéma → **ERC** (attendu 0/0 ; polarité embase corrigée).
3. PCB → **remplir toutes les zones (touche B)** — les plans GND In1/In2 + coulées F/B se calculent
   dans KiCad.
4. **DRC** (attendu : 0 violation ; d'éventuels « pads non connectés » disparaissent après le
   remplissage des zones).
5. **Remplacer l'empreinte de J_TC** par la version vérifiée SnapEDA « PCC-SMP-K-5 » (§3) — seule
   étape bloquante avant fabrication, l'empreinte actuelle est un gabarit datasheet.
6. Export **gerbers + perçage** → `04_Fabrication/gerbers_V3`. BOM : `LN2_Actuator_Shield_BOM_V3.csv`.

## 9. Avis

La V3 est la version **cohérente et complète** : elle est faite pour TON ESP32 (30 broches, brochage
relevé), TON module (enfichable), TA fiche thermocouple (embase enfichable), et sécurise le relais quel
que soit son type. La **netlist est validée** broche par broche.

Il reste **deux gestes** avant fab, tous deux dans KiCad : (1) déposer l'empreinte **vérifiée** de
l'embase (SnapEDA, 1 min), (2) faire le **routage** en suivant le guide §7 (45°, sérigraphie propre),
puis DRC + gerbers. Je ne route pas ici car KiCad n'est pas disponible dans la session — mais tout est
prêt et cadré pour que ce soit rapide et « propre du premier coup ».

Si tu veux, à la prochaine étape je peux te faire une **checklist de routage cochable** et/ou t'assister
pas-à-pas pendant que tu routes dans KiCad.

---
*V3 : brochage ESP32 relevé sur la carte de Younes (30 br, Type-C, entraxe 22,86 mm). Netlist vérifiée
par reconstruction de connectivité. Empreinte embase à finaliser depuis SnapEDA PCC-SMP-K-5.*
