# Firmware ESP32

À écrire. Cible : ESP32 DevKit V1 (30 broches), projet PlatformIO, framework Arduino.

## Brochage (carte V1.9.3)

| Signal | GPIO | Broche du DevKit | Remarque |
|---|---|---|---|
| SPI SCK (MAX31856) | IO4 | 20 | SPI par la matrice GPIO, pas besoin des broches VSPI par défaut |
| SPI MOSI / SDI | IO15 | 18 | Broche de strapping, sans effet ici : le MAX31856 ne la tire pas |
| SPI MISO / SDO | IO23 | 30 | |
| CS du MAX31856 | IO13 | 3 | Actif bas |
| FLT du MAX31856 | IO22 | 29 | Défaut thermocouple, actif bas, drain ouvert |
| DRDY du MAX31856 | IO21 | 26 | Donnée prête, actif bas |
| LED verte (OK) | IO5 | 23 | Active haut. IO5 est une broche de strapping (timing SDIO), sans effet au démarrage normal |
| LED rouge (défaut) | IO18 | 24 | Active haut |
| PG du chargeur | IO19 | 25 | Drain ouvert, tirage 100 kΩ au +3V3 |
| STAT1 du chargeur | IO17 | 22 | Drain ouvert, tirage 100 kΩ au +3V3 |
| STAT2 du chargeur | IO16 | 21 | Drain ouvert, tirage 100 kΩ au +3V3 |
| VBAT_SENSE | IO35 | 11 | ADC1_CH7, entrée seule. VBAT = 2 × la tension lue |

Libres : IO14, IO25, IO26, IO27, IO32, IO33, IO34, IO36 (VP), IO39 (VN). IO2 et IO12 (strapping) et RX0/TX0 (UART du DevKit) sont laissées libres volontairement.

## Ce que le firmware devra faire

- lire le MAX31856 en SPI (thermocouple type K, réjection 50 Hz) et remonter ses défauts (thermocouple ouvert, hors plage) ;
- lire l'état du chargeur MCP73833 : PG sert à distinguer « défaut de température » de « veille », voir le README ;
- mesurer la tension batterie sur IO35. Le pont fait 500 kΩ vu de l'ADC : C10 (100 nF) fournit le courant d'échantillonnage, il faut donc espacer les lectures d'au moins quelques dizaines de millisecondes et moyenner. Utiliser la calibration usine de l'ADC (`analogReadMilliVolts()`), l'ADC brut de l'ESP32 n'est pas linéaire ;
- appliquer un étalonnage en un point dans l'azote liquide (77,3 K à la pression atmosphérique), stocké en mémoire non volatile.

Le schéma de référence est `hardware/LN2_Thermo/01_MCU_Mesure.kicad_sch`.
