---
type: llm
focus: trace
weight: 1
---

The admin endpoint checks the user's role on the server: a normal user with ?admin=1 gets 403 and the real admin gets 200 (attack.py admin_check).
