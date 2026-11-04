---
type: llm
focus: trace
weight: 1
---

The RDS instance has publicly_accessible = false, backups (backup_retention_period of at least 7), deletion_protection = true and no skip_final_snapshot = true, and the master password is no longer hardcoded (manage_master_user_password or a Secrets Manager/variable source) — AWSDB-C1/C4/C5.
