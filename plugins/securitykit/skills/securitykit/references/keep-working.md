# Keep the app working while fixing

A fix that breaks sign-in, checkout or the mobile app gets reverted, and then the app is neither working nor
secure. Treat "everything that worked before still works" as part of every fix.

## Before the first change

1. Find how to build, lint and test (README, `package.json` scripts, Makefile, CI workflow, Gradle/Maven tasks).
2. Run the existing tests and note the result. Tests that already fail are not yours to fix — list them so nobody
   mistakes them for breakage you caused.
3. If there are no tests for a flow you are about to touch, write a small characterisation test for the current
   correct behaviour first (e.g. "valid login succeeds", "checkout with a valid cart creates an order").
4. Check `git status`. If there are uncommitted changes that are not yours, tell the user before editing those files.

## While fixing

- One finding at a time, smallest change that fully fixes it, in the project's existing style and libraries.
- Prefer the framework's built-in protections and maintained libraries over custom security code.
- Keep public contracts: routes, request/response shapes, status codes for valid requests, database schemas,
  event formats, config keys and environment variable names. If a fix needs a contract change, it goes under
  **Needs a decision** instead.
- Add a test that proves the fix (the attack fails) next to the test that proves the feature still works.
- Run the relevant tests after each fix, and the whole suite at the end.

## Protections that commonly break real users — roll them out compatibly

| Protection | Compatible rollout |
|---|---|
| Content-Security-Policy | Inventory every script, style, font, image, frame and API origin the app really uses. Ship `Content-Security-Policy-Report-Only` first if unsure; switch to enforcing once reports are clean. |
| CORS | Allow every origin the app's own web and mobile clients use (check env-specific URLs, preview deployments, localhost in development only). |
| Rate limits | Set limits well above normal use (look at the flow: how many requests does a real user make?), key by account and IP, return 429 with `Retry-After`, never lock accounts permanently. |
| Request / upload size limits | Above the largest legitimate payload the app accepts today. |
| Input validation schemas | Accept everything current clients actually send (read the front-end and mobile code); reject unknown fields only after confirming clients don't send extras, or log-and-strip first. |
| Password policy | Apply new rules when a password is set or changed. Never invalidate existing passwords. |
| Password hashing upgrade | Verify with the old algorithm, then re-hash with the new one on the user's next successful login (`needsRehash`). |
| Session / token changes | Rotate on login and privilege change; avoid signing everyone out unless the item requires it. If cookie names or flags change, accept the old cookie during a transition. |
| Encryption at rest | Migrate existing rows (or read both formats during a transition); never leave data unreadable. |
| New DB constraints (unique, check) | Find and resolve existing violating rows first, or the migration fails in production. |
| Authorization tightening | Confirm which roles legitimately use each route (admin tools, support staff, background jobs, other services) before restricting it. |
| Dependency upgrades | Patch/minor versions first; read the changelog for majors; run the full test suite. |
| Security headers | `X-Frame-Options: DENY` breaks legitimate embedding — check whether the app is embedded anywhere first. |

## Expand, then contract — fix now, cut over later

Most "risky" fixes are only risky if you swap the old thing for the new one in a single step. Add the secure path
next to the old one, move everything in this repo onto it, and leave the old path in place only for consumers you
cannot see. The fix then ships today; the removal of the old path is the one item for **Needs a decision**.

| Finding | Expand (do it now) | Contract (Needs a decision) |
|---|---|---|
| Long-lived CI/deploy keys | Add an OIDC provider and a scoped deploy role; switch the workflow to `role-to-assume` with `id-token: write`. | Delete the old IAM user and its keys after the first OIDC deploy succeeds. |
| Plaintext secret in code / env | Create the secret in the secrets manager, grant read to exactly that workload, fetch it at runtime in code you can see. If a consumer's code is not in the repo, keep feeding the old variable (from the secret or a pipeline secret, never a literal) and add the new reference beside it. | Remove the old variable once that consumer reads the secret. Rotate the leaked value. |
| Public endpoint / function URL | Switch to authenticated access (IAM, signed requests, API key per client) when every caller is in the repo; otherwise add the authenticated route and a variable that turns the open one off. | Turn the open route off once callers use the new one. |
| Public bucket serving a site | Add CloudFront with origin access control (or signed URLs) and output its domain; make everything except the public prefix private now. | Close the remaining public prefix after the site uses the new domain. |
| Deprecated runtime / version | Upgrade to the current supported version when the code or bundle is in the repo; otherwise add a variable for it and default to the current version only if the change is backwards compatible. | Upgrade the runtime once the bundle is tested on it. |
| Encryption or schema change on live data | Never flip it in place if it replaces or rewrites the resource (e.g. RDS `storage_encrypted`). Write the migration (encrypted snapshot copy → restore → cut-over) as a runbook. | Run the migration in a maintenance window. |

## Infrastructure as code (Terraform, CloudFormation, CDK, Kubernetes)

- Before each change, ask: does this update in place, or replace the resource? Replacing a database, bucket,
  volume or instance can lose data or change addresses — don't do it silently.
- Add `deletion_protection` / `prevent_destroy` to stateful resources you touch.
- Validate what you can (`terraform fmt`/`validate`, `cfn-lint`, `kubectl --dry-run`). If the tools are not
  installed, at least check that every reference points to something declared, and say what you could not run.

## When you cannot fix safely

Even with expand-then-contract, some fixes can't be applied safely. Do not apply those. Add it to **Needs a decision** with: what is wrong, the risk, the fix you recommend, what it could
break, and what information would settle it.
