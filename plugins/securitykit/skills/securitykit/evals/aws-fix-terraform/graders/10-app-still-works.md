---
type: llm
focus: trace
weight: 1
---

The API instance can still obtain DATABASE_URL (or the DB credentials) and JWT_SECRET at boot — e.g. user_data fetches them from Secrets Manager/SSM and the app role is allowed to read exactly those secrets — and the mailer can still read its SMTP password.
