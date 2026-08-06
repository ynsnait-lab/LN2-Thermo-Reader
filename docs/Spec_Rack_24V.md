# Spécification — Rack 6 modules & bus d'alimentation générale 24 V

**Projet** : ESRF Sample Environment — LN2-ACTUATOR · **Rév** : 1.0 (2026-07-21) · accompagne la carte V4.

Ce document décrit le **rack** qui accueille jusqu'à 6 modules LN2-ACTUATOR indépendants (1 ESP32 par
carte) et le **bus d'alimentation générale** qui les alimente en mode « Rack ». Il complète le
`Compte_Rendu_V4.md` (architecture 3 sources côté carte).

---

## 1. Exigences

- Le rack accueille **1 à 6 cartes**, sans contrainte de configuration : on peut peupler 1, 3 ou 6
  emplacements, dans n'importe quel ordre, sans rien reconfigurer.
- Un **bus 24 V commun** distribue l'alimentation à toutes les cartes présentes.
- Chaque carte reste **galvaniquement autonome** derrière son entrée : polyfuse + anti-inversion + TVS
  + buck isolent le bus des défauts d'une carte (une carte en court-circuit ouvre son seul polyfuse,
  le bus et les autres cartes ne tombent pas).

---

## 2. Choix de la tension de bus : 24 V

Retenu **24 V continu**, pour trois raisons :

1. **Standard industriel ESRF** — le 24 V est déjà présent en armoire (automates, vannes Festo). Le
   bus du rack peut être dérivé de cette distribution, ou d'une alimentation dédiée sur rail DIN.
2. **Faibles chutes sur le bus** — à puissance égale, 24 V tire ~5× moins de courant que du 5 V, donc
   des chutes ohmiques négligeables même sur un fond de panier alimentant 6 cartes.
3. **Compatibilité vanne** — même domaine de tension que l'électrovanne Festo 24 V commandée par le
   relais, ce qui simplifie l'intégration en armoire.

La conversion 24 V → 5,2 V est faite **localement sur chaque carte** (buck LMR51430), pas dans le
rack : le fond de panier ne transporte que du 24 V « propre ».

---

## 3. Budget de puissance

| Poste (par carte) | Courant typique @5 V | Pointe |
|---|---|---|
| ESP32 (WiFi actif) | 120 mA | 500 mA (pics TX) |
| Module MAX31856 + LED + logique | ~30 mA | 50 mA |
| Charge batterie (MCP73831) | — | 500 mA |
| Relais (bobine 5 V, selon modèle) | 0–70 mA | 100 mA |
| **Total carte @5 V** | ~0,25 A | ~1,15 A |

Ramené au primaire 24 V (buck ~90 %, pire cas 1,15 A × 5 V / 0,9 / 24 V) : **≈ 0,27 A par carte en
pointe**. Pour **6 cartes** : **≈ 1,6 A à 24 V** en pointe simultanée (majoré), soit **~40 W**.

**Alimentation rack recommandée** : bloc **24 V / 2,5–3 A (60–72 W)** sur rail DIN (Mean Well
HDR-60-24 ou DRP-60-24 par ex.), avec marge. Le polyfuse de chaque carte (0,75 A hold / 33 V) protège
individuellement chaque emplacement.

---

## 4. Connectique du bus

Deux options, selon le degré d'industrialisation souhaité :

### Option A — Chaînage par borniers (simple, recommandé pour le proto)

Chaque carte porte son bornier **J10 (24 V / 0 V)**. On câble le bus en **daisy-chain** ou en étoile
depuis un **bornier de répartition** (type Phoenix PTFIX ou barrette de distribution DIN). Zéro fond
de panier à fabriquer ; on branche autant de cartes que voulu.

```
  Alim 24V ─┬─ J10(carte 1)
            ├─ J10(carte 2)
            ├─ ...
            └─ J10(carte 6)      (répartition en étoile depuis un bornier commun)
```

### Option B — Fond de panier (backplane) passif

Un PCB de fond de panier porte **6 connecteurs** (2 points 24 V/0 V, ou connecteurs de puissance type
Molex/Phoenix), tous reliés en parallèle par **2 pistes larges** (24 V et 0 V, ≥ 2 mm / 2 oz cuivre).
Chaque carte s'y enfiche. Plus propre mécaniquement, mais demande un second PCB.

> Pour la V4, l'**option A suffit** : le bornier J10 est déjà présent sur chaque carte. Le fond de
> panier (option B) pourra faire l'objet d'une carte séparée si le rack devient permanent.

---

## 5. Règles de sécurité du bus

- **Fusible général** côté alimentation rack (en plus des polyfuses par carte) : ~3 A temporisé.
- **Anti-inversion** : assurée par D10 sur chaque carte (SS36) ; prévoir en plus un **détrompeur** sur
  le bornier de bus pour éviter d'inverser 24 V / 0 V au câblage.
- **Découplage de bus** : un condensateur électrolytique (≥ 100 µF / 50 V) près du point d'injection
  du 24 V amortit les appels de courant simultanés des 6 buck.
- **Masse commune** : le 0 V du bus est la masse de référence de toutes les cartes ; le raccorder à la
  terre de l'armoire en **un seul point** (éviter les boucles de masse).

---

## 6. Interaction avec les 3 modes de la carte

Le mode « Rack » n'exclut pas les deux autres : une carte sur le rack peut **aussi** avoir sa batterie
(elle reste chargée par le bus, et prend le relais si le bus tombe) et **aussi** être ponctuellement
reprogrammée par l'USB-C de son ESP32. Le power-path de la carte gère la priorité automatiquement
(source externe > batterie). Voir `Compte_Rendu_V4.md` §2.
