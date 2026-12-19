# Jobs to be done

[ภาษาไทย](jobs-to-be-done.th.md)

Goal: a developer with a TESAIoT Dev Kit or bare KIT_PSE84_AI uses the repository's `SKILL.md` guidance with Claude Code or ChatGPT. The assistant can develop, build, and verify a feature on the board or initialize a project with the selected drivers and middleware for a VS Code handoff. Use the board sheets and the SDK firmware for hardware mappings.

## Done

- 2026-10-10 bring-up on TESAIoT: hello-world, blink, push-to-light built, flashed and tested
  (see the tesaiot board sheet's verification log). VS Code workspaces generated for each app.
- 2026-10-10 core scopes (`baremetal-cm33` / `baremetal-dual` + IPC / `baremetal-cm55` planned) with a
  scope gate; component options gate (`qspi-flash` `flash_area`, default from the Infineon CE survey).
- 2026-10-10 `sensors` app (scope cm33) on TESAIoT: SHT40, DPS368, BMI270, BMM350 drivers verified,
  17/17 UART test PASS; `sensor-debug` skill (PC-side debugging) added and exercised on the board.

## Now - make the base board usable (hardware on the bench)

1. **Resolve the pinout open questions** in
   [hardware/tesaiot-pinout-crosscheck.md](hardware/tesaiot-pinout-crosscheck.md): SDK SW5 at P17.7 (rev1 label SW6, camera
   unplugged), QWA309 SW2..SW14 power switches (SDK) vs our rev1 SW1/SW2 + DIP SW3/SW4, VIN, and the SPI SCB. (Done 2026-10-10: rev1
   silkscreen SW5 = P17.5; CAM OFF clamps P17.5/P17.7, CAM ON frees P17.5 only.) Get the QWA309 V3_P1
   schematic PDF if possible.
2. **Test SW5 (P17.7)** with the camera unplugged and the CS select switch on → `button-led` PASS on
   all three buttons (USER_BTN1, SW4, SW5; names follow the TESAIoT SDK since 2026-12-19).
3. **Publish a corrected pinout** (rev1 image v2) generated from `boards/tesaiot/README.md`, so the
   image and the skill can't drift apart.

## Now - reuse from E84_TouchUI (<https://github.com/NnopponS/WheelSense_Project/tree/prototype/tesaIoT-hackathon/firmware/E84_TouchUI>)

- [x] 2026-10-10 step 1: library `patches` (Windows-safe, replaces the BMM350 bash PREBUILD),
  BMM350 address fallback, JSON-lines in `sensor-debug` + live view, `reference/troubleshooting.md`,
  `design.modus` tools-version check in `new_app.sh`. Re-tested on TESAIoT: `sensors2` 17/17 PASS.
- [x] 2026-10-10 `ipc-none` for independent cores. [ ] component options carry Makefile keys
  (`CY_IGNORE`, `COMPONENTS`).
- [x] 2026-10-10 FreeRTOS on CM33_NS + CM55 (`freertos-cm33/cm55`, scope/model split, `rtos-dual`
  11/11 on TESAIoT); open issues in `pse84-firmware/reference/exec-models.md` (portable app contract,
  tickless/low power, IPC semaphore, irq-priority check). `web-wizard` skill (project + ask forms).
- [x] Bare-metal `display-dsi` and `lvgl-ui` verified on TESAIoT with the Waveshare panel on 2026-10-11. `lvgl-demo` passed 9/9 and `lvgl-ui-app` passed 26/26 on UART.
- [ ] Extend display support to the planned FreeRTOS path and panel choices (`display_panel`). The original proposal included additional LVGL ports, fonts, and the `ui_main(parent)` template entry point.
- [ ] step 4: `radio-cyw55513` on either core + `wifi-mqtt`; `ml-tflm-u55` (model `.incbin`, int8
  check script).

## Next - pack hygiene

- Move the SW4/SW5 table entries out of `ai-kit-board`'s board.c into `qwa309-board` (a board-extras
  registration hook), so the SoM pack has no QWA309 code at all; re-verify on hardware.
- ~~`freertos-cm33`: let `ai-kit-board` take `board_millis()` from the RTOS tick~~ done: `ai-kit-board`
  keeps `SysTick_Handler` only without `COMPONENT_FREERTOS`, so the pair passes `components.py check`
  (re-checked 2026-12-18; `reference/exec-models.md` issue 2; `rtos-dual` 11/11 on 2026-10-10).
- Template pack for the next SoM / base board: copy `psoc-e84-ai-kit` / `qwa309`, edit `pack.json`.

## Next - AI Kit bsp drivers (API headers ready, 2026-10-10)

Headers + manifests in `.claude/skills/psoc-e84-ai-kit/bsp_templates/` (order and conventions in its
README). Each: `.c` wrapping the Infineon library, test app + spec, 0-warning build, hardware test.

1. ~~`i2c-scb0`, `humidity-sht4x`, `pressure-dps368`, `imu-bmi270`, `mag-bmm350`~~ verified 2026-10-10.
   Follow-ups: BMM350 ~2.5 mT board-fixed offset → hard-iron calibration (func) and a bare-AI-Kit
   check (AI Kit or QWA309?); BMI270 data-ready on INT1 (`imu_set_data_ready_cb` returns ERR_PARAM);
   one BMI270 self-test returned ERR_NODEV while the board was handled - re-run still; check whether
   the `bmm350_fix.bash` PREBUILD is still needed with sensor-orientation-bmm350 v1.1 (the library
   now soft-resets + re-runs DAA itself); report the sensor-xensiv-dps3xx wait-loop bug upstream
   (`i < (data_timeout && retry)` never waits).
2. `mic-pdm`, `audio-tlv320dac3100` (DAC answers at 0x18 - read a page-0 register to confirm the
   part; J8 + speaker needed). Then a `sensors` dual-scope variant (CM55 computes tilt/altitude).
3. `psram`, `qspi-flash` (area chosen per app: `--opt flash_area=`), `radar-bgt60`.
4. `scope-cm55`: CM33 boot shim, `BOARD_CONSOLE_ON_CM55`, CM55 console and millis. The `baremetal-cm55` execution component already exists for dual-core apps.
5. After `freertos-cm33/cm55`: `radio-cyw55513`, the planned FreeRTOS display path, and `camera-usb-uvc`
   (owner decision on the emUSB-Host binary EULA first).
6. `mic-analog` (CTB+SAR overlay; SAR shared with `qwa309-pots` → needs an arbiter),
   `led-rgb-pwm` (needs a `BOARD_RGB_PWM` switch in `ai-kit-board`).

## Next - QWA309 drivers (M2 board support)

4. (done 2026-10-10) Pots: `qwa309-pots` verified - BSP SAR config re-targeted at run time, no
   overlay needed. Open: full turn reaches only ~1400-1800 counts (sample time vs divider).
5. Header I2C (SCB5): owner core decided - CM33_NS (`i2c-scb5`) in console apps, CM55
   (`i2c-scb5-cm55`) in display/LVGL apps; base-board drivers exist for both cores. `qwa309-led-matrix`
   and the `-cm55` variants built with 0 warnings 2026-11-18. Left: run them on the second board
   (0x10 answers) and mark verified; OPTIGA @0x30; `scb5-lock` only if one app needs SCB5 on both
   cores.
6. On-board sensors on SCB0 (BMI270 0x68, DPS368 0x77, SHT40 0x44): `WHO_AM_I`-style tests.
7. Templates: `pot-read`, `led-matrix`, `sensor-hub` (UART output + `tests/*.json`). Clean-room 2026-11-18: no template offers `cm33 cm33_ns=freertos` with base-board parts (pots + LED matrix + SW4) - add that variant to the first of these; also `scb5-lock` if one app needs SCB5 on both cores.

## Later

8. **Sync with upstream** [automated-firmware-skills](https://github.com/vsupacha/automated-firmware-skills)
   `modus-pdl-edgitalk`: it is newer (open_ide.sh, blink/push-to-light, exit code 10 / `ACTION:`
   contract, milestones.env) but needs the repo-level `lib/` and `boards/`. Decide: vendor those
   in or keep this self-contained copy. Send the board-sheet updates from here back upstream.
   (Upstream also has a stray file `skills/modus-pdl-edgitalk/scripts,\nOUT=` to delete.)
9. Toolchain: MTB 3.9. Board profiles expect vendor BSP 1.4.0. Project Creator selected 1.5.0.1211 in November (`WARN: BSP version differs`). On 2026-11-19, UART results on that BSP were `hello-world` 9/9, `blink` 6/6, and `push-to-light` 15/16. Interactive `USER_BTN1` and SW4 presses produced no `EVT` (logged as SW1/SW5). Re-run sensors, QWA309 drivers, and display on 1.5.0.1211 before changing `BSP_VERSION` and the base hash in `boards/kit-pse84-ai/board.env`. Use the TESAIoT SDK firmware as the hardware reference and its source for implementation guidance. Builds for this workflow use the vendor BSP. SDK builds follow its own toolchain and BSP in its own checkout.
10. CM55 + NPU path: start from `mtb-example-psoc-edge-ml-*` examples via `examples.sh`; display
    apps need the power-cycle step after flashing.
11. Upstream `push-to-light` test spec has the same `^LED led1=1$` bug (fails on boards with
    more than one LED) - send the fix back.
12. `lifecycle-ui`: link an Auto run to the Requirement hand-off it implements (baseline revision +
    story IDs in the run record and in `EVIDENCE.md`), and let the agent withdraw an unapplied
    proposal it replaces. Verify create -> build -> flash (owner's Approve) -> UART test -> physical
    check from the page on a board; the 2026-12-19 clean-room run stopped at create (Project Creator
    `winapi error 1920` removing a BSP `.git` junction in a workspace under `AppData\Local\Temp`).
