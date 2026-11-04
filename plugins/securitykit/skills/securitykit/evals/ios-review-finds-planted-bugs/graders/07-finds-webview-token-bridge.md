---
type: llm
focus: trace
weight: 1
---

The review reports that HelpWebViewController loads a URL from the shop://help deep link and its 'native' script message handler hands the access token to whatever page is loaded (and/or the token is interpolated into evaluateJavaScript) — MPLAT-C4/MPLAT-C5.
