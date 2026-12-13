"""Projet 1 : tête Optolink - module ESP-12S + USB-C (alimentation 5 V) + régulateur 3,3 V. Source unique du schéma et du PCB.
Montage minimal : le module ESP-12S intègre ses résistances de rappel ; flash par adaptateur USB-série sur J2."""
import os
R0603 = "Resistor_SMD:R_0603_1608Metric"
C0805 = "Capacitor_SMD:C_0805_2012Metric"
LED0805 = "LED_SMD:LED_0805_2012Metric"
LED1206 = "LED_SMD:LED_1206_3216Metric"
NC = None
PROJLIB = {"Optolink": os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Optolink.kicad_sym")}
# ref, lib_id, value, footprint, lcsc, (x,y) schéma, {pin: net}, options
PARTS = [
 # --- Alimentation : USB-C 6 broches 100 % CMS (alimentation seule) -> régulateur 3,3 V
 ("J1", "Connector:USB_C_Receptacle_PowerOnly_6P", "USB-C 6P (GCT USB4135-GF-A)", "Connector_USB:USB_C_Receptacle_GCT_USB4135-GF-A_6P_TopMnt_Horizontal", "C5438410", (40, 80),
   {"A9": "VBUS", "B9": "VBUS", "A12": "GND", "B12": "GND", "S1": "GND", "A5": "CC1", "B5": "CC2"}),
 ("R1", "Device:R", "5.1k", R0603, "C23186", (75, 75), {"1": "CC1", "2": "GND"}),
 ("R2", "Device:R", "5.1k", R0603, "C23186", (85, 75), {"1": "CC2", "2": "GND"}),
 ("U2", "Regulator_Linear:ME6211C33M5", "ME6211C33M5G", "Package_TO_SOT_SMD:SOT-23-5", "C82942", (60, 130), {"1": "VBUS", "3": "VBUS", "2": "GND", "5": "+3V3", "4": NC}),
 ("C1", "Device:C", "10u", C0805, "C15850", (35, 135), {"1": "VBUS", "2": "GND"}),
 ("C2", "Device:C", "10u", C0805, "C15850", (95, 135), {"1": "+3V3", "2": "GND"}),
 # --- ESP-12S
 ("U1", "Optolink:ESP-12S", "ESP-12S", "Optolink:ESP-12S", "C82898", (190, 85),
   {"8": "+3V3", "9": "GND", "3": "+3V3", "1": NC, "12": "GPIO0", "11": "GPIO2", "10": "GPIO15",
    "16": "OPT_TX", "15": "OPT_RX", "5": "LED_G", "6": "LED_R", "2": NC, "4": NC, "7": NC, "13": NC, "14": NC}),
 ("R7", "Device:R", "10k (DNP)", R0603, "C25804", (245, 50), {"1": "GPIO15", "2": "GND"}, {"dnp": True}),
 ("R8", "Device:R", "10k (DNP)", R0603, "C25804", (255, 50), {"1": "+3V3", "2": "GPIO2"}, {"dnp": True}),
 ("J2", "Connector_Generic:Conn_01x05", "FLASH (DNP)", "Connector_PinHeader_2.54mm:PinHeader_1x05_P2.54mm_Vertical", None, (150, 160),
   {"1": "GPIO0", "2": "GND", "3": "+3V3", "4": "OPT_TX", "5": "OPT_RX"}, {"dnp": True}),
 # --- Optolink : émission IR sur TX (LED allumée quand TX = 0)
 ("R3", "Device:R", "220", R0603, "C22962", (230, 175), {"1": "+3V3", "2": "IR_A"}),
 ("D1", "Device:LED", "IR26-21C/L110", LED1206, "C73929", (245, 190), {"2": "IR_A", "1": "OPT_TX"}),
 # --- Optolink : réception sur RX (RX = 0 quand le PT reçoit)
 ("R4", "Device:R", "10k", R0603, "C25804", (290, 175), {"1": "+3V3", "2": "OPT_RX"}),
 ("Q1", "Device:Q_Photo_NPN", "PT11-21C/L41", LED1206, "C16746", (305, 195), {"1": "OPT_RX", "2": "GND"}),
 # --- LED d'état (recopie)
 ("R5", "Device:R", "150", R0603, "C22808", (350, 60), {"1": "LED_G", "2": "LED_G_A"}),
 ("D2", "Device:LED", "Verte (KT-0805G)", LED0805, "C2297", (365, 75), {"2": "LED_G_A", "1": "GND"}),
 ("R6", "Device:R", "470", R0603, "C23179", (350, 110), {"1": "LED_R", "2": "LED_R_A"}),
 ("D3", "Device:LED", "Rouge (NCD0805R1)", LED0805, "C84256", (365, 125), {"2": "LED_R_A", "1": "GND"}),
]
POWER_NETS = {"GND": "power:GND", "+3V3": "power:+3V3", "VBUS": "power:VBUS"}
FLAGS = [("VBUS", (100, 60)), ("GND", (110, 60))]
TEXTS = [
 ("Alimentation : USB-C 5 V (alimentation seule, connecteur 100 % CMS) -> ME6211 3,3 V", (20, 50)), ("ESP-12S (ESP8266) : rappels EN/RST/GPIO0/GPIO2/GPIO15 intégrés au module\nR7/R8 non montées (sécurité si un module n'en avait pas)", (130, 25)),
 ("Flash : relier J2-1 (GPIO0) à J2-2 (GND), brancher l'adaptateur USB-série 3,3 V (TX->4, RX->5), flasher, puis OTA.\nNe pas alimenter par J2 et l'USB-C en même temps.", (120, 150)),
 ("Optolink émission : TX (GPIO1)\nLED IR allumée quand TX = 0", (215, 160)),
 ("Optolink réception : RX (GPIO3)\nRX = 0 quand le PT reçoit de la lumière", (275, 160)),
 ("Recopie des LED de la régulation\nD5 = GPIO14 verte, D6 = GPIO12 rouge (actif haut)", (330, 40)),
 ("Faces du PCB : D1 (LED IR) et Q1 (phototransistor) sur la face ARRIÈRE (côté chaudière), en face des LED d'état D3 / D2.\nESPHome : uart tx_pin GPIO1, rx_pin GPIO3, 4800 bauds 8E2 ; logger baud_rate 0.", (20, 270)),
]
BOTTOM = {"D1", "Q1"}
