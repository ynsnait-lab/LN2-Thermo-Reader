# Historique des versions

Les dates sont celles des fichiers KiCad. Chaque version publiée a un tag git (`v1.9.2`, `v1.9.3`…) et, quand elle est bonne pour la fabrication, une Release GitHub avec les gerbers, la BOM et le fichier de placement.

## V1.9.3 (en cours)

Corrections issues de la revue du 10 novembre 2026 et du contrôle KiCad du 17 décembre 2026 (ERC, et DRC avec parité schéma/PCB).

### Bloquant : à corriger avant toute fabrication

- A1 (ESP32 DevKit V1, 30 broches) : empreinte en miroir. Avec le DevKit enfiché composants vers le haut, sa broche 3V3 tombe sur le net +5V et l'ESP32 grille à la mise sous tension. Il faut échanger les deux rangées de l'empreinte et rerouter.
- A1 : entraxe des rangées à 25,0 mm, à passer à 25,4 mm (mesuré sur le DevKit : 26,15 mm hors tout, broches de 0,6 mm).
- Fichiers de production à régénérer : la BOM et le placement datent du 5 août, le PCB du 2 septembre (C4, R1 et R16 ont bougé, C4 est polarisé).

### À corriger dans la même passe

- R14 : valeur du tirage de grille à revoir.
- R4 : la marge sur la protection en surtension du 5 V n'est que de 110 mV.
- MISO sur IO12 : IO12 fixe la tension de la flash au démarrage de l'ESP32, la broche est à déplacer.
- Mesure de la tension batterie à ajouter (pont diviseur vers une entrée ADC1).
- Parité schéma/PCB : 25 écarts relevés par le DRC (codes LCSC, valeurs des trous de fixation H2, H4 et H5, attributs « ne pas monter » de J_TC1 et J5, broches TC+/TC- de U1 et GND1 de J4 sans pastille correspondante).
- Soudure froide : prévoir une empreinte TMP117 contre l'embase J_TC1, à monter ou non selon la précision demandée, et l'étalonnage dans l'azote côté firmware.
- BOM : remplacer les codes LCSC (propres à JLCPCB) par les références fabricant et distributeur, pour une commande chez un fournisseur référencé ESRF.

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
