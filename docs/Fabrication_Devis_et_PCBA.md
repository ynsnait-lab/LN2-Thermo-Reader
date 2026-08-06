# Fabrication — devis comparés et procédure d'assemblage

**Mis à jour** 28/07/2026 — LN2 THERMO-READER V8, carte 76 × 100 mm, 4 couches, 1,6 mm

---

## 1. Devis Beta LAYOUT (PCB-POOL®, made in Germany) — 28/07/2026

Fichier envoyé : `LN2_Actuator_V8-B_Cu.zip` (nom trompeur, le contenu était complet).
Configuration : 76,1 × 100,1 mm, 4 couches, 1 pièce, sérigraphie, **fraisage intérieur**,
pochoir CMS gratuit, 6 jours ouvrés.

**Prix : 147,47 € HT / 175,49 € TTC** pour une carte.

### Grille complète (TTC)

| délai | 1 pièce | 2 pièces | 3 pièces |
|---|---|---|---|
| **6 JO** | **175,49 €** | 212,95 € | 256,81 € |
| 5 JO | 264,81 € | 323,20 € | 391,84 € |
| 3 JO | 324,36 € | 396,70 € | 481,86 € |

### Pourquoi c'est si cher — la réponse est dans la grille

La deuxième carte ne coûte que **37,46 €**, la troisième **43,86 €**. Donc sur les 175 €,
environ **135 € sont des frais fixes** : outillage, films, réglage machine, contrôle. **77 % du
prix d'une carte unique est une mise en route.** On ne paie pas une carte chère, on paie une
mise en route amortie sur un seul exemplaire.

Prix unitaire : 175,49 € (1 pc) → 106,48 € (2 pc) → **85,60 € (3 pc)**.

### Ce qui a été retenu

- **Le délai n'est pas un levier** — 6 JO est déjà le moins cher. 5 JO coûte +51 %, 3 JO +85 %.
- **PCB-OVERSEAS est grisé** — indisponible dans ce contexte.
- La ligne **« fraisage intérieur »** venait des 16 éléments Edge.Cuts de l'empreinte Würth.
  Après correction, redemander un devis : elle devrait disparaître.
- L'option « échange de données avec coûts » ajoute **17 €** — choisir la validation automatique.
- Le **pochoir laser CMS est gratuit** chez eux. C'est un vrai avantage, il est payant ailleurs.

---

## 2. Devis JLCPCB — même carte

Leur configurateur a affiché **« 4 couche détectée — Carte de 100 × 76 mm »**, ce qui valide
indépendamment que le jeu Gerber est complet.

| | |
|---|---|
| PCB, 5 pièces, 3-4 jours de production | **7,00 $** |
| DHL Express **DDP** (douane et TVA incluses), 2-4 jours | 27,92 $ |
| **total** | **34,92 $ → 6,98 $ la carte livrée** |

Deux coupons étaient disponibles (20 $ et 15 $) — le premier couvrirait presque le port.

**Rapport réel : environ 12, pas 25.** Et sur le délai il n'y a pas photo : 3-4 jours de
production + 2-4 jours de DHL contre 6 jours ouvrés.

### Ce que les 85 € de Beta Layout achètent en plus

- le **pochoir laser CMS gratuit** (payant chez JLCPCB)
- un **contrôle de plausibilité avec appel** si quelque chose ne va pas dans les fichiers —
  JLCPCB fabrique ce qu'on lui envoie, point
- la fabrication en Allemagne, sans douane
- un support technique en français

### ⚠ Le 7,00 $ ne comprend **aucun** composant

Ni résistance, ni condensateur, ni circuit intégré. Ce sont des **cartes nues** : cuivre,
métallisation, masque de soudure, sérigraphie, perçage, test électrique.

Preuve dans le détail des frais : `Composants —`, `Assemblage SMT —`, `Frais de soudure
manuelle —`, `Assemblage manuel —` sont tous vides.

### Réglages JLCPCB à vérifier

| réglage | valeur |
|---|---|
| **Épaisseur** | **1,6 mm** ← critique, c'est toute la raison du changement de connecteur USB-C |
| Couches | 4 (détecté automatiquement) |
| Finition | **HASL sans plomb** (conformité RoHS, institut européen) |
| Cuivre | 1 oz externe / 0,5 oz interne — défaut, suffisant pour deux plans de masse |
| **Confirm Production file** | **Oui** pour une première commande — équivalent du contrôle de plausibilité |
| **Confirmer le placement des pièces** | **Oui** si assemblage — voir §5 |
| Test électrique | inclus et obligatoire en 4 couches |

---

## 3. Périmètre de l'assemblage

| | |
|---|---|
| pièces CMS à poser | **36** |
| **références distinctes à sourcer** | **25** |
| points de test à exclure | 5 (TP1..TP5 — pastilles nues, pas des composants) |
| trous de fixation à exclure | 4 (H1..H4) |
| traversants à souder soi-même | 12 |
| face d'assemblage | **face avant uniquement** (53 empreintes sur F.Cu, aucune au dos) |

### Economic ou Standard ?

**Economic suffit** : simple face, CMS uniquement, c'est exactement le cas.

Standard ne devient nécessaire que pour faire souder les traversants — **à déconseiller ici** :
aucun des 12 traversants n'est au catalogue JLCPCB (support ESP32, embase Omega, USB-C Würth,
JST, borniers, interrupteur). Il faudrait leur expédier les pièces.

Et de toute façon les supports de barrettes **doivent** être soudés avec l'ESP32 et le module
MAX31856 enfichés dessus comme gabarit. Ce travail revient à l'atelier.

### La bonne raison de faire assembler

**U4 — TPS61023DRLR en SOT-563 : 6 broches au pas de 0,5 mm sur un boîtier de 1,6 × 1,6 mm.**
À la main, c'est du sport. U3 (MCP73831, SOT-23-5) est le second plus délicat. Tout le reste —
0805, SMA, SOT-23, self 4040 — se soude au fer sans drame.

---

## 4. Les 25 références à sourcer

Feuille de saisie prête : **`BOM_JLCPCB_a_completer.csv`** (colonne LCSC à remplir).

| catégorie | pronostic |
|---|---|
| 0805 : 100 nF, 10 µF, 4,7 µF, et **toutes** les résistances | « Basic », pose gratuite |
| SS34, SMAJ5.0A, AO3401A, MCP73831, LED 0805 ×4, self 1 µH 4040, 22 µF/25 V **1210** | à vérifier, souvent « Extended » (petit frais de mise en place) |

> **Astuce :** passer **toutes** les résistances en 1 %. Chez JLCPCB les 0805 « Basic » sont déjà
> du 1 % couche épaisse, au même prix. On élimine la distinction 100K / 100K-1 % et on descend
> de 25 à 23 références.

### Les trois à surveiller

| réf | risque |
|---|---|
| **U4 TPS61023DRLR (SOT-563)** | **vérifier le stock en priorité** — son absence bloque toute la commande |
| **C20 220 µF polymère 6,3 V (7343)** | choix restreint chez eux. Si absent : soudure manuelle, gros boîtier, facile |
| **F1 polyfuse 1,1 A / 33 V (1812)** | idem |

Pour les LED : **préciser les couleurs exactes** (D1 verte, D2 rouge, D3 orange, D4 verte). Leurs
références diffèrent, une substitution silencieuse donnerait quatre LED identiques.

---

## 5. Procédure d'export — plugin Fabrication Toolkit

Plugin installé : **Fabrication Toolkit** (≠ « JLCPCB Tools »).

**Ce qu'il fait en un clic :** Gerber, perçage, `bom.csv` et `positions.csv` (CPL) **au format
JLCPCB**, le tout zippé, dans un dossier `production/` — et il **corrige les rotations**.

**Ce qu'il ne fait pas :** il ne cherche pas les codes LCSC. Il se contente de **lire un champ
dans les symboles**. Inutile de chercher un moteur de recherche dedans.

### Étape 1 — créer le champ LCSC (le seul vrai travail)

Éditeur de schéma → **Outils → Éditer les champs des symboles**. On obtient un tableur de tous
les composants. Bouton **+**, nommer la colonne **`LCSC`**, remplir. Aucun symbole à rouvrir
individuellement.

Les codes se trouvent sur **jlcpcb.com/parts** — filtrer sur « Basic Part ».

> **Vérifier que le plugin lit bien le champ avant de tout saisir :** renseigner **un seul**
> composant, lancer *Generate*, ouvrir `bom.csv`. Si le code apparaît, continuer.

### Étape 2 — réglages de la boîte de dialogue

| option | à faire |
|---|---|
| **Archive name** | **remplir** `$(TITLE)_$(REVISION)` — évite le nom de zip trompeur |
| Additional layers | vide |
| ☐ Plot all active layers | **décoché** — sinon User.Drawings, Comments, Eco partent aussi et embrouillent le fabricant |
| ☐ Set User.1 as V-Cut | décoché |
| ☐ Set User.2 as alternative Edge-Cut | décoché |
| ☑ **Apply automatic component translations** | **coché** — c'est la correction des rotations |
| ☑ Apply automatic fill for all zones | coché |
| ☐ **Exclude DNP components from BOM** | **cocher** — sécurité pour TP1..TP5 et H1..H4 |
| ☑ Generate backup files | coché |

**Enregistrer le PCB (Ctrl+S) avant de générer.**

### Étape 3 — vérifier avant d'uploader

Ouvrir les deux CSV du dossier `production/` :

- `bom.csv` → **36 pièces sur 25 lignes**, chacune avec un code LCSC. Aucune ligne TP ni H.
- `positions.csv` → **36 lignes**, colonne `Layer` à `top` partout.

Puis ouvrir les Gerber dans **GerbView**. Cinq minutes, et ça voit la carte comme le fabricant
la verra.

---

## 6. Le piège des rotations

Les machines de JLCPCB utilisent une **référence 0° différente de celle des empreintes KiCad**
pour plusieurs boîtiers — SOT-23, SOT-563, diodes, LED, tout ce qui est polarisé. Un CPL brut
de KiCad fait poser une partie des composants à 90° ou 180°. Sur les résistances ça ne change
rien ; **sur Q2, U3 et U4 la carte est morte.**

Deux parades, prendre les deux :

1. **Apply automatic component translations** dans le plugin (base de corrections connues).
2. **Confirmer le placement des pièces = Oui** chez JLCPCB. Ils envoient une image du placement
   avant de souder. Quelques dollars et un jour, et c'est la seule chose qui rattrape un MOSFET
   retourné avant que 5 cartes soient perdues.

---

## 7. Pistes non explorées

- **Passer en 2 couches.** Techniquement défendable : le MAX31856 amplifie et convertit sur son
  module, à 12 mm des contacts ; c'est de la mesure continue, pas du RF ; le boîtier est blindé ;
  la boucle de sortie du boost est désormais compacte (C18 à 2,5 mm de U4). Un 2 couches avec
  plan de masse pleine face arrière tient. Économie substantielle, mais impose un re-routage
  complet — décision à prendre avant de router, pas après.
- **Réduire la surface.** Les composants tiennent dans 70 × 94 mm et la carte est très vide.
  70 × 85 mm serait atteignable. Gain limité tant que les frais fixes dominent.
- **Contrat-cadre ESRF.** À demander au tuteur : les labos ont souvent un circuit interne bien
  moins cher que le tarif public, et c'est parfois obligatoire pour un achat au nom du groupe.
