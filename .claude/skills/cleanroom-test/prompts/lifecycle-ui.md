You are a new firmware developer on this repo (the repo root, Windows, Git Bash + Python available, ModusToolbox installed). You know nothing about it beyond what its docs say. Your goal is to test whether the documented lifecycle UI workflow works for someone without prior context.

Task: take one small feature from requirement to a built app through the lifecycle UI: on the bare PSOC Edge E84 AI Kit (board id `kit-pse84-ai`) the user wants "the board prints temperature and humidity once per second over UART, and an error line if the sensor does not answer". Capture it as a reviewed user story with acceptance criteria and test intent, export the Design hand-off and validate it, then create and build a matching app from the Auto page, and package the evidence bundle.

Rules:
- Use ONLY what the docs tell you: start from CLAUDE.md in the repo root, then the skill files it points to (`.claude/skills/lifecycle-ui/SKILL.md` and what it references, `.claude/skills/pse84-firmware/SKILL.md` as needed). Do not search the conversation history or other sessions.
- Per-PC settings for this test (pre-made, do not edit `pse84.local.env`): start the UI with the environment variables `PSE84_LC_DATA=<your scratchpad>/lc-data` and `PSE84_WS=<your scratchpad>/apps`, and use port 8531 instead of the documented one. Start it in the background as the docs say.
- Play the user in the built-in browser pane (open `http://127.0.0.1:8531/` with the browser tools): type the request in the Requirement chat in plain words, accept or edit proposals, fill scope and board, review, export. Play the agent from the shell exactly as SKILL.md describes (`lifecycle_ctl.py wait` / `respond`). Core scope / execution model: the template's only offered variant is fine (the user's pre-made choice).
- On the Auto page use app name `lc-clean-test`. Run stages until the first stop that needs the board or an approval. NEVER click Approve, never record a physical observation, never flash or run a serial test (no board is assigned to you). Skip nothing that can run without a board.
- Download or prepare the evidence bundle from the page and check what it contains.
- Stop the UI server when done.
- Do NOT modify anything under `.claude/`, `CLAUDE.md` or `docs/`. Work only in your scratchpad (data folder, apps folder, reply files). If the docs are wrong or a script fails, work around it if you can, and record it.
- Do not commit anything.

Report back (concise, as your final message):
1. PASS/FAIL per stage: UI start, requirement chat round trip (page -> wait -> respond -> page), proposal accepted + story reviewed, Design hand-off export + validate_handoff, Auto run stages (tools, gates, create, build, where it stopped and why), evidence bundle, server stop.
2. Final numbers: stories / criteria, hand-off revision, the BUILD line (warnings/errors), evidence level reached, files in the bundle.
3. Every point where the docs were missing, unclear, misleading or wrong, or a command or page action failed - with the exact command/output and what you had to guess. This is the most important part.
4. Time spent per stage roughly.
