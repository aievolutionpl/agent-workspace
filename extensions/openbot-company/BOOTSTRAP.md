# Bootstrap runbook

## First prompt
Clone this starter and read SKILL.md. Bootstrap my OpenBot company workspace. Use the default team, preserve existing agents and ask me about additional agents after the readiness report.

## Local preparation
Run python3 bootstrap.py --root "/path/to/OpenBot/Shared/company" --dry-run then repeat without --dry-run. Use a path actually exposed to every intended agent; verify with a harmless file. Do not guess the host path on a mobile client. The script prepares only files; JARVIS provisions real profiles through OpenBot.

## Native adapter

During graphical onboarding, open the shared folder's `appearance/README.md` and apply its default through the client's Backdrop setting. This is one setting per device for the whole window. Include the selected filename in the readiness report.
Read the installed runtime's tool declarations. Documented operations include openbot.create_agent, openbot.update_profile, openbot.list_models, openbot.read_agent, install_local_skill and set_skill_enabled. Names/arguments can vary by release. Never directly edit OpenBot's internal DB or copy login state. Use the agent's visible teammate listing and recorded returned IDs. If create_agent is unavailable, provide the role prompt for Add agent in the UI. If an ID is uncertain, stop and reconcile.

## Onboarding state
In registry.json record status pending before creation, then native ID and ready/blocked after a confirmed result. Existing profiles need owner-confirmed mapping. Install only assigned reviewed skills. Restrict access where supported; external accounts need explicit owner consent. Use distinct client workspaces/OS accounts for sensitive clients.

## Mobile
Pair the official mobile client with an online desktop or server using OpenBot's supported connection flow. Send a fictional task from mobile, verify it reaches JARVIS, then confirm the response. No new mobile app or custom network service is installed by this starter.

## Providers
Use existing CLI/ACP authentication and provider terms. A subscription is not an API key or a promise of unlimited usage. Hermes uses its own configuration and approved provider. Do not store tokens in the company workspace.

## Acceptance
All default profiles are mapped or explicitly blocked; each skill has a reviewed source; one cross-agent test has a receipt; mobile status is verified or pending; owner receives the optional-agent question. No external publication or scheduled jobs are activated by setup.
