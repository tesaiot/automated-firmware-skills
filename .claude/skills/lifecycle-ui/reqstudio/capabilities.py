"""Read-only capability snapshots of this repository's skills, and content drift detection.

A snapshot pins what the pse84-firmware engine and its hardware packs offered when a requirement
draft was written: boards (with their hardware groups), app templates (core scopes, required parts,
UART test specs, the boards the board-scope gate allows) and components (bsp / exec / func with
their status). File hashes of the skill sources detect later changes; a changed source makes the
snapshot stale, it never rewrites it.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
from datetime import datetime, timezone, timedelta
from pathlib import Path

from . import engine

ROOT = engine.SKILL
DEFAULT_PROVIDER = engine.repo_root()
SOURCE_SUFFIXES = {".md", ".json", ".env", ".sh", ".py", ".txt", ".c", ".h", ".modus", ".mk"}
SKIP_PARTS = {"__pycache__", "reports", "logs", "backup", "lifecycle-ui"}
OPERATIONS = {
    "check_tools": "check_tools.sh", "create": "new_app.sh", "build": "build.sh", "discover": "discover.sh",
    "identity": "identity_check.sh", "flash": "flash.sh", "serial_test": "serial_test.py",
    "open_ide": "open_ide.sh", "board_gate": "board_gate.py", "components": "components.py", "backup": "backup.sh",
}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def snapshot_directory() -> Path:
    base = Path(os.environ.get("PSE84_LC_DATA", str(Path.home() / ".pse84-lifecycle"))).expanduser()
    return base / "snapshots"


def source_files(repo: Path) -> list[Path]:
    """Skill sources and docs only; never apps, benches, backups, keepout or private handoffs."""
    found: set[Path] = set()
    for name in ("README.md", "CLAUDE.md"):
        if (repo / name).is_file():
            found.add(repo / name)
    for folder in ("docs", ".claude/skills"):
        root = repo / folder
        if not root.is_dir():
            continue
        for path in root.rglob("*"):
            if not path.is_file() or path.suffix not in SOURCE_SUFFIXES:
                continue
            relative = path.relative_to(root)
            if any(part.startswith(".") or part in SKIP_PARTS for part in relative.parts):
                continue
            if path.stat().st_size <= 1_000_000:
                found.add(path)
    return sorted(found, key=lambda p: p.relative_to(repo).as_posix())


def git_revision(repo: Path) -> str | None:
    try:
        result = subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo, capture_output=True, text=True)
    except OSError:
        return None
    return result.stdout.strip() if result.returncode == 0 else None


def fingerprint(records: list[dict]) -> str:
    payload = "\n".join(f"{r['path']}:{r['sha256']}" for r in records)
    return digest(payload.encode("utf-8"))


def has_engine(repo: Path) -> bool:
    return (Path(repo) / ".claude/skills/pse84-firmware/scripts/packs.py").is_file()


def capture(repo: Path = DEFAULT_PROVIDER) -> dict:
    repo = Path(repo).resolve()
    if not has_engine(repo):
        raise ValueError(f"{repo} has no .claude/skills/pse84-firmware (not this project)")
    head = git_revision(repo)
    paths = source_files(repo)
    blobs = {p.relative_to(repo).as_posix(): p.read_bytes() for p in paths}
    records = [{"path": name, "sha256": digest(blobs[name]),
                "modified_at_utc": datetime.fromtimestamp(p.stat().st_mtime, timezone.utc).isoformat(timespec="seconds")}
               for p, name in ((p, p.relative_to(repo).as_posix()) for p in paths)]
    if repo != engine.repo_root():
        os.environ["PSE84_LC_SKILLS"] = str(repo / ".claude" / "skills")
        engine._modules.cache_clear()
    boards, templates, components = engine.boards(), engine.templates(), engine.components()
    # Reject a mixed capture when another session changes a source during acquisition.
    if paths != source_files(repo) or head != git_revision(repo) or any(p.read_bytes() != blobs[p.relative_to(repo).as_posix()] for p in paths):
        raise ValueError("Sources changed during capture; retry after the current write completes.")
    scripts = repo / ".claude/skills/pse84-firmware/scripts"
    operations = {op: (scripts / name).is_file() for op, name in OPERATIONS.items()}
    skills = []
    for name in sorted(k for k in blobs if re.fullmatch(r"\.claude/skills/[^/]+/SKILL\.md", k)):
        text = blobs[name].decode("utf-8-sig")
        description = re.search(r"(?m)^description:\s*(.+)", text)
        skills.append({"id": name.split("/")[2], "source": name,
                       "description": description.group(1).strip() if description else ""})
    captured = utc_now()
    fp = fingerprint(records)
    notes = [{"path": n, "content": blobs[n].decode("utf-8-sig")}
             for n in ("docs/development-lifecycle.md",) if n in blobs]
    return {"schema_version": 2, "snapshot_id": f"CAP-{datetime.now(timezone.utc):%Y%m%dT%H%M%S%fZ}-{fp[:8]}",
            "captured_at_utc": captured,
            "captured_at_bangkok": datetime.fromisoformat(captured).astimezone(timezone(timedelta(hours=7))).isoformat(),
            "provider": "pse84-firmware", "provider_revision": head, "fingerprint": fp,
            "readiness": "not_probed",
            "evidence_policy": "Component status and template tests are the skill's own records, not reverified here. "
                               "Script presence is not runtime proof.",
            "boards": boards, "templates": templates, "components": components, "skills": skills,
            "operations": operations, "sources": records, "source_notes": notes}


def render_markdown(snapshot: dict) -> str:
    lines = ["# PSE84 capability snapshot", "", f"Snapshot: `{snapshot['snapshot_id']}`", "",
             f"Captured UTC: **{snapshot['captured_at_utc']}** · Bangkok: **{snapshot['captured_at_bangkok']}**", "",
             f"Repository revision: `{snapshot['provider_revision']}` · content fingerprint `{snapshot['fingerprint']}`", "",
             "Read-only import of the pse84-firmware engine, its hardware packs and docs. Nothing was built, flashed or "
             "tested during import; tools and bench readiness were not probed. File content hashes decide drift.", "",
             "## Boards", "", "| Board | Name | Hardware groups | Board sheet |", "| --- | --- | --- | --- |"]
    lines += [f"| {b['id']} | {b['name']} | {', '.join(b['parts'])} | {b['sheet']} |" for b in snapshot["boards"]]
    lines += ["", "## App templates", "", "| Template | Boards (board-scope gate) | Core scope / model | Requires | UART specs |",
              "| --- | --- | --- | --- | --- |"]
    for t in snapshot["templates"]:
        variants = "; ".join(engine.variant_label(v) for v in t["variants"])
        lines.append(f"| {t['id']} | {', '.join(t['boards'])} | {variants} | {', '.join(t['requires']) or '-'} | {', '.join(t['tests']) or '-'} |")
    lines += ["", "## Components", "", "Status is the component manifest's own (planned / built / verified).", "",
              "| Component | Layer | Pack | Status | Cores | Summary |", "| --- | --- | --- | --- | --- | --- |"]
    for c in snapshot["components"]:
        summary = c["summary"].replace("|", "\\|")
        lines.append(f"| {c['id']} | {c['layer']} | {c['pack']} | {c['status']} | {', '.join(c['cores'])} | {summary} |")
    lines += ["", "## Skills", ""] + [f"- **{s['id']}**: {s['description']}" for s in snapshot["skills"]]
    lines += ["", "## Limits", "",
              "- Suitable for feasibility during Requirement, not for hardware acceptance.",
              "- A template offered for a board passed the board-scope gate on its requires.txt; the components gate "
              "(new_app.sh) still checks the exact selection.",
              "- A verified component was verified on the board and date in its manifest, not for every app.", ""]
    lines += ["## Source hashes", "", "All hashes are in the JSON sidecar; Markdown sources below.", "",
              "| Source | Modified UTC | SHA256 |", "| --- | --- | --- |"]
    lines += [f"| {s['path']} | {s['modified_at_utc']} | `{s['sha256'][:16]}…` |" for s in snapshot["sources"] if s["path"].endswith(".md")]
    return "\n".join(lines) + "\n"


def write_snapshot(snapshot: dict, directory: Path | None = None) -> tuple[Path, Path]:
    directory = Path(directory or snapshot_directory())
    directory.mkdir(parents=True, exist_ok=True)
    name = snapshot["snapshot_id"]
    if not re.fullmatch(r"CAP-[A-Za-z0-9-]+", name):
        raise ValueError("Invalid snapshot ID")
    json_path, md_path = directory / f"{name}.json", directory / f"{name}.md"
    if json_path.exists() or md_path.exists():
        raise ValueError("Snapshot exists; immutable snapshots cannot be overwritten.")
    json_path.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    md_path.write_text(render_markdown(snapshot), encoding="utf-8", newline="\n")
    return json_path, md_path


def list_snapshots(directory: Path | None = None) -> list[Path]:
    return sorted(Path(directory or snapshot_directory()).glob("CAP-*.json"), reverse=True)


def ensure_snapshot(directory: Path | None = None) -> list[Path]:
    """The snapshots on this PC; the first visit captures one from this repository."""
    found = list_snapshots(directory)
    if not found and has_engine(DEFAULT_PROVIDER):
        write_snapshot(capture(DEFAULT_PROVIDER), directory)
        found = list_snapshots(directory)
    return found


def load_snapshot(path: Path) -> dict:
    value = json.loads(Path(path).read_text(encoding="utf-8"))
    if value.get("schema_version") != 2 or fingerprint(value["sources"]) != value["fingerprint"]:
        raise ValueError("Invalid capability snapshot manifest")
    return value


def compare(snapshot: dict, repo: Path = DEFAULT_PROVIDER) -> dict:
    repo = Path(repo)
    if not has_engine(repo):
        return {"status": "unavailable", "checked_at_utc": utc_now(), "changed": [], "added": [], "removed": []}
    old = {r["path"]: r["sha256"] for r in snapshot["sources"]}
    current = {p.relative_to(repo).as_posix(): digest(p.read_bytes()) for p in source_files(repo)}
    changed = sorted(k for k in old.keys() & current.keys() if old[k] != current[k])
    added, removed = sorted(current.keys() - old.keys()), sorted(old.keys() - current.keys())
    head = git_revision(repo)
    return {"status": "changed" if changed or added or removed or head != snapshot["provider_revision"] else "current",
            "checked_at_utc": utc_now(), "provider_revision": head, "changed": changed, "added": added, "removed": removed}


def capability_options(snapshot: dict, board_id: str = "") -> dict[str, str]:
    """Reference keys a story may cite: templates the board may use, components of its packs."""
    options = {}
    groups = next((set(b["parts"]) for b in snapshot["boards"] if b["id"] == board_id), None)
    for t in snapshot["templates"]:
        if not board_id or board_id in t["boards"]:
            options[f"template:{t['id']}"] = f"template {t['id']}" + (f" · {t['description'][:60]}" if t["description"] else "")
    for c in snapshot["components"]:
        if c["status"] == "planned":
            continue
        if board_id and c["group"] and groups is not None and c["group"] not in groups:
            continue
        options[f"component:{c['id']}"] = f"{c['layer']} {c['id']} ({c['status']})"
    return options


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=["refresh", "check"])
    parser.add_argument("--repo", type=Path, default=DEFAULT_PROVIDER)
    parser.add_argument("--directory", type=Path)
    parser.add_argument("--snapshot", type=Path)
    args = parser.parse_args()
    if args.command == "refresh":
        print("\n".join(str(p) for p in write_snapshot(capture(args.repo), args.directory)))
    else:
        candidates = list_snapshots(args.directory)
        path = args.snapshot or (candidates[0] if candidates else None)
        if not path:
            parser.error("No snapshot found; run refresh first")
        result = compare(load_snapshot(path), args.repo)
        print(json.dumps(result, indent=2))
        raise SystemExit(0 if result["status"] == "current" else 2)


if __name__ == "__main__":
    main()
