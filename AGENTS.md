# Agent Workspace starter

## Asked to install or set up the workspace?

If the user asked you to install, set up or create their Agent Workspace (or just gave you this repository's link), do not edit this repository. Follow [INSTALL.md](INSTALL.md): it creates one shared workspace folder (default `~/AgentWorkspace`) with memory, tasks, skills and instructions for every agent, using `python3 workspace.py install`. Then continue in that folder, not here.

## Working on this repository

Only when the user asked you to change the starter itself:

This repo is the Agent Workspace starter, not a workspace. `starter/` is copied into new workspaces by `workspace.py`.

- Python 3.10+, standard library only. No dependencies, no network calls in `workspace.py`.
- The skill list lives in `SKILLS` in `workspace.py`. Adding a skill: create `starter/.agents/skills/<name>/` with `SKILL.md`, `LICENSE` (copy of the root one) and `references/example.md`, add the name to `SKILLS`, then mention it in `starter/SKILL_MAP.md`, `README.md` and `README.pl.md`. Tests fail until all of these agree.
- Descriptions follow the Agent Skills spec and must say when to use the skill ("Use when/before/after ...").
- Every file in Git is listed in `tests/test_public_tree.py`. New file, new entry.
- When adding a skill, update `starter/tools/route.py` (allowlist, signals and route), localized README counts and SVG labels, and router tests. Keep routing advisory and standard-library only.
- Before pushing: `python3 workspace.py check-skills` and `python3 -m unittest discover -s tests -v`.
- Shipped files changed in a release are handled by `workspace.py upgrade`; never rename a shipped file without checking the upgrade path.
- Examples are fictional. No real client data, credentials or personal information anywhere.
