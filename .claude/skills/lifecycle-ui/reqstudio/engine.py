"""Live facts from the pse84-firmware engine and its hardware packs (read only).

The lifecycle UI never keeps its own list of boards, templates or components: it reads them here
from the same data the engine scripts use (packs.py, board_gate.py, components.py), so the pages
only offer what new_app.sh can create and the board-scope gate allows.
"""
from __future__ import annotations

import os
import sys
from functools import lru_cache
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]                 # .claude/skills/lifecycle-ui


def skills_dir() -> Path:
    return Path(os.environ.get("PSE84_LC_SKILLS", str(SKILL.parent))).resolve()


def engine_dir() -> Path:
    return skills_dir() / "pse84-firmware"


def repo_root() -> Path:
    """The project folder that holds .claude/ (TEMPLATE_ROOT of env.sh)."""
    return skills_dir().parent.parent


@lru_cache(maxsize=4)
def _modules(scripts: str):
    if scripts not in sys.path:
        sys.path.insert(0, scripts)
    import board_gate  # noqa: E402
    import components  # noqa: E402
    import packs  # noqa: E402
    return packs, board_gate, components


def modules():
    return _modules(str(engine_dir() / "scripts"))


def read_lines(path: Path) -> list[str]:
    if not path.is_file():
        return []
    return [line.strip() for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.lstrip().startswith("#")]


def boards() -> list[dict]:
    packs, board_gate, _ = modules()
    values = []
    for board_id in packs.board_ids():
        env = board_gate.board_env(board_id)
        folder = packs.board_dir(board_id)
        values.append({"id": board_id, "name": env.get("BOARD_NAME", board_id),
                       "parts": sorted(board_gate.board_groups(board_id)),
                       "extends": env.get("BOARD_EXTENDS", ""),
                       "board_components": env.get("BOARD_COMPONENTS", "").split(),
                       "sheet": (folder / "README.md").relative_to(repo_root()).as_posix()
                       if folder and (folder / "README.md").is_file() else ""})
    return values


def template_allowed(board_id: str, requires: list[str]) -> bool:
    """The board-scope gate for a template's requires.txt (same rule as new_app.sh)."""
    if not requires:
        return True
    _, board_gate, _ = modules()
    have = board_gate.board_groups(board_id)
    return all(group in have for group, _, _ in board_gate.find_parts(" ".join(requires)))


def templates() -> list[dict]:
    root = engine_dir() / "templates"
    board_ids = [b["id"] for b in boards()]
    values = []
    for folder in sorted(p for p in root.iterdir() if p.is_dir() and not p.name.startswith("_")):
        variants = []
        for line in read_lines(folder / "scopes.txt"):
            parts = line.split()
            variants.append({"scope": parts[0], "models": dict(p.split("=", 1) for p in parts[1:])})
        requires = read_lines(folder / "requires.txt")
        description = folder / "description.txt"
        values.append({"id": folder.name,
                       "description": description.read_text(encoding="utf-8").strip() if description.is_file() else "",
                       "variants": variants, "requires": requires,
                       "components": read_lines(folder / "components.txt"),
                       "tests": sorted(p.name for p in (folder / "tests").glob("*.json")) if (folder / "tests").is_dir() else [],
                       "boards": [b for b in board_ids if template_allowed(b, requires)]})
    return values


def components() -> list[dict]:
    _, _, comps = modules()
    return [{"id": c["id"], "layer": c.get("layer", ""), "pack": c["_pack"], "status": c.get("status", ""),
             "cores": c.get("cores", []), "summary": c.get("summary", c.get("description", "")),
             "group": c["_group"]}
            for c in sorted(comps.load().values(), key=lambda c: (c.get("layer", ""), c["id"]))]


def variant_args(variant: dict) -> list[str]:
    """new_app.sh options for one scopes.txt line: --scope dual --model cm33=...,cm55=..."""
    models = ",".join(f"{core.replace('_ns', '')}={model}" for core, model in variant["models"].items())
    return ["--scope", variant["scope"]] + (["--model", models] if models else [])


def variant_label(variant: dict) -> str:
    return variant["scope"] + " · " + ", ".join(f"{k}={v}" for k, v in variant["models"].items())
