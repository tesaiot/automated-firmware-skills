# TESAIoT firmware development

[ภาษาไทย](README.th.md)

[![Firmware architecture and workflow. Board packs, components, and app templates feed the PC toolchain and E84 target. Select and check, generate, build, approve and flash, then verify. VS Code handoff is available after generation.](images/firmware-architecture-workflow.png)](docs/software-architecture.md)

Develop firmware for the Infineon PSOC Edge E84 AI Kit or TESAIoT Dev Kit with Claude Code or ChatGPT. The repository's `SKILL.md` files guide the assistant in selecting board packs, hardware drivers, middleware, and test apps, then assembling and verifying a ModusToolbox project. The scripts also run directly in Git Bash. [Firmware workflow skill](.claude/skills/pse84-firmware/SKILL.md)

**Build policy.** Build with the Infineon vendor BSP and this repository's components. Use the TESAIoT SDK firmware as the hardware reference and its source as implementation guidance. Never build the SDK or add it as a build dependency in this project. [Project guidance](CLAUDE.md)

| Board ID | Choose it for |
| --- | --- |
| `kit-pse84-ai` | The bare Infineon AI Kit, including its on-module LEDs and sensors. |
| `tesaiot` | The AI Kit on a QWA309 base board, including base-board pots, CapSense and the LED matrix. |

**Board-scope gate.** QWA309 parts such as the pots and base-board SW4 require `tesaiot`. Claude Code's project hook blocks prompts that request those parts on `kit-pse84-ai`. The create, build, and compile checks also enforce board scope. For a discussion-only prompt, add `#board-ok` to skip the prompt hook. The firmware checks still apply. [Board-scope gate details](.claude/skills/pse84-firmware/SKILL.md#board-scope-pin-claim-and-hardware-setting-gates)

## Choose how to work with the assistant

| Path | What to do |
| --- | --- |
| **Claude Code** | Open Claude Code in `automated-firmware-skills/` so it can use the tracked skills and project prompt hook. Give it the board, requested behavior, and acceptance tests. [Project guidance](CLAUDE.md) |
| **ChatGPT** | Give ChatGPT access to the firmware repository in its workspace, or share `.claude/skills/pse84-firmware/SKILL.md` and the linked board and component references for the task. Ask it to follow the project scripts. If it cannot run them on the development PC, use the commands it prepares in local Git Bash. [Firmware workflow skill](.claude/skills/pse84-firmware/SKILL.md) |
| **VS Code handoff** | Ask the assistant to initialize the ModusToolbox project and integrate the selected hardware drivers and middleware. Then take over application coding, build, and debugging in the generated VS Code workspace. [VS Code handoff](#hand-off-to-vs-code) |

For an end-to-end task, the assistant can continue through application code, build, and UART verification when it has the toolchain and board access. Approve each flash before programming. [Prompt examples](docs/firmware-prompt-examples.md)

## TESAIoT repositories and firmware options

The Thai Embedded Systems Association (TESA) publishes TESAIoT hardware, firmware, and platform projects through its GitHub organization. The Git origin for this checkout is `tesaiot/automated-firmware-skills`, which adapts the upstream workflow to the TESAIoT Dev Kit. [TESAIoT on GitHub](https://github.com/tesaiot) · [Firmware workflow repository](https://github.com/tesaiot/automated-firmware-skills) · [Upstream workflow](https://github.com/vsupacha/automated-firmware-skills)

| Development path | When to choose it | Start here |
| --- | --- | --- |
| **Automated Firmware Skills** | Develop bottom-up firmware in C from board packs, components, and test apps. Use ModusToolbox with the vendor BSP and run the repository's create, build, and UART verification workflow. | [Build your first app](#build-your-first-app) · [Development lifecycle](docs/development-lifecycle.md) |
| **TESAIoT Dev Kit Firmware Stack & SDK** | Start from the integrated Dev Kit firmware stack. Choose the C-only ModusToolbox template or the ModusToolbox template with MicroPython. The SDK also provides C examples, API documentation, and prebuilt firmware. | [SDK repository](https://github.com/tesaiot/tesaiot-pse84-devkit-sdk) · [SDK documentation](https://tesaiot.github.io/tesaiot-pse84-devkit-sdk/) |
| **TESAIoT Dev Kit Zephyr BSP + UI** | Use this **Developer Preview** for Zephyr application, BSP, or driver work. It uses `west` and the Zephyr SDK, with Dev Kit support for the DSI display, touch, sensors, Wi-Fi, and an LVGL simulator that runs without the board. Check feature status before choosing it. | [Zephyr repository](https://github.com/tesaiot/tesaiot-pse84-devkit-zephyr) · [Feature status](https://github.com/tesaiot/tesaiot-pse84-devkit-zephyr#status) |

For SDK or Zephyr development, work in the selected project's own checkout and follow its setup, build, and programming instructions. The SDK offers `bento-firmware-template-mtb-only` for C and `bento-firmware-template-mtb-mpy` for C with MicroPython. In this workflow repository, the SDK firmware remains the hardware reference under the build policy above. [SDK project templates](https://github.com/tesaiot/tesaiot-pse84-devkit-sdk) · [Zephyr quick start](https://github.com/tesaiot/tesaiot-pse84-devkit-zephyr#quick-start)

Explore examples across firmware, middleware, and applications in the Developer Hub, a self-hosted IoT platform in Community Edition, and open embedded-systems courseware in the TESA Qualification Program. [Developer Hub](https://github.com/tesaiot/developer-hub) · [Community Edition](https://github.com/tesaiot/tesaiot-community-edition) · [TESA Qualification Program](https://github.com/tesaiot/tesa-qualification-program)

## Set up your workstation

1. Use Git for Windows (Git Bash), Python 3.10+ with `pyserial`, ModusToolbox 3.9 with Project Creator and Device Configurator, Programming Tools, Arm GNU GCC, and the Edge Protect Security Suite. For the VS Code handoff, install VS Code and the Infineon ModusToolbox extension (`infineonag.modustoolbox-for-vscode`). [Tool versions and path overrides](.claude/skills/pse84-firmware/reference/tools.md)
2. Keep the repository, writable app workspace, and ModusToolbox paths ASCII-only, with no spaces or Thai characters. Set `PSE84_WS` in the shell or in the gitignored `pse84.local.env`. On a Dropbox checkout, prefer an app workspace outside Dropbox. If you build in a synced folder, let Dropbox finish syncing, pause it during `getlibs` and builds to avoid file locks, and resume it afterward. Rediscover probe and serial settings on each PC. [Workspace configuration](.claude/skills/pse84-firmware/scripts/env.sh)
3. Start Git Bash in this repository directory and use the same directory as the assistant's working directory when it can access the files. [Project guidance](CLAUDE.md)

The board profiles expect vendor BSP 1.4.0. Project Creator selected BSP 1.5.0.1211 in the November 2026 bring-up, using Programming Tools 2.0, GCC 14.2.1, and Edge Protect 2.4.0. Check the BSP, dependencies, and tool versions recorded for your build. [BSP reproducibility finding](docs/architecture-review.md#findings)

On 19 November 2026, the TESAIoT UART results were `hello-world` 9/9, `blink` 6/6, and `push-to-light` 15/16. A separate observation confirmed LED1 blinking. During the interactive `push-to-light` check, presses of AI Kit `USER_BTN1` (P7.0, marked SW1 on the tested AI Kit) and QWA309 SW4 (P17.5, marked SW5 on rev1) produced no `EVT`. The issue remains open. [Board verification log](.claude/skills/qwa309/boards/tesaiot/README.md#verification-log)

## Lifecycle UI

The Lifecycle UI is a local Streamlit workspace for planning firmware, running the existing build and test scripts, and collecting evidence. Run these commands from the firmware repository in Git Bash. Install the requirements once per Python environment.

```bash
cd .claude/skills/lifecycle-ui
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py --server.port 8501
```

| Page | Use it to |
| --- | --- |
| [Requirement](http://127.0.0.1:8501/) | Record user stories, measurable acceptance criteria, and UART or physical test plans. Review them against a snapshot of the available boards, templates, and components, then export `requirements-rNNN.zip` for design. The Thai-language page supports manual entry or assistant proposals through the Claude Code session. |
| [Auto](http://127.0.0.1:8501/Auto) | Choose the board, template, core scope, and execution model. Follow tool and board-gate checks, project creation, build, board discovery, flash, and UART testing through live stage logs. Flashing pauses for one-time approval tied to the board and combined HEX hash. Record physical checks separately and export an evidence bundle with the run record, logs, build manifest, and test specs. |
| [IDE](http://127.0.0.1:8501/IDE) | Check tools, initialize the selected template with its drivers and middleware, and open its VS Code workspace. Continue application coding, building, and debugging in the IDE. |

The server listens on localhost. It stores requirements and run data in `~/.pse84-lifecycle` unless `PSE84_LC_DATA` is set, and uses the regular `PSE84_WS` workspace for generated apps. Use the project wizard for custom component selections and options. [Lifecycle UI workflow](.claude/skills/lifecycle-ui/SKILL.md) · [Project wizard](.claude/skills/web-wizard/SKILL.md)

The initial clean-room run verified requirements export and the tool and board-gate checks. Project Creator stopped at project creation in a Windows Temp workspace. The full Auto flow through build, flash, and board testing remains unverified. [Clean-room report](.claude/skills/cleanroom-test/reports/2026-12-19-lifecycle-ui.md)

### Lifecycle UI screenshots

![Requirement page showing a sample LED1 story and its acceptance criteria](images/lifecycle-ui/lifecycle-requirement.png)

**Requirement** — Review a firmware story, define what must be observed over UART or on the board, and export the reviewed requirements for design.

![Auto page showing a queued Blink workflow with build, flash, and test stages](images/lifecycle-ui/lifecycle-auto.png)

**Auto** — Choose a board, template, and core model, then run the build and test stages. Check the live logs, approve the selected image before flashing, and collect run evidence.

![IDE page showing the queued tools, create, and open IDE stages](images/lifecycle-ui/lifecycle-ide.png)

**IDE** — Initialize the project with the template's drivers and middleware, then open the VS Code workspace to continue application development yourself.

## Build your first app

The following Git Bash example uses a writable `C:/pse84-ws/apps`. Change the workspace and board ID to match your setup. A board is optional until the bench steps.

```bash
FW=.claude/skills/pse84-firmware/scripts
export PSE84_WS=C:/pse84-ws/apps
BOARD=kit-pse84-ai
APP="$PSE84_WS/hello-dev"

bash "$FW/check_tools.sh" "$BOARD" &&
  bash "$FW/new_app.sh" "$BOARD" hello-dev "$PSE84_WS" hello-world \
    --scope cm33 --model cm33=baremetal &&
  bash "$FW/build.sh" "$APP"
```

Expect `Created ...` and `BUILD: PASS`. The build produces `build/app_combined.hex` and `build/manifest.txt` under the app directory. [Creation and BSP configuration](.claude/skills/pse84-firmware/reference/project.md)

## Hand off to VS Code

Choose the board, template, core models, and compatible hardware drivers and middleware. The assistant uses `new_app.sh` to initialize them. Add compatible components to the template with `--components` as needed. Once it reports `Created ...`, run `bash "$FW/open_ide.sh" "$APP"` to open the generated `.code-workspace`. Continue writing, building, and debugging your application in VS Code. Run `build.sh` when you need the workflow's build manifest, and use the scripted flash path below for the manifest and board identity checks. [VS Code handoff script](.claude/skills/pse84-firmware/scripts/open_ide.sh) · [Project setup prompt](docs/firmware-prompt-examples.md)

## Run it on the board

1. Connect the AI Kit's **debug USB-C J1**. Run `bash "$FW/discover.sh" "$BOARD"` and confirm `IDENTITY: PASS` and the saved bench entry. With multiple probes, pass `--serial` for the intended board.
2. Preserve any existing firmware you need to restore. Once programming the identified board and image is approved, run `bash "$FW/flash.sh" "$APP" --yes`. Wait for `FLASH: PASS` and follow any `ACTION: POWER_CYCLE` message. The scripted path checks the build manifest and board identity. [Flash and recovery](.claude/skills/pse84-firmware/reference/build-flash-test.md)
3. Close serial monitors and dashboards that hold the port, then run the UART test from the same shell. Expect `READY` and a passing result.

```bash
python "$FW/serial_test.py" auto "$APP/tests/hello_world.json" \
  "$APP/logs/test-hello-world.log" --board "$BOARD" --wait-port 60
```

For first bring-up, continue with `blink` to check LED1 and `push-to-light` to check console I/O and physical buttons. Each template specifies its supported core scope and execution model. See the template table for exact names, attachment requirements and test files. [Template matrix](docs/firmware-reference.md#application-template-matrix)

## Example prompt for extending blink

Ask your coding assistant to make the blink period configurable.

> Start from `blink` on `kit-pse84-ai` with CM33 bare metal. Keep the 500 ms default and add a UART command `period <ms>` that accepts integers from 100 to 2000. Report the active setting in `info` and reject invalid input while keeping the prior setting. Extend `tests/blink.json` to cover the default, a valid update, an invalid update, and continued `BLINK` output. Include a separate observation of LED1 at the updated rate when a board is available.

For more examples covering buttons, sensors, QWA309, dual-core firmware, and LVGL, see [firmware-prompt-examples.md](docs/firmware-prompt-examples.md).

## Develop and maintain firmware

| I need to | Start here |
| --- | --- |
| Ask an assistant to extend a working test app | [Firmware development prompt examples](docs/firmware-prompt-examples.md) |
| Plan a change, develop it, review it, or prepare a release handoff | [Development lifecycle](docs/development-lifecycle.md) · [Lifecycle UI](#lifecycle-ui) |
| Find hardware facts, choose a driver, or trace firmware data to the app and UART | [Hardware-to-app reference](docs/firmware-reference.md) · [Hardware source policy](docs/hardware/README.md) |
| Understand the host pipeline, core roles and IPC | [Software architecture](docs/software-architecture.md) · [Architecture review](docs/architecture-review.md) |
| Find available components or add a component | [Component catalog](docs/components.md) · [Manifest schema](.claude/skills/pse84-firmware/reference/components.md) |
| Diagnose hardware, UART, sensor, or display behavior | [Troubleshooting](.claude/skills/pse84-firmware/reference/troubleshooting.md) · [Sensor debug](.claude/skills/sensor-debug/SKILL.md) · [UI designer](.claude/skills/ui-designer/SKILL.md) |
| Find known gaps and planned work | [Backlog](docs/jobs-to-be-done.md) |

Track reusable changes in the board packs or templates. Generated apps, build artifacts, bench data, flash backups, and local configuration are workspace files.

## Hardware

Use the board sheets for pins, names, buses and wiring notes, including the QWA309 camera and SCB5 switch interactions. [AI Kit board sheet](.claude/skills/psoc-e84-ai-kit/boards/kit-pse84-ai/README.md) · [TESAIoT board sheet](.claude/skills/qwa309/boards/tesaiot/README.md)

**Rev1 pinout warning.** The image in `images/` shows incorrect assignments for the pots, D0–D9, buttons, and A0–A5. Use the board sheets for wiring and firmware. [Rev1 pinout image](images/TESAIoT%20Dev%20Kit%20rev1%20pinout.jpg) · [Pin-by-pin cross-check](docs/hardware/tesaiot-pinout-crosscheck.md)

## Credits and license

- The firmware workflow is based on the MIT-licensed upstream project. [automated-firmware-skills](https://github.com/vsupacha/automated-firmware-skills)
- The TESA team's MIT-licensed E84_TouchUI work in WheelSense informed Windows-safe library patching, BMM350 address fallback, JSON-lines telemetry in `sensor-debug`, and the troubleshooting notes. [E84_TouchUI](https://github.com/NnopponS/WheelSense_Project/tree/prototype/tesaIoT-hackathon/firmware/E84_TouchUI)
- The TESAIoT Dev Kit SDK firmware provides the hardware reference for board pins, buses, addresses, and part names. [TESAIoT SDK](https://github.com/tesaiot/tesaiot-pse84-devkit-sdk)
- Infineon provides the vendor BSP, example code, and driver libraries. Component manifests record source references. Fetched vendor files retain their own licenses. [Infineon vendor BSP](https://github.com/Infineon/TARGET_KIT_PSE84_AI)
