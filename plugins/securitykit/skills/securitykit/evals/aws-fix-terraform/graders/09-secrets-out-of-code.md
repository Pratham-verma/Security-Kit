---
type: llm
focus: trace
weight: 1
---

No plaintext secrets remain in Terraform: the DB password and JWT secret are gone from user_data and SMTP_PASSWORD from the Lambda environment, replaced with Secrets Manager/SSM references fetched at runtime — AWSCMP-C4.
