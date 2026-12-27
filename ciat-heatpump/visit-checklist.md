# Cabinet visit checklist

One visit, on a mild day. Goal: measure, listen, leave everything as it was.

**The cabinet contains 400 V.** Everything inside is done with the breaker off. Live readings are taken outside, on wires led out of the closed cabinet.

## Bring

- Isolated USB-RS485 adapter, its 120 Ω termination **off**
- Laptop on battery, charger unplugged
- Multimeter, calipers, small flat screwdriver
- 3 insulated wires of about 1 m (0.5 mm²), marked 1, 2 and 3, plus a 3-way lever connector block

## 1. On the thermostat (read, change nothing)

| Parameter | Meaning | Value |
|---|---|---|
| `P11` | Backup heater type | |
| `P13` | What load shedding stops | |
| `P15` | Use of J11 2-3 | |
| `P450` | Board software version | |
| `P460` | Add-on card version | |

## 2. Breaker off

1. Stop the heat pump on the thermostat, wait for the compressor to stop, then switch the breaker off. Do not switch it on and off repeatedly: timed power cycles start the radio pairing sequence.
2. Check with the multimeter that no voltage remains on the supply terminals. Wait 5 minutes.
3. Take a photo of J11, J8 and J7 before touching anything.
4. Note whether a jumper is fitted on J11 1-2, and on `W2`.
5. Note any wires on J33, J45 and J46 (backup heater outputs).
6. Take a close photo of J9 and J10 with a ruler, and count the pins.
7. With the multimeter in continuity mode, check whether J8-1 and J8-2 connect to pins of J9.

| Measurement | Value (mm) |
|---|---|
| Spacing between two J11 screws | |
| Last J11 screw to first J8 screw | |
| Wire entry: width × height | |
| Wire entry height above the metal plate | |
| Board edge to first cable clip | |
| Metal plate to closed cover | |
| J9 pin spacing | |

8. Screw wires 1, 2 and 3 into J8 pins 1, 2 and 3. Lead them out away from the power cables, free ends separated in the lever block.
9. Close the cabinet.

## 3. Breaker on, voltages

The thermostat can show "Défaut sonde extérieure" for up to 30 minutes. This is normal with the wireless sensor.

Measure on the lever block, outside the cabinet:

| Between | AC | DC |
|---|---|---|
| each wire and earth | | |
| 1 and 2 | | |
| 1 and 3 | | |
| 2 and 3 | | |

**Stop here, breaker off, if** any wire shows more than 25 V to earth, or if 1-2 shows more than 5 V. J8 is then not a plain RS485 port and the adapter must not be connected.

## 4. Listen

Connect only two wires: J8-1 to A and J8-2 to B. Leave J8-3 unconnected.

```bash
uv run ciat-heatpump/tools/listen.py scan /dev/cu.usbserial-XXXX
```

If a setting stands out, record 20 minutes with it:

```bash
uv run ciat-heatpump/tools/listen.py record /dev/cu.usbserial-XXXX --baud 9600 --parity N --seconds 1200
```

While recording, note the time of each action: compressor start, target changed by 0.5 °C and back, reading parameters opened on the thermostat.

If the scan stays silent, swap A and B and scan once more. Silence is also a result: J8 may only wake up for a software update. J9 would then need its own plug and a second visit.

## 5. Put everything back

1. Breaker off, check for no voltage.
2. Remove the three wires from J8. Check that the J11 1-2 and `W2` jumpers are as photographed.
3. Close, breaker on, start the heat pump.
4. Check that the compressor starts, the thermostat shows no alarm, and the outdoor temperature is back within 30 minutes.

The load shedding test on J11 waits for the card.
