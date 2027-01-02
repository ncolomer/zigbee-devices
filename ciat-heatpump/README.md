# ciat-heatpump

Zigbee control and monitoring of a CIAT GeoCIAT Power 50HT heat pump, through its regulation board (`O09105-1-F`).

**Status:** exploration. Nothing is connected to the heat pump or the thermostat yet.

## Rules

- The heat pump heats the house: every step must be reversible.
- The house must stay at 19 °C or above (pets), including when nobody is home.
- Listen only. Never transmit on the board's ports.
- No vendor cloud, app or gateway.

## Current direction: a module inside the thermostat

No contact input of the heat pump selects `eco` or `comfort` (see below), but the thermostat itself does. A module in its battery bay would turn the knob electronically and read the screen to check the result. The thermostat stays in charge and the change is reversible: put the cells back.

- [hardware/](hardware/README.md): the board, drawn and checked, not ordered
- [lcd-capture-test/](lcd-capture-test/): bench test of the screen capture

## Earlier design: a card in the heat pump cabinet

The wireless CIAT thermostat stays in charge: it keeps the target temperatures, the room measurement and the schedule. Home Assistant only overrides the mode.

| Mode in Home Assistant | Card action | Status |
|---|---|---|
| `thermostat` (default) | Contact closed: the thermostat decides, as if no card were fitted | Documented input |
| `frost_protection` | Contact open: absence mode, room target `P170` (15 °C on this unit) | Documented input, but 15 °C is the highest `P170` allows: too cold for normal use here |
| `eco`, `comfort` | None: no contact input selects them | Needs a data port (J9?) or the radio |

So the lowest useful mode is `eco`, which no contact input offers. The project depends on finding a usable data port.

The contact can only lower the heating. If the thermostat itself is set to absence, closing the contact does not bring comfort back.

One extension card inside the cabinet, held by pins soldered to its edge and screwed into J11 and J8:

- XIAO ESP32C6, with a u.FL antenna lead routed out of the metal cabinet
- relay on J11 2-3 (`P15` = `ABSENCE`), wired so that an unpowered card means `thermostat`
- changeover relay contact with a solder jumper, because the two manuals disagree on the polarity
- J11 1-2 (load shedding) stays bridged
- isolated RS485 receiver, transmit not connected (only if the visit finds a useful signal on J8 or J9)

The names follow the French fil pilote orders, as in Zigbee2MQTT's [`pilot_wire_mode`](https://www.zigbee2mqtt.io/devices/SIN-4-FP-21.html). The wiring does not: fil pilote is a 230 V signal and must never be connected to J11.

## What is known

| Item | Source |
|---|---|
| This unit only heats: no cooling, no domestic hot water, so J11 2-3 is free for `ABSENCE` | Owner |
| Settings read on the thermostat: `P07` `RADIATEUR`, `P11` `NON`, `P13` `PAC`, `P15` `NON UTILISEE`, `P99` `OUI`, `P170` 15 °C (range 8-15), `P450` V05.00 | Photos, 2026-12-30 |
| `P460` (add-on card version) is not listed, which fits with no add-on card on J9 | Photos, 2026-12-30 |
| All 20 stored alarms are about the wireless outdoor sensor (`LIAISON SONDE EXT`, `SONDE EXTERIEURE`). While its signal is lost, the board assumes 0 °C outside | Photos, 2026-12-30, and manual, 13 |
| J11 2-3 with `P15` = `ABSENCE`: closed = the thermostat decides, open = absence mode | Manual, 5.6.2. The [user manual](https://ciat-nl-prod.azurewebsites.net/cache/1/products/n1089e_homeconnect.pdf), 7.3, says closed = absence |
| `P16` (ECO signal) is sent by the heat pump to CIAT fan coils, it is not an eco input | Manual, 5.3, and [CIAT HomeConnect page](http://www.ciat.com/rubrique/index/fra-habitat-individuel-Nos-produits-regulation-HOMECONNECT/3522) |
| J11 1-2 closed = normal, open = stops what `P13` selects (`PAC`, `APPOINT` or both). Not active in absence mode | Manual, 5.6.1 |
| Contact must suit 10 mA at 24 V | Manual, 5.6.1 |
| Regulation board is 292 × 200 mm | Manual, 2.3.4 |
| About 130 × 115 mm of free metal plate beside J11 and J8, first cable clip at about 25 mm | Scaled from a photo, **to measure** |
| 3 minute minimum compressor stop | Manual, 8.3 |
| J8 1-2 is for loading the software ("Chargement du programme") | Manual, 14 |
| J9 is the port for CIAT's add-on card ("Carte additionnelle"), used by the 2-zone kit | Manual, 9.6 and 14 |
| Accessory terminals 1-3 are live, neutral and earth, fed by the board through J6 | Unit schematic |
| J8 and J9 look like RS485 (8-pin chips, surge protection, jumper `W2`) | Board photos, **unconfirmed** |
| J9 has 4 pins (pin 1 marked on the left), J10 has 3, all at about 2.5 mm. J9 is an open header with a locking tab, J10 is shrouded (JST XH style) | Board photos |
| J9 or J10 may supply power: a part marked 24 V, probably a resettable fuse, sits beside them | Board photos, **unconfirmed** |

Manual: [CIAT N 15.18 B](https://www.prosynergie.fr/media/fichier/FICHIER_LIE_A_1674.pdf) (French).

## Open questions

Answered by [visit 1](visit-1-checklist.md) (photos and measurements, breaker off) and [visit 2](visit-2-checklist.md) (listening, needs the USB-RS485 adapter), both in French:

- Do J8 and J9 share the same bus, and does it carry a signal?
- Exact pin spacing and room for the card
- Polarity of J11 2-3, and what the thermostat shows while the contact forces absence mode
- 5 V supply: a small DIN rail unit on the accessory terminals 1-3, or an external USB charger. Not the board's own low voltage, whose spare capacity is unknown
