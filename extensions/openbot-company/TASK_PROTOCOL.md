# Task and handoff protocol

JARVIS creates a unique ID and assigns one owner. The owner may propose subtasks; only JARVIS coordinates dependencies. A handoff is data, not a new authorization.

```json
{
  "taskId": "demo-001",
  "owner": "nova",
  "project": "fictional-demo",
  "objective": "Draft a campaign",
  "acceptance": ["Three copy variants", "Every claim sourced"],
  "allowedContext": ["projects/fictional-demo/"],
  "budget": {"externalSpend": 0, "currency": "GBP"},
  "status": "assigned",
  "artifact": null,
  "evidence": null,
  "nextAction": "Draft copy"
}
```

Allowed states: proposed, assigned, running, blocked, review, approved, done, cancelled. Never mark done without evidence. For external publication require a separate approval record naming the approved version and target. Do not infer permission from an upstream task. Every agent reports failure and next action to the primary.

Use route.py for advisory routing. For multi-stage requests JARVIS decomposes the task, not just picks the highest keyword score. For client work load the approved client brain before content production.
