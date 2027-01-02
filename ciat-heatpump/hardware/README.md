# ciat-heatpump: thermostat module

Board that takes the place of the 3 AA cells inside the CIAT wireless thermostat. It carries a Seeed Studio XIAO ESP32C6 and does three things:

- supplies the thermostat with a regulated 4.3 V
- listens to the LCD ribbon, to know what the thermostat shows
- acts on the three lines of the rotary knob, to change the mode

The same board serves the study firmware (record everything) and the final one.

**Status:** rev A, drawn and checked in KiCad. Nothing ordered, built or measured yet.

## Design decisions

**The LCD lines are only listened to.** Each of the 16 lines goes through 1 kΩ into an SN74LVCH16245A whose two direction pins are wired to A→B, so no firmware can drive them. Its bus hold is the only load on a line, 500 µA at most ([datasheet](https://www.ti.com/lit/ds/symlink/sn74lvch16245a.pdf), `II(hold)`). The buffer stays off (R5) until the firmware enables it.

**Any control line can reach any of three fast inputs.** The eight data lines are known from the ribbon order, the roles of the eight control lines are not. Three TMUX1208 selectors (5 Ω, 65 MHz, [datasheet](https://www.ti.com/lit/ds/symlink/tmux1208.pdf)) let the firmware choose, instead of solder jumpers.

**Knob lines go through an expander that starts as inputs.** The TCA6416A powers up with all channels as inputs ([datasheet](https://www.ti.com/lit/ds/symlink/tca6416a.pdf)), so nothing is pressed at boot. Each line has 1 kΩ in series. The PCF8575 used on `garage-console` was rejected: its outputs start high, which the thermostat reads as a press.

**4.3 V, with a switch.** The TLV759P gives 0.55 V × (1 + 68k/10k) = 4.29 V ([datasheet](https://www.ti.com/lit/ds/symlink/tlv759p.pdf)), close to the 4.3 V measured on the cells in place. SW1 acts on the regulator enable and cuts the thermostat only. **Never fit this board together with AA cells.**

**4 layers.** A full ground plane and a full 3.3 V plane leave the two outer layers to the signals. A 2-layer version could not be routed in this outline.

**XIAO soldered flat, by hand.** Its back pads GPIO6 and GPIO7 (I²C) are soldered from below, through one plated hole per pad.

## Files

| Path | Contents |
|---|---|
| `ciat-thermostat.kicad_pro`, `.kicad_sch`, `.kicad_pcb` | KiCad 10 project |
| `ciat_thermostat.kicad_sym`, `ciat_thermostat.pretty/` | Project symbols and footprints (XIAO, battery contact tabs) |

Board: 43.8 × 40.1 × 0.8 mm, 4 layers, parts on one side. The outline and the connector positions follow the 3D-printed case.

## Limits

| Item | Value | Source |
|---|---|---|
| Input | 5 V through the XIAO USB-C port, 1 A charger | Estimated peak 0.5 A, not measured |
| Regulator input | 1.5 to 6.0 V, output 1 A | TLV759P datasheet |
| Logic | 3.3 V. Knob and LCD levels are believed to be 3.3 V | **To measure** |
| I²C address | `0x20` | `ADDR` to ground |

## Pin map

The order follows the routing, the firmware maps it back.

| XIAO | Net | XIAO | Net |
|---|---|---|---|
| D0 / GPIO0 | LD2 | D6 / GPIO16 | LD0 (470 Ω, boot log output) |
| D1 / GPIO1 | LD6 | D7 / GPIO17 | OUT_A |
| D2 / GPIO2 | OUT_C | D8 / GPIO19 | LD3 |
| D3 / GPIO21 | LD7 | D9 / GPIO20 | LD1 |
| D4 / GPIO22 | LD5 | D10 / GPIO18 | LD4 |
| D5 / GPIO23 | OUT_B | GPIO6, GPIO7 (back) | SDA, SCL |

Ribbon contacts, read from photos: 1 backlight, 2-3 supply, 4-9 = C1-C6, 10-17 = LD0-LD7, 18-19 = C7-C8, 20 ground or other.

| Select value | OUT_A (U3) | OUT_B (U4) | OUT_C (U5) |
|---|---|---|---|
| 0 | C4 | C3 | C6 |
| 1 | C3 | C1 | C2 |
| 2 | C1 | C4 | C1 |
| 3 | C7 | C7 | C4 |
| 4 | C6 | C6 | C5 |
| 5 | C8 | C5 | C3 |
| 6 | C5 | C2 | C8 |
| 7 | C2 | C8 | C7 |

| Expander port | Net | Expander port | Net |
|---|---|---|---|
| P00 | BUF_OE_N (low = listen) | P11 | SB0 |
| P01 | SA2 | P12 | SA1 |
| P02 | SB1 | P13 | V43_SENSE |
| P03 | SC0 | P14 | KNOB_PRESS |
| P04 | SB2 | P15 | SA0 |
| P05 | SC1 | P16 | KNOB_RIGHT |
| P06 | SC2 | P17 | KNOB_LEFT |
| P07, P10 | not connected | | |

J2, knob: 1 left (yellow), 2 right (orange), 3 press (white). The lines idle low: drive one high to act, then return it to input.

## Before plugging it into the thermostat

1. Board alone on USB: SW1 off, 0 V between `+4.3V` and `-`. SW1 on, 4.2 to 4.4 V, with the right polarity.
2. Thermostat open, on its cells: measure ribbon contacts 1, 2, 3 and 20, and the three knob lines. Stop if a knob or LCD signal goes above 3.6 V.
3. Close JP1 only if contact 20 is proven to be ground.
4. Remove the AA cells, then fit the board.

## Ordering

Not ready to order: the flex that splits the LCD ribbon is not designed yet, and the points above are still to be measured. Run `scripts/fab-gate.sh` (KiCad closed) before exporting. U1 is not assembled by the factory. Check that the chosen assembly tier accepts 4 layers at 0.8 mm.
