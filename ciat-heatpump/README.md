# ciat-heatpump

Zigbee control and monitoring of a CIAT GeoCIAT Power 50HT heat pump, through its regulation board (`O09105-1-F`).

**Status:** exploration. Nothing is connected to the heat pump yet.

## Rules

- The heat pump heats the house: every step must be reversible.
- Listen only. Never transmit on the board's ports.
- No vendor cloud, app or gateway.

## Target design

One extension card inside the cabinet, held by pins soldered to its edge and screwed into J11 and J8:

- XIAO ESP32C6, with a u.FL antenna lead routed out of the metal cabinet
- normally closed relay on J11 1-2, so a dead card leaves the heating running
- isolated RS485 receiver, transmit not connected (only if the visit finds a useful signal on J8 or J9)

Home Assistant holds the comfort and eco targets for the whole house and opens the relay when the target is reached.

## What is known

| Item | Source |
|---|---|
| J11 1-2 closed = normal, open = stops what `P13` selects (`PAC`, `APPOINT` or both). Not active in absence mode | Manual, 5.6.1 |
| Contact must suit 10 mA at 24 V | Manual, 5.6.1 |
| Regulation board is 292 × 200 mm | Manual, 2.3.4 |
| About 130 × 115 mm of free metal plate beside J11 and J8, first cable clip at about 25 mm | Scaled from a photo, **to measure** |
| 3 minute minimum compressor stop | Manual, 8.3 |
| J8 1-2 is for loading the software ("Chargement du programme") | Manual, 14 |
| J9 is the port for CIAT's add-on card ("Carte additionnelle"), used by the 2-zone kit | Manual, 9.6 and 14 |
| Accessory terminals 1-3 are live, neutral and earth, fed by the board through J6 | Unit schematic |
| J8 and J9 look like RS485 (8-pin chips, surge protection, jumper `W2`) | Board photos, **unconfirmed** |

Manual: [CIAT N 15.18 B](https://www.prosynergie.fr/media/fichier/FICHIER_LIE_A_1674.pdf) (French).

## Open questions

Answered by the [cabinet visit](visit-checklist.md):

- Do J8 and J9 share the same bus, and does it carry a signal?
- Exact pin spacing and room for the card
- `P11` and `P13` values, and whether opening J11 1-2 really stops the compressor
- 5 V supply: a small DIN rail unit on the accessory terminals 1-3, or an external USB charger. Not the board's own low voltage, whose spare capacity is unknown
