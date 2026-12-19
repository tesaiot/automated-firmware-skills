---
name: lifecycle-ui
description: Local browser workspace for the whole PSOC Edge E84 / TESAIoT firmware lifecycle - Requirement page (user stories + acceptance criteria + test intent, checked against a capability snapshot of the pse84-firmware engine and hardware packs, exported as a versioned Design hand-off; the chat is answered by this Claude Code session via lifecycle_ctl.py), Auto page (runs the pse84-firmware scripts stage by stage - tools, gate selftest, create with the user's core scope/model, build, connect, flash only after the user's Approve click bound to the image hash, UART test, physical checks the user records, delete - with gates, live logs, artifacts and an evidence bundle for review/hand-off) and IDE page (create, then open VS Code). Use when the user wants a UI / dashboard / browser page to plan, track or run the firmware lifecycle, to collect requirements, to run create-build-flash-test from the browser, or to package evidence for review ("lifecycle UI", "เปิดหน้า lifecycle", "หน้าเว็บจัดการงาน firmware").
---

# lifecycle-ui - requirement, run, evidence in one local page

```
Requirement page  --(chat request)-->  <data>/projects/*/state.json  <--(wait / respond)--  this session
       | stories + criteria + test intent, refs to templates/components of a pinned snapshot
       v  export: requirements-rNNN.zip (offered to Design; acceptance pending)
Auto page  -->  runstudio.runner (own process)  -->  pse84-firmware/scripts/*.sh|py  (unchanged)
       | gate line + exit code decide; ACTION: -> waits for you; flash -> Approve click (image hash, once)
       v  evidence bundle: EVIDENCE.md + run record + logs + pse84-app.env + build/manifest.txt + specs
```

The UI never builds, flashes or decides on its own: every stage is a `pse84-firmware` script
with its own gates; this skill only orders them, shows them and records results.

## Start (only when the user asks for the UI)

```bash
cd .claude/skills/lifecycle-ui
python -m pip install -r requirements.txt          # once per PC: streamlit, requests, jsonschema
python -m streamlit run streamlit_app.py --server.port 8501
```
Run it in the background (`run_in_background: true`). It binds 127.0.0.1 only. Pages:
`http://127.0.0.1:8501` (Requirement - its labels are Thai: tabs เริ่มต้น / 1 · ขอบเขต / 2 · สนทนา /
3 · ตรวจทาน / 4 · ส่งต่อ Design), `/Auto`, `/IDE` (English). To look at it yourself, use the built-in
browser (`preview_start url=http://127.0.0.1:8501/`). Stop it when the user is done.

Per-PC data (drafts, snapshots, runs, logs) lives in `~/.pse84-lifecycle` (`PSE84_LC_DATA` to move
it), outside the repo and Dropbox; apps go to the same workspace as the scripts (`PSE84_WS` /
`pse84.local.env`). Nothing of it is committed. **Every process must see the same `PSE84_LC_DATA`**:
if the server was started with it, set it for `lifecycle_ctl.py` too, or `wait` watches another folder.
The Auto sidebar warns when the apps workspace is on a drive this PC does not have (a Dropbox-synced
`pse84.local.env` from another PC) - fix `PSE84_WS` first.

## Requirement page: this session is the agent

The chat queues a request; answer it from this session (same pattern as ui-designer's `ui_ctl.py`):

```bash
CTL=.claude/skills/lifecycle-ui/scripts/lifecycle_ctl.py
python $CTL wait --timeout 600          # background; prints LIFECYCLE: REQUEST + message + compact context
python $CTL respond --project <id> --request <id> --response reply.json
python $CTL runs --last 5               # what the Auto page ran (read only)
```

`reply.json` = `{"reply": "...", "questions": ["..."], "proposals": [...]}` - format in
`reqstudio/llm.py` (`SYSTEM_PROMPT`) and `schemas/agent-response.schema.json`. Rules for the reply:

- Reply in the user's language. One story per **user goal** (not per driver or component); each
  criterion measurable, with a test intent (UART line, physical stimulus + observation) and
  `requires_hardware`.
- `capability_refs` only from `context.available_capability_refs` (`template:<id>`,
  `component:<id>`); keep feasibility `unknown` without a fitting ref. Pins and parts only from the
  board sheets; a QWA309 part (pots, SW4/SW5, LED matrix, CapSense) needs board `tesaiot` - on
  `kit-pse84-ai` say so instead of proposing it (board-scope gate).
- Never decide core scope / execution model or component options for the user: put them in
  `questions` (CLAUDE.md).
- Proposals are drafts, listed `#1, #2 ...` in the Review tab (3 · ตรวจทาน) in arrival order. Before
  a story exists, a corrected proposal is a second `create`: say in `reply` which number it replaces,
  so the user rejects the old one (ไม่ใช้ข้อเสนอนี้). After acceptance, use `update` with the story's
  `base_revision`, sending every criterion again (text, test_intent, requires_hardware - all in the
  context). A story is `selected_story_id` only when the user picks it as the chat topic.
- Accepting a proposal does **not** review it: the user opens the saved-story editor, ticks
  "ฉันตรวจทาน..." and saves. Hand-off needs every story reviewed, `supported` with a reason and
  refs, and no open questions.
- Nothing you send edits a story. A stale or cancelled request is refused (`LIFECYCLE: FAIL`);
  wait for the next one.
- Export (tab 4) writes `<data>/projects/<id>/handoffs/requirements-rNNN.zip` (also offered as a
  download); check it with `python scripts/validate_handoff.py <zip>`.

The page's other agent modes: Manual / offline, or a local Ollama / OpenAI-compatible server.

## Auto page: stages and what stays with the user

| Stage | Script (pse84-firmware/scripts) | Passes on | The user's part |
| --- | --- | --- | --- |
| 1 tools | `check_tools.sh <board>` | `missing/bad=0` | install what is missing |
| 1b gates | `board_gate.py selftest` | `SELFTEST: PASS` | - |
| 2 create | `new_app.sh <board> <app> "" <template> --scope .. --model ..` | `Created ` | **scope/model chosen in the sidebar** (template `scopes.txt`); `ACTION: CHOOSE` -> answer, Retry. A failed create can leave `<ws>/<app>/` behind and `new_app.sh` refuses an existing folder: remove or rename it before Retry (or create a new run with another app name) |
| 3 build | `build.sh <app>` | `BUILD: PASS` (exit 2 = warnings, not a pass) | - |
| 4 connect | `discover.sh <board>` | `IDENTITY: PASS` | plug the board; `ACTION: CONNECT` -> Retry |
| 5 flash | `flash.sh <app> --yes` | `FLASH: PASS` | **Approve** (stops first; bound to `build/app_combined.hex` sha256 and board, used once); `ACTION: JUMPER` -> set it, Retry |
| 6 UART test | `serial_test.py auto <app>/tests/<spec>.json ...` | `RESULT: PASS` | - (interactive steps are not run here) |
| 7 physical | built-in `observe` | `OBSERVED: PASS` | **do each check and type what you did and saw** (checks = the spec's interactive steps) |
| 16 delete | built-in `delete_app` | `DELETE: done` | Approve (this app folder only; board untouched) |

IDE flow: tools, create, `open_ide.sh` (VS Code + ModusToolbox extension); build/program/debug in the IDE.

Templates in the sidebar are only those the board-scope gate allows on the chosen board. For a
custom component selection or options, use the `web-wizard` form and run its command, not this page.

The sidebar's run list is drawn when the page loads; the stage panel on the right is live (1 s).
Reload the page to refresh the list.

Rules for you while the page is used: never click Approve or record an observation for the user;
do not run `serial_test.py`, `sensor_debug.py` or the sensor-debug live view while a test stage
runs (one COM port owner); relay what a waiting stage asks. After a failure, read the stage log
(page or `<data>/runs/<run>/logs/`) and fix at the owning layer (`docs/development-lifecycle.md` §2).

## Review and hand-off

When stages passed, **Review / hand-off: evidence bundle** zips `EVIDENCE.md` (board, scope/model,
combined-HEX bytes + sha256, gate per stage, physical checks, build manifest with tool and library
versions), the run record and stage logs, and the app's `pse84-app.env`, `build/manifest.txt`,
test specs and test logs. No probe serials, COM ports or flash dumps. Skipped stages show as
skipped and add no evidence. Before committing a skill change found this way: `cleanroom-test`.

Phase rules (Requirement -> Design -> Code gen -> Test, who owns what, where findings go):
[reference/phases.md](reference/phases.md).

## Files

| Path | Content |
| --- | --- |
| `streamlit_app.py` | Requirement page (Thai UI): scope, chat, review, Design hand-off |
| `pages/1_Auto.py`, `pages/2_IDE.py`, `runstudio/ui.py` | run pages |
| `providers/pse84.json` | stage manifest: commands, gates, approval, artifacts, flows |
| `runstudio/store.py`, `runner.py`, `builtin.py` | run records, detached stage runner, delete/observe steps |
| `reqstudio/engine.py` | live boards / templates / components from pse84-firmware + packs |
| `reqstudio/capabilities.py` | immutable capability snapshots + drift check |
| `reqstudio/contracts.py`, `bridge.py`, `llm.py`, `jsonio.py` | drafts, hand-off ZIP, agent queue, local-model adapters, atomic JSON |
| `scripts/lifecycle_ctl.py` | session side: wait / respond / runs |
| `scripts/validate_handoff.py` | `VALIDATE: PASS` = ZIP integrity + structure (not engineering acceptance) |
| `tests/` | `python -m pytest tests -q` (no board needed) |

## Open items

- A run does not yet record which Requirement hand-off / stories it implements (backlog item 12).
- The agent cannot withdraw an unapplied proposal; the user rejects the replaced one.
- Not yet verified from the page on a board: create, build, flash, UART test, physical check
  (clean-room 2026-12-19 stopped at create on a Project Creator error in a Temp workspace).
