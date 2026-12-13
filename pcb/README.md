# Tête Optolink Viessmann : projet 1, carte ESP-12S (CMS) — v1.5

Remplace le câble Optolink Viessmann sur une **Vitotronic 300 KW3**, en Wi-Fi via ESPHome / Home Assistant.
Recopie aussi les deux LED d'état de la régulation (verte = fonctionnement, rouge = défaut) quand le couvercle est refermé.

Projet KiCad 9 (ce dossier) et boîtier Fusion 360 (`../cad/`, « Boîtier Optolink ESP-12S », dans Perso / IOT), prêts à commander chez JLCPCB **après validation des points en fin de document**.

## Caractéristiques
| | |
|---|---|
| Carte | 46,4 × 26,4 mm, **rectangulaire**, 2 couches, 1,6 mm. **Vernis noir, sérigraphie blanche** (moins de reflets IR). Plans de masse sur les deux faces |
| Module | Ai-Thinker **ESP-12S** (ESP8266), **antenne à droite** au-dessus des optiques, zone sans cuivre sous l'antenne. Résistances de rappel EN / RST / GPIO0 / GPIO2 / GPIO15 intégrées au module |
| Alimentation | **USB-C 6 broches 100 % CMS** (GCT USB4135-GF-A, sans patte traversante), **5 V**, sur le bord gauche, entièrement sur la carte (embouchure au ras de l'intérieur de la paroi). 2 × 5,1 kΩ sur CC : n'importe quel câble ou chargeur USB-C fonctionne. Régulateur **ME6211C33** (3,3 V / 500 mA) avec 2 × 10 µF |
| Émetteur IR | Everlight **IR26-21C/L110** (940 nm, CMS 1206, face arrière), sur **TX / GPIO1**. Allumé quand TX = 0, ≈ 9,5 mA via **R3 = 220 Ω** |
| Récepteur IR | Everlight **PT11-21C/L41** (1206, filtre lumière du jour, face arrière), sur **RX / GPIO3**. Rappel **R4 = 10 kΩ** : RX = 0 quand il reçoit de la lumière |
| Recopie des LED | Verte sur **D5 / GPIO14** (R5 = 150 Ω), rouge sur **D6 / GPIO12** (R6 = 470 Ω), actives à l'état haut, **dans l'axe des optiques** : rouge en face de l'IR, verte en face du phototransistor |
| Optique | Entraxe 14,5 mm. Phototransistor à 5,4 mm du bord droit du boîtier, bas du V à 4,6 mm du bord bas |
| Logo | « HA ● ESPLINK 2.0 J.Q » (Seri1.svg), 17,95 × 4 mm, en sérigraphie face avant, **à 2 mm des bords gauche et bas** du PCB |
| Flash | Pastilles J2 (5 trous, pas de 2,54) : 1 = GPIO0, 2 = GND, 3 = 3V3, 4 = TX, 5 = RX. Ensuite, mises à jour en OTA |

## Arborescence
Ce dossier est `pcb/` du dépôt VissLink ; le boîtier est dans `../cad/`, le firmware dans `../components/` et `../code/`.
- `Optolink_ESP12S.kicad_pro / .kicad_sch / .kicad_pcb` : projet KiCad 9 (s'ouvre aussi dans KiCad 10). `Optolink.kicad_sym` et `Optolink.pretty/` : symbole et empreinte ESP-12S du projet.
- `fabrication/Optolink_ESP12S_gerbers_JLCPCB.zip` : **fichier à téléverser chez JLCPCB**. `BOM_JLCPCB.csv` et `CPL_JLCPCB.csv` : assemblage. `BOM_complete.csv` : liste complète. `LCSC_D1_Q1_face_arriere.csv` et `LCSC_kit_complet_5_cartes.csv` : paniers LCSC.
- `docs/` : schéma PDF, tracés des deux faces, rendus 3D, STEP du PCB, rapports DRC et ERC.
- `logo/` : `Seri1.svg` et sa conversion en polygones (sérigraphie et incrustation du boîtier).
- `tools/` : générateurs (netlist, placement, routage Freerouting, logo, fichiers de fabrication). `tools/p1_build.sh` reconstruit le PCB, `python3 tools/make_fab.py . Optolink_ESP12S` régénère `fabrication/` et `docs/`, sans toucher aux paniers LCSC.
  - Freerouting n'est pas versionné (64 Mo) : placer `freerouting-2.1.0.jar` dans `tools/freerouting/`.
  - Scripts de logo : `python3 -m venv tools/.venv && tools/.venv/bin/pip install -r tools/requirements.txt`.

## Nomenclature
| Repère | Composant | LCSC | Face | Monté par |
|---|---|---|---|---|
| U1 | Ai-Thinker ESP-12S | C82898 | avant | JLC |
| U2 | ME6211C33M5G-N, régulateur 3,3 V SOT-23-5 | C82942 | avant | JLC |
| J1 | GCT USB4135-GF-A, USB-C 6P CMS | C5438410 | avant | JLC |
| C1, C2 | 10 µF 0805 | C15850 | avant | JLC |
| R1, R2 | 5,1 kΩ 0603 (CC) | C23186 | avant | JLC |
| R3 | 220 Ω 0603 | C22962 | avant | JLC |
| R4 | 10 kΩ 0603 | C25804 | avant | JLC |
| R5 | 150 Ω 0603 | C22808 | avant | JLC |
| R6 | 470 Ω 0603 | C23179 | avant | JLC |
| D2 | LED verte 0805 KT-0805G | C2297 | avant | JLC |
| D3 | LED rouge 0805 NCD0805R1 | C84256 | avant | JLC |
| D1 | Everlight IR26-21C/L110/TR8, LED IR 940 nm 1206 | C73929 | **arrière** | **toi** |
| Q1 | Everlight PT11-21C/L41/TR8, phototransistor 1206 | C16746 | **arrière** | **toi** |
| R7, R8 | 10 kΩ 0603, **non montées** (rappels GPIO15 / GPIO2 de secours) | C25804 | avant | — |
| J2 | Pastilles de flash, **non montées** | — | avant | — |

## Commande chez JLCPCB
1. Onglet *PCB* : téléverser `fabrication/Optolink_ESP12S_gerbers_JLCPCB.zip`. Options : 2 couches, FR-4, 1,6 mm, HASL sans plomb, **couleur noire** (sérigraphie blanche).
2. *PCB Assembly* : **Economic**, **Top side**. Fournir `BOM_JLCPCB.csv` et `CPL_JLCPCB.csv`. Si D1 et Q1 apparaissent, les décocher : tu les soudes à la main.
3. Dans l'aperçu JLC, contrôler l'orientation de D2 et D3 (repère cathode), de U2, de J1 (ouverture vers le bord gauche) et de U1 (antenne à droite).
4. Commander D1 (C73929) et Q1 (C16746) sur LCSC, avec envoi groupé possible.
5. Stocks et prix vérifiés le 21/11/2026, puis revérifiés le 13/12/2026 via l'API JLC : tout est en stock. Le plus juste est Q1 (≈ 4 000 pièces). Les reconfirmer au moment de commander.
6. LCSC : importer `LCSC_D1_Q1_face_arriere.csv` dans l'outil de BOM (D1 et Q1, ×10), ou `LCSC_kit_complet_5_cartes.csv` pour assembler les 5 cartes soi-même. LCSC arrondit au minimum de commande.

### Pochoir (assemblage à la main seulement)
Inutile si JLC assemble : il est compris dans la mise en route de l'assemblage. Sinon, dans l'onglet *Stencil* :
- **sans cadre** (non-framework), taille **personnalisée 100 × 100 mm** (tarif « petit pochoir »), carte de 46,4 × 26,4 mm ;
- épaisseur **0,12 mm** (ESP-12S au pas de 2 mm, 0603, USB-C) ;
- **face Top uniquement** : la face arrière ne compte que les 4 pastilles de D1 et Q1, soudées au fer.

## Coût estimé (5 PCB fabriqués) — novembre 2026
Estimation à partir des tarifs publics et des prix des composants relevés via l'API JLC. **Le devis en ligne fait foi.**

| JLCPCB, Economic, face avant | 2 cartes assemblées | 5 cartes assemblées |
|---|---|---|
| PCB 2 couches noir, 5 ex. | ≈ 2–4 $ | ≈ 2–4 $ |
| Mise en route de l'assemblage + pochoir | ≈ 9,7 $ | ≈ 9,7 $ |
| Frais des 3 pièces « étendues » assemblées (ESP-12S, USB-C, ME6211), 1,5–3 $ chacune | 4,5–9 $ | 4,5–9 $ |
| Composants (≈ 4,7 $ par carte, ESP-12S compris) | ≈ 9,5 $ | ≈ 23,5 $ |
| **Sous-total hors port** | **≈ 26–32 $** | **≈ 40–46 $** |

- D1 et Q1 sur LCSC : quelques dizaines de centimes, plus le port s'il n'est pas groupé.
- Port vers la France : environ 5–15 $ en économique, 20–30 $ en express. TVA de 20 % perçue à la commande (IOSS).
- PCBWay : environ 50–70 $ pour 2 à 5 cartes, sur devis. JLCPCB revient moins cher pour une carte de cette taille.

## Montage et flash
1. Souder D1 et Q1 sur la face arrière (repères dans `docs/pcb_face_chaudiere.pdf`). D1 : cathode côté repère. Q1 : collecteur côté repère.
2. Premier flash : enfoncer une barrette 1×5 dans J2 sans la souder. Relier **J2-1 (GPIO0) à J2-2 (GND)**, puis brancher un adaptateur USB-série **3,3 V** : GND → 2, 3V3 → 3, RX adaptateur → 4 (TX ESP), TX adaptateur → 5 (RX ESP). Flasher avec ESPHome, retirer le pont GPIO0, puis débrancher et rebrancher.
3. Les mises à jour suivantes passent par l'OTA Wi-Fi. Ne pas alimenter par J2 et par l'USB-C en même temps.
4. Pour contrôler D1, le regarder à travers la caméra d'un téléphone : il doit s'allumer pendant les émissions sur TX.

## ESPHome
Tu as déjà ta configuration ; voici les seules valeurs qui dépendent de cette carte :
```yaml
esp8266:
  board: esp12e        # ESP-12S : même brochage
logger:
  baud_rate: 0         # UART0 réservée à l'Optolink
uart:
  tx_pin: GPIO1        # LED IR (allumée quand TX = 0)
  rx_pin: GPIO3        # phototransistor (0 quand il reçoit)
  baud_rate: 4800
  data_bits: 8
  parity: EVEN
  stop_bits: 2
output:
  - { platform: gpio, pin: GPIO14, id: led_verte }   # D5
  - { platform: gpio, pin: GPIO12, id: led_rouge }   # D6
```

## Boîtier
Voir [`../cad/README.md`](../cad/README.md).

## Points à valider avant commande
- **Résistances de rappel internes de l'ESP-12S** : plusieurs sources non officielles les décrivent, mais je ne les ai pas lues sur la fiche Ai-Thinker. R7 (GPIO15 → GND) et R8 (GPIO2 → 3V3) sont prévues en secours. EN est relié directement au 3V3.
- **IR** : R3 = 220 Ω et R4 = 10 kΩ reprennent les valeurs validées sur ton montage traversant (SIR204, 875 nm, et SFH309FA). L'IR26 émet à 940 nm : si la liaison est faible, passer R3 à 150 Ω.
- **Fiche USB-C** : avec le lamage, le surmoulage s'arrête à 0,65 mm de la face de la prise, ce qui convient aux câbles courants (surmoulage ≤ 12,4 × 6,5 mm). Un câble au surmoulage très épais peut ne pas s'enfoncer complètement : l'essayer.
- **Clipsage** : avec des crans sur tout le pourtour, l'ouverture sera plus ferme qu'en v1.3. Si c'est trop dur, réduire la longueur des crans dans Fusion.
- **V** : vérifier l'emboîtement après impression. Si c'est trop serré, revenir à un décalage plus faible (fonction « Fond - V élargi 0,25 mm »).
- **Profondeur de 9,5 mm** : si la face avant doit traverser le couvercle découpé de la Vitotronic, augmenter `profondeur` ; les puits de lumière suivent.
- DRC : 0 violation, 0 connexion manquante. ERC : 0 erreur.
