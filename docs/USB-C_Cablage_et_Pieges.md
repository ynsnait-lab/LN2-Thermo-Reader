# Connecteur USB-C J11 — câblage définitif et pièges rencontrés

**Mis à jour** 28/07/2026 — LN2 THERMO-READER V8

---

## 1. Historique des références

| version | référence | broches | pourquoi abandonné |
|---|---|---|---|
| initiale | CIE **USBTC127** (RS 895-0556) | 24 | empreinte tracée à la main, perçage 0,32 mm hors procédé standard |
| essai | Molex **2137160001** | 16 | pas d'empreinte KiCad officielle facilement exploitable |
| **retenue** | **Würth 632723300011** (WR-COM USB 3.1 Type-C) | **24 + blindage** | — compatible carte **1,6 mm**, empreinte et STEP publiés par Würth au format KiCad |

---

## 2. Table de câblage — la référence à appliquer

Noms de broches tels qu'affichés par le symbole Würth.

| net | broches | noms affichés |
|---|---|---|
| **GND** | A1, A12, B1, B12, **S1** | GND, GND1, GND2, GND3, Shield |
| **VBUS_USB** | **A4, A9, B4, B9** | VBUS, VBUS1, VBUS2, VBUS3 |
| **USB_CC1** | **A5** → R12 5,1 kΩ → GND | CC |
| **USB_CC2** | **B5** → R13 5,1 kΩ → GND | VCONN |
| non connecté | A2, A3, A6, A7, A8, A10, A11, B2, B3, B6, B7, B8, B10, B11 | SSTX/SSRX, DP/DN, SBU |

### Deux points à ne surtout pas rater

**B5 s'appelle « VCONN » chez Würth, mais c'est CC2.** Ce nom correspond au rôle de la broche
quand le connecteur est côté *source*. Votre carte est un **puits** : B5 doit porter sa propre
résistance de 5,1 kΩ vers la masse, exactement comme A5.

> **Une seule Rd au lieu de deux = la carte ne s'alimente que dans un sens d'insertion.**
> Retournez la fiche, plus rien. Symptôme classique et pénible à diagnostiquer.

**Les quatre VBUS et les quatre GND se relient tous.** C'est gratuit et c'est la pratique
normale : chaque contact USB-C est calibré autour de 1,25 A, n'en utiliser que deux divise la
capacité par deux.

### État au 28/07/2026

Câblé correctement : A1, A4, A5, A9, A12, B1, B5, B12, S1..S4.
**B4 et B9 sont encore sans net.** ← à corriger

---

## 3. Le piège n°1 — changer de symbole déplace les broches, pas les fils

**Ce qui s'est produit trois fois de suite.** En remplaçant le symbole du connecteur tout en
gardant la même référence J11, KiCad conserve l'instance et applique le nouveau corps. Les
fils et les étiquettes, eux, restent à leurs **coordonnées absolues de feuille**. Ils tombent
donc sur des broches qui n'ont plus rien à voir.

Exemples réellement observés :

- `VBUS_USB` posé sur **SBU2** (bande latérale) au lieu de B4
- `USB_CC1` posé sur **DP2** (données) au lieu de A5, pendant que A5 portait une croix NC
- côté droit du symbole Würth : **fils, étiquettes et croix NC tous flottants**, décalés d'environ
  1,4 mm à droite des broches — rien n'était connecté, et toutes les broches affichaient le
  petit cercle « non connectée »

**Comment s'en prémunir**

1. Ne pas déplacer les fils un par un. Sélection rectangulaire de toute la zone du connecteur,
   supprimer fils + étiquettes + croix NC, puis recâbler.
2. **Toujours partir de la broche** : survoler l'extrémité de la broche, `W` pour tirer le fil,
   puis `L` pour poser l'étiquette. C'est le seul geste qui garantit l'accrochage.
3. Pour les masses répétées, poser un **symbole d'alimentation GND** directement sur la broche
   (`P` puis taper `GND`) plutôt que de tirer de longs fils.
4. Finir par *Inspecter → Contrôle des règles électriques* : toute broche en l'air y ressort.

**Indice visuel :** une extrémité de fil qui se termine par un **petit carré** est en l'air.
Une broche non connectée affiche un **petit cercle**.

---

## 4. Le piège n°2 — pastille ≠ perçage

Une pastille traversante porte **deux géométries indépendantes** :

| champ | rôle |
|---|---|
| `size` | le **cuivre** autour du trou (ici 1,2 × 1,8 mm, forme oblongue) |
| `drill` | le **trou** que le fabricant perce |

Changer la *forme* de la pastille en oblong ne change pas le perçage. Pour obtenir une fente,
c'est le champ **perçage** qu'il faut passer en oblong.

Pour les blindages S1..S4 de J11 : **perçage oblong 0,6 × 1,2 mm**, ce qui laisse
(1,2 − 0,6)/2 = **0,3 mm de couronne** de chaque côté.

---

## 5. Le piège n°3 — l'empreinte Würth dessinait ses fentes sur Edge.Cuts

**Le symptôme :** 8 erreurs de DRC, toutes sur J11.

- 4 × `copper_edge_clearance` — 0,000 mm au lieu de 0,300
- 4 × `unconnected_items` — le plan de masse n'atteignait pas S1..S4, **le blindage n'était pas
  à la masse**

**La cause :** l'empreinte embarquait **16 éléments Edge.Cuts** (lignes et arcs) traçant quatre
fentes de 0,6 × 1,2 mm, positionnées exactement au centre des pastilles S1..S4. Un texte
« PCB Edge » sur Dwgs.User confirmait l'intention de l'auteur.

Autrement dit, **la même fente était spécifiée deux fois** : une fois en découpe de carte, une
fois en perçage de pastille. Or une découpe interne est un **bord de carte** : le cuivre ne peut
pas la toucher, et les zones s'en écartent de 0,3 mm.

**Le correctif appliqué**

1. Sélectionner J11 dans le PCB → **Ctrl+E** (ouvre l'éditeur d'empreintes).
2. Dans le panneau *Apparence*, masquer toutes les couches **sauf Edge.Cuts**. Il ne reste que
   les 16 éléments à supprimer, aucun risque d'erreur.
3. Sélection rectangulaire → **Suppr**.
4. Passer le perçage de S1..S4 en **oblong 0,6 × 1,2 mm**.
5. *Fichier → Enregistrer* (l'empreinte part dans la bibliothèque).
6. **Retour dans le PCB : *Édition → Mettre à jour les empreintes depuis la bibliothèque*.**

> L'étape 6 s'oublie systématiquement. Les empreintes sont **recopiées dans le `.kicad_pcb`** :
> modifier la bibliothèque seule ne change rien sur la carte.

**Contrôle :** après correction, la couche Edge.Cuts ne doit plus contenir que **8 éléments** —
le contour de carte et ses 4 arcs de coin.

### Conséquence sur le devis

Ces découpes internes faisaient facturer du **« fraisage intérieur »** chez Beta Layout. Ce
n'est pas une option qu'on coche, c'est une **détection** du contenu de la couche Edge.Cuts. Une
fois les 16 éléments supprimés, la ligne doit disparaître d'elle-même du devis.

---

## 6. Reliquat — la sérigraphie de J11

Défauts encore présents dans l'empreinte Würth :

- le texte **« B1 » existe en double**, superposé à lui-même, et posé **sur la pastille B1**
- « A1 » et « B1 » font **0,32 mm de haut** ; les fabricants garantissent la sérigraphie à partir
  de ~0,8 mm — à cette taille ils ne sortiraient qu'en tache d'encre, et de l'encre sur une
  pastille peut gêner le mouillage de la soudure

**Correctif :** dans l'éditeur d'empreintes, sélectionner les trois textes (dont deux
superposés) et les **basculer sur F.Fab**. Ce sont des repères de broche 1, utiles au dossier
d'assemblage, inutiles sur un connecteur dont l'orientation est évidente.

### Les 7 sérigraphies coupées par le bord droit

J11, J_TC et A1 débordent **volontairement** de la tranche droite — c'est la contrainte du
capot de blindage. Le fabricant rogne, sans surcoût ni risque.

Deux façons de rendre le rapport propre :

- **exclure** chaque violation avec un commentaire (« débord volontaire — ouverture du capot »).
  Les exclusions sont enregistrées dans le `.kicad_pro` et ressortent en fin de rapport DRC.
  Une décision assumée et documentée vaut mieux qu'un défaut masqué.
- **nettoyer** : basculer sur F.Fab les seuls segments dépassant x = 90 mm, et raccourcir le
  cadre de A1 à x = 89,6. Résultat vraiment à zéro, ~20 min pour un bénéfice de fabrication nul.
