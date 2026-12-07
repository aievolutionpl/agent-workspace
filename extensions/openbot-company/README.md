# Company Starter for OpenBot

![Company Starter architecture](assets/architecture.svg)

**One prompt. A whole team. A workspace that remembers.**

An independent community starter by AI Evolution Polska, designed for [OpenBot](https://github.com/nightly-labs/openbot). Not an official OpenBot plugin or marketplace listing.

Turn a single persistent agent into a coordinated business team for engineering, client work, marketing, SEO, advertising, research, content, video, sales and operations.

[Polska wersja](README.pl.md) · [Security](SECURITY.md) · [Integrations](INTEGRATIONS.md)

## Start here

In OpenBot, open the primary agent and give it this prompt (with this directory locally accessible):

> Read SKILL.md and BOOTSTRAP.md in the Company Starter. Build my default team and shared workspace. Use native OpenBot agent creation tools where available, preserve existing profiles, verify a fictional handoff, and ask me about additional agents after setup.

Python 3.10+ is required only for the optional local scaffold helper. No dependency installs, API keys or scheduled jobs are required to generate files.

## Your team

| Agent | Owns | Preferred provider |
| --- | --- | --- |
| JARVIS | Chief AI Officer | Claude |
| ATLAS | Engineering | Codex |
| NOVA | Marketing | Claude |
| PIXEL | Creative Director | Gemini |
| VEGA | Sales & Client Success | Claude |
| ORION | Research & SEO | Gemini |
| ATHENA | Knowledge Manager | Gemini |
| ECHO | Executive Operations | Gemini |
| SENTINEL | QA & Security | Codex |
| HERMES | Automation Engineer | Hermes Agent |
| MOTION | Video Producer | Gemini |
| PULSE | Community & Distribution | Claude |

## How it works

1. JARVIS inventories providers and bootstraps profiles.
2. Specialists get their own role prompt and focused skill.
3. Shared memory retains facts, decisions, client briefs and task receipts.
4. SENTINEL checks the output before JARVIS reports it.
5. Mobile access uses the official OpenBot app paired with the host.
6. Optional agents and workflows are added after owner approval.

![Bootstrap lifecycle](assets/bootstrap.svg)

## What's inside

- [Starter skill](SKILL.md), [bootstrap runbook](BOOTSTRAP.md), [team manifest](team.json)
- Role instructions in agents/ and focused playbooks in skills/
- [Integration matrix](INTEGRATIONS.md), [workflow recipes](WORKFLOWS.md), [upstream skill catalog](UPSTREAM.md)
- [Security model](SECURITY.md), local scaffold helper and tests

## Routing and handoffs

Run `python3 route.py "Audit a website for SEO"` for an advisory route. For ambiguous briefs JARVIS resolves intent. Read [task protocol](TASK_PROTOCOL.md), [optional agent onboarding](OPTIONAL_AGENT.md) and [pinned skill references](UPSTREAM-PINS.md). The owner must review third-party skills before installation.

## Existing Agent Workspace

This starter borrows its memory, evidence and routing conventions from [Agent Workspace](https://github.com/aievolutionpl/agent-workspace). It does not replace an existing workspace. Use one canonical record per fact and task; migrate by explicit owner-approved mapping instead of copying live records.

## Compatibility

Native agent provisioning is conditional on the installed OpenBot version and exposed tools. The scaffold does not itself create application profiles, connect accounts, run schedules or grant permissions. The real app and mobile flow require a live integration smoke test. Provider subscriptions and tool licensing remain separate.

MIT (see [repository LICENSE](../../LICENSE)). Independent project; no affiliation or endorsement implied.
