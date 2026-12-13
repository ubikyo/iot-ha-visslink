# Boîtier de la tête Optolink ESP-12S

Boîtier Fusion 360 « Boîtier Optolink ESP-12S » (Perso / IOT) de la carte décrite dans [`../pcb/README.md`](../pcb/README.md).

## Arborescence
- `Capot_ASA.stl` (noir), `Capot_logo_blanc_ASA.stl` (blanc, incrustation du logo) et `Fond_ASA.stl` : **fichiers à imprimer**.
- `Boitier_Optolink_ESP12S.step` : assemblage complet (capot, fond, PCB).
- `images/` : vues du boîtier (face avant, côté chaudière, USB-C, intérieur du capot, éclaté avec le PCB).
- `fusion_scripts/` : scripts qui construisent et modifient le boîtier dans Fusion, dans l'ordre de leur numéro. `05_pcb.py` importe `../pcb/docs/Optolink_ESP12S.step`, `17_usb_logo.py` lit `../pcb/logo/Seri1_boitier.json` et `08_export.py` réécrit les STL et le STEP ici. Ces trois scripts utilisent des **chemins absolus** vers ce dépôt : les adapter s'il est cloné ailleurs.
- `tools/` : pilotage de Fusion depuis le terminal (`fusion.py`), captures de vues (`fview.sh`) et état des analyses de section (`fsections.py`).

## Boîtier (ASA, buse 0,4, sans support, sans vis)
- **Dimensions** : 50 × 30 × 9,5 mm, plus 7 mm de V. Elles sont pilotées par des paramètres Fusion (`profondeur`, `ep`, `ep_fond`, `jeu`…).
- **Capot** : imprimer **face avant sur le plateau**. Les puits de lumière (Ø3 mm) et trois appuis plaquent le PCB contre le fond.
- **Logo incrusté** : « HA ● ESPLINK 2.0 J.Q » sur la face avant, 17,95 × 4 mm, à 2 mm des bords gauche et bas, **sur 0,2 mm d'épaisseur, à fleur**. Il est livré comme un corps séparé (`Capot_logo_blanc_ASA.stl`) dans le même repère que le capot. Importer les deux STL ensemble dans le trancheur (« pièce unique, plusieurs parties »), affecter le blanc au logo et le noir au capot : la première couche (0,2 mm) imprime le logo en blanc dans la face. Il faut une imprimante multicolore (AMS ou équivalent). Le relief n'est pas possible, la face avant étant imprimée sur le plateau.
- **Fond** : imprimer **face intérieure sur le plateau, V vers le haut**. V mâle **élargi de 0,25 mm** par rapport à la v1.3 (paramètre `jeu_V` = −0,15 mm, soit 0,15 mm de plus que la prise par côté), avec chanfrein d'entrée. Fenêtres Ø3,3 et logements des optiques CMS.
- **Clipsage sur tout le pourtour** : crans à 45° continus sur les quatre parois du capot (interrompus seulement dans les coins), qui s'engagent de 0,3 mm dans les gorges du fond. Le fond ne bascule plus quand on appuie sur un côté. Pour ouvrir, tenir le capot et tirer sur le V.
- **USB-C** : **fenêtre fermée** dans la paroi gauche (9,2 × 3,6 mm), entièrement dans le capot, plus un **lamage extérieur de 12,8 × 6,75 mm sur 1,1 mm** de profondeur. Le surmoulage de la fiche s'y enfonce et la fiche atteint sa pleine insertion malgré la paroi. Le PCB s'insère par l'arrière sans gêne, puisque la prise reste à l'intérieur.
- Analyse d'interférences dans Fusion : aucune collision entre le PCB, le capot et le fond. Les seuls chevauchements signalés sont internes au modèle 3D de l'USB-C.
