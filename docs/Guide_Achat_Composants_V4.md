# Guide d'achat — composants à choisir (LN2-ACTUATOR V4)

Pour lever les bloquants « empreintes gabarit » de la checklist. Une fois les 3 choisis, Claude
refait les empreintes exactes et re-route. **Numéros RS à revérifier sur le site (stock/dispo).**

---

## 1. BATTERIE (J12) — 1S Li-ion / LiPo

### Critères NON négociables (imposés par le circuit)
- **Tension : 3,7 V nominal (1S)** — ⚠️ jamais 7,4 V (2S) ni plus, ça détruit chargeur + boost.
- **Capacité : 2000 à 3500 mAh** conseillé (= 2 à 3,5 Ah). Minimum 1000 mAh (sinon réduire le
  courant de charge en passant R14 de 2 kΩ à 10 kΩ → 100 mA).
- **Protégée (PCM) obligatoire** : protège surcharge / décharge profonde / court-circuit.
- **Connecteur : JST-PH 2,0 mm, 2 fils** (correspond à J12).
- Autonomie estimée (conso ~0,4 A côté batterie) : 2000 mAh ≈ 5 h, 3400 mAh ≈ 8 h.

### 3 options de forme (toutes protégées + JST)
| Forme | Recherche RS | Remarque |
|---|---|---|
| 18650 cylindrique | `18650 protected 3.7V`, `18650 battery tabs` | 2600–3500 mAh. Version protégée avec fils, pas cellule nue. |
| LiPo plate (pouch) | `lithium polymer battery 3.7V JST` | ~2000 mAh, se fixe au velcro dans la zone batterie. |
| Pack PCM + JST | `rechargeable lithium 3.7V PCM JST connector` | insister sur la protection intégrée. |

> RS = choix limité en LiPo pouch. Plus de choix chez **Adafruit / SparkFun / Mouser**.
> Ex. plug-and-play : **Adafruit 2011** (LiPo 3,7 V 2000 mAh, JST-PH + PCM).

---

## 2. J11 — EMBASE USB-C (alimentation)

Le vrai USB-C = 16 positions. L'empreinte actuelle est un gabarit simplifié → sera refaite selon
la réf choisie (on n'utilise que VBUS / GND / CC1 / CC2 + 5,1 kΩ).

| Réf GCT | Montage | Recommandation |
|---|---|---|
| **USB4085-GF-A** | **Traversant (THT)** | ✅ Recommandé : facile à souder main, robuste. |
| USB4105-GF-A | CMS (SMD) | Plus plat, soudure main difficile. |

Recherche RS : `USB4085` ou `USB4105` (GCT distribué par RS). → Donner la réf choisie à Claude.

---

## 3. SW1 — INTERRUPTEUR ON/OFF

⚠️ Prendre du **« On-On »** (2 positions stables). **PAS « On-(On) »** = momentané (revient seul).
Électriquement surdimensionné = sans problème (SW1 ne commute qu'un signal de commande, quelques µA).

| Réf RS PRO | Type | Remarque |
|---|---|---|
| **734-7066** | Toggle SPDT **On-On**, PCB THT, 250 V | ✅ Le bon pour un ON/OFF à bascule. |
| 734-7319 | Slide SPDT, PCB | Curseur discret, plus facile sous un capot bas. |

⚠️ Vérifier la **hauteur** sur la fiche : prévoir la découpe dans le capot blindé.
→ Donner la réf choisie à Claude pour l'empreinte exacte.

---

## Après tes choix
Donne à Claude les 3 références retenues (batterie / USB-C / interrupteur). Il :
1. crée les empreintes vérifiées (USB-C 16 br, interrupteur, JST batterie),
2. les pose dans la carte + re-route les liaisons concernées,
3. relance le validateur → 0 violation,
4. tu passes DRC KiCad + gerbers.
