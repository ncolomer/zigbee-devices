# Cabinet visit checklist

Goal: open the cabinet once, bring back everything needed to design the card, leave everything as it was. Allow about 2 hours, on a mild day, with any other heat source ready.

**The cabinet contains 400 V.** Everything inside is done with the breaker off. Live readings are taken outside, on wires led out of the closed cabinet.

## Bring

- [ ] Isolated USB-RS485 adapter, its 120 Ω termination **off**
- [ ] Laptop on battery, charger unplugged, `listen.py --help` already run once
- [ ] Multimeter, calipers or ruler, small flat screwdriver, phone
- [ ] 8 insulated wires of about 1 m (0.5 mm²), with labels: J7-1 to J7-3, J8-1 to J8-3, J11-2, J11-3
- [ ] 3 female jumper wires (Dupont, 2.54 mm) for J9, extended to about 1 m, labelled J9-1 to J9-3
- [ ] Lever connectors: one separate connector per wire, plus one 2-way
- [ ] Tape and cable ties

## 1. On the remote, before opening (photo of each screen)

- [ ] `P07`, `P11`, `P13`, `P15`, `P99`, `P170`, `P450`, `P460`
- [ ] Current mode (eco, comfort or programme) and target temperatures
- [ ] Alarm memory

## 2. Breaker off

1. Stop the heat pump on the remote, wait for the compressor to stop, then switch the breaker off. Do not switch it on and off repeatedly: timed power cycles start the radio pairing sequence.
2. Open the cabinet, check with the multimeter that no voltage remains on the supply terminals, wait 5 minutes.

### Photos, before touching anything

- [ ] Whole cabinet, straight from the front
- [ ] J7 to J13 from the front, with a ruler in the picture
- [ ] J7, J8 and J11 from the side, showing the wire entries
- [ ] J9 and J10 from above, with a ruler
- [ ] The chips beside J9 and `W2`, close enough to read the markings
- [ ] `W2`: which two of its three pins are bridged
- [ ] J11: is a jumper fitted on 1-2? on 2-3?
- [ ] J33, J45 and J46: any wires?
- [ ] Accessory terminals and the free rail beside them
- [ ] Cabinet walls and cable entries, for the antenna lead

### Measurements

| Measurement | Value (mm) |
|---|---|
| J11, first to last screw | |
| J11 last screw to J8 first screw | |
| Wire entry: width × height | |
| Wire entry height above the metal plate | |
| Board edge to first cable clip | |
| Free plate beside J11/J8: width × height | |
| Metal plate to closed cover | |
| J9, first to last pin | |
| Free length of rail beside the accessory terminals | |

### Multimeter in continuity mode

| Check | Result |
|---|---|
| J8-1, J8-2, J8-3 to each pin of J9 | |
| J8-1, J8-2, J8-3 to each pin of J7 | |
| J8-3 and each pin of J9 to earth | |

### Wires

3. Connect J7, J8 and J9 wires, and J11-2 and J11-3. Leave the J11 1-2 jumper in place. On J9, check that no bare metal is exposed.
4. Lead the wires out away from the power cables and tie them. Each free end goes in its own connector. If 2-3 had a jumper, join J11-2 and J11-3 in the 2-way connector.
5. Close the cabinet.

## 3. Breaker on, voltages

Start the heat pump. The remote can show "Défaut sonde extérieure" for up to 30 minutes. This is normal with the wireless sensor.

For J7, J8 and J9, measure outside the cabinet, in DC then AC:

| Port | 1-earth | 2-earth | 3-earth | 1-2 | 1-3 | 2-3 |
|---|---|---|---|---|---|---|
| J7 | | | | | | |
| J8 | | | | | | |
| J9 | | | | | | |

- **More than 25 V to earth on any wire except a steady 24 V DC supply:** breaker off, stop there.
- **A pair with more than 5 V DC:** one of the two wires is a supply. Keep it isolated and never connect it to the adapter.
- **A data pair** shows less than 5 V between its two wires. Only such a pair may go to the adapter.

## 4. Listen

J8 first (J8-1 to A, J8-2 to B), then the data pair of J9. Two wires only.

```bash
uv run ciat-heatpump/tools/listen.py scan /dev/cu.usbserial-XXXX
```

A scan takes about 5 minutes. If it is silent, swap A and B and scan again. If a setting stands out, record 20 minutes with it:

```bash
uv run ciat-heatpump/tools/listen.py record /dev/cu.usbserial-XXXX --baud 9600 --parity N --seconds 1200
```

While recording, note the time of each action on the remote: eco, comfort, target changed by 0.5 °C and back, parameters opened. Note compressor starts too.

Silence everywhere is also a result: the card then only needs the relay.

## 5. Frost mode test (optional, only if agreed beforehand)

This changes a setting on the running heat pump. It shows the real polarity of J11 2-3.

1. Join J11-2 and J11-3. Set `P15` to `ABSENCE`, then `P99` back to `OUI`.
2. Does the remote still control eco and comfort? Photo.
3. Separate the two wires. What does the remote show? Can its mode still be changed? Photo.
4. Join them again. Does the previous mode come back by itself?
5. Set `P15` back to its first value, then `P99` to `OUI`.

If the result is reversed (joined = absence), note it: the card supports both.

## 6. Put everything back

1. Stop the heat pump, breaker off, open, check for no voltage.
2. Remove all added wires. Compare J11 and `W2` jumpers with the photos.
3. Close, breaker on, start the heat pump.
4. Check: `P15` as in step 1, `P99` = `OUI`, same mode and targets, compressor starts, no alarm, outdoor temperature back within 30 minutes.
