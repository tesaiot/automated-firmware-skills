# Hardware notes

[ภาษาไทย](README.th.md)

Research and evidence for people. Verified facts the agent uses are in the skill's board sheets:
[kit-pse84-ai](../../.claude/skills/psoc-e84-ai-kit/boards/kit-pse84-ai/README.md) ·
[tesaiot](../../.claude/skills/qwa309/boards/tesaiot/README.md).

| File | Content |
| --- | --- |
| [tesaiot-pinout-crosscheck.md](tesaiot-pinout-crosscheck.md) | rev1 pinout image vs SDK/schematic vs BSP, row by row, plus open questions |

## Sources

| Key | Source | Use for |
| --- | --- | --- |
| UG | Infineon KIT_PSE84_AI kit guide 002-41506 Rev *B - <https://www.infineon.com/assets/row/public/documents/30/44/infineon-kit-pse84-ai-user-guide-usermanual-en.pdf> | AI Kit parts, connectors, addresses |
| RN / QSG | Release notes / quick start (same folder: `...-release-notes-usermanual-en.pdf`, `...-qsg-usermanual-en.pdf`) | kit revisions (Rev *A: USB camera replaces DVP), MTB ≥ 3.5 |
| BSP | <https://github.com/Infineon/TARGET_KIT_PSE84_AI> (`config/design.modus`) | Vendor BSP pin configuration, aliases and generated initialization |
| Zephyr | <https://docs.zephyrproject.org/latest/boards/infineon/kit_pse84_ai/doc/index.html> | clocks, boot source |
| SDK | <https://github.com/tesaiot/tesaiot-pse84-devkit-sdk> · `bento_libs/claw/kit-tesaiot-pse84-ai/` | Project reference for pins, buses, addresses and part names |
| SDK web | <https://tesaiot.github.io/tesaiot-pse84-devkit-sdk/> | Hardware overview and examples. Use the SDK firmware and board sheets for reference mappings and names. |
| Examples | <https://github.com/orgs/Infineon/repositories?q=mtb-example-psoc-edge> | code examples (`examples.sh` lists those for the BSP) |

## Source priority (when they disagree)

Use the TESAIoT SDK firmware's mappings and names, as recorded in the board sheets. The vendor BSP, schematic and Infineon guide provide configuration and hardware context. Record differences observed on the physical board with its revision, test conditions and date. The board sheets document both the reference mapping and applicable bench observations. Raise unresolved pins before using them in firmware. [Project hardware policy](../../CLAUDE.md)

| Input | SDK or firmware name | Pin | Label on the inspected board |
| --- | --- | --- | --- |
| AI Kit user button | USER Button 1 (`USER_BTN1`). The SDK gives SW2 as its silkscreen. | P7.0 | SW1. The Infineon Rev *B guide also uses SW1 and identifies SW2 as reset. |
| First QWA309 user button | SW4 | P17.5 | SW5 on rev1 |
| Second QWA309 user button | SW5 | P17.7 | SW6 on rev1 |

Use the SDK name and pin in firmware instructions. Include the observed label when asking someone to press a button on the bench. [AI Kit board sheet](../../.claude/skills/psoc-e84-ai-kit/boards/kit-pse84-ai/README.md) · [TESAIoT board sheet](../../.claude/skills/qwa309/boards/tesaiot/README.md)

Follow the [hardware-to-app reference](../firmware-reference.md) to turn board facts into component selections, app behavior and test evidence.
