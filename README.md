<p align="center"><img src="assets/readme/hero.webp" alt="Agent Workspace · OpenBot · Hermes Agent · AI Evolution Polska" width="100%"></p>

# Agent Workspace

**Give your agents a project they can pick up tomorrow.** Agent Workspace is an open-source starter from AI Evolution Polska. It puts the brief, task board, decisions, deliverables and verification evidence in a local folder that compatible agents can read.

[Polski](README.pl.md) · [Install the workspace](INSTALL.md) · [OpenBot Company Starter](extensions/openbot-company/README.md) · [Portfolio source and local preview](portfolio/README.md)

## Choose your setup

| Client | What you get | First step |
| --- | --- | --- |
| **OpenBot** | A persistent company team with a coordinator, specialist profiles, role playbooks and a shared task protocol. | [Set up the team](extensions/openbot-company/README.md) |
| **Hermes Agent** | Durable project context and 36 discoverable skills in the folder where Hermes works. | [Install the shared workspace](INSTALL.md), open it in Hermes, review the skills and run `hermes skills trust` there. |
| **Codex, Claude Code, Cursor and Gemini CLI** | The same files and handoffs through each client's native entry points. | [Client connection guide](starter/BOOTSTRAP.md) |

## Build a company team in OpenBot

<img src="assets/brand/openbot.png" alt="OpenBot" width="56">

**Company Starter for OpenBot** is the community integration distributed here as a local skill and a setup script. Start with an authenticated OpenBot installation. In a direct conversation, ask your primary agent to follow the [starter skill](extensions/openbot-company/SKILL.md) and [bootstrap runbook](extensions/openbot-company/BOOTSTRAP.md).

1. **Prepare the shared company folder.** The bootstrap stages role briefs, skills, a task board and a registry. Running it again preserves existing files.
2. **Provision real teammates.** The primary agent checks which providers and native tools are available. JARVIS coordinates 11 specialists across research, marketing, design, sales, engineering, operations and QA. The setup records the native profile IDs and tests a fictional handoff.
3. **Adapt the team to your work.** Give an additional role a purpose, inputs, deliverables and allowed tools. For example, a training business can add a course designer and keep SENTINEL responsible for review. Existing profiles can be mapped during onboarding.

For a launch brief, ORION can record source material, NOVA can write the campaign and PIXEL can prepare visuals. SENTINEL checks the work against the brief before JARVIS brings the resulting files back to the owner. Provider availability, account connections and publication permissions are configured on the host.

## Continue the project in Hermes

<img src="assets/brand/hermes.png" alt="Hermes Agent by Nous Research" width="56">

Start Hermes in the generated workspace. It reads `AGENTS.md` and can discover skills in `.agents/skills/`. The router suggests a focused skill for the current task. A later session can read the decision, open the delivered file and repeat its check. Across clients, this handoff requires access to the same folder and a recorded task state.

<p align="center"><img src="assets/readme/architecture-en.svg" alt="Shared workspace entry points and project folders" width="100%"></p>

## Quick start

From a checkout, run the following with Python 3.10 or newer.

```bash
git clone https://github.com/aievolutionpl/agent-workspace.git
cd agent-workspace
python workspace.py install
```

The default destination is `~/AgentWorkspace`. Supply a folder to choose another location, or append `--dry-run` to preview. Repeating the install upgrades shipped files and keeps local edits. The separate [OpenBot setup](extensions/openbot-company/README.md#quick-start) also requires a running host and an authenticated provider.

During graphical onboarding, the agent can select the bundled **Black Dots** video for the whole OpenBot window or for Hermes Desktop with Wallpaper enabled. Image-only clients can use the matching still. Details are in the [backdrop guide](starter/appearance/README.md).

## Follow a task through the workspace

<p align="center"><img src="assets/readme/work-loop-en.svg" alt="Work loop from brief to verified handoff" width="100%"></p>

| Question | Where to look |
| --- | --- |
| What are we doing next? | [Active context](starter/ACTIVE_CONTEXT.md) and [task board](starter/TASKS.md) |
| Why did we take this approach? | [Decisions](starter/memory/DECISIONS.md) and the project's approved facts |
| What can the next agent verify? | The deliverable in `output/<task-id>/` and the check in `evidence/<task-id>/` |

Try the [community garden brief](starter/examples/community-garden/brief.md) to practise a handoff across two sessions. The [company brain](starter/.agents/skills/workspace-company-brain/SKILL.md) keeps each client's approved claims and source material scoped to that project.

<p align="center"><img src="assets/readme/memory-en.svg" alt="Where project decisions and verification records live" width="100%"></p>

## 36 skills

<p align="center"><img src="assets/readme/skills-en.svg" alt="Reusable skills by discipline" width="100%"></p>

Run `python tools/route.py "Prepare a campaign brief" --json` inside the generated workspace. The router runs locally, and the [skill map](starter/SKILL_MAP.md) describes the expected outputs.

| Create | Grow | Run the project | Agents and learning |
| --- | --- | --- | --- |
| `workspace-design` | `workspace-company-brain` | `workspace-intake` | `workspace-codex-cli` |
| `workspace-build` | `workspace-marketing` | `workspace-plan` | `workspace-agent-cli` |
| `workspace-docs` | `workspace-reels` | `workspace-research` | `workspace-continuity` |
| `workspace-step-beyond` | `workspace-meta-ads` | `workspace-verify` | `workspace-coordinate` |
| `workspace-knowledge` | `workspace-seo` | `workspace-git-review` | `workspace-memory` |
| `workspace-restructure` | `workspace-grill` | `workspace-handoff` | `workspace-report` |
| `workspace-ci-triage` | `workspace-campaign-measurement` | `workspace-automation-plan` | `workspace-dreaming` |
|  |  | `workspace-backlog-triage` | `workspace-skill-scout` |
| `workspace-humanizer` | `workspace-ad-creative` | `workspace-improve` | `workspace-router` |
| `workspace-visual-qa` | `workspace-social-content` |  |  |

## Verification and upgrades

```bash
python workspace.py check-skills
python -m unittest discover -s tests -v
python -m unittest discover -s extensions/openbot-company/tests -v
```

Check an installed folder with `python workspace.py doctor <folder>`. Use `python workspace.py upgrade <folder> --dry-run` to inspect an upgrade. Updated copies of locally edited files are kept in `.workspace/incoming/` for review.

[Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Changelog](CHANGELOG.md) · [MIT license](LICENSE) · [Product marks](assets/brand/README.md)
