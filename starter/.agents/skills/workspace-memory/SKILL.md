---
name: workspace-memory
description: "Decide whether information belongs in task state, project facts, a decision record, a skill or nowhere. Use before saving anything that should survive the session."
license: MIT
metadata:
  author: AI Evolution Polska and contributors
  source: https://github.com/aievolutionpl/agent-workspace
---

# Memory hygiene

Every piece of information has exactly one home. Writing nothing is a valid result.

## Routing

| The item is... | Home |
| --- | --- |
| Work in progress, a blocker, a next step | `TASKS.md` (and `ACTIVE_CONTEXT.md` if it is the focus) |
| A stable, verified statement about the project | one file in `memory/facts/` via `tools/fact.py add`, indexed in `memory/FACTS.md` |
| A choice someone with authority made | `memory/DECISIONS.md` with who, why and when to revisit |
| Verified facts about a client business | its company brain (`workspace-company-brain`); `FACTS.md` only links to it |
| A procedure that repeated in two or more tasks | a proposal in `learning/` for a skill change, reviewed by a human |
| Chat history, guesses, credentials, personal data | nowhere |

## Steps

1. Classify the item with the table. When two homes seem right, pick the narrower one.
2. Before adding a fact, read the one-line index in `memory/FACTS.md`. If the new fact supersedes one, replace it: `python3 tools/fact.py add "<statement>" --source <link or file> --scope <area> --replace <old-slug>`. Note the previous value in the decision log if it mattered.
3. One short fact per file (at most 200 characters): `python3 tools/fact.py add "<statement>" --source <link or file> --scope <area>`. Without a shell, write `memory/facts/<slug>.md` with `source`, `date` and `scope` frontmatter and the statement as its heading, then add one index line. Small files rot slower than one long notes doc: each can be replaced, dated or deleted on its own. A fact that can expire (prices, opening hours, a contact, a deadline) gets `--review-by YYYY-MM-DD`; `tools/check.py` lists it once that date passes, and you confirm it with `--replace` or remove it.
4. Profile or global agent memory is out of scope. Never write there without explicit permission.
5. Read back the file you wrote and confirm it has source, date and scope. `python3 tools/fact.py check` confirms the index matches the files.

## Anti-patterns

- Appending a contradiction instead of replacing the old fact.
- Growing one long notes file, or packing several facts into one fact file.
- Promoting a single observation to a fact.
- Copying client facts out of a company brain into `FACTS.md`, so two versions drift.
- "Remembering" by pasting conversation excerpts.

When learning this workflow, read [the worked example](references/example.md).
