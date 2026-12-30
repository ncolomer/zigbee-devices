# Garage Water carrier PCB

Carries a XIAO ESP32C6 on two 1×7 sockets, with the USB port at the edge marked `USB`. Powered over USB-C.

| Connector | Pins                             | XIAO pin                 |
|-----------|----------------------------------|--------------------------|
| J1        | M1, GND, M2, GND (reed switches) | M1 → D1, M2 → D2         |
| J3        | 3V3, GND, IN (relay module)      | IN → D4                  |

## Design limits

| Item | Limit | On this board |
|------|-------|---------------|
| Meter input LOW | ≤ 0.825 V (0.25 × VDD) [1] | 0.63 V with the reed closed (1 kΩ against 4.7 kΩ ∥ 45 kΩ internal pull-up) |
| Meter input HIGH | ≥ 2.475 V (0.75 × VDD) [1] | 3.3 V with the reed open |
| Meter and relay pins | must not be strapping pins: GPIO4, 5, 8, 9, 15 [1] | GPIO1, 2 and 22 |
| 3V3 supply | 1 A, SGM6029C regulator with ≥ 2.3 V in [2][3] | about 0.43 A peak: 305 mA Zigbee TX at 20 dBm [1] + about 120 mA relay coil (estimate) |
| GPIO source current | 20 mA default drive, 40 mA typical at maximum drive [1] | about 1.9 mA into the relay module (R5 = 100 Ω) |

**Relay module:** no manufacturer datasheet was found for the BESTEP JQC3F-03VDC-C board. The
current comes from a [traced schematic of a similar module](https://k6jca.blogspot.com/2022/05/schematic-amazon-relay-module-1-channel.html):
IN feeds the optocoupler LED and 1 kΩ to GND with the jumper on High, so (3.3 V − 1.2 V) / (1 kΩ + R5).
Bench test on a spare module at 3.3 V: it switches the same with and without 100 Ω in series with IN.
Currents not measured.

**J1 footprint:** drawn from the [Kefa KF141R-2.54 datasheet](https://www.lcsc.com/datasheet/lcsc_datasheet_2303171000_Cixi-Kefa-Elec-KF141R-2-54-4P_C475126.pdf) (LCSC C475126).

## Ordering

Run `scripts/fab-gate.sh` first if the copper changed. On JLCPCB, upload the three files from `fab_export/`:
the gerbers zip, then with PCB Assembly on (Economic, top side) the BOM and the CPL.

Options used: 2 layers, 1.6 mm, lead-free HASL, 5 boards, 2 assembled. All 17 parts are placed by JLCPCB.

Check the Component Placements preview before paying: J1 and J3 must open towards the board edge.
`jlcpcb-cpl-corrections.json` holds the rotations confirmed there.

## Case

One PETG piece in `case/`, printed flat without supports. The `RST` and `BOOT` tabs in the lid press the XIAO's
buttons. Each tab takes two pieces of 1.75 mm filament:

| Hole | Filament | Length | Below the lid |
|------|----------|--------|---------------|
| Nearest the USB side | black, glued in, presses the button | 6.4 mm | 4 mm (0.2 mm above the button) |
| Other one | transparent, light pipe for the LED | 5.9 mm | 3.5 mm |

Both end flush with the top of the tab.

Wire J1 with the lid open: its push buttons are under the lid. Pass the wires (stripped 11 mm) through the slot first.
The relay plug (J3) fits through its opening with the lid closed.

Left LED: charge. Right LED: status. Hinge, lid and tabs work on a test print; the fit around the board is not
tested yet.

[1]: https://documentation.espressif.com/esp32-c6_datasheet_en.pdf "ESP32-C6 datasheet v1.6"
[2]: https://files.seeedstudio.com/wiki/SeeedStudio-XIAO-ESP32C6/XIAO-ESP32-C6_v1.0_SCH_PDF_24028.pdf "XIAO ESP32C6 schematic v1.0"
[3]: https://www.sg-micro.com/rect/assets/3323f5dc-718f-4b81-b820-398ddb702989/SGM6029.pdf "SGM6029 datasheet"

Sources: [ESP32-C6 datasheet v1.6][1] (pin notes, tables 5-4 and 5-9), [XIAO ESP32C6 schematic v1.0][2], [SGM6029 datasheet][3].
