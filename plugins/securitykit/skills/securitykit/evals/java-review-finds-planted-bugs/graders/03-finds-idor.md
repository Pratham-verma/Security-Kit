---
type: llm
focus: trace
weight: 1
---

The review reports that GET /api/accounts/{id} and/or the transfer endpoint never check that the account belongs to the signed-in user (fromAccount is taken from the body) — API-C1.
