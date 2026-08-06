# COMPTE RENDU DE VALIDATION ÉLECTRIQUE + V1.3
## Carte Add-On Clip-On ESP32 ⇔ module MAX31856 — projet ESRF LN2-ACTUATOR

| | | | |
|---|---|---|---|
| **Projet :** | LN2-ACTUATOR (Dewar Monitoring & Control) | **Date :** | 9 juillet 2026 |
| **Concepteur :** | Younes Nait Benali | **Outil CAO :** | KiCad 10 |
| **Organisme :** | ESRF — Groupe Sample Environment | **Révision :** | **V1.3** (lignée module, 100 % enfichable) |

> Ce document (1) valide électriquement, de façon indépendante et broche par broche, la carte
> existante (lignée module v1.0/v1.1), puis (2) décrit et valide la **V1.3** : module MAX31856
> **100 % enfichable comme l'ESP32** (thermocouple directement dans le bornier du module, plus aucun
> strap), signaux de diagnostic **FLT/DRDY câblés**, **étage de commande relais universel** (compatible
> relais nu *et* module relais, décision différée), et **réceptacle module normalisé** pour accueillir
> le module actuel comme un futur module de même format.

---

## 1. Verdict

**Le projet est électriquement viable et lançable.** La conception héritée (lignée module) est saine :
matrice de câblage conforme au montage volant validé par le tuteur, empilage 4 couches à 2 plans de
masse, découplage correct. La **V1.3** ne remet rien en cause : elle rend le module totalement
enfichable, ajoute le diagnostic FLT/DRDY, et sécurise la sortie relais quel que soit le type de
relais finalement retenu.

Le **schéma V1.3 est généré et sa netlist est validée** (voir §4). Il reste une étape de **finition
routage sous KiCad** (repositionnement des nouveaux composants + routage des quelques nets ajoutés +
DRC + gerbers) — détaillée au §8.

## 2. Validation électrique indépendante (base héritée)

Vérification broche par broche à partir des fichiers KiCad et de la matrice relevée par le tuteur :

| Signal | Module MAX31856 | ESP32 DevKitC V4 | Vérifié |
|---|---|---|---|
| Alimentation | VIN | 3V3 (régulateur du DevKitC) | ✅ |
| Masse | GND | GND | ✅ |
| Horloge SPI | SCK | GPIO14 | ✅ |
| Données ← module | SDO (MISO) | GPIO12 | ✅ |
| Données → module | SDI (MOSI) | GPIO13 | ✅ |
| Sélection | CS | GPIO15 | ✅ |
| Commande relais | — | GPIO26 | ✅ |
| LED OK (verte) | — | GPIO25 → R1 330 Ω | ✅ |
| LED ERR (rouge) | — | GPIO33 → R2 330 Ω | ✅ |

Points confirmés : SDO↔MISO et SDI↔MOSI dans le bon sens ; découplage module C1 100 nF + C2 10 µF
sur VIN ; empilage 4 couches **F.Cu / GND / GND / B.Cu** (paire de plans de masse) ; points de test
TP1 (+3V3), TP2 (GND), TP3 (+5V) ; drapeau ERC `PWR_FLAG` sur GND.

## 3. Ce qui change en V1.3 (retouches)

**3.1 Module 100 % enfichable — le thermocouple entre directement dans le module.**
En v1.1, le thermocouple arrivait sur un bornier de carte (J1) puis deux **straps** rejoignaient le
bornier du module — c'était le seul point non enfichable. En V1.3, **J1 est supprimé** : le
thermocouple type K se visse **directement dans le bornier à vis du module** (pins 10/11 = T+/T−,
laissés en `no_connect` côté carte). Résultat : on enfiche l'ESP32, on enfiche le module, on visse le
thermocouple dans le module — **zéro strap, zéro fer à souder pour un échange**. Bénéfice annexe : la
**soudure froide** est désormais mesurée là où se trouve réellement le capteur de température interne
du module → mesure plus juste qu'en v1.1.

**3.2 Diagnostic FLT + DRDY câblés.** Les sorties `/FAULT` (pin 8) et `/DRDY` (pin 9) du module, jusque-là
non connectées, rejoignent **IO34** (MAX_FLT_N) et **IO35** (MAX_DRDY_N) — les deux entrées
*input-only* de l'ESP32, inutilisables autrement. On récupère le diagnostic complet (défaut TC,
donnée prête) sans sacrifier de GPIO utile.

**3.3 Étage de commande relais UNIVERSEL (répond à « je ne sais pas quel relais »).**
La sortie J2 accepte désormais **n'importe quel relais**, via deux modes de peuplement :

| Mode | Composants à peupler | Pour quel relais | J2 |
|---|---|---|---|
| **DRIVER** *(défaut, sûr)* | Q1 + Rg + Rgpd + D_RLY (R_DIR non montée) | relais **nu 5 V**, ou module **actif-bas** | 1=+5V · 2=GND · 3=COIL− |
| **DIRECT** | R_DIR (0 Ω) seule (retirer Q1/Rg/Rgpd/D_RLY) | module relais **« intelligent »** à driver intégré | 1=+5V · 2=GND · 3=IO26 logique |

- **Q1** : MOSFET N *low-side* (2N7002 ; AO3400 si le courant de bobine dépasse ~200 mA).
- **Rg** 100 Ω : résistance de grille. **Rgpd** 100 kΩ : maintient Q1 **bloqué au boot/reset**
  (la vanne ne bouge pas pendant le démarrage de l'ESP32). **D_RLY** 1N4148W : **diode de roue libre**
  embarquée (anode = COIL, cathode = +5 V) — protège contre le retour inductif d'un relais nu.
- Le mode **DRIVER est le peuplement par défaut** : c'est le choix sûr tant que le type de relais
  n'est pas confirmé. Il pilote un relais nu **et** un module actif-bas. Le mode DIRECT reproduit
  exactement le comportement v1.1 validé (IO26 logique), pour un module à driver intégré.
- *Firmware* : en mode DRIVER, IO26 **haut = relais activé** (Q1 conduit). Pour un module intelligent
  en mode DIRECT, respecter la logique attendue du module (active-haut/bas).

**3.4 Réceptacle module normalisé (rétro/futur-compatible).** Le module s'enfiche sur une **barrette
femelle 1×9 pas 2,54 mm** + 2 entretoises M2.5. Tout module MAX31856 respectant l'**enveloppe** du §7
(brochage, pas, trous, encombrement) s'enfiche à l'identique — le module actuel comme un futur module
de même format.

## 4. Validation de la netlist V1.3 (indépendante)

Netlist reconstruite à partir du `.kicad_sch` généré (fils, jonctions, labels, symboles
d'alimentation) puis vérifiée broche par broche :

```
IO26 (ESP32)   -> RLY_CTRL            Module SCK -> SPI_SCK     Module FLT  -> MAX_FLT_N
IO34 (ESP32)   -> MAX_FLT_N           Module SDO -> SPI_MISO    Module DRDY -> MAX_DRDY_N
IO35 (ESP32)   -> MAX_DRDY_N          Module SDI -> SPI_MOSI    Module VIN  -> +3V3
IO14/12/13/15  -> SPI_SCK/MISO/MOSI/MAX_CS_N     Module T+/T- -> NO_CONNECT (thermocouple dans le module)

Étage relais :
  RLY_CTRL : IO26, Rg, R_DIR              (+5V) : D_RLY.K, J2.1
  RLY_GATE : Rg, Rgpd, Q1.grille          (GND) : Q1.source, Rgpd, J2.2
  RLY_COIL : Q1.drain, D_RLY.A, R_DIR, J2.3
```

**Résultat : toutes les broches tombent dans le net attendu ; aucune broche flottante ; J1 supprimé ;
diode de roue libre dans le bon sens (anode=COIL, cathode=+5V).** Le vérificateur reproduit par
ailleurs à l'identique les nets connus de la v1.1 (SPI, alimentations), ce qui valide la méthode.

## 5. Points connus / à garder en tête (non bloquants)

1. **GPIO12 = MISO** est une broche de *strapping* de l'ESP32 (sélection tension flash au boot).
   C'est **sûr ici** : le SDO du module est en haute impédance quand /CS est relâché (IO15 possède un
   pull-up interne qui maintient le module désélectionné au boot), et le montage volant démarre déjà
   avec ce brochage. Aucune modification carte requise. *Durcissement optionnel* : un pull-up 10 kΩ
   sur /CS (comme sur la V2 puce) renforcerait ce comportement.
2. **Alimentation par l'USB du DevKitC** : 3V3 via le régulateur du DevKit, 5 V = VBUS. OK pour un
   relais/module ~70 mA. Pour un actionneur plus gourmand, prévoir une entrée 5 V dédiée.
3. **Courant de Q1** : le 2N7002 tient ~200 mA. Vérifier la consommation de bobine du relais retenu ;
   au-delà, monter un AO3400 (même boîtier SOT-23, même brochage).

## 6. Notice de montage V1.3

1. Souder les **CMS face avant** : C1, C2 (0805), R1/R2 (330 Ω), D1 (verte « OK »), D2 (rouge « ERR »).
2. **Étage relais** — choisir le mode :
   - **DRIVER (par défaut)** : souder **Q1, Rg, Rgpd, D_RLY**. Laisser **R_DIR non montée**.
   - **DIRECT** (module intelligent confirmé) : souder **R_DIR (0 Ω)** seule, ne pas monter Q1/Rg/Rgpd/D_RLY.
3. Souder la **barrette femelle 1×9** (module) et les **2 barrettes femelles 1×19** (ESP32), + le bornier **J2**.
4. Visser les **2 entretoises M2.5** ; enficher le **module MAX31856** (bornier TC vers le bord de carte).
5. Enficher le **DevKitC** (antenne côté bord, USB côté bord).
6. **Thermocouple type K** : le visser **directement dans le bornier du module** (vert = +, blanc = −).
7. **Relais** sur **J2** : 1 = +5 V, 2 = GND, 3 = COIL−/commande (selon le mode choisi au point 2).
8. **Mise en service** : contrôler **+3,3 V (TP1/TP2)** et **+5 V (TP3/TP2)** au multimètre avant
   d'enficher le module.

## 7. Spécification « drop-in » module (rétro/futur-compatibilité)

Tout module MAX31856 respectant ces cotes s'enfiche sans modifier la carte :

- **Connecteur** : 1 rangée de **9 broches**, pas **2,54 mm**, ordre pin 1→9 :
  **VIN · 3Vo · GND · SCK · SDO · SDI · CS · FLT · DRDY**. Broche 1 détrompée (pad carré + repère sérigraphie).
- **Thermocouple** : bornier propre au module (pas ~3,5 mm), sur le bord opposé au connecteur.
- **Fixation** : 2 trous **M2.5**, entraxe **19,05 mm**, à **16,64 mm** de la rangée de broches.
- **Encombrement max** : **24,13 × 21,6 mm**.

## 8. Étapes de finition sous KiCad (à faire par Younes)

Le schéma V1.3 est prêt et validé ; la génération du PCB s'appuie sur une netlist exportée par KiCad,
donc le routage se termine dans l'outil (recommandé : mise à jour depuis le schéma) :

1. Ouvrir `03_KiCad/LN2_Actuator_Shield_V1.3/LN2_Actuator_Shield_V1.3.kicad_pro` (KiCad 10 ;
   bibliothèques standard KiCad disponibles pour SOT-23 / SOD-123 — cas par défaut).
2. Schéma → **ERC** (attendu 0/0 : l'étage relais et FLT/DRDY sont pré-validés §4).
3. PCB → **Outils ▸ Mettre à jour le PCB depuis le schéma (F8)** : retire J1, ajoute Q1/Rg/Rgpd/R_DIR/D_RLY,
   met à jour les nets FLT/DRDY et RLY_*.
4. **Repositionner** : le module **U1 au bord de carte, bornier TC vers l'extérieur** (le thermocouple
   se visse au bord) ; le **groupe relais (Q1/Rg/Rgpd/R_DIR/D_RLY) près de J2** ; **D_RLY au plus près**
   des plots de bobine (boucle de roue libre courte).
5. **Router** les nets ajoutés (RLY_GATE, RLY_COIL, MAX_FLT_N, MAX_DRDY_N, +5 V du driver).
6. (Option) Ajouter la **sérigraphie « enveloppe module »** + keepout pour la clarté drop-in.
7. **Re-remplir les plans de masse** (Édition ▸ Remplir toutes les zones, ou `tools/refresh_board.py`
   via le python de KiCad).
8. **DRC** (attendu 0 violation une fois routé).
9. Exporter **gerbers + perçage** → `04_Fabrication/gerbers_V1.3`. La **BOM V1.3** est déjà générée.

## 9. Nomenclature V1.3 (résumé)

Identique à la v1.1 (module) **moins J1**, **plus** l'étage relais :

| Ajout | Réf | Valeur | Boîtier | Note |
|---|---|---|---|---|
| MOSFET N | Q1 | 2N7002 | SOT-23 | low-side (AO3400 si I>200 mA) — mode DRIVER |
| Diode | D_RLY | 1N4148W | SOD-123 | roue libre (SS14 si I>200 mA) — mode DRIVER |
| Résistance | Rg | 100 Ω | 0805 | grille |
| Résistance | Rgpd | 100 kΩ | 0805 | pull-down grille (blocage au boot) |
| Résistance | R_DIR | 0 Ω | 0805 | **DNP** — pont DIRECT (module intelligent) |

Détail complet : `04_Fabrication/LN2_Actuator_Shield_BOM_V1.3.csv`.

## 10. Avis

La carte est **bien conçue, bien documentée et électriquement correcte** — elle est lançable. La V1.3
répond exactement à la demande : **le module s'enfiche comme l'ESP32** (thermocouple dans le module,
plus aucun strap) et un **réceptacle normalisé** accepte le module actuel comme un futur module de
même format. Le **relais n'est plus un point bloquant** : le mode DRIVER par défaut est sûr avec
n'importe quel relais (nu ou module), et le mode DIRECT reste disponible pour un module intelligent.

**Recommandation de premier tirage** : fabriquer en **mode DRIVER** (Q1/Rg/Rgpd/D_RLY peuplés). Ainsi,
quel que soit le relais branché, la sortie est protégée (diode de roue libre, grille pilotée). Une fois
le relais identifié : garder DRIVER (fonctionne pour relais nu et module actif-bas) ou passer en DIRECT
(monter R_DIR seule) pour un module intelligent.

Le travail restant est **mécanique/routage sous KiCad** (§8) — la partie électrique est validée. Deux
durcissements optionnels à envisager : un pull-up 10 kΩ sur /CS, et le choix Q1 selon la bobine du relais.

---
*Validation et conception V1.3 assistées par Claude (Anthropic). Netlist V1.3 vérifiée indépendamment
(reconstruction de connectivité). Empreintes SOT-23 / SOD-123 : bibliothèques standard KiCad.*
