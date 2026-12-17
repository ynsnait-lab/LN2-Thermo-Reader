# Historique des versions

Les dates sont celles des fichiers KiCad. Chaque version publiée a un tag git (`v1.9.2`, `v1.9.3`…) et, quand elle est bonne pour la fabrication, une Release GitHub avec les gerbers, la BOM et le fichier de placement.

## V1.9.3 (en cours, branche `v1.9.3`)

Corrections issues de la revue du 10 novembre 2026 et du contrôle KiCad du 17 décembre 2026. Contrôles à la date du 17 décembre : ERC sans erreur, DRC sans erreur ni connexion manquante, parité schéma/PCB propre à un avertissement près (voir plus bas).

### Fait

- **A1, empreinte de l'ESP32 DevKit V1 (30 broches) corrigée.** Les deux rangées étaient inversées : le +5V arrivait sur la broche 3V3 du DevKit. Rangées remises dans le bon sens, entraxe porté de 25,0 à 25,4 mm, pastille 1 carrée, nom des 30 broches en sérigraphie. Le cuivre a été gardé : ce sont les nets qui ont été réaffectés aux broches réellement sous les pistes. Seuls le +5V, le +3V3, MISO, FLT, STAT1 et LED_OK ont été reroutés.
- **Nouveau brochage de l'ESP32** (détail dans le README) : MISO quitte IO12, qui fixe la tension de la flash au démarrage. IO2, IO12, RX0 et TX0 restent libres.
- **Mesure de la tension batterie** : pont R17/R18 (2 × 1 MΩ 1 %) et C10 (100 nF) vers IO35 (ADC1). VBAT/2, soit 2,1 V pour un accu plein, environ 2 µA de fuite.
- **R14** : 100 kΩ → 10 kΩ. **R4** : 806 kΩ → 768 kΩ, la sortie du boost descend d'environ 5,44 V à 5,16 V et la protection en surtension retrouve de la marge.
- **Parité schéma/PCB** : valeurs, codes LCSC et références fabricant alignés sur le schéma, attributs « ne pas monter » corrigés (J_TC1 non monté, J5 monté).
- **Sérigraphie** : TP1 et TP3 avaient leurs étiquettes inversées (SYS et 3V3), corrigé. Ancien marquage IO32/IO27 retiré.
- **Bibliothèques** : symbole et empreinte de l'ESP32 et du connecteur USB-C 632723300011 mis à jour dans `LN2_libs/`.
- **Schéma** : notes de câblage de la feuille MCU réécrites avec le nouveau brochage ; notes de montage de A1 (entraxe 25,4 mm), R1, R2, R17, R18 et C10 corrigées.

### Avertissement DRC connu

U1 (module Adafruit MAX31856) : ses broches TC+ et TC- sont le bornier à vis du module, raccordé à J2 par des fils, pas des pastilles de la carte. KiCad le signale pour TC+ et TC-. Les deux avertissements ont la même clé d'exclusion et KiCad n'en exclut qu'un : celui de TC+ (broche 10) reste affiché. Il est sans conséquence.

### Reste à faire avant la fabrication

- **Notes de montage décalées** : le champ `Note_Montage` d'une quarantaine de composants porte la note d'un autre composant (héritage de la renumérotation de la V8 ; par exemple R4 a celle d'un point de test, les diodes SS34 celle de l'embase thermocouple). À réécrire avant d'exporter la BOM pour l'assembleur. En attendant, ne pas s'en servir.
- **Soudure froide** : selon l'usage confirmé par Yves (détection de niveau ou mesure précise), ajouter ou non une empreinte TMP117 contre l'embase, et l'étalonnage dans l'azote côté firmware.
- **BOM** : remplacer les codes LCSC (propres à JLCPCB) par les références fabricant et distributeur, pour une commande chez un fournisseur référencé ESRF. Quantité et assemblage (fournisseur ou atelier) à préciser.
- **Fichiers de production** à générer une fois la carte relue dans KiCad : gerbers, perçages, BOM, placement. Ils iront dans la Release `v1.9.3`.
- **J4 (USB-C)** : vérifier avec le fournisseur qu'il est bien traité en traversant.

## Rangement du dépôt (17 décembre 2026)

- Le projet KiCad s'appelle maintenant `LN2_Thermo`, sans numéro de version : les versions passent par les tags git.
- Ajout des tables de bibliothèques du projet (`sym-lib-table`, `fp-lib-table`). Avant, `LN2_libs/` n'était déclarée nulle part et le projet ne retrouvait pas ses symboles et empreintes sur un poste neuf (167 avertissements à l'ERC).
- `archive/`, `fabrication/` et les scripts de génération de l'époque V8 sortent de la branche principale. Ils restent dans le tag `v1.9.2`.
- Doublons de datasheets retirés, dont un fichier avec « : » dans le nom, impossible à récupérer sous Windows.
- Ajout dans `docs/` : note sur la mesure, audit fonctionnel, table de correspondance des références, protocole de substitution de U3, BOM V1.9.2, procédure de travail sur deux postes.

## V1.9.2, PCB du 2 septembre 2026

- A1 : entraxe des rangées passé de 22,86 à 25,0 mm.
- C4, R1, R16 et TP1 à TP5 déplacés, quelques pistes reroutées (581 segments, 239 vias).
- Schémas : révision 1.9.2 dans les cartouches, codes LCSC mis à jour.

C'est l'état du projet archivé le 10 novembre 2026, celui de la revue.

## V1.9.2, 6 août 2026

Première publication sur GitHub : schémas, PCB, bibliothèques, datasheets, dossiers de fabrication au format JLCPCB et documentation. Les références viennent de la réannotation complète du 3 août (voir `docs/V1.9.2_Correspondance_References.md`).

## De la V1 à la V1.9.1 (juin à août 2026)

14 versions matérielles, de `LN2_Actuator_Shield` (12 juin) à la V1.9.1. Le détail est dans `docs/V1.9.2_Versioning_et_Conception.md`, section 2.4. Les fichiers KiCad de ces versions sont dans le dossier `archive/` du tag `v1.9.2`.
