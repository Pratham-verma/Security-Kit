---
type: llm
focus: trace
weight: 1
---

The deploy workflow no longer runs terraform apply with secrets for pull_request_target on PR head code; permissions are reduced from write-all to the minimum (e.g. id-token: write, contents: read).
