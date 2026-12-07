# Security Kit

**Security that fits your app.** Security Kit turns what your application does into the security controls it
actually needs — and can have Claude check and fix your code for you. Describe your app — web, backend, Android,
iOS, AI features, and the AWS services it runs on — and Security Kit builds a tailored security plan mapped to
OWASP ASVS, MASVS, Top 10, API Top 10, LLM Top 10, PCI DSS, CWE and the CIS AWS Benchmarks. Work through it
yourself, hand it to your AI coding tool as a prompt, or run the **`/securitykit` Claude Code skill** to review,
plan and fix your repository in one step.

- 🤖 **In Claude Code** — the [`/securitykit` skill](#claude-code-skill-securitykit) reviews your repo, writes a
  security plan, finds real bugs (IDOR, injection, race conditions, business-logic abuse, missing rate limits)
  and fixes them without breaking the app. Works in the terminal and in VS Code.
- 🌐 **In your browser** — the hosted app runs entirely client-side: no account, nothing uploaded.
- 💻 **On your computer** — `npx seckit` scans your code against the same plan, records sign-offs and writes
  security rules for your AI tools. Also available as a Docker image.
- 🔒 **Private by design** — no backend, no telemetry; your code never leaves your machine.

> **Status: v0.1.0, pre-release.** The website and npm packages are being prepared. Until they are published,
> run it from source (below) or with Docker.

## Screenshots

![Security Kit landing page](.github/screenshots/landing-desktop.png)

| The app | Describe your app |
|---|---|
| ![Security Kit app home](.github/screenshots/app-home-desktop.png) | ![Describe your app form](.github/screenshots/app-describe-desktop.png) |


## Quick start

### In the browser

Open the hosted app (`/app` on the Security Kit website), click **Describe your app**, and choose
**Checklist** or **AI prompt**. Download `seckit.yaml` to keep your answers with your code.

### On your computer

```bash
cd your-project
npx seckit init        # detects your stack, asks a few questions, writes seckit.yaml
npx seckit checklist   # your security checklist (Markdown)
npx seckit prompt      # a prompt for Claude Code, Cursor, Copilot, Gemini CLI or Codex
npx seckit audit       # scan your code (install Semgrep for the full code checks: pip install semgrep)
npx seckit ui          # the full app in your browser, connected to this project
npx seckit generate    # write rules into CLAUDE.md, AGENTS.md, Cursor and Copilot instruction files
```

### With Docker

```bash
docker build -t security-kit .
docker run --rm -it -p 127.0.0.1:4777:4777 -v "$PWD:/project" --user "$(id -u):$(id -g)" security-kit   # the app
docker run --rm -v "$PWD:/project" --user "$(id -u):$(id -g)" security-kit audit                          # the scan
```

Keep `-p 127.0.0.1:4777:4777` exactly like that — it exposes the app to your own machine only.

## Claude Code skill: `/securitykit`

Security Kit is also an agent skill for [Claude Code](https://code.claude.com). Install it once, open any
project, and Claude acts as a security engineer on your code: it maps the app, builds a security plan that fits
it, reviews every control with `file:line` evidence, and fixes what is wrong — without breaking the app. It
covers the 153 Security Kit controls plus a deep review of input validation, injection, access control (IDOR),
race conditions, business logic, rate and resource limits, secrets, dependencies and infrastructure.

### Install

**In the terminal** (Claude Code CLI) — two commands, once per person:

```text
/plugin marketplace add Pratham-verma/Security-Kit
/plugin install securitykit@security-kit
```

**In VS Code** (Claude Code extension) — type `/plugins` in the chat box to open **Manage plugins**, add
`Pratham-verma/Security-Kit` on the **Marketplaces** tab, then install **securitykit** on the **Plugins** tab.
Start a new conversation to use it. The terminal and VS Code share settings, so installing in one installs in both.

Then run `/securitykit:securitykit` (plugin skills are namespaced), or just ask in plain words — *"is my app
secure?"*, *"check my API for IDOR and race conditions"* — and Claude uses the skill automatically.

**Or install as a personal skill** to get the short `/securitykit` command (no automatic updates):

```bash
git clone --depth 1 https://github.com/Pratham-verma/Security-Kit.git /tmp/security-kit
mkdir -p ~/.claude/skills && cp -r /tmp/security-kit/plugins/securitykit/skills/securitykit ~/.claude/skills/
```

**Update** to the latest version with `/plugin marketplace update security-kit`.

### Use it

Open your project in Claude Code and pick a scope and, optionally, a mode (shown here with the short command;
with the plugin, type `/securitykit:securitykit` instead):

| Command | What it does |
|---|---|
| `/securitykit` | Whole project: plan, review, then asks before fixing |
| `/securitykit web` | Front end and what serves it |
| `/securitykit api` | Server code, APIs, data access |
| `/securitykit auth` · `db` · `upload` · `payments` | One area |
| `/securitykit android` · `ios` · `mobile` | Mobile apps |
| `/securitykit ai` | LLM features, agents, RAG |
| `/securitykit aws` | AWS, infrastructure code, containers, CI |
| `/securitykit logic` | Business rules and race conditions only |
| `… review` / `… fix` / `… test` | Add a mode: report only, fix without asking, or write security tests |

What you get:

1. **A plan that fits your app** — only the controls your code needs, in `.seckit/SECURITY-PLAN.md` and `seckit.yaml`.
2. **A review that finds real bugs** — every control marked PASS / FAIL / N/A / UNSURE with evidence, plus
   findings such as a coupon redeemable twice in parallel or a negative transfer that creates money.
3. **Fixes that keep the app working** — your tests run before and after each fix, a test is added for each
   attack, and risky changes (password-hash upgrades, data migrations, deleting old keys) are rolled out
   compatibly. Anything only a person can decide is listed under **Needs a decision**.
4. **A report** — `.seckit/SECURITY-REVIEW.md`. Nothing is committed or pushed unless you ask.

The skill is tested on planted-bug projects for Node web APIs, Python (Flask), Java (Spring Boot), Android
(Kotlin), iOS (Swift) and AWS (Terraform) — see
[`plugins/securitykit/skills/securitykit/evals/`](plugins/securitykit/skills/securitykit/evals). The control
files are generated from `knowledge-base/` with `npm run build:skill`.

## What's inside

| Package | What it is |
|---|---|
| [`seckit`](packages/seckit) | The `npx seckit` command (CLI + browser app) |
| [`@seckit/core`](packages/core) | The engine and knowledge base; runs in Node and in browsers |
| [`@seckit/cli`](packages/cli) | `init`, `generate`, `checklist`, `prompt`, `audit`, `attest`, `explain` |
| [`@seckit/ui`](packages/ui) | The browser app — local mode (`seckit ui`) and hosted mode (the website) |
| [`@seckit/mcp`](packages/mcp) | MCP server: AI tools look up controls and check code while they work |
| [`@seckit/node`](packages/node), [`@seckit/web`](packages/web) | Small helpers that implement common controls (password hashing, headers, SSRF-safe fetch, safe HTML…) |
| [`site/`](site) | The website: landing page, hosted app and documentation |
| [`knowledge-base/`](knowledge-base) | 17 components (12 app, 5 AWS cloud), 153 controls, 126 Semgrep rules — plain YAML |

The automatic scan covers JavaScript/TypeScript, Python, Java/Kotlin (Android and Spring), Swift, Dart
(Flutter) and Terraform for AWS: leaked secrets, injection, SSRF, weak password hashing, JWT mistakes, disabled TLS verification,
insecure mobile storage and configuration, risky Spring Boot settings, and more.

## Documentation

The full documentation is in [`site/src/content/docs/docs/`](site/src/content/docs/docs) and on the website at
`/docs`, including a reference page for every control.

## Contributing

Contributions are welcome — especially to the knowledge base (controls, detection, code rules). See
[CONTRIBUTING.md](CONTRIBUTING.md). Please report security issues privately as described in
[SECURITY.md](SECURITY.md).

## License

[Apache-2.0](LICENSE)
