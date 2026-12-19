"""Stage manifest and durable run records for the Auto and IDE pages (pse84-firmware engine).

A run is one app on one board: a folder <data>/runs/<run_id>/ with
    run.json        the record (stages, states, approvals); written atomically
    events.jsonl    append-only history of every state change
    logs/           one raw log per stage attempt
The UI only reads and writes these files; `runstudio.runner` executes the stages in its own
process, so a run continues when the browser closes. A stage is passed only by its script's exit
code and gate line - nothing here can mark a stage passed by hand.
"""
from __future__ import annotations

import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import io
import uuid
import zipfile
from pathlib import Path

from reqstudio import engine
from reqstudio.jsonio import atomic_json, read_json

ROOT = Path(__file__).resolve().parents[1]
STATES = ("queued", "running", "passed", "warnings", "failed", "waiting", "skipped", "cancelled")
EVIDENCE = ("none", "created", "built", "flashed", "tested", "observed")
APP_NAME = re.compile(r"^[a-z][a-z0-9-]{1,19}$")
HEARTBEAT_STALE_S = 8


def data_directory() -> Path:
    return Path(os.environ.get("PSE84_LC_DATA", str(Path.home() / ".pse84-lifecycle"))).expanduser()


def runs_directory() -> Path:
    return data_directory() / "runs"


def now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S")


# ---- provider manifests -------------------------------------------------------------------------

def manifests_directory() -> Path:
    return Path(os.environ.get("PSE84_LC_PROVIDERS", str(ROOT / "providers")))


def load_manifests() -> dict[str, dict]:
    values = {}
    for path in sorted(manifests_directory().glob("*.json")):
        value = json.loads(path.read_text(encoding="utf-8"))
        if value.get("schema") != 1:
            continue
        ids = [s["id"] for s in value["stages"]]
        if len(ids) != len(set(ids)):
            raise ValueError(f"{path.name}: duplicate stage id")
        value.setdefault("flows", {"auto": ids})
        if value.get("targets") == "engine":
            value["targets"] = engine_targets()
        for name, flow in value["flows"].items():
            if set(flow) - set(ids):
                raise ValueError(f"{path.name}: flow {name!r} names an unknown stage")
        value["_file"] = str(path)
        values[value["id"]] = value
    return values


def engine_targets() -> list[dict]:
    """Boards from the hardware packs; per board the templates the board-scope gate allows."""
    templates = engine.templates()
    return [{"board": b["id"], "label": b["name"], "skill": "pse84-firmware",
             "templates": [t["id"] for t in templates if b["id"] in t["boards"]],
             "variants": {t["id"]: t["variants"] for t in templates if b["id"] in t["boards"]}}
            for b in engine.boards()]


def provider_repo(manifest: dict) -> Path:
    """The project folder the stage scripts run in (holds .claude/ and pse84.local.env)."""
    override = os.environ.get(manifest.get("env", ""), "")
    if override:
        return Path(override).resolve()
    if manifest.get("repo"):
        return (Path(manifest["_file"]).resolve().parent.parent / manifest["repo"]).resolve()
    return engine.repo_root()


def scripts_dir(manifest: dict, skill: str) -> Path:
    repo = provider_repo(manifest)
    for candidate in (repo / ".claude" / "skills" / skill / "scripts", repo / "skills" / skill / "scripts"):
        if candidate.is_dir():
            return candidate
    return repo / ".claude" / "skills" / skill / "scripts"


def workspace() -> Path | None:
    """This PC's apps workspace, the same rule as env.sh: PSE84_WS, then pse84.local.env, then <project>/apps."""
    if os.environ.get("PSE84_WS"):
        return Path(os.environ["PSE84_WS"])
    root = engine.repo_root()
    settings = root / "pse84.local.env"
    if settings.is_file():
        for line in settings.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.strip().startswith("PSE84_WS="):
                value = line.split("=", 1)[1].split("#", 1)[0].strip().strip('"')
                if value:
                    return Path(value)
    return root / "apps"


def find_bash() -> str:
    """Git Bash, never WSL's bash.exe in System32 (the provider scripts need Git Bash on Windows)."""
    if os.environ.get("PSE84_LC_BASH"):
        return os.environ["PSE84_LC_BASH"]
    if os.name == "nt":
        for base in (os.environ.get("ProgramFiles", r"C:\Program Files"), os.environ.get("LOCALAPPDATA", "") + r"\Programs"):
            candidate = Path(base) / "Git" / "bin" / "bash.exe"
            if candidate.is_file():
                return str(candidate)
    return shutil.which("bash") or "bash"


def target_of(manifest: dict, board: str) -> dict:
    for target in manifest["targets"]:
        if target["board"] == board:
            return target
    raise ValueError(f"board {board!r} is not a target of provider {manifest['id']!r}")


def flow_stages(manifest: dict, flow: str) -> list[str]:
    """Labels of the stages one flow runs, in order."""
    by_id = {s["id"]: s["label"] for s in manifest["stages"]}
    return [by_id[i] for i in manifest["flows"].get(flow, [])]


# ---- run records --------------------------------------------------------------------------------

def run_dir(run_id: str) -> Path:
    if not re.fullmatch(r"[0-9]{8}-[0-9]{6}-[0-9a-f]{6}", run_id):
        raise ValueError("Invalid run ID")
    return runs_directory() / run_id


def new_run(provider_id: str, board: str, template: str, app: str, flow: str = "auto", variant: int = 0) -> dict:
    manifests = load_manifests()
    if provider_id not in manifests:
        raise ValueError(f"Unknown provider {provider_id!r}")
    manifest = manifests[provider_id]
    target = target_of(manifest, board)
    if flow not in manifest["flows"]:
        raise ValueError(f"Provider {provider_id!r} has no flow {flow!r}")
    specs = {s["id"]: s for s in manifest["stages"]}
    if template not in target["templates"]:
        raise ValueError(f"Template {template!r} is not offered for {board}")
    if not APP_NAME.fullmatch(app):
        raise ValueError("App name: 2-20 characters, lower-case letters, digits and '-', starting with a letter")
    if not scripts_dir(manifest, target["skill"]).is_dir():
        raise ValueError(f"Skill scripts not found: {scripts_dir(manifest, target['skill'])}")
    variants = target.get("variants", {}).get(template, [])
    if variants and not 0 <= variant < len(variants):
        raise ValueError("Choose a core scope / execution model from the template's scopes.txt")
    chosen = variants[variant] if variants else None
    ws = workspace()
    run_id = f"{time.strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:6]}"
    run = {"schema": 1, "run_id": run_id, "created": now(), "updated": now(), "provider": provider_id, "flow": flow,
           "provider_label": manifest["label"], "board": board, "board_label": target.get("label", board),
           "skill": target["skill"], "template": template, "app": app, "variant": chosen,
           "app_dir": str(ws / app).replace("\\", "/") if ws else "",
           "manifest_sha256": hashlib.sha256(Path(manifest["_file"]).read_bytes()).hexdigest(),
           "stages": [{"id": s["id"], "label": s["label"], "state": "queued", "attempts": 0, "gate": "", "exit": None,
                       "action": None, "note": "", "started": "", "ended": "", "seconds": None, "log": ""}
                      for s in (specs[i] for i in manifest["flows"][flow])],
           "approvals": {}}
    folder = run_dir(run_id)
    (folder / "logs").mkdir(parents=True)
    atomic_json(folder / "run.json", run)
    append_event(run_id, {"event": "created", "flow": flow, "provider": provider_id, "board": board, "template": template, "app": app})
    return run


def load_run(run_id: str) -> dict | None:
    return read_json(run_dir(run_id) / "run.json")


def save_run(run: dict) -> None:
    run["updated"] = now()
    atomic_json(run_dir(run["run_id"]) / "run.json", run)


def list_runs(flow: str | None = None) -> list[dict]:
    """All runs, newest first; with `flow`, only that flow's (records from before flows count as "auto")."""
    values = []
    for path in runs_directory().glob("*/run.json"):
        value = read_json(path)
        if value and value.get("schema") == 1 and flow in (None, value.get("flow", "auto")):
            values.append(value)
    return sorted(values, key=lambda r: r["run_id"], reverse=True)


def append_event(run_id: str, event: dict) -> None:
    line = json.dumps({"at": now(), **event}, ensure_ascii=False)
    with (run_dir(run_id) / "events.jsonl").open("a", encoding="utf-8", newline="\n") as output:
        output.write(line + "\n")


def events(run_id: str) -> list[dict]:
    path = run_dir(run_id) / "events.jsonl"
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def stage(run: dict, stage_id: str) -> dict:
    return next(s for s in run["stages"] if s["id"] == stage_id)


def stage_spec(run: dict, stage_id: str) -> dict:
    manifest = load_manifests()[run["provider"]]
    return next(s for s in manifest["stages"] if s["id"] == stage_id)


def next_stage(run: dict) -> dict | None:
    """The first stage that is not passed or skipped (the one the runner would look at next)."""
    return next((s for s in run["stages"] if s["state"] not in ("passed", "skipped")), None)


def summary(run: dict) -> str:
    states = [s["state"] for s in run["stages"]]
    for state in ("running", "waiting", "failed", "warnings", "cancelled"):
        if state in states:
            return state
    if all(s in ("passed", "skipped") for s in states):
        return "done"
    return "idle"


def evidence(run: dict) -> str:
    """Highest evidence level reached by passed stages, in stage order (a skipped stage adds none)."""
    manifest = load_manifests().get(run["provider"])
    level = "none"
    if not manifest:
        return level
    specs = {s["id"]: s for s in manifest["stages"]}
    for record in run["stages"]:
        spec = specs.get(record["id"], {})
        if record["state"] == "passed" and spec.get("evidence"):
            if EVIDENCE.index(spec["evidence"]) > EVIDENCE.index(level):
                level = spec["evidence"]
    return level


# ---- placeholders, artifacts, approvals ----------------------------------------------------------

def test_spec(run: dict) -> str:
    """The app's UART test spec: tests/<template_with_underscores>.json, else its first spec (not liveview)."""
    tests = Path(run["app_dir"]) / "tests" if run["app_dir"] else None
    preferred = run["template"].replace("-", "_")
    if tests and tests.is_dir() and not (tests / f"{preferred}.json").is_file():
        specs = sorted(p.stem for p in tests.glob("*.json") if p.stem != "liveview")
        if specs:
            return specs[0]
    return preferred


def substitutions(run: dict) -> dict[str, str]:
    manifest = load_manifests()[run["provider"]]
    repo = provider_repo(manifest)
    return {"bash": find_bash(), "python": sys.executable, "repo": repo.as_posix(),
            "scripts": scripts_dir(manifest, run["skill"]).as_posix(), "board": run["board"],
            "app": run["app"], "app_dir": run["app_dir"], "template": run["template"],
            "spec": test_spec(run), "ts": time.strftime("%Y%m%d-%H%M%S"),
            "ws": str(workspace() or "").replace("\\", "/"), "run_dir": run_dir(run["run_id"]).as_posix()}


def command(run: dict, stage_id: str, approved: bool = False) -> list[str]:
    spec, values = stage_spec(run, stage_id), substitutions(run)
    builtin = [sys.executable, "-B", str(ROOT / "runstudio" / "builtin.py")]
    if spec.get("builtin") == "delete_app":                    # the manager's own per-app step (runstudio/builtin.py)
        ws = workspace()
        return (builtin + ["delete_app", run["app_dir"], str(ws) if ws else "", spec["marker"]]
                + ([spec["approve_flag"]] if approved else []))
    if spec.get("builtin") == "observe":                        # physical checks recorded by a person
        return builtin + ["observe", str(run_dir(run["run_id"])), str(Path(run["app_dir"]) / "tests" / f"{values['spec']}.json")]
    argv = []
    for part in spec["argv"]:
        if part == "{variant}":
            argv += engine.variant_args(run["variant"]) if run.get("variant") else []
        else:
            argv.append(part.format(**values))
    if approved and spec.get("approve_flag"):
        argv.append(spec["approve_flag"])
    return argv


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as source:
        for block in iter(lambda: source.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def bound_file(run: dict, stage_id: str) -> Path | None:
    """The image an approval is tied to (manifest 'binds' glob inside the app folder), if any."""
    pattern = stage_spec(run, stage_id).get("binds")
    if not pattern or not run["app_dir"]:
        return None
    matches = sorted(glob.glob(str(Path(run["app_dir"]) / pattern)))
    return Path(matches[0]) if matches else None


def artifacts(run: dict) -> list[dict]:
    """Files named by the manifest's artifact globs, with the stage that produces them."""
    rows, seen = [], set()
    manifest = load_manifests().get(run["provider"])
    if not manifest or not run["app_dir"] or not Path(run["app_dir"]).is_dir():
        return rows
    base = Path(run["app_dir"])
    in_run = {record["id"] for record in run["stages"]}
    for spec in manifest["stages"]:
        if spec["id"] not in in_run:
            continue
        for pattern in spec.get("artifacts", []):
            for match in sorted(glob.glob(str(base / pattern))):
                path = Path(match)
                if not path.is_file() or path in seen:
                    continue
                seen.add(path)
                size = path.stat().st_size
                rows.append({"stage": spec["id"], "file": path.relative_to(base).as_posix(), "bytes": size,
                             "modified": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(path.stat().st_mtime)),
                             "sha256": file_sha256(path) if size <= 64 * 1024 * 1024 else "", "path": str(path)})
    return rows


def approve(run: dict, stage_id: str) -> None:
    """Record the developer's yes for one waiting stage, tied to the action text and the image hash."""
    record = stage(run, stage_id)
    if record["state"] != "waiting" or not record["action"] or record["action"]["kind"] != "APPROVE":
        raise ValueError("Only a stage waiting on ACTION: APPROVE can be approved")
    if spec_changes_board(run, stage_id) and not bound_file(run, stage_id):
        raise ValueError("No image to approve: build the app first")
    if not stage_spec(run, stage_id).get("approve_flag"):
        raise ValueError("This stage has no approval flag in the manifest")
    bound = bound_file(run, stage_id)
    run["approvals"][stage_id] = {"at": now(), "action": record["action"]["text"], "board": run["board"],
                                 "file": str(bound) if bound else "", "sha256": file_sha256(bound) if bound else ""}
    save_run(run)
    append_event(run["run_id"], {"event": "approved", "stage": stage_id, "sha256": run["approvals"][stage_id]["sha256"]})


def spec_changes_board(run: dict, stage_id: str) -> bool:
    return bool(stage_spec(run, stage_id).get("changes_board"))


def hold_for_approval(run: dict, record: dict) -> None:
    """approve_first: stop before running, because the script itself refuses without the flag."""
    spec = stage_spec(run, record["id"])
    bound = bound_file(run, record["id"])
    text = spec.get("approve_text", f"run {record['label']}").format(**substitutions(run))
    image = f" image {bound.name}" if bound else " (no image built yet)"
    record.update(state="waiting", note="", action={"kind": "APPROVE", "text": f"ACTION: APPROVE {text};{image}"})
    save_run(run)
    append_event(run["run_id"], {"event": "approval_requested", "stage": record["id"]})


# ---- physical checks (a person records what they did and saw) -----------------------------------

def observations_file(run_id: str) -> Path:
    return run_dir(run_id) / "observations.json"


def observations(run_id: str) -> list[dict]:
    return read_json(observations_file(run_id), [])


def planned_checks(run: dict) -> list[dict]:
    """The interactive steps of the app's UART spec (stimulus prompts), else one free check."""
    spec = Path(run["app_dir"]) / "tests" / f"{test_spec(run)}.json" if run["app_dir"] else None
    steps = []
    if spec and spec.is_file():
        try:
            steps = [s for s in json.loads(spec.read_text(encoding="utf-8")).get("steps", []) if s.get("interactive")]
        except ValueError:
            steps = []
    if not steps:
        return [{"name": "physical check", "prompt": "Describe the stimulus and what the board did (LED, display, buttons, attachments)."}]
    return [{"name": s.get("name", f"step {i + 1}"), "prompt": s.get("prompt", "")} for i, s in enumerate(steps)]


def record_observation(run: dict, check: str, stimulus: str, setup: str, observed: str, result: str) -> None:
    if result not in ("pass", "fail"):
        raise ValueError("Result must be pass or fail")
    if not stimulus.strip() or not observed.strip():
        raise ValueError("Write what you did and what you observed")
    values = [o for o in observations(run["run_id"]) if o["check"] != check]
    values.append({"check": check, "stimulus": stimulus.strip(), "setup": setup.strip(), "observed": observed.strip(),
                   "result": result, "at": now(), "by": "developer (entered on the page)"})
    atomic_json(observations_file(run["run_id"]), values)
    append_event(run["run_id"], {"event": "observed", "stage": "physical", "check": check, "state": result})


# ---- review / hand-off bundle --------------------------------------------------------------------

def handoff_markdown(run: dict) -> str:
    manifest_file = Path(run["app_dir"]) / "build" / "manifest.txt" if run["app_dir"] else None
    manifest = manifest_file.read_text(encoding="utf-8", errors="replace") if manifest_file and manifest_file.is_file() else ""
    hex_line = next((l for l in manifest.splitlines() if l.endswith("app_combined.hex")), "")
    variant = engine.variant_label(run["variant"]) if run.get("variant") else "template default"
    lines = [f"# Evidence: {run['app']} on {run['board_label']}", "",
             f"Run `{run['run_id']}` · created {run['created']} · repository revision `{run_git_revision()}`", "",
             "| Field | Value |", "| --- | --- |",
             f"| Board | `{run['board']}` ({run['board_label']}) |", f"| Template | `{run['template']}` |",
             f"| Core scope / model | {variant} |", f"| App folder | `{run['app_dir']}` |",
             f"| Combined HEX (bytes sha256 path) | `{hex_line or 'not built'}` |",
             f"| Evidence reached | **{evidence(run)}** |", "",
             "## Stages", "", "| Stage | State | Gate | Attempts |", "| --- | --- | --- | --- |"]
    lines += [f"| {r['label']} | {r['state']} | `{r['gate']}` | {r['attempts']} |" for r in run["stages"]]
    lines += ["", "Skipped stages add no evidence. A passed test stage covers only the steps its spec ran.", "",
              "## Physical checks (entered by a person)", ""]
    obs = observations(run["run_id"])
    lines += [f"- **{o['check']}** ({o['result']}, {o['at']}): did *{o['stimulus']}*; setup *{o['setup'] or '-'}*; saw *{o['observed']}*"
              for o in obs] or ["None recorded."]
    lines += ["", "## Build manifest", "", "```text", manifest.strip() or "(no build/manifest.txt)", "```", "",
              "Not included: probe serials, COM ports, flash dumps (they stay on this PC).", ""]
    return "\n".join(lines)


def run_git_revision() -> str:
    try:
        result = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=engine.repo_root(), capture_output=True, text=True)
        dirty = subprocess.run(["git", "status", "--porcelain", "--", ".claude"], cwd=engine.repo_root(), capture_output=True, text=True)
    except OSError:
        return "unknown"
    return (result.stdout.strip() or "unknown") + (" + uncommitted skill changes" if dirty.stdout.strip() else "")


def handoff_bundle(run: dict) -> bytes:
    """Zip for review / hand-off: summary, run record, stage logs, observations and the app's evidence files."""
    folder, app = run_dir(run["run_id"]), Path(run["app_dir"]) if run["app_dir"] else None
    files = {"EVIDENCE.md": handoff_markdown(run).encode("utf-8")}
    for name in ("run.json", "events.jsonl", "observations.json"):
        if (folder / name).is_file():
            files[f"run/{name}"] = (folder / name).read_bytes()
    for log in sorted((folder / "logs").glob("*.log")):
        files[f"run/logs/{log.name}"] = log.read_bytes()
    if app and app.is_dir():
        patterns = ["pse84-app.env", "build/manifest.txt", "tests/*.json", "logs/test-*.log", "logs/build*.log"]
        for pattern in patterns:
            for match in sorted(app.glob(pattern)):
                if match.is_file() and match.stat().st_size <= 8 * 1024 * 1024:
                    files[f"app/{match.relative_to(app).as_posix()}"] = match.read_bytes()
    files["manifest.json"] = json.dumps({"run_id": run["run_id"], "sha256": {n: hashlib.sha256(b).hexdigest() for n, b in files.items()}},
                                        indent=2).encode("utf-8")
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, body in files.items():
            archive.writestr(name, body)
    return buffer.getvalue()


def retry(run: dict, stage_id: str) -> None:
    """Queue a stopped stage again (a new attempt; earlier logs are kept)."""
    record = stage(run, stage_id)
    if record["state"] not in ("failed", "warnings", "waiting", "cancelled", "skipped"):
        raise ValueError("Only a stopped stage can be retried")
    run["approvals"].pop(stage_id, None)
    record.update(state="queued", action=None, note="")
    save_run(run)
    append_event(run["run_id"], {"event": "retry", "stage": stage_id})


def skip(run: dict, stage_id: str) -> None:
    record = stage(run, stage_id)
    if record["state"] in ("passed", "running"):
        raise ValueError("A passed or running stage cannot be skipped")
    run["approvals"].pop(stage_id, None)
    record.update(state="skipped", action=None, note="skipped by the developer")
    save_run(run)
    append_event(run["run_id"], {"event": "skipped", "stage": stage_id})


# ---- runner process ------------------------------------------------------------------------------

def heartbeat_file(run_id: str) -> Path:
    return run_dir(run_id) / "runner.heartbeat"


def runner_alive(run_id: str) -> bool:
    path = heartbeat_file(run_id)
    return path.is_file() and time.time() - path.stat().st_mtime < HEARTBEAT_STALE_S


def request_cancel(run_id: str) -> None:
    (run_dir(run_id) / "cancel.request").write_text(now(), encoding="utf-8")
    append_event(run_id, {"event": "cancel_requested"})


def start_runner(run_id: str, one_stage: bool = False) -> None:
    """Start the detached runner for this run (no-op when one is already alive)."""
    if runner_alive(run_id):
        return
    argv = [sys.executable, "-B", "-m", "runstudio.runner", run_id] + (["--one"] if one_stage else [])
    flags = 0
    if os.name == "nt":
        flags = subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.CREATE_NO_WINDOW
    log = (run_dir(run_id) / "runner.log").open("a", encoding="utf-8")
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    subprocess.Popen(argv, cwd=str(ROOT), stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
                     creationflags=flags, env=env, close_fds=True)
    heartbeat_file(run_id).write_text(now(), encoding="utf-8")       # the UI shows "running" at once


def recover(run: dict) -> bool:
    """A stage left 'running' with no live runner did not finish: mark it failed, never passed."""
    changed = False
    if runner_alive(run["run_id"]):
        return changed
    for record in run["stages"]:
        if record["state"] == "running":
            record.update(state="failed", note="interrupted: the runner stopped before this stage ended")
            changed = True
    if changed:
        save_run(run)
        append_event(run["run_id"], {"event": "interrupted"})
    return changed
