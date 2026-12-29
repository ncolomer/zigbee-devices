# Agent Guidelines for Zigbee Firmware Development

## Quick Reference

**Target Hardware:** Seeed Studio XIAO ESP32C6
**Build Tool:** PlatformIO (pio)
**Framework:** Arduino 3
**Platform:** https://github.com/pioarduino/platform-espressif32
**Board:** `seeed_xiao_esp32c6`
**PCB Design:** KiCad 10, edited exclusively via the Copperpour MCP server

**Key Rules:**
- Keep code simple, not defensive (DIY philosophy)
- Keep documentation concise and minimal
- Comments only where they add value
- Battery devices: deep sleep mandatory
- All firmwares: OTA support required
- Devices join Zigbee2MQTT network (external converters needed)
- **Test all changes**: Always run `pio run` after code or config changes

## Repository Context

This repository contains **Zigbee firmware projects** targeting the **Seeed Studio XIAO ESP32C6** module. All projects use PlatformIO (pio) as the build tool and for firmware uploads.

## Build System & Framework

- **Build Tool**: PlatformIO (pio)
- **Framework**: Arduino 3
- **Platform**: Use the pioarduino platform: `https://github.com/pioarduino/platform-espressif32`
- **Board**: `seeed_xiao_esp32c6`

**Note:** Always use the pioarduino platform, not the standard espressif32 platform.

## Essential Documentation

**Always reference these documentation sources for context:**

1. **Seeed Studio XIAO ESP32C6 Zigbee Arduino Guide**: https://wiki.seeedstudio.com/xiao_esp32c6_zigbee_arduino/
2. **Using Cursor to Create Zigbee Projects**: https://wiki.seeedstudio.com/use_cursor_create_zigbee_prj/
3. **Espressif Arduino Zigbee API (high-level)**: https://docs.espressif.com/projects/arduino-esp32/en/latest/zigbee/zigbee.html
4. **Espressif ESP-Zigbee SDK (low-level stack reference)**: https://docs.espressif.com/projects/esp-zigbee-sdk/en/latest/esp32/api-reference/index.html

## Code Examples & Inspiration

**Systematically search and reference examples from these repositories:**

1. **PlatformIO ESP32 Examples**: https://github.com/pioarduino/platform-espressif32/tree/main/examples
   - Look for Zigbee-related examples, deep sleep patterns, and OTA implementations

2. **XIAO ESP32C6 Sketches**: https://github.com/sigmdel/xiao_esp32c6_sketches
   - Contains practical examples for the XIAO ESP32C6 board, including Zigbee implementations

3. **Seeed Studio Platform Boards**: https://github.com/Seeed-Studio/platform-seeedboards
   - Platform definitions and board support for Seeed Studio hardware

4. **Espressif Arduino ESP32**: https://github.com/espressif/arduino-esp32
   - Official Arduino framework for ESP32, includes Zigbee library examples and implementations

Use the **GitHub MCP** to search and fetch code from these repositories. Adapt patterns from official examples when implementing features.

## Code Philosophy

**This is DIY firmware, not commercial-grade code:**

- **Do NOT over-engineer** - Keep code simple and straightforward
- **Do NOT add excessive defensive programming** - Focus on the happy path
- **Handle main edge cases** - Only add error handling that helps with debugging and understanding issues
- **Prioritize clarity** - Code should be easy to read and understand
- **Add helpful debug output** - Use conditional compilation for debug builds to aid troubleshooting
- **No licensing headers** - Do not include license notices or copyright headers in source files

## Documentation & Comments

**Keep documentation concise and minimal:**

- **Markdown documentation** - Keep README files concise, focus on essential information only
- **Code comments** - Add comments only in relevant places where they add value:
  - Explain non-obvious logic or design decisions
  - Document workarounds or platform-specific quirks
  - Clarify complex algorithms or calculations
  - **Do NOT** comment obvious code or repeat what the code already clearly shows

## Power Management Requirements

**For battery-powered firmwares:**

- **Deep sleep is mandatory** - Devices must deep sleep as much as possible to maximize battery life
- **Wake-up strategies**:
  - Use external interrupts for event-driven wake-ups (e.g., sensor pulses, button presses)
  - Use RTC timers only when necessary for periodic tasks
  - Minimize active time - process events quickly and return to sleep
- **RTC memory** - Use `RTC_DATA_ATTR` for variables that need to persist across deep sleep cycles
- **Zigbee sleepy end device mode** - Configure devices as sleepy end devices (ED) to minimize power consumption
- **Optimize Zigbee reporting** - Report periodically rather than on every event to balance power vs. connectivity

## OTA (Over-The-Air) Updates

**All firmwares MUST support OTA updates:**

- Enable OTA functionality in PlatformIO configuration
- Use Zigbee OTA cluster for firmware updates over the Zigbee network
- Ensure OTA updates work reliably even for battery-powered devices
- Test OTA update process during development
- Document OTA update procedure in project README

**OTA Flash Requirements:**
- OTA uses internal flash memory - no external flash IC required
- XIAO ESP32C6 has 4MB internal flash, which is sufficient for OTA with typical firmware sizes
- OTA requires partitioning flash into two application slots (ota_0, ota_1) plus OTA data partition
- The `zigbee.csv` partition scheme supports OTA using internal flash
- If firmware grows very large (>1.5MB), consider using an ESP32 module with 8MB+ flash

## Project Structure

Each project should follow this structure:
```
project-name/
├── firmware/
│   ├── platformio.ini
│   ├── src/
│   │   └── main.cpp
│   └── z2m-external-converter/   # Zigbee2MQTT external converter (if needed)
└── hardware/                     # KiCad schematic/PCB project, if hardware is co-located
    ├── README.md                 # connectors, pins, electrical limits with their sources
    ├── project-name.kicad_pro
    ├── project-name.kicad_sch
    ├── project-name.kicad_pcb
    ├── fp-lib-table              # project-local footprint library table
    ├── sym-lib-table             # project-local symbol library table
    ├── jlcpcb-cpl-corrections.json  # CPL position/rotation fixes, if needed
    ├── 3dmodels/
    ├── datasheets/
    ├── fab_export/               # BOM, positions, gerbers for assembly
    └── case/                     # 3D-printed case: Fusion script, STL, STEP
```

See `garage-console/hardware` for the established reference layout. `contact-sensor` and `water-meter` still use the older flat layout, with `platformio.ini` and `src/` at the project root.

Shared libraries live in `libraries/` at the repo root and are referenced via `lib_extra_dirs = ../../libraries` in each project's `platformio.ini`.

## PlatformIO Configuration Guidelines

- Use `default_envs = debug` for development
- Create separate `debug` and `release` environments
- In `release` builds: disable serial output, optimize for size and power
- In `debug` builds: enable serial logging, USB CDC, and debug macros
- Always set `ZIGBEE_MODE_ED` flag for end device mode
- Configure appropriate partition schemes for OTA support

## Zigbee Implementation Guidelines

- Use the official ESP32 Zigbee library from the Arduino framework
- Follow patterns from official Zigbee examples
- Configure devices as **End Devices (ED)** for battery-powered applications
- Use appropriate Zigbee clusters for sensor/actuator types:
  - Analog Input for numeric sensors
  - Binary Input/Output for switches
  - Flow Sensor for water/flow meters
  - Temperature/Humidity sensors as appropriate
- Set power source attributes correctly (battery vs. mains)
- Configure reporting intervals appropriately for battery life

## Zigbee2MQTT Integration

**Network Context:**
- Custom firmwares will join a Zigbee network managed by **Zigbee2MQTT**
- Devices must be compatible with Zigbee2MQTT's discovery and management

**External Converters:**
- Zigbee messages from custom devices will require **external converters** for proper interpretation
- External converters documentation: https://www.zigbee2mqtt.io/advanced/more/external_converters.html
- Converters map Zigbee cluster attributes to MQTT topics and Home Assistant entities

**Converter Development:**
- Reference existing converters for patterns and structure: https://github.com/Koenkk/zigbee-herdsman-converters/tree/master/src/devices
- Study similar device types to understand:
  - Cluster usage patterns
  - Attribute reporting configurations
  - Device type definitions
  - Expose patterns for Home Assistant integration
- When implementing firmware, consider how attributes will be exposed via converters
- Ensure device exposes standard Zigbee clusters that converters can interpret

**ZCL Configure Reporting sentinels — never use as literal intervals:**
- `max: 0xFFFF` means "cancel reporting for this attribute" (ZCL §2.5.7.1.6), not a long interval.
  `zigbee-herdsman` drops it from its own tracking with no error, so reporting silently never
  fires. Use a real value like `65000` instead.
- `max: 0x0000` + `min: 0xFFFF` together mean "revert to default reporting config".

## Debugging & Development

- Use the shared `libraries/Debug/Debug.h` library for debug output:
  - `DEBUG_INIT()` / `DEBUG_END()` — initialize/teardown serial
  - `DEBUG_PRINT(...)` / `DEBUG_PRINTLN(...)` — printf-style logging, compiled out in release builds
- Serial output should only be enabled in debug builds
- Add meaningful debug messages that help understand device behavior
- Include wake-up reason logging in debug builds
- Log Zigbee connection status and sensor updates

## Common Patterns

### Deep Sleep with External Wake-up
```cpp
// Configure external wake-up
esp_sleep_enable_ext1_wakeup(PIN_BITMASK, ESP_EXT1_WAKEUP_ANY_LOW);
esp_deep_sleep_start();
```

### RTC Memory Persistence
```cpp
RTC_DATA_ATTR uint32_t counter = 0;  // Persists across deep sleep
```

### NVS Persistent Storage
```cpp
#include <Preferences.h>
Preferences nvs;

nvs.begin("namespace", false);
uint16_t val = nvs.getUShort("key", defaultValue);
nvs.putUShort("key", val);
nvs.end();
```

## Hardware / PCB Work (KiCad 10 + Copperpour MCP)

Hardware design files live alongside firmware in each project's `hardware/` folder (see `garage-console/hardware` for the established pattern). All PCB projects target **KiCad 10** and are edited through the **Copperpour MCP server** — never a different KiCad version or a bare `kicad-cli`/GUI workflow without it. Explore Copperpour's own tool catalog at runtime (it's self-describing); the notes below are gotchas that aren't obvious from the tool descriptions themselves. When editing `.kicad_pro`/`.kicad_sch`/`.kicad_pcb` files:

- **Close KiCad before editing a schematic; keep the board open in KiCad for board edits.** Schematic tools write the file directly, and a stale KiCad session can later save over it. Board tools work on the open board: save it when done.
- **Never hand-edit KiCad files with text tools.** They're serialized object graphs with UUIDs and cross-references — a text edit can silently corrupt them. Route changes through the Copperpour MCP server (KiCad IPC + validated file editing), not `str_replace`/raw file writes.
- **Prefer project-local library tables** (`fp-lib-table`/`sym-lib-table` inside `hardware/`, as `garage-console` already does) over relying on global KiCad library aliases defined only in this machine's KiCad config — a global alias doesn't travel with the repo and silently breaks the project for anyone else who clones it.
- **Save before running DRC, never in the same batch/call.** DRC reads the saved file from disk; calling it alongside a save can read pre-save state and report stale results.
- **Zone fills go stale after copper edits.** After routing a trace, adding a via, or moving a component near a copper pour, refill zones before trusting DRC output (native `B` / Fill All Zones in KiCad, or Copperpour's `refill_zones` tool) — otherwise clearance violations can be false in either direction (phantom errors against an un-refreshed pour, or a false "clean" result).
- **Fab export gate.** Never export fab files (gerbers, position files, IPC-2581, ODB++) from a board whose zones weren't just refilled: gerbers are plotted from the *stored* fill, and a stale pour once shorted 3V3 to GND on ordered boards. Run `scripts/fab-gate.sh <board.kicad_pcb>` first, which does:
  ```bash
  kicad-cli pcb drc --refill-zones --save-board --severity-error --exit-code-violations -o "$report" "$board"
  ```
  It refills all zones, saves the board, and fails on any DRC error. It rewrites the board file, so KiCad must be closed (the script refuses otherwise). Re-run it after the last copper edit, then export.
- **Fab export hook.** `.claude/settings.json` runs the gate before Copperpour's `export_gerber`, `export_manufacturing_package`, `export_position_file`, `export_ipc2581` and `export_odb`, and blocks the export if it fails (exit code 2 is what blocks a hook; the script's stderr goes back to the agent). Requires `jq` and `kicad-cli` on `PATH`. It only guards agent calls through Copperpour, not exports done by hand in the KiCad GUI.
  ```json
  {
    "hooks": {
      "PreToolUse": [{
        "matcher": "mcp__copperpour__(export_gerber|export_manufacturing_package|export_position_file|export_ipc2581|export_odb)",
        "hooks": [{ "type": "command", "command": "\"$CLAUDE_PROJECT_DIR\"/scripts/fab-gate.sh" }]
      }]
    }
  }
  ```
- **`check_clearance` never measures copper clearance** — its default `anchor` mode gives footprint-anchor-to-anchor distance and `courtyard` mode gives courtyard-to-courtyard distance. Don't use either to predict whether a trace/via will clash with a pad; use `get_component_pads` (it returns pad size/shape/rotation) for the geometry and `run_drc` for real clearance.
- **Rebuilding a pour**: `delete_graphics` excludes zones; use `list_zones` then `delete_zone` with the UUID and revision it returns, then add the new zone and refill.
- **No tool sets a schematic symbol's "Exclude from BOM" / "Exclude from Board" flags** (`in_bom`/`on_board`) — `edit_schematic_component` doesn't expose either. A documentation-only symbol (module sourced/assembled by hand, kept in the schematic for reference) has to be marked up by hand-editing the `.kicad_sch` file directly; track upstream issue #435.

### Board design

- **Protect every pin that leaves the board.** Two GPIOs died on garage-water with unprotected inputs. Inputs from cables: TVS at the connector, series resistor, 100 nF to GND, external pull-up. Outputs: series resistor. See `garage-water/hardware` for an example.
- **Don't use strapping pins** (GPIO4, 5, 8, 9, 15) for external signals.
- **Record electrical limits with their datasheet source** in `hardware/README.md`.
- **Mount the XIAO on two 1×7 sockets** so it can be swapped. Its PCB then sits about 11 mm above the board (8.5 mm socket + 2.5 mm header strip). The Seeed 3D model doesn't include the pin headers.

### 3D-printed cases

Current approach, from `garage-water/hardware/case` (hinge and snap lid confirmed by a test print):

- Generate the case from a Fusion Python script kept in `hardware/case/`, and re-export the STL and STEP after each change.
- Print in PETG, designed to need no supports. A living hinge is a single 0.2 mm first layer.

## Testing & Validation

**Mandatory Testing:**
- **All code and PlatformIO config changes MUST be tested** using `pio run` to verify compilation succeeds
- Test both `debug` and `release` build environments: `pio run -e debug` and `pio run -e release`
- Verify no compilation errors or warnings before considering changes complete

**Considerations for Implementation:**
- Keep in mind that deep sleep wake-up functionality will need manual testing
- Consider Zigbee connectivity and reporting patterns during development
- Be aware that OTA update process will be validated manually
- For battery-powered devices, consider power consumption implications in code design
- Design code to handle edge cases that may arise in real-world deployment

## Documentation Requirements

**Keep project README files concise and minimal.** Each project should include only essential information:
- Hardware requirements and connections
- Configuration options
- Build and deployment instructions
- OTA update procedure
- Troubleshooting section (only common issues)
- Power consumption notes (for battery-powered devices only)

**Avoid verbose explanations or redundant information.**
