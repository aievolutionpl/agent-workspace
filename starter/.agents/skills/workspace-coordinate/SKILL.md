---
name: workspace-coordinate
description: "Split parallel work with one owner per file or record and evidence-based handoffs. Use when two or more agents or people work on the same project at once."
license: MIT
metadata:
  author: AI Evolution Polska and contributors
  source: https://github.com/aievolutionpl/agent-workspace
---

# Workspace coordination

1. Preflight: define the shared outcome, permitted data, destinations, boundaries and available workers. Do not delegate unless each worker has the scoped data and access needed for its assignment.
2. Partition work by deliverable and assign exactly one writer per shared file. Other workers may review read-only; resolve overlapping ownership before work begins. Record dependencies and who integrates the results.
3. Give each worker a structured handoff: objective, allowed inputs, owned files, exclusions, acceptance checks, expected evidence and blocker reporting. Never include secrets or unrelated private material.
4. Publishing is a shared record too. Only one session publishes a target at a time, and never over a deploy it has not seen: `python3 tools/publish_lock.py begin <target> --live <version the destination reports now> --owner <name>`, deploy, then `finish <target> --token <token> --version <new version>` (or `abort`). A refusal means another session holds the lock or published since the last recorded deploy: stop, pull their change, rebuild, and retry. Only a human clears a mismatch with `adopt`. If a command answers that the target is busy, another session is mid-change for a moment: retry, never delete the `.mutex` file.
5. Each worker leaves a receipt (`tools/receipt.py`) for every task it calls done.
6. Collect actual artifact paths, checks run and results, unresolved issues and next actions. The integration owner inspects artifacts against the original criteria; a worker's success message alone is not verification.

When learning this workflow, read [the worked example](references/example.md).
