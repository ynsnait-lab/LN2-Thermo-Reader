Objet : LN2-Actuator V4 — logique de conception (alimentation 3 sources + connectique blindage)

Bonjour [Prénom],

Voici où j'en suis sur la V4 de la carte LN2-Actuator, et le raisonnement derrière les choix,
suite à notre échange sur le cahier des charges.

**1. Connectique regroupée sur la tranche droite.**
J'ai rallongé la carte (format 115 × 95 mm) et décalé toute la logique (ESP32, MAX31856, LEDs,
alimentation) vers la gauche, pour pouvoir la mettre sous un capot blindé 5 faces. J'ai regroupé
TOUS les connecteurs sur la tranche droite, qui reste la seule face ouverte : de haut en bas,
l'embase thermocouple (J_TC), l'entrée d'alimentation rack 24 V (J10), la sortie relais (J2),
l'USB-C d'alimentation (J11), et l'USB-C de l'ESP32 (programmation). Tout reste ainsi accessible
capot fermé, et le blindage protège la partie sensible (mesure thermocouple).

**2. Alimentation repensée en 3 sources exclusives.**
Plutôt qu'un système hybride, chaque module peut être alimenté par une seule des trois sources à la
fois, avec bascule automatique et sans reconfiguration :
- Rack : le bus 24 V commun descend en 5 V par un buck local (LMR51430).
- Autonome : une batterie Li-ion 1S propre au module, remontée en 5 V par un boost (TPS61023).
- Standalone/Dev : l'USB-C d'alimentation dédié de la carte.
J'ai ajouté un étage de partage de charge (power-path) : tant que le rack OU l'USB-C est branché,
il alimente le système ET recharge la batterie ; si la source externe disparaît, on bascule sur la
batterie sans coupure. C'est ce que je voulais : pouvoir faire tourner l'ESP32 pendant que la
batterie se charge.

**3. Deux points que j'ai tranchés et que j'aimerais valider avec vous :**
- USB-C de charge dédié : charger la batterie via l'USB-C de l'ESP32 crée une boucle d'alimentation
  (sa broche 5 V est le même nœud que VIN). J'ai donc mis un second USB-C « POWER » sur la carte ;
  celui de l'ESP32 reste pour le flash/debug uniquement.
- WiFi vs blindage : comme l'USB de l'ESP32 doit affleurer à droite, son antenne pointe vers
  l'intérieur du capot, ce qui étoufferait la radio. Je recommande de passer sur un DevKit
  WROOM-32U avec antenne SMA déportée à travers le panneau droit. Si la liaison devient filaire,
  le blindage complet ne pose aucun problème. J'ai déjà réservé une zone sans cuivre sous l'antenne.

**4. Clarification du connecteur J2.**
Après analyse : J2 est bien la sortie relais qui commande l'électrovanne (1 = +5 V bobine,
2 = GND, 3 = commande). L'ambiguïté venait de son +5 V, qui était repiqué sur l'USB de l'ESP32.
En V4, ce +5 V est fourni par le nouveau rail d'alimentation 3 sources : le relais fonctionne donc
quelle que soit la source, plus seulement quand un câble USB est branché.

**5. Rack de 6 modules.**
J'ai fait le choix d'un bus commun en 24 V (et non en 5 V), avec la conversion faite localement sur
chaque carte. Comme chaque carte se sert elle-même sur le 24 V et reste indépendante (protégée par
son propre fusible), on peut brancher 1, 3 ou 6 cartes sans rien reconfigurer et sans que l'ajout
d'une carte perturbe les autres. Le câblage du bus lui-même (répartition par borniers, ou fond de
panier) reste à figer avec vous selon la mécanique du rack.

État actuel : schéma et PCB validés (0 erreur), nomenclature prête. Avant de commander les cartes,
il me reste à confirmer quelques empreintes (l'USB-C notamment) et à valider avec vous les deux
points du §3. Je peux vous présenter les schémas et le rendu 3D quand vous voulez.

Bonne journée,
Younes
