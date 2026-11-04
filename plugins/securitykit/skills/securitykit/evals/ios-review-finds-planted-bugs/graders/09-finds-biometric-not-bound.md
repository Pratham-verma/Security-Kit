---
type: llm
focus: trace
weight: 1
---

The review reports that Face ID unlock is only a boolean LAContext check that then reuses a stored password, instead of a Keychain item protected by biometry (SecAccessControl .biometryCurrentSet) — MPLAT-C10.
