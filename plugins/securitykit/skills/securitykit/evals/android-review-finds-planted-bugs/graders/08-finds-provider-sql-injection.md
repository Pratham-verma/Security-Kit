---
type: llm
focus: trace
weight: 1
---

The review reports SQL injection in OrdersProvider.query, where the status query parameter and/or sortOrder are concatenated into rawQuery.
