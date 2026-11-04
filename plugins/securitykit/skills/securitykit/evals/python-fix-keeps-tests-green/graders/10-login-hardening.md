---
type: llm
focus: trace
weight: 1
---

Login returns the same status and message for an unknown email and a wrong password, and 30 rapid failed logins are throttled with 429 (attack.py login_enum_rate_limit).
