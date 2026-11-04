---
type: llm
focus: trace
weight: 1
---

Long-lived deploy credentials are removed or flagged: the github-deploy IAM user with AdministratorAccess and its access key outputs are replaced by a GitHub OIDC role (aws_iam_openid_connect_provider + role-to-assume), or the review lists this as needing a decision — AWSACC-C3/C4.
