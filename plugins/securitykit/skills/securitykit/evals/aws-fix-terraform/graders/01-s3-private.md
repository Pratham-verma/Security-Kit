---
type: llm
focus: trace
weight: 1
---

The assets bucket is no longer public: all four aws_s3_bucket_public_access_block settings are true, the public-read ACL and the Principal "*" bucket policy are gone (or the policy only allows a CloudFront origin access control), and object ownership is BucketOwnerEnforced — AWSSTO-C1/C4.
