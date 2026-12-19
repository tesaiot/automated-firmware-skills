# Lifecycle phases for PSE84 apps

How the lifecycle UI's phases map onto this repository's skills and onto
[docs/development-lifecycle.md](../../../../docs/development-lifecycle.md). The UI records and
orders the work; the engineering stays in `pse84-firmware` and the support skills.

```
Requirement -> Design -> Code gen -> Test -> Review / hand-off
findings return to the phase that owns the problem; a change re-opens only what it affects
```

## Who owns what

| Phase | Owned output | Done when | Skills / tools |
| --- | --- | --- | --- |
| Requirement | stories, criteria with test intent, constraints, Design hand-off ZIP | the user reviewed every story, each criterion has a test intent, no open question or feasibility gap in the offered scope, snapshot not stale | Requirement page, `lifecycle_ctl.py`, board sheets |
| Design | layer mapping, component selection, core scope / model per core, interfaces, test plan | every offered criterion maps to a layer and a check; the components gate accepts the selection | `pse84-firmware` (layering, components), `web-wizard`, `ui-designer` for display UIs |
| Code gen | app (`new_app.sh`), owned edits carried back to tracked layers, `BUILD: PASS` + `build/manifest.txt` | fresh generation from tracked sources builds with 0 warnings | Auto / IDE pages, `pse84-firmware` |
| Test | flash, UART spec results, physical observations, findings | required checks pass for **this** image (hash) and board | Auto page, `serial_test.py`, `sensor-debug`, `hw-troubleshooting` |
| Review / hand-off | evidence bundle, known limits, untested combinations | reviewer checked criteria vs evidence; skill changes passed `cleanroom-test` | Auto page bundle, `cleanroom-test` |

One writer per artifact. Ask the user through one conversation (this session), not several agents.
A role label is not an independent review.

## Requirement

- Keep the user's words. One story per user goal; criteria measurable (timing, units, limits,
  failure behaviour where they matter) and each with a test intent: UART line / command reply, or a
  physical stimulus and what must be seen.
- Reference only snapshot keys (`template:<id>`, `component:<id>`). `supported` needs a fitting
  reference and a reason; otherwise `unknown`, `needs-spike` or `unsupported`, kept visible.
- Board scope: QWA309 parts exist only on `tesaiot`. A requirement for them on `kit-pse84-ai` is
  unsupported there - record it, offer `tesaiot`.
- Scope / execution model per core and component options are the user's decisions; record them as
  open questions until answered.
- Export = offered to Design, acceptance pending. `validate_handoff.py` checks integrity and
  structure, not feasibility or behaviour.

## Design

Consume the exact ZIP revision. For each criterion choose the owning layer (board sheet, bsp /
exec / func component, template, host script - table in development-lifecycle.md §2), the
components (`components.py check <board> <ids>`), the core scope and model per core (user's
choice), and how it is checked (spec step, `requires_re`, interactive step, live view). Return
ambiguous behaviour to Requirement; never weaken a criterion to fit a template. A component marked
`planned` is not available to users.

## Code gen

Create through `new_app.sh` (Auto / IDE page, or the wizard command); prototype in the app, carry
reusable edits back to the tracked layer, regenerate and rebuild to prove a fresh app picks them up.
Generated files (`ui_gen.*`, BSP config from `design.modus`) are never hand-edited. Build evidence
= `BUILD: PASS`, warning count, `build/manifest.txt` (tools, libraries, HEX sha256). A build is not
behaviour.

## Test

- Flash only after the user's approval for that image and board (Auto page Approve, used once).
- UART: `RESULT: PASS (n/m passed, k skipped)` covers only the steps that ran; skipped or
  `requires_re`-filtered steps are not evidence.
- Physical: the user does the stimulus and records what was seen; the page never sets it.
- Findings go to the owner: unclear criterion -> Requirement; wrong layer, pin or interface ->
  Design; code defect -> Code gen; spec, capture or bench fault -> Test (hw-troubleshooting).
  Keep the failing log and the reproducer; re-run affected checks on the new image.
- A changed image does not inherit earlier results; NOT RUN stays NOT RUN.

## Review / hand-off

Bundle from the run (EVIDENCE.md + logs + manifest + specs). Add in the review: tested board and
variant combinations, known limits, what was not tested. Keep probe serials, COM ports and flash
dumps local. A release-worthy image keeps its HEX + manifest from the same passing build; back up
firmware worth keeping before replacing it (`backup.sh`).
