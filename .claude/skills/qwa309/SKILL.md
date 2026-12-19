---
name: qwa309
description: Hardware pack for the TESAIoT QWA309 base board (TESAIoT Dev Kit = PSOC Edge E84 AI Kit on QWA309, board id tesaiot) - base-board parts (buttons SW4/SW5 (TESAIoT SDK names), pots VR1..VR4, DFR0522 LED matrix, CapSense, Arduino/mikroBUS headers, CAN/RS-485, OPTIGA), their pin conflicts and the switch settings they need (CS select, CAM ON/OFF, CAN/RS-485). Use together with pse84-firmware when code or a request touches base-board parts, or when base-board I/O misbehaves. Not usable on the bare AI Kit (kit-pse84-ai).
---

# QWA309 base board - TESAIoT Dev Kit pack

Adds the QWA309 base board to the `psoc-e84-ai-kit` SoM pack (`pack.json`: kind `baseboard`,
som `psoc-e84-ai-kit`). Board `tesaiot` = `BOARD_EXTENDS=kit-pse84-ai` + `BOARD_PARTS="ai-kit qwa309"`
+ `BOARD_COMPONENTS="qwa309-board"`. The workflow is in `pse84-firmware`.

| Item | Where |
| --- | --- |
| board profile | `boards/tesaiot/board.env` |
| pins, Arduino map, quirks, verification log | `boards/tesaiot/README.md` - the only pin source (never the rev1 pinout image) |
| parts + prompt keywords + source symbols | `parts.json` (group `qwa309`) |
| bsp components | `bsp_templates/` (status = `components.py list --all`): CM33_NS `qwa309-board` (qwa309.h + SW4/SW5, built, auto for `tesaiot`), `qwa309-pots` (verified), `qwa309-capsense` (built, HW-checked on one board), `qwa309-led-matrix` (built 2026-11-18, not run on HW), `qwa309-can` (planned); CM55 `qwa309-board-cm55`, `qwa309-capsense-cm55`, `qwa309-led-matrix-cm55` (built 2026-11-18, not run on HW: same files, for display/LVGL apps where CM55 owns SCB5) |
| gate regression cases | `pse84-firmware/scripts/board_gate_cases.json` - run `board_gate.py selftest` after editing `parts.json` / `pack.json` |

**Hardware reference = the TESAIoT SDK firmware** (owner decision 2026-12-19); its names and pins
override our rev1 bench notes. Base-board push buttons: **SW4 = P17.5, SW5 = P17.7** (SDK production
silkscreen; older docs and the TESAIoT Zephyr port use SW9/SW10 - owner kept SW4/SW5 on
2026-12-19; our rev1 PCB prints SW5/SW6). **SW2..SW14 are power switches**
(SDK: thirteen of them, one cuts power to a header) - not on MCU GPIO. Pots: **VR1..VR4 =
P15.4..P15.7** (schematic numbering; the PCBA silkscreen swaps the VR1/VR2 labels).

**SCB5 owner core:** CM33_NS apps use `i2c-scb5` + `qwa309-capsense` / `qwa309-led-matrix`; display
/ LVGL apps own SCB5 on CM55 (`i2c-scb5-cm55`, touch + panel MCU) and use the `-cm55` variants on the
same core. Mixing the two is BLOCKED (SCB5 claimed twice) until `scb5-lock` exists.

## Gates (enforced by the engine - relay them, never work around them)

- **Board scope:** every component in this pack (and every part in `parts.json`) is BLOCKED for a
  board without group `qwa309` - prompt hook, `components.py check`, `new_app.sh`, `build.sh` and
  the `#error` in `board/qwa309.h`.
- **Pin conflicts:** components `claim` resources; two claimers of one resource are BLOCKED unless
  a selected component `arbitrates` it (e.g. `scb5-lock` for SCB5 used by CM33 and CM55).
- **Hardware settings:** components list `hw_settings`; `components.py` prints them as
  `ACTION: JUMPER`, `new_app.sh` stores them as `APP_HW_SETTINGS`, `flash.sh` prints `CHECK HW:`
  before programming. Ask the user to confirm them before tests that use the part.

## Known conflicts and settings

| Part | Pins | Conflict / setting |
| --- | --- | --- |
| SW4 / SW5 (SDK names) | P17.5 / P17.7, active low, pull-up, 50 ms debounce | = DVP camera RESET/PWDN: **camera unplugged, or CAM ON/OFF = ON**. CAM OFF (camera unpowered) clamps both low = read pressed; with CAM ON only SW4 works (SW5/P17.7 stays low) [HW 2026-10-10]. A SW4 press also resets the camera. The SDK frees these pins by disabling the DVP camera. P17.5 = USB-host VBUS enable |
| base-board I2C parts (CapSense @0x08, LED matrix @0x10, OPTIGA @0x30) | SCB5 P17.0/P17.1, 3.3 V | **CS select = ON for CapSense** (LED matrix answered with either position); SCB5 is shared with display touch - one owner core (CM55 in display apps) or `scb5-lock` (planned). If CS ON holds SCB5 low, see `hw-troubleshooting` |
| pots VR1..VR4 | P15.4..P15.7, SAR ch 4..7, 0-1.8 V | VR1 = P15.4 ... VR4 = P15.7 (SDK / schematic; PCBA labels VR1/VR2 swapped); never feed 3.3 V/5 V |
| CAN | P16.2 / P16.3 | camera data pins → camera off; **CAN/RS-485 switch = CAN** |
| Arduino D2/D3 | P13.0 / P13.5 | outputs do not latch (erratum); A0-A3, VIN, AREF not connected |

The TESAIoT SDK is **never built**. Its hardware facts are the reference; its code is only a
guideline when writing these components (cite the path in `source` / `guideline`).
