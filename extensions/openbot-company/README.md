<p align="center"><img src="assets/hero-en.svg" alt="Company Starter for OpenBot: independent team blueprint with 12 profiles and 12 skills" width="100%"></p>

<h1 align="center">Company Starter for OpenBot</h1>

<p align="center"><b>Build your AI team, not another isolated chatbot.</b><br>Bring persistent teammates, role-specific skills, company memory and verified handoffs into one working structure.</p>

<p align="center"><a href="README.pl.md">Polski</a> · <a href="#quick-start">Quick start</a> · <a href="#meet-the-team">Team</a> · <a href="#memory-and-handoffs">Memory</a> · <a href="#integrations">Integrations</a> · <a href="#status-and-limitations">Status</a></p>

> Independent community starter by AI Evolution Polska for [OpenBot](https://github.com/nightly-labs/openbot). Not an official plugin, marketplace listing or endorsement.

## What problem does it solve?

A new OpenBot agent has a workspace and a conversation, but a business also needs defined responsibilities, repeatable workflows, shared knowledge and evidence. This starter supplies those conventions and an agent-led setup runbook. It is a self-contained extension of [Agent Workspace](../../README.md), not a replacement for it.

| Agent Workspace (core) | Company Starter (optional) |
| --- | --- |
| 36 portable skills and a local work structure | 12 additional role-specific playbooks and profiles |
| Shared files across compatible assistants | JARVIS plus 11 specialist teammates, provisioned through OpenBot where supported |
| Project memory, evidence, routing | Team registry, task protocol, optional automation recipes |
| Install with the core workspace CLI | Separate bootstrap; existing workspace is not automatically migrated |

OpenBot provides the actual agent sessions, queues, communication and mobile/desktop transport. The starter provides the team design, instructions and local files. No second agent runtime is installed.

![Team architecture](assets/team-en.svg)

## Quick start

**Prerequisites:** OpenBot running on an accessible host, an authenticated supported provider, a primary agent with the required native tools, Git to clone the repository, and Python 3.10+ for the scaffold helper. Review [security](SECURITY.md) first.

### Option A: ask OpenBot to set itself up

Paste this into your selected primary agent in a human-origin OpenBot conversation:

```text
Clone https://github.com/aievolutionpl/agent-workspace
and open extensions/openbot-company/ from the main branch.

Read SKILL.md and BOOTSTRAP.md. Bootstrap my company workspace.
Discover available providers and existing agents. Preserve existing
files and profiles. Create missing native agents, assign reviewed
skills, record native IDs and test a fictional cross-agent handoff.
Set the Black Dots backdrop on this device if the client supports it.
Report what is ready or blocked, then ask about additional agents.
Do not connect new accounts, publish, spend or activate schedules
without my explicit approval.
```

The agent needs local access to the repository on the OpenBot host. If the required native tools are absent, follow the manual profile instructions in [BOOTSTRAP.md](BOOTSTRAP.md); the starter must report incomplete provisioning, not pretend that folders are live agents.

### Option B: prepare the shared files manually

```bash
git clone https://github.com/aievolutionpl/agent-workspace.git
cd agent-workspace/extensions/openbot-company
python3 bootstrap.py --root "$HOME/OpenBot/Shared/company" --dry-run
python3 bootstrap.py --root "$HOME/OpenBot/Shared/company"
python3 route.py "SEO research"
```

The example path is the usual shared location on a Unix-like host; use the actual writable shared path on your installation (on Windows, adapt the shell, Python executable and path). The preview does not write files; the scaffold creates missing files and preserves existing ones. It **does not** register profiles, configure credentials, connect the phone or run schedules. Return to Option A for native provisioning.

![Onboarding lifecycle](assets/onboarding-en.svg)

## Meet the team

Each profile has a mission, preferred provider and focused playbook. Provider preferences are suggestions, not guaranteed availability or an automatic subscription transfer.

| Agent | Responsibility | Preferred provider | Skill |
| --- | --- | --- | --- |
| [JARVIS](agents/jarvis.md) | Plans outcomes, delegates tasks, limits concurrency, handles approvals and verifies evidence. | Claude | [task-router](skills/task-router/SKILL.md) |
| [ATLAS](agents/atlas.md) | Builds websites and software, investigates CI and infrastructure, prepares tested patches. | Codex | [engineering](skills/engineering/SKILL.md) |
| [NOVA](agents/nova.md) | Creates positioning, content calendars, copy and ad test plans using approved claims. | Claude | [marketing](skills/marketing/SKILL.md) |
| [PIXEL](agents/pixel.md) | Designs visual campaigns, thumbnails, brand systems and cinematic briefs. | Gemini | [creative](skills/creative/SKILL.md) |
| [VEGA](agents/vega.md) | Qualifies leads, maintains client briefs, drafts proposals and follow-ups. | Claude | [sales](skills/sales/SKILL.md) |
| [ORION](agents/orion.md) | Researches markets and AI, audits technical SEO and records dated sources. | Gemini | [research-seo](skills/research-seo/SKILL.md) |
| [ATHENA](agents/athena.md) | Maintains scoped facts, decisions, SOPs, client brains and skill provenance. | Gemini | [memory](skills/memory/SKILL.md) |
| [ECHO](agents/echo.md) | Summarises email and calendar, prepares daily priorities and flags blockers. | Gemini | [operations](skills/operations/SKILL.md) |
| [SENTINEL](agents/sentinel.md) | Independently verifies deliverables, checks secrets, claims, tests and permissions. | Codex | [quality](skills/quality/SKILL.md) |
| [HERMES](agents/hermes.md) | Designs event-driven and recurring workflows; monitors results and deduplicates runs. | Hermes Agent | [automation](skills/automation/SKILL.md) |
| [MOTION](agents/motion.md) | Produces shot lists, consistent references, motion prompts and draft video review plans. | Gemini | [cinematic](skills/cinematic/SKILL.md) |
| [PULSE](agents/pulse.md) | Packages approved content for YouTube, Discord, Instagram and Facebook; drafts publication plans. | Claude | [distribution](skills/distribution/SKILL.md) |

After the default readiness report, the owner can choose additional roles (finance, support, education, analytics or custom). Follow [optional agent onboarding](OPTIONAL_AGENT.md). No duplicates or silent expansion.

## How work moves through the team

Imagine a client asks for a campaign, a landing page, short video and a distribution plan. JARVIS assigns work, ATHENA supplies approved context, specialists produce drafts, SENTINEL reviews evidence and the owner approves external actions. This is an illustrative target workflow, not a recorded production run.

![Campaign workflow](assets/campaign-en.svg)

Every task has an ID, owner, allowed context, expected output, acceptance criteria, budget and evidence. By default JARVIS limits parallel tasks to three and delegation depth to two. The local bilingual router is advisory: ambiguous briefs return to JARVIS, which resolves dependencies. See [task protocol](TASK_PROTOCOL.md), [router](route.py) and [workflow recipes](WORKFLOWS.md).

## Memory and handoffs

The scaffold makes human-readable records. It does not silently import chat history, provide automatic synchronization or enforce permissions.

![Memory architecture](assets/memory-en.svg)

```text
company/
  AGENTS.md             # operating instructions
  ACTIVE_CONTEXT.md     # current context and next action
  TASKS.md              # task ownership and status
  registry.json         # native IDs, readiness and mobile status
  agents/               # 12 role instructions
  skills/               # 12 focused playbooks
  memory/               # facts, decisions, SOPs
  projects/             # scoped project and client context
  output/               # deliverables
  evidence/             # real checks and verdicts
  approvals/            # exact artifact, target and consent
  workflows/            # opt-in automation specifications
```

Keep one canonical record per fact and task. If you already use core Agent Workspace, map records deliberately instead of copying live data into two systems. ATHENA maintains knowledge; SENTINEL checks results. Separate client data with actual operating-system permissions or isolated environments.

## Integrations

| Area | Candidate tools | Owner | Initial mode |
| --- | --- | --- | --- |
| AI providers | Claude Code, Codex, Gemini | JARVIS | Discover existing auth |
| Automation | Hermes Agent / ACP or OpenBot routines | HERMES | Disabled |
| Development | GitHub, Supabase, Vercel | ATLAS | Read-only |
| Business | Gmail, Calendar, Drive, CRM | ECHO, ATHENA, VEGA | Read / draft |
| Creative & video | Higgsfield, Remotion, Hyperframes | MOTION / PIXEL | Prompt / draft |
| Growth | Meta Ads, Search Console | NOVA / ORION | Read / draft |
| Distribution | YouTube, Discord | PULSE | Draft |
| Mobile | Official OpenBot client and reachable host | JARVIS | Verify pairing |

These are integration candidates, not installed connectors. ZMotion remains unverified. See [integration matrix](INTEGRATIONS.md) for prerequisites and [OpenBot upstream documentation](https://github.com/nightly-labs/openbot) for its native capabilities. Subscriptions, API access and paid rendering are separate.

### Ready-to-plan automations

| Trigger | Team | Output |
| --- | --- | --- |
| Morning briefing | ECHO + ORION → JARVIS | Inbox, calendar, AI radar and priorities |
| New client | VEGA → ATHENA → NOVA → SENTINEL | Client brief and campaign draft |
| CI failure | HERMES → ATLAS → SENTINEL | Diagnosis, patch proposal and checks |
| Weekly content | NOVA → PIXEL + MOTION → PULSE → SENTINEL | Channel-ready drafts |
| Monthly reporting | ORION + NOVA → SENTINEL → JARVIS | Sourced KPI report |

Every schedule is opt-in. Use one scheduler per job, define deduplication and retry limits, and test with fictional data first.

## Extend the skill library

The twelve bundled playbooks work from local files. For deeper capabilities, start with [pinned upstream references](UPSTREAM-PINS.md) and the [extended catalog](UPSTREAM.md): SEO audit, Superpowers, Agent Design Taste, Company Brain Builder, Social Motion Agent, Remotion and Hyperframes. Review source, license, dependencies and tool permissions before importing or executing anything. Nothing external is automatically installed.

## Status and limitations

| Capability | Status |
| --- | --- |
| Team manifest, role instructions, starter skill | Included |
| Local scaffold and advisory router | Included; regression tests in repository |
| Native agent creation and skill installation | Conditional on installed OpenBot tools; live verification needed |
| Remote/mobile pairing | Uses OpenBot; live verification needed |
| External accounts and schedules | Not connected or enabled by this starter |

OpenBot upstream warns that its agents can run with broad host access. The starter's approval instructions are **not a security sandbox**. Use least-privilege accounts, isolated client environments, reviewed tools and backups. See [SECURITY.md](SECURITY.md).

### Test locally

```bash
python3 -m unittest discover -s tests -v
```

Run this inside the extension directory. These checks cover local scaffolding, preservation, symlinks, role contracts and advisory routing, not a live OpenBot installation.

[Starter skill](SKILL.md) · [Bootstrap](BOOTSTRAP.md) · [Team manifest](team.json) · [Security](SECURITY.md) · [Core workspace](../../README.md)

<p align="center"><b>One prompt. A whole team. A workspace that remembers.</b><br>Built independently by <a href="https://www.aievolutionpolska.pl/">AI Evolution Polska</a> · <a href="../../LICENSE">MIT</a></p>
