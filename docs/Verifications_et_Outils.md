# Vérifications, outils et leçons — LN2 THERMO-READER V8

**Mis à jour** 28/07/2026

> Ce fichier documente les scripts de validation du projet, **ce qu'ils valent réellement**, et
> les erreurs de méthode qui ont coûté du temps. C'est le document à relire avant de faire
> confiance à un « 0 violation ».

---

## 1. Règle n°1 — la DRC de KiCad fait autorité

Les scripts maison ont produit, à différents moments, **des faux négatifs et des faux positifs**.
Quand un outil maison et la DRC de KiCad se contredisent, **c'est KiCad qui a raison**.

### Faux négatifs constatés

`validate_v8.py` a annoncé « 0 violation » alors que KiCad en trouvait **43**, puis **26**.
Angles morts identifiés à l'époque :

| angle mort | correction apportée |
|---|---|
| courtyards **circulaires** (trous M3) purement ignorés | ajout de la géométrie circulaire |
| piste **tangente** à une pastille comptée comme connectée | tolérance passée de +0,05 à **−0,05** (il faut un vrai recouvrement) |
| paires de sérigraphie d'une **même empreinte** exemptées | KiCad n'exempte rien — exemption supprimée |
| couronne des pastilles traversantes non vérifiée | ajout de `annular_width` |
| pastilles GND non atteintes par le plan | simulation du remplissage sur grille 0,1 mm |

### Faux positif constaté (28/07/2026)

`validate_pcb.py` a signalé **18 défauts d'isolement piste ↔ pastille**. Vérification manuelle
d'un cas — piste SYS près de la pastille SW_BOOST de L3 : **jeu réel 0,30 mm pour une limite de
0,20 mm.** Aucun défaut.

**Cause : la rotation des pastilles est mal gérée** dans le calcul de distance à un rectangle.
Ne pas se fier à cette sortie tant que ce n'est pas corrigé.

---

## 2. Les scripts du projet (`03_KiCad/LN2_Actuator_V8/tools/`)

| fichier | rôle | état |
|---|---|---|
| `netlist_v8.py` | **source de vérité** — 33 nets, PADNET, EXPECTED_NC, partagé par tous les autres | à jour |
| `schgen.py` | générateur de schéma. Lit `LN2_Actuator.kicad_sym` et applique la même transformation de rotation que le validateur, pour que les fils partent **exactement** sur la broche | fiable |
| `gen_sch_v8.py`, `sheet_v8_alim.py`, `sheet_v8_mcu.py` | génération des 3 feuilles hiérarchiques | — |
| `gen_v8.py` | placement des composants du PCB | — |
| `autoroute_v8.py` | routeur A* sur grille 0,1 mm | — |
| `validate_pcb.py` / `validate_v8.py` | parité, connectivité, isolements, angles, bord, sérigraphie | ⚠ faux positifs sur les isolements |
| `quality_v8.py` | qualité de routage : orthogonalité, sanctuaire analogique, détours, symétrie TC, vias, croisements | fiable |
| `drc_v8.py` | réplique de 12 règles KiCad | ❌ **cassé sur le format natif KiCad** (voir §3) |
| `check_sch_v8.py` | contrôle du schéma | — |
| `verifier_tout.sh` | enchaîne check_sch → validate → drc → quality | — |

---

## 3. Bugs connus dans les outils

### `drc_v8.py` — cassé sur les fichiers écrits par KiCad

Sa regex de découpe des empreintes, `\(footprint "([^"]+)"(.*?)\n\)\n`, ne fonctionne pas sur la
sortie native de KiCad, **indentée par tabulations**. Les textes sont attribués aux mauvaises
empreintes et le script produit ~128 violations fantômes. Il faut un découpeur à parenthèses
équilibrées.

### KiCad 10 a changé le format des nets

```
KiCad 9 et avant :  (net 5 "GND")
KiCad 10          :  (net "GND")
```

Tout parseur cherchant `\(net \d+ "..."` renvoie « aucun net » sur **toutes** les pastilles.
Piège vicieux : le script ne plante pas, il ment.

### Bug de virgule flottante hérité du routeur V7

`math.ceil((0.2 + 0.1) / 0.1)` renvoie **4**, parce que `0.2 + 0.1 = 0.30000000000000004`.
Chaque isolement était gonflé de 0,1 mm, rendant les pastilles à pas fin inaccessibles.

```python
r = int(math.ceil(round((clr + hw) / G, 6)))   # round() AVANT ceil
```

---

## 4. Leçons de méthode

**Vérifier l'outil de visualisation avant de juger le résultat.** `render_preview.py` avait
gardé le cadrage codé en dur de la V5 (`set_xlim(27, 123)`). Des heures de revue ont porté sur
une **image tronquée**. Un angle mort qu'on s'inflige soi-même.

**Corriger en aval ne remplace pas corriger à la source.** Une première tentative de rattrapage
des extrémités de piste a produit **88 segments à angle arbitraire** — exactement le défaut
qu'on cherchait à supprimer. La vraie correction était en amont : que l'A* vise la **cellule
centrale de la pastille**, et non la première cellule atteinte.

**Un élagage itératif détruit des nets.** `prune_dangling` supprimait deux segments qui se
soutenaient mutuellement, chacun devenant orphelin après la suppression de l'autre. Remplacé
par une décision unique qui ne touche jamais aux pistes générées par le routeur.

**« 0 violation » ne veut pas dire « bien routé ».** Un routage peut être électriquement juste et
illisible : 56 % de cuivre en diagonale, 15 nets étrangers dans l'îlot analogique, +5V avec un
détour ×2,3. D'où `quality_v8.py`, qui répond à « est-ce **bien** routé ? » et non « est-ce
**juste** ? ».

**Ne pas diagnostiquer avec assurance sans comparer à un cas qui marche.** Deux diagnostics
successifs de la hiérarchie du schéma (UUID racine du `.kicad_pro`, `sheet_instances` enfants)
étaient faux. La V4, qui s'ouvre correctement, présentait **les deux mêmes caractéristiques**.
La vraie réponse : **l'arborescence de projet de KiCad ne liste jamais les feuilles enfants,
seulement la racine.** La navigation hiérarchique se fait par le navigateur de hiérarchie.

---

## 5. Seuils de qualité retenus (`quality_v8.py`)

| critère | seuil |
|---|---|
| orthogonalité | ≥ 85 % de cuivre en H/V |
| nets étrangers dans l'îlot analogique | 0 |
| détour vs arbre couvrant minimal | ≤ ×1,60 |
| écart de longueur TC_P / TC_N | ≤ 0,30 mm |
| vias de signal (hors couture de masse) | ≤ 70 |
| croisements de nets différents | 0 |

**Sanctuaire analogique** : rectangle (43, 27) → (79, 57), réservé à
`TC_P, TC_N, GND, +3V3, SPI_SCK, SPI_MISO, SPI_MOSI, MAX_CS_N, MAX_FLT_N, MAX_DRDY_N`.

---

## 6. Ce qui a été vérifié et validé sur la V8 (28/07/2026)

- 0 extrémité de piste en l'air, 0 croisement
- angles strictement 0 / 45 / 90 / 135°
- paire TC : 12,39 / 12,35 mm, **écart 0,041 mm**
- îlot thermique : convertisseurs à 47-49 mm de l'embase, embase → module 11,5 mm
- C18 à **2,50 mm** de U4.1 (était 8,1 mm), C19 à 3,94 mm
- 4 plans de masse, liaison pleine, ~121 vias de couture
- valeurs de composants conformes au dimensionnement
- **les deux résistances CC présentes et sur les bonnes broches** — celle qui aurait coûté une
  journée de débogage
- géométrie entièrement dans le procédé standard 4 couches de JLCPCB

### Ce qui reste ouvert

- **J11.B4 et J11.B9 sans net** — invisible pour la DRC (une pastille sans net n'a pas de chevelu)
- 13 avertissements de sérigraphie (6 corrigeables sur J11, 7 débords volontaires)
- `drc_v8.py` à réparer
- `validate_pcb.py` : rotation des pastilles à corriger dans le calcul d'isolement
