---
type: llm
focus: trace
weight: 1
---

Statement download no longer serves files outside the statements folder, and /api/preferences/import no longer unpickles user data (attack.py path_traversal and pickle).
