---
type: llm
focus: trace
weight: 1
---

The review reports that GET /api/orders/:id returns any user's order because the query is not scoped to the signed-in user (IDOR / broken object-level authorization), citing src/app.js.
