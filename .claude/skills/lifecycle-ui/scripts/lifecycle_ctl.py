#!/usr/bin/env python3
"""Session side of the lifecycle UI: this Claude Code session answers the Requirement chat.

  lifecycle_ctl.py wait [--timeout S]      block until the page queues a request; print it
                                           (project, request id, the user's message, compact context)
  lifecycle_ctl.py inbox                   pending requests now, JSON (no waiting)
  lifecycle_ctl.py respond --project P --request R --response reply.json
                                           publish the reply: {"reply", "questions", "proposals"}
                                           (format: reqstudio/llm.py SYSTEM_PROMPT; schemas/agent-response.schema.json)
  lifecycle_ctl.py runs [--last N]         recent Auto/IDE runs: stages, states, evidence (read only)

Same pattern as ui-designer's ui_ctl.py: the page queues, the session answers. Proposals land in the
page's Review tab; only the user's click turns one into a story. Nothing here builds or flashes.
Exit: 0 = done, 3 = timeout (wait), 1 = error (stale/cancelled request, invalid reply).
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from reqstudio import bridge, capabilities as cap, contracts, llm  # noqa: E402


def pending_with_context() -> list[dict]:
    items = []
    snapshots = {p.stem: p for p in cap.list_snapshots()}
    for project in contracts.load_projects():
        request = project.get("agent_request", {})
        if request.get("status") != "pending":
            continue
        message = next((m for m in project["messages"] if m["id"] == request.get("turn_id")), None)
        context = None
        if project["snapshot_id"] in snapshots:
            context = llm.compact_context(project, cap.load_snapshot(snapshots[project["snapshot_id"]]),
                                          request.get("selected_story_id"))
        items.append({"project_id": project["project_id"], "project_name": project["name"],
                      "request_id": request["id"], "selected_story_id": request.get("selected_story_id"),
                      "user_message": message["content"] if message else "",
                      "recent_messages": project["messages"][-8:], "context": context})
    return items


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")   # Thai, µ and dashes survive a cp1252 console
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    wait = sub.add_parser("wait")
    wait.add_argument("--timeout", type=float, default=600)
    sub.add_parser("inbox")
    respond = sub.add_parser("respond")
    respond.add_argument("--project", required=True)
    respond.add_argument("--request", required=True)
    respond.add_argument("--response", type=Path, required=True)
    runs = sub.add_parser("runs")
    runs.add_argument("--last", type=int, default=5)
    args = parser.parse_args()

    if args.command == "inbox":
        print(json.dumps(pending_with_context(), ensure_ascii=False, indent=2))
        return 0
    if args.command == "wait":
        end = time.monotonic() + args.timeout
        while time.monotonic() < end:
            items = pending_with_context()
            if items:
                print("LIFECYCLE: REQUEST")
                print(json.dumps(items[0], ensure_ascii=False, indent=2))
                return 0
            time.sleep(1)
        print("LIFECYCLE: TIMEOUT (no request)")
        return 3
    if args.command == "respond":
        try:
            payload = json.loads(args.response.read_text(encoding="utf-8"))
            project = bridge.respond(args.project, args.request, payload, producer="host-agent / Claude Code")
        except (ValueError, OSError) as exc:
            print(f"LIFECYCLE: FAIL {exc}")
            return 1
        print(f"LIFECYCLE: REPLIED {project['project_id']} request={project['agent_request']['status']} "
              f"proposals={len(project['proposals'])}")
        return 0
    from runstudio import store
    for run in store.list_runs()[:args.last]:
        stages = " ".join(f"{s['id']}={s['state']}" for s in run["stages"])
        print(f"{run['run_id']} {run['board']} {run['template']} {run['app']} [{store.summary(run)}, "
              f"evidence {store.evidence(run)}] {stages}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
