# Clean-room run 2026-12-19: lifecycle-ui (requirement -> hand-off -> Auto run -> evidence)

- **Prompt:** `../prompts/lifecycle-ui.md`. Feature: temperature + humidity once per second over
  UART on `kit-pse84-ai`, with an error line when the sensor does not answer; app `lc-clean-test`.
  The agent played the user in the built-in browser and the agent role via `lifecycle_ctl.py`.
  Data folder, apps workspace and port were set in the prompt (scratchpad, port 8531).
- **Change under test:** the new `lifecycle-ui` skill (copied from the firmware lifecycle UI and
  adapted to pse84-firmware).
- **Agent:** general-purpose, no conversation context. 193 tool calls, about 14 min.
- **Verified by the session:**
  - `git status` showed no change under `.claude/`, `CLAUDE.md` or `docs/` from the agent; only
    this session's own new or edited files were there.
  - The bundle and draft bugs were reproduced from the code lines the agent named.
  - The agent left undeletable folders in the session scratchpad (broken `.git` junctions from
    Project Creator). They are outside the repo.

## Stages

| Stage | Result | Evidence |
| --- | --- | --- |
| UI start (env data/apps folder, port 8531) | PASS | HTTP 200; Auto shows the scratchpad workspace |
| Requirement chat round trip | PASS (3 times) | page -> `wait` -> `respond` -> page in about 10 s |
| Proposal accepted + story reviewed | PASS, with friction | US-001 rev 4, 4 criteria, refs `template:sensors`, `component:humidity-sht4x`, `i2c-scb0`, `console` |
| Hand-off export + `validate_handoff.py` | PASS | `requirements-r001.zip`, `VALIDATE: PASS` |
| Auto 1 tools / 1b gates | PASS | `missing/bad=0`, `SELFTEST: PASS 28/28` |
| Auto 2 create | FAIL (environment) | Project Creator: `unable to remove the .git folder ... winapi error, code: 1920` (BSP junction); same from the shell with `hello-world` |
| Auto 3 build and later | not reached | no Approve, no observation, no flash |
| Evidence bundle | FAIL on the page | `StreamlitAPIException` (button key = session key); the store function worked |
| Server stop | PASS | own process only |

## Findings and triage

| # | Finding | Class | Fix | Status |
| --- | --- | --- | --- | --- |
| 1 | Project Creator fails removing a BSP `.git` junction (`winapi error 1920`) in a workspace under `AppData\Local\Temp`; also from the shell, outside the UI | noise (environment) | not a lifecycle-ui issue; recorded in backlog item 12 with the conditions; recheck create in a normal workspace | open |
| 2 | A failed create leaves `<ws>/<app>/`; `new_app.sh` refuses an existing folder, so Retry repeats the failure | doc-fix | SKILL stage table: remove or rename the folder before Retry, or start a run with another app name | done |
| 3 | "Prepare bundle" raises `StreamlitAPIException` (button key equals the session key); nothing is shown | script-fix | separate keys (`bundle-btn-`, `bundle-data-`), errors shown through `act()`; new AppTest case `test_auto_page_prepares_the_evidence_bundle` | done |
| 4 | `StopIteration` in `select_draft` after saving Scope on a fresh data folder | script-fix | a stale selector entry keeps the current draft instead of raising | done |
| 5 | SKILL does not say `lifecycle_ctl.py` needs the server's `PSE84_LC_DATA` | doc-fix | "Every process must see the same `PSE84_LC_DATA`" | done |
| 6 | Replacing an unapplied proposal: two identical labels, order undocumented, no withdraw | doc-fix + feature | proposals numbered `#n` in arrival order; SKILL: say which number a new `create` replaces; withdraw = backlog 12 | doc/script done, feature open |
| 7 | `update` needs every criterion's test intent, but the context summaries omitted it; `selected_story_id` only from the chat topic | script-fix + doc-fix | summaries now carry `test_intent` and `requires_hardware`; SKILL explains `selected_story_id` | done |
| 8 | `wait` output shows mojibake on a cp1252 console | script-fix | `lifecycle_ctl.py` writes UTF-8 | done |
| 9 | Hand-off zip location and `validate_handoff.py` usage not in SKILL; no confirmation on Save | doc-fix | SKILL: `<data>/projects/<id>/handoffs/requirements-rNNN.zip`, `validate_handoff.py <zip>` | done (toasts: accepted) |
| 10 | Accepting a proposal does not review it; the reviewed tick lives in the story editor | doc-fix | SKILL: the user ticks the review box and saves; what the hand-off needs | done |
| 11 | Auto run is not linked to the Requirement hand-off / stories | feature | backlog item 12, SKILL Open items | open |
| 12 | Sidebar run list says "idle" while the panel says "failed" | accepted | SKILL: the list is drawn at page load; reload to refresh | done |
| 13 | Requirement page labels are Thai only | accepted | SKILL lists the Thai tab names | done |
| 14 | Tab underline once showed the wrong tab | noise | Streamlit rendering | - |

Suite after the fixes: 47 passed. Re-running the clean-room agent is due after create works in a normal
workspace (finding 1). The fixes did not change the workflow.
