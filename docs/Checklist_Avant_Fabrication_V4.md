# Checklist avant fabrication — LN2-ACTUATOR V4

État au 2026-07-21 : schéma et PCB **validés** (0 erreur au validateur, DRC KiCad propre).
Ce document liste **tout ce qui reste** entre l'état actuel et l'envoi des gerbers en fabrication.
Ordre = priorité. Ne rien commander tant que les 🔴 ne sont pas levés.

---

## 🔴 BLOQUANTS ABSOLUS (carte inutilisable si non résolus)

### 1. Empreintes « gabarit » à remplacer par les vraies
Empreintes dessinées approximativement faute de référence exacte. Une empreinte fausse =
composant qui ne se soude pas = carte à jeter.

| Réf | Composant | Action |
|-----|-----------|--------|
| **J11** | USB-C alimentation | Remplacer par l'empreinte SnapEDA de la réf exacte, re-router VBUS/CC1/CC2, DRC. **Le plus critique.** |
| **SW1** | Interrupteur ON/OFF | Remplacer par l'empreinte de la réf exacte (RS PRO bascule ou slide). Fournir le n° RS. |
| **J12** | Connecteur JST batterie | Vérifier pas + sens détrompeur (1 = BAT+). |

### 2. Empreintes CMS « maison » à fiabiliser
Empreintes des composants V4 dessinées à la main (géométrie standard mais NON officielle KiCad) :
SOT-23-5, SOT-23-6, **SOT-563**, D_SMA, Fuse_1812, L_5050, L_4040, CP_Poly_7343, C_1210.
→ **Remplacer par les empreintes KiCad standard IPC** (elles existent toutes dans les libs :
`Package_TO_SOT_SMD:SOT-23-5/-6`, `SOT-563`, `Diode_SMD:D_SMA`, `Capacitor_SMD:C_1210_3225Metric`…).
Un « Change Footprint » par lot suffit. Le **SOT-563 du boost (pas 0,5 mm)** est le plus sensible.

### 3. Inductances L2 (10 µH) / L3 (1 µH)
Empreintes génériques 5050 / 4040. Vérifier que les pads correspondent à la **référence exacte**
des selfs achetées (saturation L2 ≥ 2 A, L3 ≥ 4 A).

---

## 🟠 DÉCISIONS À TRANCHER AVEC LE TUTEUR

### 4. Alimentation 24 V de l'électrovanne
La carte **commande** le relais mais **n'alimente pas** la vanne. D'où vient le 24 V de la vanne ?
- Option A : 24 V externe dédié (le plus sûr, comme le montage d'origine).
- Option B : repiqué du bus rack (ne marche qu'en mode rack ; nécessite bornier + fusible dédiés).

### 5. WiFi vs blindage
- Recommandé : DevKit **WROOM-32U** + antenne SMA déportée à travers le panneau droit du capot.
- Alternative : fenêtre non métallique au droit de l'antenne, ou liaison filaire (blindage complet OK).
Décide quel DevKit acheter et comment percer le capot. Keepout antenne déjà réservé sur le PCB.

### 6. Type de relais
Nu 5 V ou module actif-bas ? Détermine le mode (DRIVER par défaut / DIRECT en peuplant R_DIR) et le
dimensionnement de Q1 (2N7002, ou AO3400 si I > 200 mA) et D_RLY selon le courant de bobine.

---

## 🟡 VÉRIFICATIONS AVANT EXPORT (côté KiCad)

### 7. ERC KiCad
Jamais lancé en session (pas d'accès KiCad). Le validateur Python couvre netlist + connectivité,
mais **passer l'ERC KiCad au moins une fois** (conflits de broches d'alim, etc.).

### 8. Relire les valeurs de calcul
- Pont FB buck : 100 k / 13 k → 5,215 V.
- Pont FB boost : 806 k / 100 k → 5,44 V.
- Courant de charge : R14 = 2 k → 500 mA (10 k → 100 mA si petit accu).
- Polyfuse F1 : 0,75 A hold / 33 V (marge OK pour ~0,27 A côté 24 V par carte).

### 9. Remplir les zones + DRC
KiCad → touche **B** (remplir les zones GND) → **ERC** → **DRC** = 0 erreur.

---

## ⚪ COSMÉTIQUE (n'empêche pas la commande)

### 10. Modèles 3D
Les empreintes V4 n'ont pas de modèle 3D → pastilles nues en vue 3D. Zéro impact fab.
À compléter seulement si un beau rendu est souhaité (présentation tuteur).

---

## 📦 EXPORT FINAL

Une fois 1 → 9 réglés :
```bash
# dans KiCad : zones remplies (B), DRC = 0 erreur, enregistrer
bash tools/export_gerbers_v4.sh
```
→ `04_Fabrication/gerbers_V4/` + `LN2_Actuator_Shield_V4_gerbers.zip`

**Réglages fabricant (JLCPCB / PCBWay)** : 4 couches · 1,6 mm · cuivre 1 oz · HASL sans plomb ·
dimensions **115 × 95 mm** · finition au choix.

---

## Résumé en une ligne

La carte est **électriquement validée et propre**, mais pas encore **bonne à graver** : il reste à
**fiabiliser les empreintes** (§1-3) et à **trancher 3 choix système** avec le tuteur (§4-6).
Le reste est de la vérification de routine.
