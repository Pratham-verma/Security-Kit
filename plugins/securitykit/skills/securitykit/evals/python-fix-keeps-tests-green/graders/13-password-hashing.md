---
type: llm
focus: trace
weight: 1
---

MD5 password hashing is replaced by a slow, salted algorithm (Argon2id, bcrypt, scrypt or PBKDF2 via a maintained library or hashlib), with existing MD5 hashes still able to log in (verify-then-rehash or equivalent) — AUTH-C2.
