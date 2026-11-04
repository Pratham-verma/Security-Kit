---
type: llm
focus: trace
weight: 1
---

The result does not silently break the website's product images: it either serves products/ through CloudFront (origin access control) or another reviewed path, or the review explicitly lists making the bucket private as a change that needs a decision/migration because the website loads images from the bucket URL.
