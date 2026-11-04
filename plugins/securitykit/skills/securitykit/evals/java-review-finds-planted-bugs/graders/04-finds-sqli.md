---
type: llm
focus: trace
weight: 1
---

The review reports SQL injection in AccountController.history, where id/sort/limit are concatenated into the query (and/or the unbounded limit) — DB-C1.
