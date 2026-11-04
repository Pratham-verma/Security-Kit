# Detection — which components the project has

Decide each component from evidence in the repository, and record the evidence (file and what you saw). When the
evidence is unclear, include the component and leave the unclear option unset — an unset option means every
control that could apply is included, which is safer than guessing "no".

Read dependency manifests first (`package.json`, `requirements*.txt`, `pyproject.toml`, `Pipfile`, `pom.xml`,
`build.gradle(.kts)`, `go.mod`, `Gemfile`, `composer.json`, `*.csproj`, `Podfile`, `Package.swift`,
`pubspec.yaml`), then config and infrastructure (`Dockerfile`, `docker-compose*`, `*.tf`, CloudFormation/SAM/CDK,
`serverless.yml`, Kubernetes YAML, CI workflows), then source. Never open `.env` files or other secret stores —
note that they exist; their names are enough.

## Platforms

| Platform | Evidence |
|---|---|
| web | React/Vue/Angular/Svelte/Solid, Next/Nuxt/Remix/SvelteKit/Astro, server-rendered templates (Django, Rails, Laravel, Thymeleaf, Razor), `index.html` with app scripts |
| backend | Express, Fastify, Koa, NestJS, Hono, Django, Flask, FastAPI, Spring, Ktor, Micronaut, Quarkus, Rails, Laravel, ASP.NET, Go `net/http`/Gin/Echo, serverless functions, Firebase Functions |
| android | `AndroidManifest.xml`, Gradle Android plugin, React Native / Expo / Flutter / Capacitor projects |
| ios | `*.xcodeproj`, `Info.plist`, `Podfile`, `Package.swift` with iOS targets, React Native / Expo / Flutter / Capacitor projects |
| cloud | Terraform AWS provider, CloudFormation/SAM/CDK, Serverless Framework, Elastic Beanstalk config, AWS SDK packages |

## Components

| Component | Evidence | Options to decide |
|---|---|---|
| `auth` | password hashing libs (bcrypt, argon2), passport, next-auth/Auth.js, Auth0, Cognito, Firebase Auth, Clerk, Supabase auth, Spring Security, Devise, django.contrib.auth, login/sign-up routes | `methods` from what the code does (password, OAuth providers, SMS/email codes, passkeys, magic links); `mfa` |
| `session` | cookies/sessions middleware, JWT libraries, token refresh routes; almost always present with `auth` | `kind` (server session / JWT / opaque token), `transport` (cookie / Authorization header) |
| `web_frontend` | any web platform evidence | `rendering` (SPA / server-rendered / static), `third_party_scripts`, `user_html` (rich text, markdown, CMS) |
| `api` | routes/controllers/resolvers serving JSON, GraphQL, gRPC, WebSockets; a mobile app or SPA calling the backend | `style`, `consumers` (own front end / own mobile app / third parties / internal services), `fetches_user_urls` |
| `database` | ORMs and drivers (Prisma, TypeORM, Sequelize, Drizzle, Knex, Mongoose, SQLAlchemy, Django ORM, JPA/Hibernate, ActiveRecord, `pg`, `mysql2`, `redis`), migrations folders | one entry per database: `engine`, `kind` (sql / nosql), `stores_sensitive_data` |
| `file_upload` | multer, busboy, formidable, `UploadFile`, `MultipartFile`, S3/GCS upload code, image pickers in mobile apps | `types`, `storage` (local disk / object storage), `served_to_other_users` |
| `payments` | Stripe, PayPal, Braintree, Adyen, Razorpay, Square SDKs; in-app purchase libraries; webhook routes for these | `provider`, `integration` (hosted checkout / embedded fields / direct API), `webhooks` |
| `secrets` | any backend; API keys for third parties; config loaders (dotenv, Vault, Secrets Manager) | `storage` (env vars / secrets manager / config files), `ci_cd` |
| `logging` | any backend; logger libraries (winston, pino, logback, structlog); Sentry/Datadog/OpenTelemetry | `destination`, `regulated_data` |
| `mobile_platform` | any android or ios evidence | `webviews`, `deep_links`, `biometrics` |
| `mobile_storage` | AsyncStorage, SharedPreferences, Keychain/Keystore, SQLite/Realm, secure-storage libraries, offline caches | `data` (auth tokens, personal, payment, health, offline cache, encryption keys) |
| `ai_feature` | OpenAI, Anthropic, Gemini, Bedrock, Mistral, LangChain, LlamaIndex, Vercel AI SDK, vector DBs, Ollama | `capabilities` (chat / RAG / tools / agent), `provider` (hosted API / self-hosted) |
| `aws_account` | any cloud evidence | `organization`, `federated_identity` |
| `aws_compute` | EC2, ECS/Fargate, EKS, Lambda, Elastic Beanstalk, App Runner, Lightsail, Batch resources | `services`, `public_endpoint` |
| `aws_storage` | S3, EBS, EFS, FSx, AWS Backup resources | `services`, `public_content` |
| `aws_database` | RDS, Aurora, DynamoDB, ElastiCache, MemoryDB, DocumentDB, Neptune, Keyspaces, Timestream | `services` |
| `aws_end_user` | WorkSpaces, AppStream 2.0 | `services` |

## Data sensitivity and level

| Choose | When |
|---|---|
| sensitivity **high** | payments, health, finance, government IDs, children's data, confidential business data |
| sensitivity **medium** | user accounts, emails, basic personal data |
| sensitivity **low** | public content, no accounts, no personal data |
| level **3** | banking, healthcare, government, critical infrastructure, or the user asks for strict |
| level **2** | most apps with accounts or personal data (default) |
| level **1** | low-risk apps with low sensitivity |

A control with `level N` is in the plan when N ≤ the chosen level.
