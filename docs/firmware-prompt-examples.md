# Firmware development prompt examples

[ภาษาไทย](firmware-prompt-examples.th.md)

Copy a prompt into Claude Code or ChatGPT and point it to the firmware workflow `SKILL.md`. Replace the board ID, app name, and requested behavior to match your setup. The examples name the template and the relevant UART or physical checks. [Firmware workflow skill](../.claude/skills/pse84-firmware/SKILL.md) · [Template matrix](firmware-reference.md#application-template-matrix)

For a reusable repo change, add the sentence below to any example. Use the generated app alone when you want a local prototype.

> After proving the change in a generated app, carry the reusable source and UART tests back to the owning component or app template. Regenerate a fresh app to verify that developers get the change through `new_app.sh`.

Add this instruction if you want the assistant to prepare a build for the bench.

> Run preflight and build where the toolchain is available. Report the exact board, app, and HEX hash before asking for approval to flash. Report build, UART, and physical checks with their own results.

## Initialize a display project for VS Code

> Follow `.claude/skills/pse84-firmware/SKILL.md`. Initialize `display-dev` from `lvgl-demo` for `tesaiot` with the supported Waveshare DSI panel, bare metal on both cores, and `ipc-mailbox`. Include the template's display and touch drivers and LVGL middleware. Run the project and component checks, then hand off the generated VS Code workspace. Tell me which drivers and middleware were selected and where to continue application development. Stop after project setup so I can write the app and run builds myself.

[Display template](../.claude/skills/pse84-firmware/templates/lvgl-demo/) · [VS Code handoff](../README.md#hand-off-to-vs-code)

## Bring-up with hello-world

> Create `hello-dev` from `hello-world` for `kit-pse84-ai`, using CM33 bare metal. Build the stock app as a baseline. Then add a `version` command that reports the app version and board ID. Keep the existing startup and heartbeat output. Extend `tests/hello_world.json` to assert the new reply and keep the boot and heartbeat checks.

[Template and test](../.claude/skills/pse84-firmware/templates/hello-world/)

## Configurable blink period

> Start from `blink` on `kit-pse84-ai` with CM33 bare metal. Keep the 500 ms default and add a UART command `period <ms>` that accepts integers from 100 to 2000. Report the active setting in `info` and reject invalid input while keeping the prior setting. Extend `tests/blink.json` to cover the default, a valid update, an invalid update, and continued `BLINK` output. Include a separate observation of LED1 at the updated rate when a board is available.

[Template and test](../.claude/skills/pse84-firmware/templates/blink/)

## Count button presses

> Use `push-to-light` on `kit-pse84-ai` with CM33 bare metal. Count debounced presses of USER Button 1 while keeping the existing LED toggle behavior. Add `presses?` to read the count and `presses reset` to clear it. Extend `tests/push_to_light.json` to check the read and reset commands and the existing LED console commands. Add an interactive step that asks for one press, checks the event, and verifies that the count increases by one.

[Template and test](../.claude/skills/pse84-firmware/templates/push-to-light/)

## Add derived sensor telemetry

> Use the `sensors` template on `kit-pse84-ai`, using CM33 bare metal. Add a `tempavg` command that reports the average of the latest four valid SHT40 temperature samples in degrees Celsius. Return `ERR tempavg not-ready` until four valid samples are available. Keep the existing `ENV`, `IMU`, and `MAG` line formats and sampling controls. Extend `tests/sensors.json` to check the average reply and retain the existing sensor checks. Exercise the not-ready behavior under controlled startup or sample input so the outcome does not depend on UART timing.

[Template and test](../.claude/skills/pse84-firmware/templates/sensors/)

## Report a QWA309 knob threshold

> Start from `qwa309-io` on `tesaiot` with CM33 bare metal. Add an event when SDK VR1 crosses 1000 raw ADC counts upward. Rearm only after it drops below 900 counts. Reuse the existing pot driver, consult the board sheet for the SDK channel and physical knob label, and suppress threshold events until readings are valid. Keep the `pots`, `caps`, and `scan5` commands. Extend `tests/qwa309_io.json` with a physical check for one event per crossing and record whether the bench knob reaches both thresholds. Record the CapSense and SCB5 result separately.

[Template and test](../.claude/skills/pse84-firmware/templates/qwa309-io/) · [TESAIoT board sheet](../.claude/skills/qwa309/boards/tesaiot/README.md)

## Add a CM55 mailbox command

> Start from `dual-core-ipc` on `kit-pse84-ai`, using bare metal on CM33 and CM55. Add a console command `square <n>` for integers from 0 to 255. Keep the console and argument checking on CM33 and compute the result in the CM55 worker via `ipc-mailbox`. Use an app-specific command ID and surface a mailbox timeout as an error. Extend `tests/dual_core_ipc.json` with valid and out-of-range input, and keep the existing ping and worker LED checks.

[Template and test](../.claude/skills/pse84-firmware/templates/dual-core-ipc/)

## Change a FreeRTOS task period

> Start from `rtos-dual` on `tesaiot`, using FreeRTOS on both cores. Add `blink period <ms>` for a CM33 LED task period from 100 to 2000 ms, while keeping the bare `blink` status command. Pass updates to the CM33 blink task through a FreeRTOS-safe mechanism. Keep the CM55 mailbox worker on its existing core. Extend `tests/rtos_dual.json` to verify the task reports the new period, rejects an invalid period, and still answers `ping` and `uptime` after the update.

[Template and test](../.claude/skills/pse84-firmware/templates/rtos-dual/)

## Extend a generated LVGL screen

> Use `lvgl-ui-app` on `tesaiot` with the supported Waveshare DSI panel, bare metal on both cores, and `ipc-mailbox`. In `ui/ui.json`, add a second-screen label bound to the existing `level` value. Keep the label within the display and regenerate the C files and `tests/ui_app.json`. Use the CM33 UART commands `uiset` and `uitree` to verify that the CM55 screen reflects a changed value. Include a separate touch check for navigation and slider behavior on the physical panel.

[Template](../.claude/skills/pse84-firmware/templates/lvgl-ui-app/) · [UI designer and generated tests](../.claude/skills/ui-designer/SKILL.md)
