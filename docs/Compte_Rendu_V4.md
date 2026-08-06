# Compte rendu de conception — LN2-ACTUATOR V4

**Projet** : ESRF — Groupe Sample Environment — monitoring et régulation de niveau d'azote liquide (Dewar)
**Carte** : add-on ESP32 DevKit V1 ⇔ module Adafruit MAX31856 + sortie relais d'électrovanne + **alimentation 3 sources**
**Concepteur** : Younes Naït Benali (M1 mécatronique, alternance ESRF) — CAO KiCad 10, assisté par Claude
**Révision** : 4.0 — 2026-07-21
**Format** : 115 × 95 mm, 4 couches (F.Cu / 2 plans GND / B.Cu), routage 100 % H/V/45°

---

## 1. Objet de la V4

La V3 « tout enfichable » était une carte de mesure : ESP32 + thermocouple + sortie relais, alimentée
par l'USB du DevKit. La V4 répond au cahier des charges actualisé avec le tuteur, sur deux axes :

1. **Remaniement mécanique** en vue d'un **blindage** : format allongé, toute la logique décalée à
   gauche, **toute la connectique regroupée sur la tranche droite** (accessible capot fermé).
2. **Alimentation repensée en 3 sources distinctes** (rack 24 V / batterie dédiée / USB-C), avec
   basculement automatique et charge de la batterie pendant le fonctionnement.

La chaîne de mesure (SPI ESP32 ⇔ MAX31856, embase thermocouple, LED, diagnostic FLT/DRDY) et la
sortie relais universelle sont **reprises à l'identique** de la V3 déjà validée — la netlist de cette
partie est inchangée.

---

## 2. Architecture d'alimentation (3 sources)

### 2.1 Principe

Chaque module (1 ESP32 par carte) peut être alimenté par **une seule des trois sources à la fois**,
et le passage de l'une à l'autre est **automatique, sans configuration** :

| Mode | Source | Chemin | Charge la batterie ? |
|------|--------|--------|----------------------|
| **Rack** | Bus 24 V commun (rack de 6) | J10 → fuse → anti-inversion → **buck LMR51430 → 5,2 V** | **Oui** (500 mA) |
| **Autonome** | Batterie Li-ion 1S propre au module | J12 → partage de charge Q2 → **boost TPS61023 → 5,44 V** | — |
| **Standalone / Dev** | USB-C dédié de la carte (J11) | J11 → **5 V direct** | **Oui** (500 mA) |

Le cœur du système est un **power-path à partage de charge** : tant qu'une source externe (rack ou
USB-C) est présente, elle alimente le système **et** charge la batterie ; dès qu'elle disparaît, le
système bascule sur la batterie **sans coupure**.

### 2.2 Chaîne détaillée

```
  RACK 24V ─ J10 ─ F1(polyfuse) ─ D10(anti-inv) ─┬─ [D_TVS 26V]         VBUS_USB (J11)
                                                  │                          │
                                          buck LMR51430                      │
                                          (VREF 0,6V, 100k/13k)              │
                                                  │ V5DC 5,2V                │
                                                  └────── D11 ──┐   ┌── D12 ─┘
                                                                ▼   ▼
                                                              VCHG (OU des sources)
                                                                │
                                        ┌── MCP73831 (charge 1S 4,2V, 500mA) ── VBAT ── J12
                                        │                                         │
                                        └────────── D13 ──┐        Q2 (partage de charge)
                                                          ▼        │
                                                         SYS ◄─────┘
                                                          │
                                              SW1 (ON/OFF) → EN
                                                          │
                                          boost TPS61023 (VREF 0,6V, 806k/100k → 5,44V)
                                                          │ V5BST
                                                          └── D14 ── rail +5V ── VIN ESP32 + relais J2
```

**Logique du partage de charge (Q2, P-MOSFET AO3401A)** : sa grille est tirée par VCHG (via R21) et
maintenue basse par R16 (100 k). Source présente → VCHG haut → Q2 **bloqué** : le système tire sur
VCHG à travers D13 (la batterie se contente de charger, tranquillement). Source absente → R16 tire la
grille à la masse → Q2 **passant** : la batterie alimente SYS **sans la chute d'une diode**.

**Pourquoi un boost derrière une batterie 1S ?** Un accu Li-ion 1S varie de 3,0 à 4,2 V ; l'ESP32 et le
relais veulent 5 V stables. Le boost TPS61023 (0,5–5,5 V en entrée, *true shutdown*) monte SYS à 5,44 V
en permanence ; D14 ramène ça à ~5,1 V sur le rail — dans la fenêtre VIN du DevKit.

### 2.3 Composants d'alimentation (brochages vérifiés sur datasheets, 2026-07-20)

| Réf | Composant | Rôle | Brochage vérifié |
|-----|-----------|------|------------------|
| U2 | **TI LMR51430** (SOT-23-6) | Buck 24 V → 5,2 V, 3 A | 1=GND 2=SW 3=VIN 4=FB 5=EN 6=BST |
| U3 | **Microchip MCP73831** (SOT-23-5) | Chargeur Li-ion 1S 4,2 V | 1=STAT 2=VSS 3=VBAT 4=VDD 5=PROG |
| U4 | **TI TPS61023** (SOT-563) | Boost SYS → 5,44 V, 3,7 A | 1=FB 2=EN 3=VIN 4=GND 5=SW 6=VOUT |
| Q2 | AO3401A (P-MOS) | Partage de charge | G=1 S=2 D=3 |
| F1 | Polyfuse 1812 0,75 A / 33 V | Protection bus | — |
| D10 | SS36 (SMA) | Anti-inversion 24 V | — |
| D_TVS | SMAJ26A (SMA) | Écrêtage transitoires | — |
| D11–D14 | SS34 (SMA) | OU de sources / power-path | — |

Valeurs des ponts de contre-réaction : buck 5,215 V = 0,6 × (1 + 100 k/13 k) ; boost 5,44 V =
0,6 × (1 + 806 k/100 k). Inductances : 10 µH (buck, sat ≥ 2 A), 1 µH (boost, sat ≥ 4 A).

### 2.4 Supervision

- **LED CHG** (D3, ambre) : allumée pendant la charge (STAT du MCP73831 tiré bas), éteinte batterie
  pleine ou pas de source.
- **LED PWR** (D4, verte) : présence du rail +5 V.
- **LED OK / ERR** (D1/D2, verte/rouge sur IO25/IO33) : supervision applicative, reprises de la V3.
- **Points de test** : TP1 (+3V3), TP2 (GND), TP3 (+5V), TP4 (SYS), TP5 (VBAT).

---

## 3. Clarification du connecteur J2 (demandée par le tuteur)

**En V3**, J2 était — et reste — le **bornier de sortie relais** (Phoenix à vis, 3 points :
1 = +5 V bobine, 2 = GND, 3 = COIL−/CTRL). C'est la seule sortie de puissance de la carte : elle
commande, via un relais, l'**électrovanne Festo 24 V** du circuit d'azote. L'ambiguïté venait de son
alimentation : le +5 V de J2.1 était repiqué sur la broche VIN du DevKit, donc **tiré de l'USB de
l'ESP32** — ce qui le faisait ressembler à une entrée d'alimentation alors que J2 est une **sortie**.

**En V4**, la fonction de J2 est **strictement inchangée** (étage universel DRIVER/DIRECT conservé),
mais son +5 V est désormais fourni par le **rail 5 V du nouvel étage 3 sources**. Résultat : la
commande du relais fonctionne quelle que soit la source (rack, batterie ou USB-C), plus seulement
quand un câble USB est branché sur l'ESP32. J2 a par ailleurs déménagé sur la tranche droite avec le
reste de la connectique.

**Rappel de l'étage universel** (repris V1.3) :
- **DRIVER** (défaut, sûr pour relais inconnu) : Q1 + Rg + Rgpd + D_RLY peuplés, R_DIR en DNP. Pilote
  un relais nu 5 V ou un module actif-bas ; roue libre embarquée.
- **DIRECT** : peupler R_DIR seul (retirer Q1/Rg/Rgpd/D_RLY) → J2.3 = IO26 logique direct.

---

## 4. Implantation et blindage

### 4.1 Organisation (voir `05_Rendus/rendu_V4_routage.png`)

- **Tranche droite (x = 145, hors blindage)**, du haut vers le bas : embase thermocouple **J_TC**,
  bornier rack **J10 (24 V)**, bornier relais **J2**, **USB-C d'alimentation J11**, et l'**USB-C de
  l'ESP32** qui affleure (programmation / debug).
- **Zone mesure** (haut-droit) : module MAX31856 (U1) + découplage, au plus près de l'embase.
- **Zone alimentation** (bas-gauche et centre) : entrée 24 V → buck, chargeur + partage de charge,
  interrupteur + boost.
- **Zone batterie** (haut-gauche) : emplacement sérigraphié (18650 ou LiPo, fixation velcro/mousse),
  relié à J12.
- **LED OK/ERR** : bord gauche. **Points de test** : répartis.
- **4 trous M3** aux angles (capot + châssis).

### 4.2 Blindage — capot 5 faces

Le PCB est prévu pour un **capot métallique sur 5 faces**, l'ouverture étant la **tranche droite**
(toute la connectique y est accessible). Une **couture de vias GND** court sur les trois bords
concernés (haut, gauche, bas) pour raccorder le capot au plan de masse.

### 4.3 Compromis assumés (à valider avec le tuteur)

1. **WiFi vs blindage** — L'USB de l'ESP32 doit affleurer à droite ; son antenne PCB pointe donc vers
   l'**intérieur** du capot, ce qui étoufferait la radio. Deux options, un **keepout cuivre 4 couches**
   étant déjà réservé sous l'antenne :
   - **Recommandé** : DevKit en version **ESP32-WROOM-32U** (connecteur d'antenne) + **antenne SMA
     déportée** traversant le panneau droit du capot — solution industrielle propre.
   - Sinon : fenêtre non métallique au droit de l'antenne (compromis CEM).
   - Si la liaison devient filaire (UART/USB), le blindage complet est sans souci.

2. **USB-C de charge dédié (J11)** — Charger la batterie via l'USB-C de l'ESP32 est impossible
   proprement : sa broche 5 V est le même nœud que VIN, ce qui créerait une boucle d'alimentation.
   D'où un **2ᵉ USB-C « POWER »** sur la carte ; celui de l'ESP32 reste pour flash/debug/alim directe.
   D14 isole le boost quand l'ESP32 est alimenté par son propre USB.
   > **Note d'exploitation** : mettre **SW1 sur OFF** pendant les longues sessions branchées sur l'USB
   > de l'ESP32, sinon le boost soutient le rail et tire inutilement sur la batterie.

3. **Soudure froide** — Le module MAX31856 reste à ~15 mm de l'embase (pas complètement à gauche),
   pour que la compensation de soudure froide voie une température proche de celle des contacts de
   l'embase. Tout le reste part à gauche comme demandé.

---

## 5. Validation

- **Schéma hiérarchique** (4 feuilles : racine synoptique + MCU/Mesure + Alimentation + Relais),
  netlist re-vérifiée par `tools/check_sch_v4.py` : **159 broches / 40 nets, 0 broche flottante,
  0 net parasite**.
- **PCB** re-vérifié indépendamment de KiCad par `tools/validate_pcb.py` : **0 violation** —
  parité schéma⇔PCB (pad à pad), connectivité de chaque net, clearances (0,2 mm ; 0,25 mm TC ;
  bord 0,3 mm), angles H/V/45° (aucun coude aigu), keepout antenne, sérigraphie hors pastilles,
  courtyards, contour fermé.
- **DRC KiCad** : réglée à hauteur de texte mini 0,6 mm (capacité standard JLC/PCBWay) ; contrôle
  « empreinte ≠ librairie » ignoré (empreintes volontairement embarquées dans le projet). Après
  chirurgie de sérigraphie (barres de cathode, contours SOT/USB-C reculés des pastilles, textes
  repositionnés) : **0 erreur**.

---

## 6. Checklist AVANT commande des cartes

> ⚠️ **Ne pas commander tant que ces points ne sont pas levés.**

1. **Empreinte USB-C J11** = gabarit « À VÉRIFIER ». La **remplacer par l'empreinte SnapEDA** de la
   référence exacte achetée (même workflow que l'embase PCC-SMP-K en V3), puis re-router les 4 bouts
   VBUS/CC et relancer la DRC.
2. **SW1** : vérifier le **pas réel** de l'interrupteur acheté (2,54 mm supposé) ; sinon remplacer par
   un header 1×3 + cavalier (positions 1-2).
3. **Inductances L2 (10 µH) / L3 (1 µH)** : vérifier que les pads correspondent à la **référence
   exacte** choisie (empreintes génériques 5050 / 4040).
4. **Batterie** : prévoir un accu **1S avec protection PCM** (≥ 1000 mAh), câble JST-PH ; vérifier le
   **détrompeur** de J12 (1 = BAT+).
5. **Modèles 3D** (cosmétique) : les empreintes créées pour la V4 n'ont pas de modèle 3D → la vue 3D
   affiche des pastilles nues (sans impact sur la fab). À compléter si un beau rendu est souhaité.

### Après ces points : export gerbers

Depuis KiCad (zones remplies, ⌘S) : `bash tools/export_gerbers_v4.sh`
→ `04_Fabrication/gerbers_V4/` + `LN2_Actuator_Shield_V4_gerbers.zip` (4 couches, 1,6 mm, HASL sans
plomb, prêt JLCPCB/PCBWay).

---

## 7. Fichiers livrés

| Fichier | Contenu |
|---------|---------|
| `03_KiCad/LN2_Actuator_Shield_V4/` | Projet KiCad 10 : racine + 3 feuilles + PCB + libs + `tools/` |
| `04_Fabrication/LN2_Actuator_Shield_BOM_V4.csv` | Nomenclature (44 lignes / 58 composants + accessoires) |
| `05_Rendus/rendu_V4_routage.png` | Aperçu du routage (F.Cu rouge / B.Cu bleu) |
| `00_Docs/Compte_Rendu_V4.md` | Le présent document |
| `00_Docs/Spec_Rack_24V.md` | Spécification du bus d'alimentation générale du rack |
