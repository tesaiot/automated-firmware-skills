# Firmware development lifecycle

[ภาษาไทย](development-lifecycle.th.md)

Use this guide when changing a board pack, driver, execution component, app template, or host workflow. The [repository README](../README.md) takes you through the first build and bench test. The [hardware-to-app reference](firmware-reference.md) identifies the source files and test contracts for each layer.

For a concrete starting point, use the [firmware development prompt examples](firmware-prompt-examples.md) to specify a base app, expected behavior and acceptance tests.

Use the firmware `SKILL.md` with Claude Code or ChatGPT to guide component selection, generation, and verification. For an initialization-only request, the assistant creates the project and integrates the selected hardware drivers and middleware. The developer then takes over application code, build, and debugging in VS Code. [Firmware workflow skill](../.claude/skills/pse84-firmware/SKILL.md) · [VS Code handoff](../README.md#hand-off-to-vs-code)

Use the Infineon vendor BSP and local components for this workflow. The TESAIoT SDK firmware defines hardware names and mappings. Its source may guide an implementation, with attribution in the component manifest. SDK and Zephyr builds use their own project checkouts. [Build policy](../README.md) · [Hardware source policy](hardware/README.md)

## 1. Define the change

Record the behavior the user should see, the target board ID and revision, required peripherals and attachments, applicable core scope and per-core execution model, and one observable acceptance criterion per behavior. Include timing, units, limits and failure behavior when they affect the interface. State which existing templates and boards could regress. For a hardware issue, record the SDK reference, observed board behavior, switch positions and open questions. For a host workflow change, record the entry point, supported input, expected output and failure mode.

For example, a QWA309 pot feature can require CM33 bare metal, report all four raw channels over UART, and only report samples as ready when the ADC indicates valid conversion. Compare the SDK channel names with the physical knobs on the test board. The serial spec checks output shape and readiness, and a knob turn checks that the expected channel moves. [QWA309 board sheet](../.claude/skills/qwa309/boards/tesaiot/README.md) · [Pot driver](../.claude/skills/qwa309/bsp_templates/qwa309-pots/component.json) · [QWA309 UART spec](../.claude/skills/pse84-firmware/templates/qwa309-io/tests/qwa309_io.json)

## 2. Design and implement at the owning layer

| If the change affects | Update | Review focus |
| --- | --- | --- |
| A hardware mapping, pin, bus or attachment | The board sheet, and the profile or part definitions if composition must change | SDK naming, actual board revision and evidence, electrical limits, alternate functions, pack availability |
| A driver or register-level interface | The hardware pack's `bsp_templates/<component>/` | Public API, timeout and status behavior, resource claims, owner core, build dependencies |
| Scheduling or communication between cores | The relevant `exec_templates/` component and app entry points | Startup order, one execution model per active core, resource ownership, IPC timeout and compatibility with template source |
| A reusable service | The relevant `func_templates/` component | Board and service APIs, input range, units, error reporting, polling and task behavior |
| App behavior, template selection, or tests | `templates/<app>/` and its applicable `scopes.txt`, `components.txt`, `requires.txt` and test spec | Startup and failure handling, console compatibility, capability checks, acceptance tests |
| PC-side behavior from create through test | The owning host script, reference page and affected caller such as the wizard | CLI contract, existing workspaces, pass and failure paths, logs and expected exit status |

Prototype in a generated app. For a self-directed handoff, open that project in VS Code after initialization. Carry reusable edits back to the tracked layer and regenerate from those sources to verify that a fresh app picks them up. Vendor configuration is generated from `design.modus` and applicable overlays. LVGL-generated files and UI tests come from `ui/ui.json`. Place custom LVGL handlers in `ui_actions.c`. Preserve source attribution and license information in new or revised component manifests. [Layering](../.claude/skills/pse84-firmware/reference/layering.md) · [Component schema](../.claude/skills/pse84-firmware/reference/components.md) · [UI generation](../.claude/skills/ui-designer/SKILL.md)

## 3. Verify the change

Run offline checks first, then build each affected board and variant. These examples assume Git Bash in the repository and require Python. Pick the affected template and component IDs for your change.

```bash
ENGINE=.claude/skills/pse84-firmware
python "$ENGINE/scripts/board_gate.py" selftest
python "$ENGINE/scripts/components.py" variant \
  "$ENGINE/templates/qwa309-io" cm33 cm33=baremetal
python "$ENGINE/scripts/components.py" check tesaiot \
  scope-cm33 baremetal-cm33 ai-kit-board console i2c-scb5 \
  qwa309-pots qwa309-capsense
```

The variant command prints execution IDs. The component check combines those IDs with the template's `components.txt` entries and automatically includes board defaults. Add an expected rejection where the change touches board scope, component claims, the execution model or required options. For instance, the same QWA309 component selection must block on `kit-pse84-ai`. For a dual-core app, verify that the selected IPC implementation supplies the headers and protocol expected by its C entry points. [Current IPC validation gap](architecture-review.md#findings)

| Check | Evidence to record |
| --- | --- |
| Offline preflight | Command, board, variant, expected pass or block, and relevant output |
| Fresh generation and build | `pse84-app.env`, `BUILD: PASS`, warning count, BSP and tool versions, `build/manifest.txt`, and the combined HEX hash |
| Programming and boot | Board ID and revision, image hash, program/verify result, and expected `INFO` and `READY` |
| Automated UART | Test spec path, result and step count, plus log excerpts for failures and skips |
| Physical acceptance | Attachment and switch states, the stimulus, and what was physically observed, such as LED blinking, a press event, a knob movement, or touch response |

Use the [bench instructions in the README](../README.md#run-it-on-the-board) for discovery, approved flashing and test execution. Add a serial step when the change affects an app's output or commands. The runner supports `expect`, `expect_re`, `requires_re` for optional board features, and `interactive` for physical steps. Test representative commands, failures and behavior after reset when relevant. A bus scan confirms an address response. A register read, physical response or rendered screen needs its own evidence. [Serial runner](../.claude/skills/pse84-firmware/scripts/serial_test.py) · [Build, flash and test reference](../.claude/skills/pse84-firmware/reference/build-flash-test.md)

## 4. Review and integrate

- Compare the change against its acceptance criteria and check that each edit is in the owning tracked layer. Check board compatibility and firmware wire contracts, including console command names, reply formats, units, and shared IPC data.
- Include a short summary, tested board and variant combinations, artifact and log references, known limitations, and any unverified combinations in the review. Review both the success path and affected guard or failure paths.
- For a new or changed skill or workflow, use the repository's documented clean-room check before committing. Keep generated projects, local settings, probe identifiers and board dumps out of Git. [Repository guidance](../CLAUDE.md) · [Git ignore rules](../.gitignore)

## 5. Package and hand off

For a build intended for another developer, lab or release, record the source revision, board and variant, components and options, BSP and tool versions, artifact filename and full hash, acceptance evidence, and known limitations. Identify the required accessories and switch states. Use the combined HEX and its manifest from the same passing build. Retain the test spec and relevant logs with the handoff. Keep bench identifiers and personal board backups local.

Before replacing firmware worth retaining, follow the documented backup process. Record the recovery image and compatible board for any rollout that needs rollback. A rebuild on another workstation should use the recorded inputs and compare the new build evidence to the original, especially if Project Creator resolves a different BSP revision. [Recovery procedure](../.claude/skills/pse84-firmware/reference/build-flash-test.md#recovery) · [Build script](../.claude/skills/pse84-firmware/scripts/build.sh)

## 6. Maintain and troubleshoot

Start with the earliest failing gate and capture its log. For a missing tool or wrong BSP, inspect the tool check and project-creation log. For a board mismatch, check the board ID, physical hardware and current bench registration. For runtime failures, collect UART output before changes and record the stimulus and switch state. If a hardware fact is newly verified, add a dated entry to the board sheet and resolve the corresponding open question. Track unresolved work in the backlog with the last verified stage. [Troubleshooting](../.claude/skills/pse84-firmware/reference/troubleshooting.md) · [Hardware cross-check](hardware/tesaiot-pinout-crosscheck.md) · [Backlog](jobs-to-be-done.md)
