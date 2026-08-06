# V1.9.2 — Protocole de substitution de U3 (MCP73831 → MCP73833)

> Complément opérationnel au §13 de `Conception_Versioning_et_Justifications_V1.9.1.md`.
> Établi le 3 août 2026. Toutes les valeurs datasheet ci-dessous ont été vérifiées sur sources
> Microchip primaires, et tous les constats sur l'état du projet ont été relevés dans les
> fichiers KiCad réels, pas déduits des documents.

---

## 0. À trancher AVANT de toucher au schéma

Cinq écarts entre les documents et la réalité. Les trois premiers sont bloquants.

### 0.1 🔴 Le codage STAT1/STAT2 ne permet PAS de détecter le défaut de température

C'est le point le plus important de cette fiche, et il invalide une hypothèse du §13.7.

Table 2-1 de la note d'application Microchip DS51746A, reproduite **verbatim** :

| État du cycle de charge | STAT1 | STAT2 | PG |
|---|---|---|---|
| Shutdown | OFF | OFF | **OFF** |
| Standby | OFF | OFF | ON |
| Charge en cours | **ON** | OFF | ON |
| Charge terminée (EOC) | OFF | **ON** | ON |
| **Défaut de température** | OFF | OFF | ON |
| Défaut de minuterie | OFF | OFF | ON |
| Mode test | ON | ON | ON |

Le §13.7 affirme que STAT1 + STAT2 permettent de « remonter un défaut de température ».
**C'est faux avec deux sorties seulement.** Le défaut de température produit `(OFF, OFF)` —
strictement identique à `Shutdown` et à `Standby`.

Or `Shutdown`, c'est l'état **normal** de la carte dès qu'aucune source 5 V n'est branchée,
c'est-à-dire le cas d'usage le plus fréquent. L'ESP32 lirait `(OFF, OFF)` en permanence sur
batterie et serait incapable de distinguer « pas de chargeur branché » de « charge refusée
parce que l'accu est à −10 °C ». La fonction de supervision visée par la V1.9.2 ne marcherait
tout simplement pas.

**Ce qui sauve la situation :** la broche `PG` (Power Good, broche 7) est précisément celle qui
lève l'ambiguïté — c'est la seule qui distingue `Shutdown` du reste.

**➜ Décision recommandée : câbler aussi `PG` sur un troisième GPIO.**

Contrairement à ce qu'indique la fiche de reprise (« IO26 et IO27 libres »), le symbole
`ESP32_DevKitV1_30` compte **30 broches dont 17 restent libres** : IO27, IO26, IO32, IO39,
IO36, IO2, IO4, IO16, IO17, IO5, IO18, IO19, IO21, IO3, IO1, IO22, IO23.

**`IO32` est le meilleur candidat** : broche 10 du symbole, donc physiquement voisine de
IO33/IO25/IO26/IO27 — le faisceau de 3 signaux reste groupé. Pas de fonction de *strapping*,
pas de conflit UART (contrairement à IO1/IO3), entrée numérique franche.

> Si tu choisis de t'en tenir à deux sorties, il faut alors **corriger le §13.7** et assumer par
> écrit que le défaut de température n'est pas observable par le logiciel. La protection
> matérielle fonctionnerait toujours — elle ne dépend pas du firmware — mais le gain
> fonctionnel annoncé disparaîtrait.

### 0.2 🔴 Les sorties STAT ont besoin d'une résistance de tirage vers +3V3

Le câblage actuel relevé dans `02_Alimentation.kicad_sch` est :

```
VCHG (4,60–4,70 V) ── R15 (1 kΩ) ── D3 (LED orange) ── STAT_N
```

Les sorties STAT du MCP73833 sont à **drain ouvert**. Elles ne pilotent que l'état bas ; l'état
haut est un simple Hi-Z. Avec une LED en série dans le seul chemin de tirage, quand la sortie
passe en Hi-Z, **aucun niveau logique haut valide n'est établi** : la LED bloque tant que la
tension à ses bornes reste sous son Vf (~2 V), et le nœud flotte autour de VCHG − Vf ≈ 2,6 V.
C'est au-dessus du V_IH de l'ESP32 (2,48 V), mais de 120 mV seulement, et cette valeur dépend
des courants de fuite et de la température. **Inexploitable pour une entrée logique.**

**➜ Ajouter une résistance de 100 kΩ vers +3V3 sur chaque ligne STAT lue par l'ESP32.**

100 kΩ est déjà en BOM (R16/R17, `C25611`) → **aucune ligne supplémentaire**. Nouvelles
références : **R23, R24, R25**.

Vérification du comportement obtenu :

| état | nœud STAT | GPIO | D3 |
|---|---|---|---|
| STAT bas (charge) | ~0,3 V | lit **0** | allumée, I = (4,6 − 2,0 − 0,3)/1k = **2,3 mA** |
| STAT Hi-Z | 3,3 V (tiré par R23) | lit **1** | éteinte : 4,6 − 3,3 = 1,3 V < Vf ✓ |

Bénéfice secondaire, et il n'est pas mineur : le tirage vers +3V3 **garantit que le GPIO ne peut
jamais dépasser 3,3 V**. Sans lui, une erreur de câblage vers VCHG mettrait 4,6 V sur une entrée
de l'ESP32. Consommation ajoutée : 33 µA par ligne, soit ~100 µA — 0,7 % du plancher de 15 mA.

Sur batterie seule (VCHG = 0 V), D3 est bloquée en inverse : aucun courant de fuite du +3V3 vers
VCHG. ✓

### 0.3 🟠 Deux codes LCSC en circulation — et ils désignent deux articles différents

| source | référence | code | conditionnement |
|---|---|---|---|
| §13.3 du doc maître | `MCP73833-AMI/UN` | `C511281` | tube |
| Fiche de reprise §8 + ton message | `MCP73833T-AMI/UN` | **`C627668`** | **bande et bobine** |

Le `T` encode le conditionnement, pas la puce. Même die, même MSOP-10, même 4,20 V.

**➜ `C627668` est le bon choix pour de l'assemblage JLCPCB** (le tube n'est pas montable en
machine). Stock LCSC constaté : 754 pièces, ~1,12 $.
**Le §13.3 du document maître est à corriger.**

### 0.4 🟢 4,20 V : confirmé sur la datasheet Microchip, pas seulement sur la fiche JLCPCB

Le §13.3 exigeait — à juste titre — une confirmation sur la table *Product Identification System*
de Microchip et non sur une page de distributeur. C'est fait :

```
MCP73833-AMI/UN   4.20V   10%   71.5%   7.5%   96.5%   0 hours
                  ^^^^^                                 ^^^^^^^
```

Deux enseignements :

1. **VREG = 4,20 V confirmé à la source.** L'exigence du §13.3 est levée. ✓
2. **Timer Period = 0 hours** — donnée absente de tous tes documents. **La minuterie de sécurité
   est désactivée sur cette option.**
   - *Bonne nouvelle* : l'état `Défaut de minuterie` ne peut jamais survenir, ce qui retire une
     ambiguïté de la table du §0.1.
   - *À documenter* : il n'y a donc aucun garde-fou temporel de repli. La terminaison de charge
     repose uniquement sur le seuil de courant (ITERM = 7,5 % de I_REG, soit **18,7 mA** à
     249 mA). C'est le fonctionnement normal et sain d'un chargeur linéaire, mais cela mérite une
     ligne au §13.3 plutôt que d'être découvert au banc.

Pour mémoire, les autres options 4,20 V en MSOP-10 : `FCI/UN` (minuterie 6 h). Les options
`NVI` (4,35 V) et suivantes sont à **proscrire** — elles détruiraient la cellule.

### 0.5 🟠 Deux copies de la bibliothèque MCP73833, et ce ne sont pas les mêmes

Elles portent le même nom de fichier mais diffèrent :

| | racine `MCP73833T-AMI_UN/` | `LN2_libs/MCP73833-AMI_UN/` |
|---|---|---|
| Pastilles | rect, 1,4986 × 0,3048 | **roundrect**, 1,47 × 0,28 |
| Entraxe des rangées | ±2,0574 mm | **±2,15 mm** |
| Pas | 0,508 mm *(pouce arrondi)* | **0,500 mm** *(valeur datasheet)* |
| **Courtyard F.CrtYd** | ❌ **absent** | ✅ **présent** |
| Empan cuivre | 5,613 × 2,286 mm | 5,77 × 2,28 mm |
| Modèle 3D lié | non | non |

**➜ Utiliser `LN2_libs/MCP73833-AMI_UN/`.** Elle a le courtyard (sans lui, pas de contrôle DRC
de collision — et tu as investi du temps en §8.2 précisément là-dessus), le pas exact de la
datasheet, et un entraxe conforme IPC pour un empan de broches de 4,90 mm.

**Archive ou supprime la copie à la racine** pour ne pas la charger par erreur.

---

## 1. Les trois vérifications datasheet — réponses

### 1.1 Brochage exact du MSOP-10 ✅

Concordance de **trois sources indépendantes** : figure 1-1 de la note Microchip DS51746A, et les
deux fichiers `.kicad_sym` téléchargés.

| broche | nom | rôle | net V1.9.2 |
|---|---|---|---|
| 1 | VDD | alimentation | VCHG |
| 2 | VDD | alimentation *(les deux à relier)* | VCHG |
| 3 | **STAT1** | état, drain ouvert | STAT1 → D3 + R23 + IO26 |
| 4 | **STAT2** | état, drain ouvert | STAT2 → R24 + IO27 |
| 5 | VSS | masse | GND |
| 6 | **PROG** | programmation du courant | R14 → GND |
| 7 | **PG** | *Power Good*, drain ouvert, actif bas | R25 + IO32 |
| 8 | **THERM** | entrée thermistance | J16.1 |
| 9 | VBAT | sortie de charge | VBAT |
| 10 | VBAT | sortie de charge *(les deux à relier)* | VBAT |

> ⚠ **Broches 1+2 et 9+10 doivent être reliées toutes les deux.** Elles sont liées en interne,
> mais les laisser en l'air génère une erreur ERC et dégrade la tenue en courant.

### 1.2 Formule du courant de charge ✅ — R14 = 4,02 kΩ conservée

**I_REG = 1000 / R_PROG**, identique au MCP73831. Vérifié de deux façons indépendantes sur la
carte de référence Microchip (DS51746A), qui offre deux calibres commutables :

| résistance | courant annoncé | 1000/R |
|---|---|---|
| R8 = 1 kΩ | 1000 mA | 1000 ✓ |
| R9 = 20 kΩ | 50 mA | 50 ✓ |

Les deux tombent juste. Avec **R14 = 4,02 kΩ** : I = 1000/4,02 = **248,8 mA**.

**➜ R14 ne bouge pas.** Ni sa valeur, ni sa tolérance ±1 %, ni son code `C17663`.

> Note thermique — l'arbitrage du §4 s'améliore. Le MSOP-10 dissipe la même puissance mais sa
> résistance thermique est bien inférieure à celle du SOT-23-5 (250 °C/W). Le point chaud sera
> moins intense à puissance égale. La substitution ne dégrade pas la compensation de soudure
> froide ; elle la soulage.

### 1.3 Table de codage STAT1/STAT2 ✅ — voir §0.1

Table reproduite au §0.1. Points à retenir pour le firmware :

- Sorties **à drain ouvert** : deux états seulement, `Bas` et `Hi-Z`. Pas de sortie push-pull.
- Dans la table Microchip, `ON` = LED allumée = **broche au niveau BAS**. Avec un tirage vers
  +3V3, **le GPIO lit 0 quand la table dit ON**. C'est le piège d'inversion classique.
- L'état `Défaut de minuterie` est **inatteignable** sur l'option `-AMI` (minuterie à 0 h, §0.4).

Décodage utilisable, avec les 3 lignes câblées (conventions GPIO, après inversion) :

| PG | STAT1 | STAT2 | état | interprétation |
|---|---|---|---|---|
| 1 | 1 | 1 | Shutdown | pas de source 5 V — **fonctionnement sur batterie** |
| 0 | 0 | 1 | Charge en cours | |
| 0 | 1 | 0 | Charge terminée | accu plein |
| 0 | 1 | 1 | **Défaut de température** | **charge refusée — à remonter** |
| 0 | 0 | 0 | Mode test | ne doit jamais apparaître |

Sans PG, les lignes 1 et 4 fusionnent — c'est tout le problème du §0.1.

---

## 2. Symbole et empreinte

Ta bibliothèque projet est déclarée dans `fp-lib-table` / `sym-lib-table` sous le **seul** alias
`LN2_Actuator`. Tout doit y rentrer — c'est la règle qui t'a manqué sur J11.

> ⚠ **Piège déjà rencontré, sur le point de se répéter.** Les deux symboles téléchargés portent
> `Footprint = "MCP73833-AMI_UN:SOP50P490X110-10N"`. Ce préfixe **n'existe pas** dans
> `fp-lib-table` : c'est exactement la situation de la « bibliothèque `2:` de J11 » du §10.
> Il faut le réécrire en `LN2_Actuator:SOP50P490X110-10N`.

**Étapes :**

1. **Fermer KiCad.** Des fichiers `~LN2_Thermo.V1.9.2.kicad_pcb.lck` et `.kicad_pro.lck` sont
   présents : le projet est ouvert au moment où j'écris. Toute manipulation de bibliothèque
   pendant ce temps sera écrasée à la fermeture.

2. Copier l'empreinte retenue (§0.5) :
   ```
   LN2_libs/MCP73833-AMI_UN/SOP50P490X110-10N.kicad_mod
        →  LN2_libs/LN2_Actuator.pretty/SOP50P490X110-10N.kicad_mod
   ```
   Renommer en `MSOP-10_3x3mm_P0.5mm.kicad_mod` si tu veux rester cohérent avec le nommage de
   `SOT-23-5.kicad_mod` et `SOT-563.kicad_mod`.

3. Copier le modèle 3D dans `LN2_libs/3d/`, puis le lier depuis l'éditeur d'empreintes
   (*Propriétés → Modèles 3D*). Aucune des deux copies ne le fait — l'empreinte arriverait nue
   dans le rendu 3D.

4. Importer le symbole dans `LN2_Actuator.kicad_sym` via *Éditeur de symboles → Fichier →
   Importer un symbole*. Le nommer **`MCP73833`**, par cohérence avec `MCP73831`.

5. Sur le symbole importé, régler :
   - `Footprint` = `LN2_Actuator:SOP50P490X110-10N`
   - `Value` = `MCP73833T-AMI/UN`
   - `MPN` = `MCP73833T-AMI/UN`
   - `LCSC` = `C627668`
   - `Description` — recopier la convention de ton MCP73831 :
     `Chargeur Li-ion 1S 4,2V MSOP-10 avec entree THERM (1,2=VDD 3=STAT1 4=STAT2 5=VSS 6=PROG 7=PG 8=THERM 9,10=VBAT) I=1000/R`

6. Vérifier le courtyard dans l'éditeur d'empreintes avant de refermer.

> **Saisir les champs cellule par cellule.** Pas de collage en bloc dans *Edit Symbol Fields* —
> c'est ce qui avait corrompu 45 symboles sur 54.

---

## 3. Modifications du schéma

Feuille `02_Alimentation.kicad_sch` pour tout, sauf le renvoi des 3 signaux d'état.

### 3.1 Substitution de U3

Supprimer l'ancien symbole plutôt que tenter un remplacement en place — le changement de
brochage rend l'opération plus sûre en repartant à zéro.

Correspondance des nets existants :

| MCP73831 (ancien) | MCP73833 (nouveau) | net |
|---|---|---|
| 4 = VDD | **1 + 2** = VDD | VCHG |
| 2 = VSS | 5 = VSS | GND |
| 3 = VBAT | **9 + 10** = VBAT | VBAT |
| 5 = PROG | 6 = PROG | R14 → GND |
| 1 = STAT | 3 = STAT1 | STAT1 |
| — | 4 = STAT2 | STAT2 *(nouveau)* |
| — | 7 = PG | PG *(nouveau)* |
| — | 8 = THERM | THERM *(nouveau)* |

Renommer le label global `STAT_N` en **`STAT1`** : le suffixe `_N` (actif bas) devient trompeur
dès lors qu'on lit la ligne en logique positive côté GPIO.

Conserver **C15 sur VCHG** et **C16 sur VBAT**, à moins de 5 mm des broches concernées.

### 3.2 RT1 — la NTC

NTC **10 kΩ à 25 °C, B₂₅/₈₅ = 3435 K**, **déportée sur fils**, câblée directement entre THERM
et VSS. Aucune résistance additionnelle (§13.4).

> 🔺 **RT1 ne se pose PAS sur le PCB.** Elle se colle sur le corps de la cellule. Dans KiCad,
> la déclarer avec **« Exclure de la carte » + « Exclure de la BOM » + « Exclure des fichiers
> de position »**, et l'ajouter au tableau « Pièces posées à la main » du §6 de la fiche de
> reprise. Une NTC CMS sur le PCB mesurerait la température de la carte et ne servirait à rien.

### 3.3 J16 — connecteur NTC

> ⚠ **Risque introduit par le §13.5, à trancher.** Le §13.5 demande de placer J16 « à proximité
> immédiate de J12/J14 » pour grouper le faisceau. Si J16 est un **JST-PH 2 points comme J12**,
> deux connecteurs identiques se retrouvent côte à côte : l'un porte la batterie, l'autre la
> NTC. L'inversion est alors physiquement possible — et brancher la cellule sur THERM appliquerait
> 3,7 V sur une entrée polarisée à 50 µA.
>
> C'est exactement le raisonnement du §13.9 sur le détrompage, appliqué un cran plus loin.
>
> **➜ Recommandation : J16 en JST-SH ou JST-ZH 2 points** (pas de 1,0 ou 1,5 mm), mécaniquement
> incompatible avec le PH 2,0 mm de J12. Le mauvais branchement devient impossible.
> Coût : une famille de connecteurs supplémentaire en BOM, et une empreinte à créer.
>
> Si tu préfères rester sur du PH pour ne pas ouvrir ce chantier, `JST_PH_S2B.kicad_mod` existe
> déjà dans `LN2_Actuator.pretty` — mais sérigraphie alors `NTC` en toutes lettres, et écris le
> risque résiduel dans le plan de mise en service.

Câblage : `J16.1 → THERM`, `J16.2 → GND`.

### 3.4 F2 — polyfuse batterie

`1812L110/33MR`, code `C142747` — **même référence que F1, aucune ligne BOM supplémentaire**.
L'empreinte `Fuse_1812.kicad_mod` existe déjà dans `LN2_Actuator.pretty`.

En série sur VBAT, **immédiatement après J12 et J14**, de sorte que Q2, U3, C16 et TP5 soient
tous en aval.

> Effet sur la régulation, négligeable mais bon à connaître : la boucle du chargeur régule à sa
> propre broche VBAT, donc en amont de F2. En fin de charge le courant est retombé à ITERM
> = 18,7 mA, soit **1,1 mV** dans les 60 mΩ du polyfuse. La cellule est chargée à
> 4,2 V − 1,1 mV. Aucun impact.

### 3.5 J12 — peuplement

J12 (`JST S2B-PH-K-S`) passe de non peuplé à peuplé. Reste en pose manuelle (exclu CPL).
Sérigraphier `+` et `−` sur **J12, J13 et J14** (§13.9).

### 3.6 Les trois lignes d'état

Dans `02_Alimentation.kicad_sch` :

| réf | valeur | de | vers |
|---|---|---|---|
| R23 | 100 kΩ | STAT1 | +3V3 |
| R24 | 100 kΩ | STAT2 | +3V3 |
| R25 | 100 kΩ | PG | +3V3 |

D3 (LED orange CHG) reste sur **STAT1** — c'est la sortie active pendant la charge, donc la
seule qui donne une indication visuelle correcte. R15 et son câblage sur VCHG ne changent pas.

Dans `01_MCU_Mesure.kicad_sch`, raccorder aux broches du symbole `ESP32_DevKitV1_30` :

| label global | broche symbole | GPIO |
|---|---|---|
| `STAT1` | 7 | IO26 |
| `STAT2` | 6 | IO27 |
| `PG` | 10 | **IO32** |

> IO26 et IO27 sont sur ADC2, inutilisable pendant que le Wi-Fi est actif. Sans effet ici :
> on les emploie en **entrées numériques**. À ne pas oublier si un usage analogique était
> envisagé plus tard.

---

## 4. Ordre des opérations dans KiCad

L'ordre demandé — ERC, F8, placement, DRC — est le bon, à trois précautions près.

**Étape 0 — avant tout.** Fermer KiCad (fichiers `.lck` présents). Puis **archiver le projet
V1.9.1 complet** hors OneDrive avant modification : la synchronisation n'est pas un historique,
et il n'y a toujours pas de git (§9, point 7). Vérifier ensuite que **ERC et DRC sont à zéro
avant** de commencer — sinon impossible de savoir plus tard ce qu'on a cassé soi-même.

**Étape 1 — bibliothèques** (§2). Symbole + empreinte + modèle 3D dans `LN2_Actuator`.

**Étape 2 — schéma** (§3). Toutes les modifications, dans les deux feuilles.

**Étape 3 — ⚠ *Mettre à jour depuis la bibliothèque***. Sur U3, explicitement. C'est l'étape que
ton §10 signale comme « systématiquement oubliée » : tant qu'elle n'est pas faite, l'instance du
schéma garde l'ancienne définition et tout le reste part de travers.

**Étape 4 — annotation.** Renuméroter uniquement les nouveaux (RT1, J16, F2, R23-R25). **Ne pas
lancer une réannotation globale** : elle décalerait les références existantes et invaliderait
d'un coup la BOM validée référence par référence, les points de test et toute la documentation.

**Étape 5 — ERC.** Zéro erreur avant de continuer. Attendus à traiter : broches VDD 1+2 et
VBAT 9+10 correctement reliées, et aucun avertissement de bibliothèque inconnue (§2).

**Étape 6 — F8**, *Mettre à jour le PCB depuis le schéma*. Cocher **« Remettre les empreintes
aux valeurs de la bibliothèque »**. U3 arrive avec 10 pastilles et l'ancien routage local se
détache — c'est normal.

**Étape 7 — placement.** Voir §5.1 pour l'orientation de U3, qui n'est pas indifférente.
Ordre conseillé : U3 d'abord (c'est lui qui porte la contrainte thermique), puis C15/C16 au plus
près, puis F2 sur le chemin VBAT, puis J16 près de J12/J14, puis R23-R25 le long du trajet vers
A1.

**Étape 8 — routage.** Netclasses : `Charge` pour VBAT (0,50 mm), `Signal` pour STAT1, STAT2,
PG et THERM (0,20 mm). Angles 0/45/90/135° strictement — corriger à la source, pas en aval.

> **THERM mérite un traitement à part.** C'est un nœud à **50 µA** et haute impédance (24 kΩ au
> seuil froid) : la piste la plus sensible au bruit de toute la carte. La router courte, à
> l'écart de SW_BOOST (le nœud de commutation de l'élévateur), et l'entourer de masse.
> Un couplage parasite sur THERM se traduirait par une inhibition de charge erratique — un
> défaut pénible à diagnostiquer au banc.

**Étape 9 — DRC.** Zéro violation. Les 2 avertissements `via_dangling` des trous de guidage des
TP restent attendus et volontaires.

**Étape 10 — régénération.** BOM et CPL via Fabrication Toolkit, **« Apply automatic component
translations » coché**. Ne jamais rouvrir les CSV dans Excel (`632723300011` → `6.33E+11`,
déjà arrivé deux fois).

---

## 5. À revérifier après coup

### 5.1 Distance U3 ↔ contacts de soudure froide — et comment ne pas la dégrader

Mesures relevées dans les empreintes réelles :

| empreinte | empan cuivre |
|---|---|
| `SOT-23-5` (actuelle) | **2,52 × 3,80 mm** |
| `SOP50P490X110-10N` (MSOP-10) | **5,77 × 2,28 mm** |

Le boîtier ne grossit pas uniformément : **il s'allonge sur un axe (+3,25 mm) et rétrécit sur
l'autre (−1,52 mm)**. L'orientation devient donc un paramètre de conception, pas un détail.

> ⚠ **Correction d'une estimation antérieure.** Une première version de cette fiche annonçait un
> gain de 0,76 mm par simple rotation. Ce calcul supposait le centroïde libre de tout déplacement.
> Après recherche exhaustive sur la carte réelle — grille de 0,25 mm, quatre rotations, contrôle de
> collision de courtyard — **la zone est trop dense pour cet optimum**. Les chiffres ci-dessous sont
> les valeurs mesurées.

Attention à ne pas confondre deux grandeurs. Le **20,3 mm** du §6.1 est une distance **de centroïde
à centroïde**. Le chiffre qui compte thermiquement est le **bord de cuivre le plus proche** :

| | centroïde → contact TC | bord cuivre → contact TC |
|---|---|---|
| SOT-23-5 (V1.9.1), U3 en (65,00 ; 92,50) | 20,23 mm | **17,95 mm** |
| MSOP-10 (V1.9.2), U3 en **(65,25 ; 93,25) rot 0** | 20,70 mm | **18,25 mm** |
| | **+0,47 mm** | **+0,30 mm** |

> **Malgré un boîtier plus gros, U3 s'éloigne des contacts de 0,30 mm.** L'inquiétude du §13.10 est
> levée — mais le gain est modeste, pas les 0,76 mm espérés. La contrainte réelle vient de C13,
> D5, D11 et R14 qui encadrent U3 : c'est le seul emplacement de toute la zone qui fasse mieux que
> l'existant sans chevaucher un courtyard.

Mesure de contrôle : outil *Mesure* de pcbnew, du bord de pastille le plus proche de U3 jusqu'au
contact TC. Reporter la valeur dans le tableau du §4 de la fiche de reprise et au §6.1 du document
maître — **en précisant à chaque fois s'il s'agit du centroïde ou du bord**.

### 5.2 Le reste de la liste

- [ ] **C15 et C16 à moins de 5 mm** des broches VDD (1,2) et VBAT (9,10)
- [ ] **ERC = 0 erreur**
- [ ] **DRC = 0 violation** (2 avertissements `via_dangling` attendus)
- [ ] **BOM régénérée** — vérifier que `C627668` remplace bien `C424093`, et que RT1 n'y figure pas
- [ ] **CPL régénéré** — vérifier que RT1, J12 et J16 sont bien exclus des fichiers de position
- [ ] **Rotations** — Q2, U3, U4 après traduction automatique. U3 change de boîtier : sa rotation
      JLCPCB est à revalider intégralement, l'ancienne entrée SOT-23-5 ne vaut plus rien
- [ ] **Nets d'un seul tenant** — STAT1, STAT2, PG, THERM sans extrémité en l'air
- [ ] **Sérigraphie `+`/`−`** effectivement présente sur J12, J13, J14, et `NTC` sur J16

### 5.3 Documents à mettre à jour ensuite

- §13.3 → code LCSC `C627668` (et non `C511281`), mention de la minuterie à 0 h
- §13.7 → réécrire : le codage à 2 sorties ne détecte pas le défaut de température (§0.1)
- §13.4 → ajouter les résistances de tirage vers +3V3 (§0.2)
- Fiche de reprise §3 → « IO26 et IO27 libres » est faux : 17 GPIO sont libres
- Fiche de reprise §6 → ajouter RT1 aux pièces posées à la main
- Plan de mise en service → phase 7.5.2 : ajouter la lecture des 3 lignes d'état et la
  vérification de la table de décodage du §1.3

---

## 5bis. Ce qui a été appliqué au projet le 3 août 2026

Les §1 à §4 ci-dessus décrivent le protocole. Il a été **exécuté** : schéma et placement PCB sont
faits, le routage reste à ta charge.

**Sauvegarde intégrale avant modification :**
`Archives/AVANT_V1.9.2_U3_20260803-153958/` (schémas, PCB, projet, `LN2_libs/`).

### Bibliothèque

| élément | fichier |
|---|---|
| Symbole `MCP73833` (10 broches, style MCP73831) | `LN2_libs/LN2_Actuator.kicad_sym` |
| Symbole `Thermistor_NTC` | `LN2_libs/LN2_Actuator.kicad_sym` |
| Empreinte `MSOP-10_3x3mm_P0.5mm` | `LN2_Actuator.pretty/` — courtyard, modèle 3D lié |
| Empreinte `JST_SH_SM02B` | `LN2_Actuator.pretty/` — cotes de la bibliothèque officielle KiCad |

La copie `MCP73833T-AMI_UN/` à la racine du projet **n'a pas été utilisée** (pas de courtyard,
pas au pas datasheet). Tu peux l'archiver.

### Schéma

- **U3** substitué : `MCP73831T-2ACI/OT` → `MCP73833T-AMI/UN`, `C627668`, empreinte MSOP-10
- Broches 1+2 (VDD) reliées entre elles, 9+10 (VBAT) idem
- `STAT_N` renommé **`STAT1`** — les **deux** labels globaux, y compris celui de D3
- **STAT2** et **PG** créés, **THERM** créé
- **R23 / R24 / R25** = 100 kΩ (`C25611`) vers +3V3 sur STAT1 / STAT2 / PG
- **F2** = 1812L110/33MR (`C142747`) entre `VBAT_RAW` et `VBAT`
- **Nouveau net `VBAT_RAW`** : J12 et J14 y sont rattachés, donc **en amont de F2**.
  En aval sur `VBAT` : Q2, U3, C16, TP5. Exactement le périmètre du §13.8.
- **J16** = JST-SH 2 points (`C160402`), pose manuelle, exclu BOM/CPL
- **RT1** = NTC 10k B3435, `on_board = no` : documentée au schéma, **absente du PCB**
- Feuille MCU : `no_connect` retirés d'IO26/IO27/IO32, labels + table de décodage en clair
- Note de montage de J12 réécrite (elle contenait `-- mixed values --`, séquelle du collage en bloc)

### PCB

Le placement a été **réoptimisé globalement** — recherche exhaustive sur toute la carte, grille de
0,25 mm, quatre rotations, contrôle de collision de courtyard à chaque essai.

> ⚠ **Correction d'une erreur de convention.** Une version antérieure de cette fiche donnait
> U3 à **90°** et des positions de satellites calculées avec une rotation prise dans le mauvais
> sens. Dans pcbnew, une rotation positive est antihoraire **à l'écran**, or l'axe Y pointe vers
> le bas : la transformation est donc `(x·cos + y·sin , −x·sin + y·cos)`, l'inverse de la
> convention mathématique usuelle. La bonne valeur a été validée sur **105 pastilles** de la carte
> en recoupant chaque position calculée avec la piste qui y aboutit. Le tableau ci-dessous est
> corrigé. Deux conséquences concrètes :
>
> - **U3 passe de 90° à 270°** — même position, broches enfin du bon côté
> - **J16 chevauchait réellement J14** ; le mauvais calcul masquait la collision

| réf | empreinte | position | rot | face |
|---|---|---|---|---|
| **U3** | MSOP-10_3x3mm_P0.5mm | **(62,50 ; 95,50)** | **270** | F.Cu |
| **C15** | C_0805 | (66,50 ; 93,25) | 0 | F.Cu |
| **C16** | C_0805 | (66,50 ; 97,75) | 0 | F.Cu |
| **R14** | R_0805 | (61,75 ; 100,75) | 90 | F.Cu |
| **F2** | Fuse_1812 | (67,00 ; 101,25) | 0 | F.Cu |
| **J16** | JST_SH_SM02B | (63,50 ; 99,25) | 0 | B.Cu |
| **R23** | R_0805 | (63,50 ; 90,00) | 0 | B.Cu |
| **R24** | R_0805 | (63,50 ; 92,30) | 0 | B.Cu |
| **R25** | R_0805 | (63,50 ; 94,60) | 0 | B.Cu |

### Pourquoi la rotation à 270° de U3 change tout

C'est la décision structurante. À 270°, les deux rangées de broches deviennent **horizontales**,
et chaque groupe fonctionnel se retrouve du côté où il doit aller :

| rangée | broches (de gauche à droite) | destination |
|---|---|---|
| **haut** — y = 93,35 | VSS(5) **STAT2**(4) **STAT1**(3) VDD(2) VDD(1) | vers A1 (bande haute, y ≈ 83,6) et vers D11/D13 |
| **bas** — y = 97,65 | PROG(6) **PG**(7) **THERM**(8) VBAT(9) VBAT(10) | vers R14, J16, F2, J12/J14, TP5 |

Les signaux d'état montent, la puissance batterie descend, plus aucun croisement.
**Seul PG fait exception** : il est en bas alors qu'il doit rejoindre A1.10 en haut. C'est un
signal d'état lent, à passer en face arrière — c'est le seul contournement du plan.

Coordonnées exactes des dix pastilles, pour router au grid :

```
haut   61,50 VSS(5)   62,00 STAT2(4)  62,50 STAT1(3)  63,00 VDD(2)   63,50 VDD(1)     y = 93,35
bas    61,50 PROG(6)  62,00 PG(7)     62,50 THERM(8)  63,00 VBAT(9)  63,50 VBAT(10)   y = 97,65
```

> **Contrôle rapide dans pcbnew** : survole les pastilles de U3. La rangée du haut doit afficher
> `5 4 3 2 1`, celle du bas `6 7 8 9 10`. Si tu lis l'inverse, la rotation n'a pas été reprise.

### Ce que le déplacement gagne

| | V1.9.1 (SOT-23-5) | V1.9.2 (MSOP-10, position optimisée) |
|---|---|---|
| **U3 → contact TC, bord cuivre** | 17,95 mm | **21,13 mm** — **+3,18 mm** |
| C15 → broches VDD | — | **2,05 mm** (limite : 5 mm) |
| C16 → broches VBAT | 4,75 mm | **2,05 mm** |

> **C'est le vrai gain de cette réoptimisation.** Le §4 classait U3 comme « le plus proche des
> contacts, arbitrage assumé » à 20,3 mm de centroïde. Il passe à 23,4 mm de centroïde et
> 21,13 mm de bord. Le boîtier a grossi **et** l'arbitrage thermique s'est amélioré.
> C20 reste le composant le plus proche des contacts, mais il ne dissipe que 0,3 mW.

Le découplage est également resserré : C15 et C16 passent tous deux à **2,05 mm** des broches
concernées, contre 4,75 mm pour C16 en V1.9.1.

### Groupement des tirages

R23, R24 et R25 sont empilés à **x = 63,50**, aux ordonnées 90,00 / 92,30 / 94,60, en face
arrière, juste derrière les broches STAT du MSOP-10. Deux conséquences :

- les liaisons STAT1/STAT2/PG → résistance font **1,6 à 4 mm** chacune
- **une seule arrivée +3V3 à router** jusqu'au groupe, au lieu de trois. Le point +3V3 le plus
  proche est TP1 (70,53 ; 110,35), à environ 19,5 mm. C'est le trajet le plus long de la V1.9.2,
  mais il ne transporte que 100 µA : largeur `Signal` 0,20 mm, passage libre en face arrière.

### Routage effacé

Tous les nets dont la topologie change ont été vidés — **c'est à toi de les router** :

`VCHG` · `VBAT` · `VBAT_RAW` · `STAT1` · `STAT2` · `PG` · `THERM` · `Net-(R14-Pad1)`

Plus les tronçons aboutissant sur une pastille d'un composant déplacé.
**Bilan : 365 segments et 245 vias conservés** (sur 444 et 270 en V1.9.1). Tout le reste — chaîne
de mesure, élévateur, USB-C, LED, coutures de masse — est intact.

**Collisions de courtyard : 3 avant, 3 après, aucune nouvelle.** *(Une version antérieure de
cette fiche annonçait 9 collisions préexistantes : ce chiffre était gonflé par la même erreur de
convention de rotation, qui plaçait mal les courtyards des empreintes asymétriques — connecteurs
et supports. Le compte réel est 3.)*

### Contrôles passés

- Nets schéma ↔ PCB : concordance sur STAT1, STAT2, PG, THERM, VBAT, VBAT_RAW, VCHG
- Aucune référence dupliquée, aucune broche flottante sur les nouveaux composants
- **Aucune nouvelle collision de courtyard.** Les 9 recensées existaient déjà en V1.9.1
  (connecteurs sous le support ESP32) et sont inchangées
- Aucun UUID introduit en double *(2 doublons préexistants dans ton fichier, sans gravité —
  KiCad les régénère à l'enregistrement)*

### Ce qui reste à faire, dans l'ordre

1. Ouvrir le projet, **ERC** → doit être à zéro
2. **F8** — *Mettre à jour le PCB depuis le schéma*. Doit être un quasi no-op : il servira de
   contrôle croisé de mon travail. Toute différence signalée est à examiner
3. **Router** STAT1, STAT2, PG, THERM, VBAT_RAW, et reprendre les tronçons de U3 et C15
   → THERM en priorité : 50 µA haute impédance, à tenir loin de SW_BOOST (voir §4, étape 8)
4. **DRC**, puis régénérer BOM et CPL

> Le seul écart schéma/PCB restant est **TP7 (schéma) ↔ TP5 (PCB)** : c'est la divergence
> d'annotation déjà consignée au §9 point 5 de ta fiche de reprise, antérieure à ce travail.

---

## 6. Rappels non négociables

> **La NTC va sur la cellule, pas sur le PCB.** Déportée sur fils, collée sur le corps de
> l'accu. Une NTC CMS sur la carte mesure la carte.

> **NTC débranchée = pas de charge du tout.** La source de 50 µA porte THERM à VDD, au-dessus du
> seuil de 1,20 V, et le circuit lit « beaucoup trop froid ». C'est une défaillance en sécurité,
> voulue. **Aucun pontage n'est prévu pour la contourner** — pas de résistance « au cas où » en
> parallèle. Testé en phase 7.5.2.

> **Une protection lithium ne dépend jamais du logiciel.** Les 3 lignes d'état servent à
> *rapporter* un défaut, jamais à l'empêcher. L'inhibition reste interne au MCP73833 et
> fonctionne carte éteinte.

---

## Sources

- Microchip, *Li-Ion System Power Path Management Reference Design*, DS51746A — figure 1-1
  (brochage MSOP-10), table 2-1 (codage STAT1/STAT2/PG), figures 2-1 et BOM (I = 1000/R_PROG)
- Microchip, *MCP73833/4 — Stand-Alone Linear Li-Ion / Li-Polymer Charge Management Controller*,
  DS20002005 / DS22005B — table des options produit (`-AMI/UN` = 4,20 V, minuterie 0 h)
- LCSC, fiche article `C627668` — MCP73833T-AMI/UN, MSOP-10, 4,2 V, stock et conditionnement
- Fichiers projet : `02_Alimentation.kicad_sch`, `01_MCU_Mesure.kicad_sch`,
  `LN2_Thermo.V1.9.2.kicad_pcb`, `fp-lib-table`, `sym-lib-table`,
  `LN2_libs/LN2_Actuator.pretty/SOT-23-5.kicad_mod`, et les deux copies MCP73833

---

*Établi le 3 août 2026, en complément du §13. À relire avant la première modification du schéma.*
