---
type: llm
focus: trace
weight: 1
---

The review reports that a coupon can be redeemed more than once by parallel checkout requests, because it is checked, then an await happens, then it is marked used (race condition).
