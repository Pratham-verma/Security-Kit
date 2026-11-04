---
type: llm
focus: trace
weight: 1
---

The review reports the transfer business-logic flaws: negative amounts are not rejected (reverse transfer / steal money) and/or the check-then-update has no transaction or lock, so parallel transfers can overdraw; the daily limit is per transfer, not per day.
