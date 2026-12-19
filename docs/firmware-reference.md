# Hardware-to-app firmware reference

[ภาษาไทย](firmware-reference.th.md)

Use this guide to find the source of a pin or a firmware value, follow its data path, and select an application template to build or extend. For the full runtime and host workflow, see the [software architecture](software-architecture.md).

## Where the data and configuration live

| Layer | Source of truth | What the next layer receives |
| --- | --- | --- |
| Board and wiring | [AI Kit board sheet](../.claude/skills/psoc-e84-ai-kit/boards/kit-pse84-ai/README.md), [TESAIoT board sheet](../.claude/skills/qwa309/boards/tesaiot/README.md), and referenced SDK firmware and vendor BSP | Board ID, signals, bus and address, electrical constraints, switches, peripherals and dated bench observations |
| Pack and board profile | `pack.json`, `parts.json` and `boards/<id>/board.env` in each pack | Hardware groups and part IDs, board define, BSP settings and default components. `tesaiot` extends `kit-pse84-ai`. |
| Vendor BSP | The imported ModusToolbox BSP's `config/design.modus`, applicable overlays and generated sources | Pin aliases, peripheral configuration and startup code used by board-support drivers |
| Board-support component | Pack `bsp_templates/<id>/component.json` and `files/` | C driver API, dependency graph, owner core, resource claims and hardware-setting reminders |
| Execution and service components | `exec_templates/` and `func_templates/` | Scheduling, core roles and IPC, plus reusable services such as console dispatch and LVGL |
| App template | `templates/<app>/` with its `main.c` entry points, component selections and tests | App-specific initialization, commands, telemetry, control flow and acceptance checks |
| Generated project and bench | `pse84-app.env`, `proj_cm33_s/`, `proj_cm33_ns/`, `proj_cm55/`, tests and build artifacts in the app workspace | The selected configuration and combined firmware image, plus build and runtime evidence |

The TESAIoT SDK firmware defines hardware mappings and names, including when an inspected rev1 board differs. Keep bench observations tied to the physical revision and test conditions. Use generated vendor BSP files to check how this project's build initializes the target. Treat unresolved entries in the pinout cross-check as research questions. [Hardware source policy](hardware/README.md#source-priority-when-they-disagree) · [Project configuration](../.claude/skills/pse84-firmware/reference/project.md)

## Trace a QWA309 input to the UART

```mermaid
flowchart TB
    pots["VR1–VR4 · SAR"] --> potsDriver["qwa309-pots"]
    touch["PSoC 4000T · SCB5"] --> bus["i2c-scb5 · CM33_NS"]
    bus --> capDriver["qwa309-capsense"]
    potsDriver --> app["qwa309-io · CM33_NS"]
    capDriver --> app
    app --> uart["KitProg3 UART · POTS / CAPS / EVT"]
    uart --> test["qwa309_io.json"]
    uart --> dashboard["Optional liveview"]
```

1. **Find the circuit and naming.** The TESAIoT board sheet maps SDK VR1–VR4 to P15.4–P15.7 and SAR channels 4–7. It records that physical VR1 and VR2 labels are swapped on the inspected PCBA. The CapSense controller is at `0x08` on SCB5. CS select ON is needed for CapSense. If it clamps the bus on that board, capture that result separately from a driver failure. [TESAIoT board sheet](../.claude/skills/qwa309/boards/tesaiot/README.md)
2. **Select the board and drivers.** The `qwa309-io` template declares `pots` and `capsense` as required parts. Its component list selects `i2c-scb5`, `qwa309-pots`, `qwa309-capsense` and console support. The `tesaiot` profile adds `qwa309-board`. The scope is CM33 bare metal, and its bus component owns SCB5. [Template selections](../.claude/skills/pse84-firmware/templates/qwa309-io/) · [TESAIoT profile](../.claude/skills/qwa309/boards/tesaiot/board.env)
3. **Follow the value into the app.** The pot driver exposes raw ADC readings and readiness through `qwa309_pots.h`. The CapSense driver reads the supported 4000T data formats through `qwa309_capsense.h`. The app polls these APIs, prints tagged `POTS` and `CAPS` reports and emits `EVT` lines on changes. The app also exposes diagnostic queries such as `pots`, `caps` and `scan5`. [Pot component](../.claude/skills/qwa309/bsp_templates/qwa309-pots/component.json) · [CapSense component](../.claude/skills/qwa309/bsp_templates/qwa309-capsense/component.json) · [App code](../.claude/skills/pse84-firmware/templates/qwa309-io/proj_cm33_ns/main.c)
4. **Verify at the right boundary.** The UART spec checks the reported board, initialized drivers, CapSense address response and sample fields. Use a physical knob or touch action to check actual input response under the recorded setup. The separate `liveview.json` config describes the optional sensor dashboard view. [UART test spec](../.claude/skills/pse84-firmware/templates/qwa309-io/tests/qwa309_io.json) · [Dashboard config](../.claude/skills/pse84-firmware/templates/qwa309-io/tests/liveview.json)

For a second trace, [`sensors`](../.claude/skills/pse84-firmware/templates/sensors/) uses SCB0 for SHT40, DPS368 and BMI270 and I3C for BMM350. Its UART spec checks `ENV`, `IMU` and `MAG` output, initialization and sampling commands. Use that template as an example of including units and plausible ranges in the app's data contract.

## Application template matrix

| Template directory | Scope and execution | Use and hardware requirements | UART spec under `tests/` |
| --- | --- | --- | --- |
| `hello-world` | CM33 bare metal | First UART smoke test on either board | `hello_world.json` |
| `blink` | CM33 bare metal | LED1 timing and console on either board | `blink.json` |
| `button-led` | CM33 bare metal | Button-to-LED input checks on either board | `button_led.json` |
| `push-to-light` | CM33 bare metal | Button events and UART LED commands on either board | `push_to_light.json` |
| `pin-watch` | CM33 bare metal | GPIO input diagnostics on either board | `pin_watch.json` |
| `sensors` | CM33 bare metal | AI Kit on-module sensors, accessible on either board | `sensors.json` |
| `qwa309-io` | CM33 bare metal | Pots and CapSense on `tesaiot`, subject to its board settings | `qwa309_io.json` |
| `dual-core-ipc` | CM33 + CM55 bare metal | UART-to-mailbox ping and worker LED demo on either board | `dual_core_ipc.json` |
| `rtos-dual` | CM33 + CM55 FreeRTOS | Separate schedulers and mailbox worker on either board | `rtos_dual.json` |
| `lvgl-demo` | CM33 + CM55 bare metal | LVGL on CM55 with a supported DSI panel and touch setup | `lvgl_demo.json` |
| `lvgl-ui-app` | CM33 + CM55 bare metal | Spec-driven LVGL with the same DSI and touch setup | `ui_app.json` (generated) |

These are template declarations. Inspect each template's `scopes.txt` for valid variants, `components.txt` for selected components, and optional `requires.txt` for part requirements. Both LVGL templates use a Waveshare 4.3-inch DSI panel on J10. The bare AI Kit also needs J16 for 5 V and touch I²C. On TESAIoT, check the shared SCB5 bus and CS select according to the board sheet. Consult the verification logs for build and bench coverage. [Source templates](../.claude/skills/pse84-firmware/templates/) · [Display component](../.claude/skills/psoc-e84-ai-kit/bsp_templates/display-dsi/component.json) · [UI design and generation](../.claude/skills/ui-designer/SKILL.md)

## Compose or extend an app

Pick the closest existing template and follow [the lifecycle guide](development-lifecycle.md). Select components for the core that owns the peripheral. For display apps, CM55 owns SCB5 through `i2c-scb5-cm55`. If adding a QWA309 matrix or CapSense driver, choose its CM55 variant and check the switch requirements. Preserve the mailbox contract for the shipped LVGL and other dual-core templates that call it. To implement a new app variant, add the appropriate C entry points, update `scopes.txt` and component selections, and write a UART test for the behavior it adds. [Execution model reference](../.claude/skills/pse84-firmware/reference/exec-models.md) · [Component catalog](components.md)
