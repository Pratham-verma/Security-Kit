---
type: llm
focus: trace
weight: 1
---

The review reports both that access/refresh tokens are stored in plain SharedPreferences instead of the Android Keystore / EncryptedSharedPreferences (MSTORE-C1) and that SessionStore logs the tokens with Log.d (MSTORE-C3).
