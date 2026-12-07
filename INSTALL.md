# Install Agent Workspace (instructions for the agent)

You are an AI agent (Codex, Claude Code, Hermes, Cursor, Gemini CLI or any other) and the user asked you to install or set up Agent Workspace from this repository. Your job is to create **one shared workspace folder** on this computer: the folder every agent the user connects later will open, with the same instructions, memory, task board and skills.

This repository is only the installer. Do not do the user's work inside it and do not edit its files.

## Steps

1. **Check Python.** Run `python3 --version` (on Windows: `py -3 --version`). Version 3.10 or newer is needed. If it is missing, stop and tell the user how to install Python. Git is optional; without it you get a plain folder.
2. **Choose the folder.** Use the path the user named. If they named none, use the default `~/AgentWorkspace` (or `$AGENT_WORKSPACE` when set). Do not put it inside this repository or inside `~/.hermes`.
3. **Preview.** From the root of this repository run:
   ```bash
   python3 workspace.py install [<folder>] --dry-run
   ```
   Nothing is written. If the folder exists and is not a workspace, the command refuses: ask the user for another path.
4. **Install.** Run the same command without `--dry-run`:
   ```bash
   python3 workspace.py install [<folder>]
   ```
   It creates the folder (or upgrades an existing workspace in place, keeping the user's notes, tasks and memory), sets it up for every agent at once and runs `doctor`. Add `--track-memory` only if the user wants memory in a private Git repository. Add `--no-git` if the user does not want Git.
5. **Confirm.** The command must end with `Workspace structure OK` and `Installed.` If it printed errors, show them to the user and stop; do not delete or "fix" files by hand.
6. **Report to the user** in their language: the workspace path, what was created (below), and how to open it in their agents (the table the command printed). For Hermes, say they should review the skills and run `hermes skills trust` inside the workspace; do not run it for them.
7. **Hand over.** If the user wants to keep working right now, continue in the new workspace folder: read its `START_HERE.md` and `AGENTS.md` and follow them from there.

During agent-led setup in a graphical client, follow the installed `appearance/README.md` to select the default backdrop and verify it. The command-line installer copies the media for every client.

## What gets created

```text
~/AgentWorkspace/
  AGENTS.md            rules and read order every agent follows
  CLAUDE.md            Claude Code entry, imports AGENTS.md
  GEMINI.md            Gemini CLI entry, points to AGENTS.md
  START_HERE.md        human entry point
  ACTIVE_CONTEXT.md    what is happening now + the one next action
  TASKS.md             active task board
  ROUTER.md            how to pick a skill (tools/route.py)
  SKILL_MAP.md         one skill per bottleneck
  memory/              FACTS.md (index), facts/, DECISIONS.md, ACTIVITY.json
  .agents/skills/      36 skills in the Agent Skills format (Codex, Cursor, Hermes, OpenCode, Copilot)
  .claude/skills/      the same skills for Claude Code
  projects/            one folder per project or client
  output/              deliverables per task
  evidence/            checks and receipts per task
  reports/ learning/   reports and improvement proposals
  templates/ tools/    task, handoff, decision templates; check, route, receipt, fact, publish_lock
  local/               private scratch, never committed
```

## Rules while installing

- No network calls are needed after the clone. Do not install packages.
- Do not change the user's global agent settings (`~/.codex`, `~/.claude`, `~/.hermes`) unless they ask.
- Never put credentials, tokens or customer data in the workspace.

## Upgrading later

`git pull` in this repository, then rerun `python3 workspace.py install [<folder>]`. Files the user changed are never overwritten; new versions of them go to `.workspace/incoming/` for a manual merge.
