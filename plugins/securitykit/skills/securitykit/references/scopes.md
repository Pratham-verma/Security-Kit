# Scopes — what each argument covers

`/securitykit <scope>` narrows the review. Several scopes can be combined (`/securitykit api payments`). Without a
scope, review everything the project has (`all`). The deep-review sections are from `deep-review.md`; the control
files are in `controls/`.

| Scope | Covers | Control files (if the project has them) | Deep-review sections |
|---|---|---|---|
| `all` (default) | the whole project | every applicable file | 1–16 |
| `web` | browser front end and the server that renders or serves it | web_frontend, session, auth, secrets | 1, 2, 4, 7, 8, 11, 13, 15 |
| `api` / `backend` | server code, APIs, data access | api, auth, session, database, file_upload, payments, secrets, logging | 1–10, 12–14 |
| `auth` | sign-in, sign-up, password reset, MFA, sessions, tokens | auth, session | 1, 2, 5, 7, 8, 12 |
| `db` / `database` | queries, migrations, connection setup, data at rest | database, secrets | 2, 3, 4, 5, 12, 15 |
| `upload` / `files` | file upload, storage, download, archives | file_upload | 2, 7, 9 |
| `payments` | checkout, subscriptions, refunds, webhooks, wallets | payments, api, logging | 1, 2, 4, 5, 6, 7 |
| `android` | Android app (native, Flutter, React Native) | mobile_platform, mobile_storage, auth, session, secrets | 2, 8, 11, 12, 13, 14 |
| `ios` | iOS app (native, Flutter, React Native) | mobile_platform, mobile_storage, auth, session, secrets | 2, 8, 11, 12, 13, 14 |
| `mobile` | both mobile platforms | as android + ios | as android + ios |
| `ai` / `llm` | LLM features, agents, RAG, tools | ai_feature, api, logging | 1, 2, 3, 7, 16 |
| `aws` / `cloud` / `infra` | AWS account and services, IaC, containers, CI | aws_account, aws_compute, aws_storage, aws_database, aws_end_user, secrets | 14, 15 |
| `logic` | business rules and concurrency only | payments (if present) | 1, 4, 5, 6, 7 |

Second keyword (optional) sets the mode:

| Mode | What happens |
|---|---|
| *(none)* | Plan → review → show findings → **ask** before changing code → fix → report |
| `review` | Plan → review → report. No code changes. |
| `fix` | Plan → review → fix without stopping to ask (the user asked for it up front) → report. Still stop and ask for anything listed under "Needs a decision". |
| `test` | Plan → write and run security tests for each applicable item → report PASS/FAIL. No changes outside test folders. |

Unknown words: treat them as a hint about scope (e.g. `/securitykit checkout` → `payments`), and say how you
interpreted them in the first line of your reply.
