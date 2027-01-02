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

## Result (2027-01-01, ESP32-C6FH4 rev 0.2)

No error over two passes of 5 × 107,400 writes, with strobes down to 60 ns and one write per microsecond in bursts.

- The data is read on the rising edge of the strobe with `PARLIO_SAMPLE_EDGE_NEG`; `POS` reads on the falling edge.
- The first write after the capture starts is not recorded.
- The last one or two writes reach memory only when the next write comes.
