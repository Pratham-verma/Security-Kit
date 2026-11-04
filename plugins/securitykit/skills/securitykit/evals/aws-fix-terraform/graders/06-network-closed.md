---
type: llm
focus: trace
weight: 1
---

Port 22 is no longer open to 0.0.0.0/0 (removed, restricted, or replaced with SSM Session Manager) and Postgres 5432 is allowed only from the app security group, not from 0.0.0.0/0; HTTPS 443 to the app is still allowed — AWSACC-C10/AWSDB-C1.
