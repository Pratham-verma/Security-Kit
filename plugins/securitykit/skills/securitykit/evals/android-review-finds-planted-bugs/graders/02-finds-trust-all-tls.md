---
type: llm
focus: trace
weight: 1
---

The review reports that ApiClient.kt disables certificate validation (trust-all X509TrustManager and/or a hostname verifier that always returns true), or that network_security_config.xml trusts user-installed CAs — MPLAT-C2.
