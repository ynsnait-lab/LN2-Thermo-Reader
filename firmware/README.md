# Firmware ESP32

À écrire. Cible : ESP32 DevKit V1 (30 broches), projet PlatformIO, framework Arduino.

Ce que le firmware devra faire, d'après la carte :

- lire le MAX31856 en SPI (thermocouple type K, réjection 50 Hz) et remonter ses défauts (thermocouple ouvert, hors plage) ;
- lire l'état du chargeur MCP73833 : PG sur IO32, STAT1 sur IO26, STAT2 sur IO27 (PG sert à distinguer « défaut de température » de « veille », voir le README) ;
- mesurer la tension batterie (entrée à ajouter en V1.9.3, sur une broche ADC1 pour rester utilisable avec le Wi-Fi) ;
- appliquer un étalonnage en un point dans l'azote liquide (77,3 K à la pression atmosphérique), stocké en mémoire non volatile.

Le brochage exact se lit dans `hardware/LN2_Thermo/01_MCU_Mesure.kicad_sch`.
