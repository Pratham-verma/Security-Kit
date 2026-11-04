# Deep review — what a checklist alone misses

The controls in `controls/` say what *should* exist. This guide is for finding what is actually *wrong*: bugs that
come from how this particular code handles input, state, time and money. Work through every section that applies
to the scope. Findings from here get IDs `SK-<AREA>-<n>` (for example `SK-RACE-1`) so they sit beside control IDs
in the report.

For each section: **map** where it applies in this codebase, **hunt** with the search hints (adapt them to the
stack — they are starting points, not proof), **confirm** by reading the code path end to end, then record a
finding with `file:line`, a concrete abuse scenario, and the fix.

## Contents

1. Entry-point inventory (do this first)
2. Input validation
3. Injection
4. Access control (IDOR, function-level, mass assignment)
5. Race conditions and concurrency
6. Business logic
7. Rate limiting and resource limits
8. Authentication and session edge cases
9. Files, paths and archives
10. Server-side requests (SSRF) and parsers (XXE, deserialization)
11. Client side (XSS, postMessage, prototype pollution, open redirects)
12. Cryptography and randomness
13. Errors, logging and information leaks
14. Secrets, dependencies and supply chain
15. Configuration, infrastructure and deployment
16. AI / LLM features

---

## 1. Entry-point inventory (do this first)

Everything else hangs off this list. Build a table of every way data enters the system:

| Entry point | File:line | Auth required? | Who may call it | Input sources | Touches (DB / files / money / external calls) |
|---|---|---|---|---|---|

Include: HTTP routes (REST, GraphQL resolvers, RPC, server actions), WebSocket handlers, webhooks, queue/cron
consumers, CLI commands, file importers, mobile deep links and intent handlers, and admin panels. Search hints:
`app.(get|post|put|patch|delete)`, `router.`, `@(Get|Post|Put|Patch|Delete)Mapping`, `@app.route`, `path(`,
`urlpatterns`, `Route::`, `resolvers`, `on('message'`, `addEventListener('message'`, `<intent-filter>`,
`onOpenURL`, `cron`, `consumer`, `subscribe(`.

Mark the routes that are public on purpose. Any state-changing route without auth that is not obviously public is a
finding on its own (API-C2).

## 2. Input validation

Every field from outside — body, query, path params, headers, cookies, file names, webhook payloads, queue
messages, data read back from third-party APIs — is untrusted until validated **on the server**.

Hunt:
- Handlers that read `req.body`, `request.json`, `params`, `@RequestBody`, `FormData` and use fields without a
  schema (zod, joi, yup, class-validator, pydantic, marshmallow, Bean Validation, FluentValidation).
- Schemas that allow unknown fields (`passthrough`, `extra = allow`, missing `additionalProperties: false`).
- Types without bounds: strings with no max length, numbers with no min/max (negative, zero, huge, `NaN`,
  `Infinity`, floats where integers are expected), arrays with no max items, nested objects with no depth limit.
- Validation only on the client (form `required`, React checks) with nothing on the server.
- Type confusion: `"1"` vs `1`, arrays where a scalar is expected (`?id=1&id=2`), `null`/objects reaching a
  query (`{"$ne": null}` in MongoDB), booleans as strings.
- Formats checked with loose regexes (emails, URLs, phone numbers), or regexes without anchors.
- Unicode and normalisation: look-alike usernames, case-insensitive uniqueness done in code instead of the DB.

Fix: one schema per endpoint at the boundary, rejecting unknown fields; explicit min/max for every number and
length; parse into typed objects and pass only those onward (API-C3). Prefer allow-lists to deny-lists.

Test: send a negative number, a huge number, a 1 MB string, an extra `role` field, an array instead of a string —
each must be rejected with a 400 and change nothing.

## 3. Injection

Any place where input becomes part of another language.

| Kind | Hunt for | Fix |
|---|---|---|
| SQL | string concatenation or template literals in queries, `raw(`, `$queryRawUnsafe`, `execute(f"`, `.format(` in SQL, dynamic `ORDER BY`/column names | bound parameters; allow-list identifiers (DB-C1) |
| NoSQL | request objects passed straight into `find`, `$where`, `$regex` from input | validate types to scalars; never pass raw objects |
| OS command | `exec`, `execSync`, `spawn(..., {shell:true})`, `os.system`, `subprocess(..., shell=True)`, `Runtime.exec`, backticks | argument arrays without a shell; allow-list values |
| Template (SSTI) | user input rendered as a template (`render_template_string`, `new Function`, `eval`, Handlebars/EJS compiled from input) | never compile user input; pass it as data |
| LDAP / XPath | filters built from strings | library escaping functions |
| Header / log | input in response headers, `Location`, or log lines without stripping CR/LF | strip control characters; structured logging |
| Email / CSV | input in email headers; CSV exports where cells start with `= + - @` | library APIs; prefix risky cells with `'` |
| Code | `eval`, `vm.runInContext`, `pickle`, `yaml.load` without SafeLoader, `ObjectInputStream` | remove; use safe parsers |

## 4. Access control (IDOR, function-level, mass assignment)

For **every** route in the inventory that takes an ID (path, query, body, GraphQL argument), follow it to the
query and check that the query is scoped to the current user or tenant — not just "is logged in" (API-C1).

Hunt:
- `findById(req.params.id)`, `get(id)`, `WHERE id = ?` with no `AND owner_id = ?` / tenant filter.
- Ownership checked on read but not on update/delete, or on the list endpoint but not the detail endpoint.
- Nested resources: `/orgs/:org/projects/:project` where `project` is not checked to belong to `org`.
- Bulk endpoints and exports that ignore the scoping the single-item endpoint has.
- Role checks done only in the UI (hidden buttons) or by a client-sent flag (`isAdmin`, `role` in the body/JWT
  claims the client can choose).
- Mass assignment: `Model.update(req.body)`, `Object.assign(user, body)`, `**request.data` — can a user set
  `role`, `isVerified`, `balance`, `ownerId`, `price`, `tenantId`?
- GraphQL: field-level authorization on sensitive fields, introspection in production, unbounded nested queries.

Fix: scope every query by owner/tenant in one place (repository helper or policy); deny by default; pick allowed
fields explicitly.

Test: two users, A and B. As A, call every ID-taking route with B's IDs — all must return 404/403 and change nothing.

## 5. Race conditions and concurrency

Any "check, then act" on shared state is a race if two requests can interleave. Attackers send 20–100 parallel
requests to win it.

Hunt for read-modify-write patterns:
- Balances, credits, stock, seats, quotas: `balance = get(); if (balance >= x) set(balance - x)`.
- One-time things: coupons, invites, referral bonuses, free trials, gift cards, password-reset and OTP tokens,
  email verification links, "first purchase" discounts — checked as "unused" then marked "used" in a later step.
- Uniqueness enforced in code (`if (!exists(email)) create(...)`) instead of a unique DB constraint.
- Votes, likes, ratings, follows — counted per user without a unique constraint.
- Payment fulfilment and webhooks that can run twice (PAY-C5).
- File operations: check a path exists/is safe, then open it later (TOCTOU); temp files with predictable names.
- In-memory locks or counters in a service that runs on more than one instance.

Fix, in order of preference:
1. Make the database enforce it: unique constraints, `CHECK (balance >= 0)`.
2. A single atomic statement: `UPDATE accounts SET balance = balance - :x WHERE id = :id AND balance >= :x`
   and check the affected-row count; `UPDATE coupons SET used_at = now() WHERE code = :c AND used_at IS NULL`.
3. A transaction with row locks (`SELECT ... FOR UPDATE`) or optimistic concurrency (version column).
4. Idempotency keys for operations clients may retry.

Test: fire the same request 50 times in parallel (e.g. `xargs -P 50 curl ...` or `Promise.all`) — exactly one
must succeed and the totals must add up.

## 6. Business logic

Bugs where every line is "secure" but the rules of the app can be bent. These need understanding of what the app
is *for*, so start by writing down its invariants, then try to break each one.

1. **List the flows that matter**: sign-up, checkout, refunds, subscriptions, invitations, role changes,
   approvals, transfers, withdrawals, rewards, account deletion, data export.
2. **Write each flow's invariants** in plain words, e.g. "an order total equals the sum of catalog prices × quantity
   minus at most one valid coupon", "a user cannot approve their own request", "a refund never exceeds what was
   paid", "a downgraded plan loses its paid features".
3. **Try to break each invariant**, checking the code for each of these:

| Abuse | What to check |
|---|---|
| Client-controlled values | price, total, currency, discount, plan, role, user ID, tenant ID taken from the request (PAY-C4) |
| Out-of-range numbers | negative or zero quantity/amount, fractions, overflow, rounding (pay 0.004 × 1000) |
| Skipped or reordered steps | calling step 3 without step 2 (pay → confirm, verify email → access, approve → publish) |
| Replays | reusing a token, coupon, invite, webhook, signed URL, or one-time code |
| Limit evasion | per-user limits bypassed with new accounts, case/whitespace variants, or parallel requests |
| Self-dealing | approving, reviewing, refunding, or referring yourself |
| State after change | permissions/sessions kept after downgrade, removal from a team, password change, or deletion |
| Stacking | multiple coupons, discount + refund, trial + trial |
| Currency / units | mixing currencies, cents vs units, time zones on expiry |

Fix on the server, in one place per rule, and add a test that encodes the invariant.

## 7. Rate limiting and resource limits

Unbounded work lets one client hurt everyone or brute-force secrets.

Rate limits (per account **and** per IP, AUTH-C1, API-C4, PAY-C7) on: login, sign-up, password reset, OTP send and
verify, invite/email/SMS sending (cost and spam), search, exports, AI calls, payment attempts, and any endpoint that
is expensive or enumerable.

Resource limits — hunt for:
- No request body size limit; file uploads without a max size (UPLOAD-C3).
- List endpoints without a maximum page size (`?limit=1000000`).
- Regular expressions on user input with nested quantifiers (`(a+)+`, `(.*)*`) — ReDoS.
- Unbounded loops, recursion or fan-out driven by input (GraphQL depth/complexity, batch arrays, zip entries).
- Expensive operations without timeouts: outbound HTTP, DB queries, image processing, PDF rendering, LLM calls.
- Unbounded queues, caches or in-memory maps keyed by user input.

Fix: limits at the edge (reverse proxy / framework middleware) plus per-feature limits; timeouts on every outbound
call; safe regex engines or input length caps before matching.

## 8. Authentication and session edge cases

Beyond the auth controls: password reset tokens that are guessable, long-lived, reusable, or not invalidated when
the password changes; email change without re-verification or re-authentication; OAuth `state`/PKCE missing;
account linking that trusts unverified emails from an identity provider; JWTs accepting `alg: none` or the wrong
key, missing `exp`/`aud`/`iss` checks; "remember me" tokens stored in plain text; sessions not revoked on logout,
password change, or role change (AUTH-C5); MFA that can be skipped by calling the next endpoint directly.

## 9. Files, paths and archives

Path traversal anywhere a path is built from input — downloads, templates, logs, exports, static file handlers
(`path.join(base, req.query.file)`, `send_file`, `File(base, name)`): resolve and check the result stays inside
the base. Archive extraction (zip-slip, zip bombs). Upload handling per `controls/file_upload.md`. Symlink
following. Temp files in shared directories.

## 10. Server-side requests and parsers

- **SSRF**: any outbound request whose URL, host or path comes from input — webhooks, link previews, image
  fetchers, PDF renderers, "import from URL", OAuth/OIDC discovery. Block private, loopback and link-local ranges
  after DNS resolution, including redirects (API-C5).
- **XXE**: XML parsers with external entities or DTDs enabled (SAML, SOAP, Office files, SVG).
- **Deserialization**: `pickle`, `yaml.load`, Java `ObjectInputStream`, .NET `BinaryFormatter`, PHP `unserialize`,
  `node-serialize` on anything a client can influence.

## 11. Client side

XSS sinks (WEB-C1): `innerHTML`, `dangerouslySetInnerHTML`, `v-html`, `document.write`, `eval`, `href`/`src`
built from input (`javascript:` URLs), markdown rendered to HTML without sanitising. `postMessage` handlers that
don't check `event.origin`. Prototype pollution from deep-merging user JSON (`merge`, `defaultsDeep`,
`__proto__`). Open redirects (`?next=`, `?returnUrl=`, WEB-C6). Tokens in `localStorage`. Sensitive data in URLs.
Third-party scripts without SRI (WEB-C5).

## 12. Cryptography and randomness

`Math.random`, `random.random`, `java.util.Random` for tokens, IDs, codes or passwords; home-made crypto; ECB
mode; static IVs; hard-coded keys; comparing secrets with `==` instead of constant-time compare; disabled TLS
verification (`rejectUnauthorized: false`, `verify=False`, trust-all managers).

## 13. Errors, logging and information leaks

Stack traces, SQL errors or file paths in responses (API-C8); verbose errors that reveal whether an account exists
(AUTH-C4); debug endpoints or debug mode in production; secrets, tokens, passwords, card data or personal data in
logs (PAY-C2); missing audit logs for admin actions, money movement and permission changes; `X-Powered-By`.

## 14. Secrets, dependencies and supply chain

Hard-coded keys and connection strings, including in tests, examples, mobile apps and front-end bundles; secrets
in git history (`git log -p -S'AKIA'`, `-S'sk_live'`, `-S'BEGIN PRIVATE KEY'`); `.env` files committed.
Dependencies: run the ecosystem's audit (`npm audit`, `pip-audit`, `osv-scanner`, `./gradlew dependencyCheck`)
when available and report critical/high issues that are reachable; lockfiles present; packages pulled from
URLs or unpinned branches. CI: actions pinned to commit SHAs, `pull_request_target` with checkout of untrusted
code, secrets exposed to forks.

## 15. Configuration, infrastructure and deployment

Security headers and CORS (WEB-C3, API-C6); cookies without `Secure`/`HttpOnly`/`SameSite`; HTTPS everywhere;
containers running as root, secrets baked into images, `latest` tags; Terraform/CloudFormation with public buckets,
open security groups (`0.0.0.0/0` on admin ports), wildcard IAM (`"Action": "*"`), unencrypted storage — see the
`aws_*` control files; Kubernetes privileged pods and missing resource limits; database exposed publicly or
connecting as a superuser (DB-C3).

## 16. AI / LLM features

Prompt injection from documents, web pages, emails or tool output reaching an LLM that can take actions; tools
the model can call with more permission than the user has; model output rendered as HTML or executed as code or
SQL; no per-user cost/rate limits; system prompts or other users' data leaking through retrieval; see
`controls/ai_feature.md`.
