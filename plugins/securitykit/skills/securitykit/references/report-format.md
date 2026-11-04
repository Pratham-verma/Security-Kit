# Output files

Write both files into `.seckit/` at the project root (create it if needed). Also write `seckit.yaml` so the Security
Kit CLI, website app and future runs can reuse the answers.

## `.seckit/SECURITY-PLAN.md`

```markdown
# Security plan — <app name>

> Created by the /securitykit skill on <date>. Scope: <scope>. Level <1–3> of 3 (OWASP ASVS), data sensitivity <low|medium|high>.

## About this application

- Runs on: <platforms>
- Stack: <languages, frameworks, databases, hosting>
- Parts of the app (with evidence):
  - <Component> — <options> — evidence: `<file>` (<what you saw>)

## Entry points

| Entry point | File:line | Auth | Notes |
|---|---|---|---|

## Controls in this plan — <n>

### <Component>

| ID | Control | Severity |
|---|---|---|

## Deep-review areas covered

<list of deep-review sections reviewed for this scope>
```

## `.seckit/SECURITY-REVIEW.md`

```markdown
# Security review — <app name>

> <date> · scope <scope> · mode <review|fix|test> · <n> controls checked, <n> deep-review findings

## Summary

<3–6 sentences: overall state, the most serious problems, what was fixed, what needs a person.>

| Result | Count |
|---|---|
| PASS | |
| FIXED | |
| FAIL (not fixed) | |
| N/A | |
| UNSURE | |

## Findings, most severe first

| ID | Severity | Title | Result | Evidence (file:line) | Change / recommendation |
|---|---|---|---|---|---|

For each FAIL or FIXED item with severity critical or high, add a short section:

### <ID> — <title>

- **Where:** `file:line`
- **Abuse scenario:** <how an attacker exploits it, concretely>
- **Fix:** <what was changed, or what to change>
- **Test:** <test name / command proving the fix>

## Needs a decision

<items that need a product decision, infrastructure change, data migration, or more information — with the trade-off>

## Tests

- Before: <command> → <result>
- After: <command> → <result>
- New security tests: <files>

## Not covered

<scopes or areas not reviewed, tools that were unavailable (e.g. no network for dependency audit), and anything
only a live test or a person can confirm>
```

## `seckit.yaml`

Only the fields you could decide; omit unknown options rather than guessing.

```yaml
version: 1
app:
  name: <app name>
  platforms: [web, backend]          # web | backend | android | ios | cloud
  data_sensitivity: medium           # low | medium | high
  assurance_level: 2                 # 1 | 2 | 3
ai_assistants: [claude, agents_md]   # agents_md | claude | cursor | copilot
components:
  - type: auth
    methods: [email_password, oauth]
  - type: database
    name: main-db                    # name is needed only when a type appears more than once
    engine: postgres
    kind: sql
```

Use the option names and values exactly as listed in the control files' **Options** sections. Write yes/no options as
`true` / `false` — the YAML parser reads `yes` and `no` as text, and the file then fails validation.
