# Datasheets — LN2 THERMO-READER V1.9.2

Nommage : `<référence>_<pièce>_<fabricant>_<numéro de document>.pdf`.
Le préfixe est la **référence V1.9.2** — celles d'avant la réannotation du 3 août ne valent plus,
voir `V1.9.2_Correspondance_References.md`.

| fichier | réf | pièce | LCSC / RS | justifie |
|---|---|---|---|---|
| `U1_MAX31856_Maxim.pdf` | U1 | MAX31856 (module Adafruit) | — | §4, §14.5 |
| `U2_TPS61023DRLR_TI_SLVSEK1.pdf` | U2 | TPS61023DRLR, SOT-563 | `C919459` | §5.6, §5 |
| `U3_MCP73833T-AMI-UN_Microchip_DS22005B.pdf` | U3 | MCP73833T-AMI/UN, MSOP-10 | `C627668` | §13, §14 |
| `RT1_NTCALUG01A103F161A_Vishay_RETENUE.pdf` | RT1 | NTC 10 kΩ cosse, fils PTFE 160 mm | RS `126-300` | §13.4, §14.2 |
| `ECARTE_NTCS0603E3103_Vishay_0603.pdf` | — | NTC 0603 **écartée** (boîtier inadapté) | — | pour mémoire |
| `J4_USB-C_Wurth_632723300011.pdf` | J4 | USB-C Würth WR-COM | `C2830802` | §5.9 |
| `J_TC1_RS-PRO_381-7564_thermocouple_K.pdf` | J_TC1 | embase K RS PRO | RS `381-7564` | ⚠️ §9.1 |
| `BATTERIE_18650_protegee_RS_144-9406.pdf` | — | pack 18650 protégé | RS `144-9406` | §7 |

> Les trois PDF d'origine (`MCP73833T-AMI:UN- datasheet.pdf`, `TPS61023DRLR-datasheet.pdf`,
> `datasheet-max31856.pdf`) sont restés en place — droits en lecture seule. Ce sont des doublons
> des `U1_`/`U2_`/`U3_`, à supprimer à la main.

> Le `:` du nom d'origine (`MCP73833T-AMI:UN`) a été retiré : c'est un séparateur de chemin sur
> plusieurs systèmes et il casse les scripts et les archives.

---

## Vérifications faites le 4 août 2026, source à l'appui

### U3 — MCP73833T-AMI/UN

| point vérifié | datasheet | conception | verdict |
|---|---|---|---|
| Tension de régulation de l'option `-AMI/UN` | **4,20 V** (table Product Identification, p. 30) | 4,20 V attendus | ✅ |
| Minuterie de sécurité de l'option `-AMI/UN` | **0 heure** — désactivée | non documenté avant | ⚠️ à connaître |
| Source de polarisation THERM | I_THERM = 47 / **50** / 53 µA | 50 µA supposés | ✅ |
| Seuil froid | V_T1 = 1,20 / **1,23** / 1,26 V | 1,20 V supposés | ✅ (le §13.4 prenait le min) |
| Seuil chaud | V_T2 = 0,235 / **0,25** / 0,265 V | 0,25 V supposés | ✅ |
| Plage R_PROG admissible | **1 kΩ à 20 kΩ** | R9 = 4,02 kΩ | ✅ |
| Plage V_DD | **3,75 V à 6 V** | VCHG = 4,60–4,70 V | ✅ |
| Plage R_THERM garantie | 2 kΩ < R < 50 kΩ | 5 à 24,6 kΩ en service | ✅ |

**Fenêtre de charge, calculée sur toute la dispersion.** C'est le calcul qui compte, parce que la
cellule impose 0–52 °C et qu'il faut que la protection déclenche **à l'intérieur** de cette plage
quel que soit l'exemplaire :

| | seuil froid | seuil chaud |
|---|---|---|
| Cas typique | +3,4 °C | +44,1 °C |
| Pire cas bas | **+1,5 °C** | +40,6 °C |
| Pire cas haut | +5,3 °C | **+47,6 °C** |
| Exigence du pack | > 0 °C | < 52 °C |
| | ✅ marge 1,5 °C | ✅ marge 4,4 °C |

> **La protection tient sur toute la dispersion.** Même sur l'exemplaire le plus défavorable, la
> charge est coupée avant que la cellule ne sorte de sa plage. Aucune résistance additionnelle
> n'est nécessaire, comme prévu au §13.4.

**Table 5-1 des sorties d'état, verbatim :**

| État | STAT1 | STAT2 | PG |
|---|---|---|---|
| Shutdown | Hi-Z | Hi-Z | Hi-Z |
| Standby | Hi-Z | Hi-Z | L |
| Charge en cours | **L** | Hi-Z | L |
| Charge terminée | Hi-Z | **L** | L |
| **Défaut de température** | Hi-Z | Hi-Z | L |
| Défaut de minuterie | Hi-Z | Hi-Z | L |
| Mode test | L | L | L |

> Confirme que **PG était indispensable** : le défaut de température est indiscernable du mode
> Standby sur les seules STAT1/STAT2. C'est ce qui a justifié la troisième ligne vers IO32.
> Le défaut de minuterie ne peut pas survenir : minuterie à 0 h sur l'option `-AMI`.

### U2 — TPS61023DRLR

| point vérifié | datasheet | conception | verdict |
|---|---|---|---|
| Plage d'entrée V_IN | 0,5 V à 5,5 V | SYS = 3,6 à 4,35 V | ✅ |
| Seuil haut de EN | **1,2 V max** | EN = 0,909 × SYS ≥ 2,7 V | ✅ large |
| Plage d'inductance | 0,37 à 2,9 µH | L1 = 1 µH | ✅ valeur de référence |
| Plage de réglage V_OUT | 2,2 V à 5,5 V | 5,4 V visés | ⚠️ voir ci-dessous |
| **Référence de contre-réaction V_REF** | **580 / 595 / 610 mV** en PWM | **600 mV supposés au §5** | ⚠️ **écart** |
| **Seuil de protection en surtension V_OVP** | **5,5 / 5,7 / 6,0 V** | — | ⚠️ **marge faible** |

**Le §5 calcule V5BST = 0,6 × (1 + 8,06) = 5,436 V. La vraie référence est 595 mV en PWM**, donc
V5BST **typique = 5,39 V**, pas 5,436. Après D3 (SS34, Vf ≈ 0,35 V à 100 mA) le rail +5V vaut
**≈ 5,04 V** — le bas de la fourchette 5,05–5,15 V annoncée, pas le milieu.

> ⚠️ **Le point à surveiller : V_OVP démarre à 5,5 V au minimum.**
> En cumulant V_REF au maximum (610 mV) et la dispersion ±1 % de R4/R5, V5BST peut atteindre
> **≈ 5,6 V** sur un exemplaire défavorable — **au-dessus du seuil OVP minimum**. Le convertisseur
> cesserait alors de commuter, puis reprendrait : oscillation lente du rail +5 V.
>
> Le cas typique (5,39 V contre 5,7 V) est confortable, et le cumul des pires cas est improbable.
> Mais la marge nominale n'est que de **110 mV**, pas les 264 mV que laissait croire le calcul à
> 0,6 V. **À vérifier au banc sur chaque carte** : mesurer V5BST à TP5 et confirmer < 5,45 V.

### U1 — MAX31856

| point vérifié | datasheet | conception | verdict |
|---|---|---|---|
| **AVDD / DVDD, maximum absolu** | **−0,3 V à +4,0 V** | alimenté en 3V3 | ✅ |
| Précision de la soudure froide | **±0,7 °C max** (−20 à +85 °C) | — | contexte |
| Résolution du convertisseur | 0,0078125 °C | — | — |
| Réjection d'alimentation, capteur de soudure froide | **0,15 °C/V** | — | ⚠️ propreté du +3V3 |

> **La règle « U1 en 3V3, jamais en 5 V » du §3 est confirmée au niveau du silicium** : 5 V
> dépasserait le maximum absolu de 4,0 V. Ce n'est donc pas seulement l'affaire des adaptateurs
> de niveau du module — la puce elle-même serait détruite.

> **Mise en perspective de l'isothermie.** La compensation de soudure froide de la puce est donnée
> à **±0,7 °C** au mieux. Le gradient de 1 à 2 °C craint au §4 pendant la charge est donc **du même
> ordre que l'erreur intrinsèque du capteur**, pas un ordre de grandeur au-dessus. Cela ne retire
> rien à l'arbitrage de placement, mais cela relativise : viser mieux que 0,5 °C de gradient
> n'apporterait plus rien, l'erreur du capteur domine.

---

## J_TC1 — embase RS PRO 381-7564 : vérifiée conforme

**Le PCB est bon.** L'instance J_TC1 de la carte V1.9.2 a été relevée et confrontée au plan
mécanique du PDF RS (page 4, « Miniature PCB Socket ») :

| | plan RS **381-7564** | instance J_TC1 du PCB |
|---|---|---|
| Entraxe des broches signal | **7,9 mm** | **7,90 mm** ✅ |
| Diamètre des broches | ⌀1,3 mm | perçage ⌀1,6 ✅ |
| Fixation | 1 trou traversant **⌀2,7 mm** | S1, perçage **⌀2,8** ✅ |
| Encombrement | 20,5 × 16,6 × 8 mm | courtyard 20,8 × 15,5 ✅ |

Le MPN de l'instance est déjà `381-7564 RS-PRO`, et le modèle 3D pointe sur `3817564.stp`.

> ⚠️ **Une fausse alerte a été émise sur ce point.** Elle venait de la lecture du **fichier de
> bibliothèque** au lieu de l'**instance du PCB** : un fichier `.kicad_pcb` embarque sa propre
> copie de chaque empreinte, et les deux avaient divergé. **Le PCB était juste, la bibliothèque
> était restée sur l'ancienne géométrie Omega** (entraxe 13,7 mm, deux trous ⌀1,77).

### Le vrai risque, corrigé le 4 août

Cette divergence était un piège réel : un *Mettre à jour les empreintes depuis la bibliothèque*
sur J_TC1 aurait **silencieusement remplacé les trous à 7,90 mm par des trous à 13,70 mm**, et
rendu la carte incompatible avec son embase.

Ce qui a été fait :

- `OMEGA_PCC-SMP-K-5.kicad_mod` **réécrit** avec la géométrie réelle du PCB — le nom est conservé
  pour ne pas casser le lien de l'instance existante
- `RS_PRO_381-7564_TC_K.kicad_mod` **créé**, même géométrie sous le nom correct
- descriptif, tags et modèle 3D corrigés dans les deux
- sauvegarde dans `Archives/AVANT_FIX_EMPREINTE_TC_20260804-112937/`

**Bibliothèque et PCB sont désormais identiques : 7,90 mm des deux côtés.** Plus aucun risque.

*Quand ce sera commode : basculer le champ Footprint de J_TC1 sur
`LN2_Actuator:RS_PRO_381-7564_TC_K`, puis F8. Rien ne presse — les deux empreintes sont
identiques. À noter que le champ `Note_Montage` de J_TC1 contient `-- mixed values --`, séquelle
d'un collage en bloc (§10), à réécrire.*

**Sur le prix :** 5 € contre 60 € pour l'Omega, à performance identique — le choix RS est le bon.

---

## RT1 — le choix de la NTC, tranché par la table de commande

La série retenue est la **Vishay NTCALUG01A** : une NTC à **cosse annulaire isolée**, montée sur
**fils PTFE AWG#24**, conçue pour la mesure de température de surface. C'est le bon objet pour un
capteur qu'on plaque sur le corps d'une cellule — pas de puce CMS à souder, pas de terminaison en
flexion.

> ⚠️ **Deux erreurs de lecture ont été commises avant d'ouvrir cette datasheet.** Elles sont
> consignées ici pour que personne ne les refasse.
>
> 1. La fiche RS du `NTCG203EH471JT1` annonce **10 kΩ** : c'est faux, c'est un **470 Ω**
>    (`471` = 47 × 10¹). Monté, il aurait donné V_THERM = 23,5 mV, lu comme « beaucoup trop
>    chaud », et **la charge n'aurait jamais démarré**.
> 2. Une recherche en ligne attribuait au suffixe `A` la valeur B = 3435 K. **C'est faux.**
>    La table ci-dessous montre que le `A` désigne la version **RoHS sans dérogation**, et que
>    le B est encodé ailleurs dans la référence.
>
> **Règle : la table de commande de la datasheet fait foi. Ni la fiche du distributeur,
> ni un résumé trouvé en ligne.**

### Extrait de la table de commande (10 kΩ ±1 %, fils 160 mm)

| R25 | tol. | **B25/85** | tol. B | longueur | référence RoHS |
|---|---|---|---|---|---|
| 10 kΩ | ±1 % | **3984 K** | ±0,5 % | 160 mm | `NTCALUG01A103F161A` ← **RS 126-300** |
| 10 kΩ | ±1 % | **3435 K** | ±1 % | 160 mm | **`NTCALUG01A103F165A`** |

Les mêmes existent en 38 mm (`...FLA` en 3435) et 80 mm (`...F804A` en 3435).

### Conséquence sur la fenêtre de charge

Le §13.4 est calculé avec **B = 3435 K**. Les deux valeurs protègent la cellule ; seule la largeur
de la fenêtre utile change.

| | B = 3435 (`F165A`) | B = 3984 (`F161A`, RS 126-300) |
|---|---|---|
| Seuil froid typique | +3,4 °C | +6,2 °C |
| Seuil chaud typique | +44,1 °C | +41,3 °C |
| Pire cas froid | +1,5 °C | +4,0 °C |
| Pire cas chaud | +47,6 °C | +44,8 °C |
| Plage exigée par le pack | 0 à 52 °C | 0 à 52 °C |
| **Sécurité** | ✅ | ✅ |
| Charge garantie entre | ~8 et ~48 °C | ~8 et ~38 °C |

> **Les deux sont sûrs.** Aucun des deux ne laisse charger hors des 0–52 °C du pack, même sur
> l'exemplaire le plus défavorable. La différence est ergonomique : avec le B = 3984, la carte
> refuse de charger dès ~38 °C au pire cas.

### Recommandation

1. **Chercher d'abord `NTCALUG01A103F165A`** chez RS ou chez un autre distributeur. C'est
   l'équivalent exact de ce que décrit le §13.4 : **aucune ligne de documentation à modifier**,
   et la fenêtre la plus large.
2. **À défaut, `NTCALUG01A103F161A` (RS 126-300) convient** — il faut alors reprendre le §13.4
   avec B = 3984 et la fenêtre +6,2 / +41,3 °C.

### Point de montage à ne pas oublier

Les fils sont en **AWG#24**, alors que les contacts du **JST-SH de J5 acceptent du 32 au 28 AWG**.
Le sertissage direct est impossible. Prévoir une queue de cochon JST-SH pré-sertie et une jonction
soudée puis gainée **à mi-faisceau** — loin du capteur et loin du connecteur, pour qu'elle ne
subisse aucune contrainte mécanique.

---

## Ce qui manque encore

- **Connecteur USB-C Würth 632723300011** (J4) — datasheet non fournie.
- **Pack batterie RS 144-9406** — les seuils du PCM sont cités au §7 mais la fiche n'est pas ici.
- **Embase thermocouple Omega PCC-SMP-K-5** (J_TC1).


---

*Index établi le 4 août 2026. À compléter à chaque datasheet ajoutée.*
