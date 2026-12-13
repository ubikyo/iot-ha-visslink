# VissLink

Composant externe [ESPHome](https://esphome.io) pour lire une régulation
**Viessmann Vitotronic** via son interface optique **Optolink**, en protocole
**KW**, et publier les mesures dans Home Assistant.

## Arborescence
- `components/` : composants ESPHome (chargés par `github://ubikyo/visslink`, d'où leur place à la racine).
- `code/` : développement : tests (`code/tests`), exemples ESPHome (`code/examples`), carte Lovelace (`code/lovelace`) et `Makefile` (`make -C code test`, `make -C code compile`…).
- `docs/` : documentation des versions.
- `pcb/` : carte « tête Optolink » ESP-12S (KiCad), fichiers de fabrication JLCPCB / LCSC.
- `cad/` : boîtier imprimé en 3D (Fusion 360, STL, STEP).
