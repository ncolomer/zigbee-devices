# Garage Water

Mains-powered Zigbee **router** for a garage water console. Drop-in replacement for a
ptvo.info `garage.water` firmware, reimplemented on a Seeed XIAO ESP32-C6 with a
[carrier PCB](../hardware/README.md). It selects the water source with a relay and totals two water meters.

## Hardware

- **Board**: Seeed Studio XIAO ESP32C6 + [carrier PCB](../hardware/README.md) (same pins as the former Grove Shield)
- **Power**: mains via USB-C (no battery) — always awake, no deep sleep
- **Relay**: 3.3V-piloted module (3 V coil, e.g. JQC3F-03VDC) with the trigger jumper on **High**: energized on HIGH

### Pin Connections

| Function            | Pin  | GPIO   | Notes                                              |
|---------------------|------|--------|----------------------------------------------------|
| Relay control       | D4   | 22     | ON/grid = HIGH (energized), OFF/tank = LOW         |
| Water meter 1 pulse | D1   | 1      | internal + 4.7 kΩ carrier pull-up, CHANGE interrupt, counts first LOW, 500 ms HIGH to re-arm|
| Water meter 2 pulse | D2   | 2      | internal + 4.7 kΩ carrier pull-up, CHANGE interrupt, counts first LOW, 500 ms HIGH to re-arm|
| Factory reset       | BOOT | 9      | onboard button, hold 3 s                           |
| Status LED          | —    | 15     | pairing / activity feedback                        |
| Spare               | D0, D7 | 0, 17 | unused                                            |

**Water source / fail-safe:** the relay is de-energized when the pin is LOW. The firmware
drives it LOW first thing in `setup()`, and the tank is wired to the de-energized side, so an
**unpowered device selects the rain tank**. Selecting grid (`ON`) energizes the coil. Relay state is remembered across power loss.

## Behavior

- **Relay (EP1)**: Z2M on/off toggles the water source. `ON` = grid, `OFF` = rain tank.
  State persists to NVS and is restored (driven to the GPIO) on boot; a fresh device
  defaults to tank.
- **Water meters (EP2, EP3)**: each pulse adds `liters_per_pulse` to that meter's
  cumulative volume and reports it over the SE Metering cluster (`currentSummReceived`).
- **Factory reset**: hold BOOT ≥ 3 s to leave the Zigbee network and re-pair. Meter
  totals and relay state (NVS) are preserved; a full wipe is `pio run --target erase`.

## Configuration

All configuration is done over Zigbee2MQTT after pairing:

| Entity                     | Description                                | Default |
|----------------------------|--------------------------------------------|---------|
| `state_relay`              | Water source (ON = grid, OFF = tank)       | tank    |
| `water_volume_meter1/2`    | Cumulative volume (m³, read-only)          | 0       |
| `set_volume_meter1/2`      | Calibrate the cumulative volume (m³)       | —       |
| `liters_per_pulse_meter1/2`| Liters per pulse (1–1000)                  | 10      |

## Storage (NVS)

- Relay state saved on every change.
- Each meter reading saved every 1000 L (1 m³) change, and immediately on a remote
  calibration write.

## Zigbee2MQTT

External converter in `z2m-external-converter/garage-water.mjs`:

1. Copy to `data/external_converters/`
2. Add to `configuration.yaml`:
   ```yaml
   external_converters:
     - garage-water.mjs
   ```
3. Restart Zigbee2MQTT

## Router mode

This firmware runs as a Zigbee **router** (`ZIGBEE_MODE_ZCZR`, `zigbee_zczr.csv`
partitions). Being permanently powered, it repeats the mesh and can parent other end
devices.

## OTA

Not implemented yet. The `zigbee_zczr.csv` partition scheme already provides the dual
OTA app slots, so OTA can be added later without repartitioning.

## Libraries

- `ZigbeeRelaySwitch` — genOnOff relay endpoint (toggle mode, NVS-persisted state)
- `ZigbeeWaterMeter` — SE Metering endpoint plus config cluster `0xFC03` (`set_volume`, `liters_per_pulse`)
- `StatusLed` — async LED blink via FreeRTOS task
- `Debug` — conditional serial logging (debug builds only)
