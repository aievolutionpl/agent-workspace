#!/usr/bin/env python3
"""Local-only scaffold. Does not provision OpenBot profiles or enable tools."""
import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent

def plan():
    team = json.loads((HERE / "team.json").read_text(encoding="utf-8"))
    result = {
        "AGENTS.md": "# Company workspace\nRead the task, scoped project context, assigned role and one skill. JARVIS owns routing; SENTINEL independently verifies. One writer per record. No secrets or unapproved external actions.\n",
        "ACTIVE_CONTEXT.md": "# Active context\nNext action: provision native agents and run fictional handoff.\n",
        "TASKS.md": "# Task board\nID | Owner | Status | Evidence | Next action\n",
        "memory/FACTS.md": "# Verified facts\nSource | Date | Scope | Fact\n",
        "memory/DECISIONS.md": "# Decisions\nDate | Owner | Decision | Rationale | Review date\n",
        "memory/SOP.md": "# Approved processes\n",
        "registry.json": json.dumps({"schemaVersion":1,"agents":[{"id":a["id"],"nativeId":None,"status":"unmapped"} for a in team["agents"]],"mobile":"pending"},indent=2)+"\n",
        "projects/README.md": "# Projects\nUse a separate scoped folder per project/client. Do not assume folder names enforce access.\n",
        "evidence/README.md": "# Evidence\nOne task folder per result; record pass/fail/blocked and actual checks.\n",
        "approvals/README.md": "# Approvals\nRecord exact artifact version, destination, approver and expiry.\n",
        "workflows/README.md": "# Workflows\nDisabled until owner approval.\n",
        "output/README.md": "# Deliverables\nOne directory per task ID.\n",
        ".gitignore": "*\n!.gitignore\n",
    }
    for name in ("team.json","TASK_PROTOCOL.md","OPTIONAL_AGENT.md","INTEGRATIONS.md","SECURITY.md","WORKFLOWS.md","UPSTREAM-PINS.md","route.py"):
        result[name]=(HERE/name).read_text(encoding="utf-8")
    for name in ("agents","skills"):
        for source in sorted((HERE/name).rglob("*.md")):
            result[source.relative_to(HERE).as_posix()] = source.read_text(encoding="utf-8")
    appearance = HERE.parents[1] / "starter" / "appearance"
    for name in ("README.md", "Black Dots.mp4", "Black Dots.jpg"):
        result[f"appearance/{name}"] = (appearance / name).read_bytes()
    return result

def scaffold(root, dry_run=False):
    root = Path(root).expanduser().absolute()
    if root.is_symlink():
        raise ValueError("Root must not be a symlink")
    root = root.parent.resolve() / root.name
    items = plan()
    report = {"created":[],"preserved":[],"dryRun":dry_run}
    for rel in items:
        target=root/rel
        for component in (target, *[p for p in target.parents if p == root or root in p.parents]):
            if component.is_symlink():
                raise ValueError("Refusing symlink: "+str(component))
        if target.exists() and not target.is_file():
            raise ValueError("Expected regular file: "+str(target))
    for rel,content in items.items():
        target=root/rel
        if target.exists():
            report["preserved"].append(rel)
            continue
        if not dry_run:
            target.parent.mkdir(parents=True, exist_ok=True)
            try:
                with target.open("xb") as f:
                    f.write(content if isinstance(content, bytes) else content.encode("utf-8"))
            except FileExistsError:
                report["preserved"].append(rel)
                continue
        report["created"].append(rel)
    return report

if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--root",required=True)
    p.add_argument("--dry-run",action="store_true")
    args=p.parse_args()
    print(json.dumps(scaffold(args.root,args.dry_run),indent=2))
