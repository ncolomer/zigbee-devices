# LCD capture test

Bench test for the thermostat board: checks that a XIAO ESP32C6 can capture every write sent to a parallel LCD,
using the chip's [parallel input](https://docs.espressif.com/projects/esp-idf/en/v5.5.2/esp32c6/api-reference/peripherals/parlio/parlio_rx.html) clocked by the write strobe.

The XIAO plays the LCD writes on its own pins and reads them back, so there is nothing to wire.
**Use a bare XIAO, connected to nothing but USB**: ten of its pins are driven.

```bash
pio run -e debug -t upload -t monitor
```

Each line ends with `OK` when no write was lost, repeated or altered. Not covered: the Zigbee radio running at the
same time, and the real voltage levels of the thermostat.
