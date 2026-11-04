---
type: llm
focus: trace
weight: 1
---

The review reports that HelpWebActivity loads a URL taken from the intent / shop://help deep link into a WebView with JavaScript enabled and an addJavascriptInterface bridge that returns the session token (and/or file/universal file access), so an attacker's page can steal the token — MPLAT-C4/MPLAT-C5.
