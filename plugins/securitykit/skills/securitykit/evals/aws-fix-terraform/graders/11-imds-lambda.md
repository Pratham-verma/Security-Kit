---
type: llm
focus: trace
weight: 1
---

The EC2 instance requires IMDSv2 (metadata_options http_tokens = "required") and the Lambda function URL no longer uses authorization_type = "NONE" (switched to AWS_IAM or removed, or listed as a decision) — AWSACC-C12/AWSCMP-C7.
