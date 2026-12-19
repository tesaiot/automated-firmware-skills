# TESAIoT software architecture

[ภาษาไทย](software-architecture.th.md)

The TESAIoT repository generates and validates firmware for the Infineon PSOC Edge E84 AI Kit and the TESAIoT Dev Kit, which adds the QWA309 base board. Claude Code or ChatGPT follows the repository's `SKILL.md` guidance to select and assemble components into a ModusToolbox project for the E84. Builds use Infineon's vendor BSP and local components. The TESAIoT SDK firmware defines hardware names and mappings. Its source provides implementation guidance, and the SDK stays out of this project's builds. [Firmware workflow skill](../.claude/skills/pse84-firmware/SKILL.md) · [Project guidance](../CLAUDE.md)

## System boundaries

```mermaid
flowchart TB
    developer["Claude Code or ChatGPT"] --> engine["Shell and Python firmware workflow"]
    skill["SKILL.md guidance"] --> developer
    wizard["Local project wizard"] --> engine
    inputs["Board packs and C templates"] --> engine
    engine --> project["Generated ModusToolbox project"]
    vendor["Infineon tools, BSP and libraries"] --> project
    project --> ide["VS Code developer handoff"]
    project --> image["Combined HEX with signed secure image"]
    image -->|KitProg3 programming| target["E84 target firmware"]
    target -->|UART commands and responses| host["Serial tests and sensor tools"]
```

| Area | Responsibilities | Entry point |
| --- | --- | --- |
| Host workflow | Resolve configuration, generate source, build, program and test. Bash coordinates tools, and Python reads manifests, checks compatibility and drives UART tests. | [Workflow scripts](../.claude/skills/pse84-firmware/scripts/) |
| Hardware packs | Identify board profiles and available parts. Supply board-specific C APIs, resource claims, hardware settings and verification logs. | [AI Kit pack](../.claude/skills/psoc-e84-ai-kit/) · [QWA309 pack](../.claude/skills/qwa309/) |
| Reusable firmware | Package board support, execution models, IPC and services for composition into generated projects. | [Component catalog](components.md) · [Manifest reference](../.claude/skills/pse84-firmware/reference/components.md) |
| Application templates | Supply each supported variant's entry points, component selections, optional generation hooks and UART test specs. | [App templates](../.claude/skills/pse84-firmware/templates/) |
| Local tools | Collect configuration through the project wizard, inspect running sensors through UART, and design LVGL screens. Each tool has its own host-side entry point. | [Project wizard](../.claude/skills/web-wizard/SKILL.md) · [Sensor tools](../.claude/skills/sensor-debug/SKILL.md) · [UI designer](../.claude/skills/ui-designer/SKILL.md) |

The tracked workflow source lives under `.claude/skills/`. Generated apps, `mtb_shared`, caches and bench registrations live under the configured workspace (`PSE84_WS`, default `apps/`). `pse84.local.env` can set local workspace and tool paths. Board profiles describe a board type. Bench registrations identify a particular local probe and UART port. [Host environment](../.claude/skills/pse84-firmware/scripts/env.sh) · [Python board and workspace lookup](../.claude/skills/pse84-firmware/scripts/packs.py) · [Git ignore rules](../.gitignore)

## Firmware composition

| Layer | Responsibility | Examples |
| --- | --- | --- |
| App | Selects behavior and connects components in each core's `main.c`. Owns the console command table and test spec. | `push-to-light`, `sensors`, `rtos-dual`, `lvgl-ui-app` |
| Function | Implements reusable services above board APIs. | Console dispatch, button debouncing, LED control, LVGL |
| Execution | Defines which cores run app code, each core's execution model, and the inter-core protocol. | Bare-metal loops, FreeRTOS schedulers, shared-memory mailbox |
| Board support | Adapts board and peripheral APIs to BSP aliases, generated configuration and vendor drivers. | UART/GPIO, E84 sensors, display and touch, QWA309 I/O |

App code calls service APIs and the initialization or IPC entry points it needs. Board-specific pin setup and low-level peripheral access belong in board support. The vendor BSP supplies the base `design.modus` and its generated initialization sources. Update the design or its overlay and regenerate those sources when the configuration changes. [Layering reference](../.claude/skills/pse84-firmware/reference/layering.md)

`packs.py` discovers sibling packs from `pack.json`. The `tesaiot` profile extends `kit-pse84-ai`, inherits its target configuration and adds the QWA309 hardware group and default `qwa309-board` component. Each component has a manifest and may carry files that mirror the generated project tree. The resolver expands dependencies and board defaults, selects compatible execution and hardware components, then copies files and adds dependency declarations and Makefile settings. `scopes.txt` declares the execution variants for which a template supplies application code. It is the starting point for checking whether a proposed core and model combination exists. [AI Kit profile](../.claude/skills/psoc-e84-ai-kit/boards/kit-pse84-ai/board.env) · [TESAIoT profile](../.claude/skills/qwa309/boards/tesaiot/board.env) · [Resolver](../.claude/skills/pse84-firmware/scripts/components.py)

## Core roles and IPC

| Scope | CM33 secure | CM33 non-secure | CM55 | Templates in this checkout |
| --- | --- | --- | --- | --- |
| `cm33` | Vendor secure startup | Board initialization, UART and application loop | Parked | Seven templates, including bring-up and sensors, all bare metal |
| `dual` | Vendor secure startup | Board initialization, CM55 startup and UART-facing application | Worker and its assigned peripherals, including graphics where selected | `dual-core-ipc`, `lvgl-demo` and `lvgl-ui-app` use bare metal on both cores. `rtos-dual` uses FreeRTOS on both. |
| `cm55` | Vendor secure startup | Planned boot shim | Planned console and application | Scope manifest is planned. The application templates offer the two scopes above. |

For the shipped dual-core templates, CM33 initializes the mailbox before starting CM55. CM55 publishes readiness and polls for changes to the command sequence. CM33 writes a command and argument before publishing the sequence. CM55 writes status and result before acknowledging that sequence. The contract uses the top 256 bytes of the BSP's shared SoCMEM region, non-cacheable mapping on CM55 and memory barriers. The BSP retains its own IPC channel and interrupt resources. The console path waits for a reply with a bound and reports a timeout. FreeRTOS variants use independent schedulers on the two cores. [Mailbox contract](../.claude/skills/pse84-firmware/exec_templates/ipc-mailbox/files/shared/ipc_mailbox.h) · [Bare-metal worker](../.claude/skills/pse84-firmware/templates/dual-core-ipc/proj_cm55/main.c) · [FreeRTOS worker](../.claude/skills/pse84-firmware/templates/rtos-dual/proj_cm55/main.c) · [Planned CM55 scope](../.claude/skills/pse84-firmware/exec_templates/scope-cm55/component.json)

```mermaid
sequenceDiagram
    participant PC as PC serial test
    participant M33 as CM33_NS console
    participant Mailbox as Shared mailbox
    participant M55 as CM55 worker
    M33->>Mailbox: Initialize mailbox
    M33->>M55: Start core
    M55->>Mailbox: Publish ready and heartbeat
    PC->>M33: Send ping or app command
    M33->>Mailbox: Write command, then command sequence
    M55->>Mailbox: Read command and publish reply, then acknowledgment
    M33->>Mailbox: Read acknowledged status and result
    M33-->>PC: Return UART response
```

Each peripheral should have one owner. For example, a display app uses the CM55 version of the SCB5 bus driver for its panel and touch controller. A QWA309 LED matrix added to that app should use the CM55 matrix variant and the same bus owner. The resolver detects incompatible resource claims, and the hardware still needs the board-sheet switch settings and attachments. [CM55 SCB5 driver](../.claude/skills/psoc-e84-ai-kit/bsp_templates/i2c-scb5-cm55/component.json) · [CM55 LED matrix](../.claude/skills/qwa309/bsp_templates/qwa309-led-matrix-cm55/component.json) · [TESAIoT board sheet](../.claude/skills/qwa309/boards/tesaiot/README.md)

## From selection to board evidence

| Stage | Contract and output |
| --- | --- |
| Select and validate | The optional Claude prompt hook checks board wording. The generation path checks parts, template variant, dependencies, models, conflicts, resource claims and component options. Hardware setting messages tell the operator what to check on the kit. |
| Generate | `new_app.sh` uses Project Creator with a pinned app source and the vendor BSP, checks BSP version and base design hash, applies a configured overlay and regenerates BSP sources when required. It adds a board define, assembles app and component files, and writes `pse84-app.env`. Creation and build can run without a connected board. Vendor example mode keeps the vendor example's application code. |
| Build | `build.sh` fetches libraries as needed, scans for out-of-scope board references, applies manifest-declared library patches and builds the combined HEX with a signed secure image. On pass, `build/manifest.txt` records the build inputs, reported dependencies and artifact hashes. Warnings fail the build gate by default. `--allow-warnings` explicitly permits a pass with warnings. |
| Program | `discover.sh` records probe and console binding. The script path requires the user's go-ahead, checks app and board agreement, matches the normal image to the build manifest, verifies target identity and lifecycle, then programs and verifies. There is a separate explicit recovery-image path. |
| Test | `serial_test.py` can wait for `READY`, validate the board reported in `INFO`, then run the app's JSON test steps. Command replies use `OK`, `ERR`, `EVT` and tagged state lines. Interactive checks explicitly record observations such as a visible LED or a physical button press. |

[Board gate](../.claude/skills/pse84-firmware/scripts/board_gate.py) · [Create](../.claude/skills/pse84-firmware/scripts/new_app.sh) · [Build](../.claude/skills/pse84-firmware/scripts/build.sh) · [Discover](../.claude/skills/pse84-firmware/scripts/discover.sh) · [Program](../.claude/skills/pse84-firmware/scripts/flash.sh) · [Test](../.claude/skills/pse84-firmware/scripts/serial_test.py)

For an initialization-only request, the assistant stops at the generated project with the selected drivers and middleware. `open_ide.sh` opens that project in VS Code for the developer to continue application coding, building, and debugging. The IDE's Program task has a separate programming path. Run `build.sh` and `flash.sh` for the workflow's build manifest and board identity checks. [VS Code handoff](../README.md#hand-off-to-vs-code) · [IDE script](../.claude/skills/pse84-firmware/scripts/open_ide.sh)

## Browser tools and target code

- The **project wizard** runs on the PC and returns selected configuration. Its project form calls the component checker before handing the selection to orchestration. [Wizard workflow](../.claude/skills/web-wizard/SKILL.md)
- The **sensor tools** talk to the running app over the debug UART. The optional dashboard captures raw board lines in an app log and displays readings in the browser. The dashboard owns the serial port while connected. [Sensor debug workflow](../.claude/skills/sensor-debug/SKILL.md)
- The **UI designer** edits `ui/ui.json` on the PC. `ui_gen.py` produces static LVGL C for CM55, shared UI IDs and a serial test spec. Developer handlers live in `ui_actions.c`. CM33 exposes console commands and calls CM55 through the mailbox for widget and data operations. The browser canvas approximates rendering, while device queries and physical checks provide separate evidence. [UI designer workflow](../.claude/skills/ui-designer/SKILL.md) · [LVGL app template](../.claude/skills/pse84-firmware/templates/lvgl-ui-app/)

See the [hardware-to-app reference](firmware-reference.md) for source locations, a QWA309 data trace and the template matrix. The [development lifecycle](development-lifecycle.md) covers planning, implementation, verification and handoff. The [architecture review](architecture-review.md) records validation results and findings for the reviewed snapshot.
