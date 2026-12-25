---
name: backup-recovery
description: Backup and recovery that works when it matters — 3-2-1, tested restores, no single point of failure.
---

# Backup Recovery

## 3-2-1 rule
3 copies, 2 different media, 1 offsite/encrypted cloud.

## Rules
- Automate; manual backup = forgotten backup. Schedule + failure alert.
- Encrypt offsite backups; key stored separately from backup.
- Test restore regularly — untested backup is a hope, not a backup.
- Version/snapshot before risky change (migration, upgrade, bulk delete).
- Back up: code (git remote), DB dumps, .env in password manager (never repo), documents, bot state.
- Retention: daily x7, weekly x4, monthly x6; verify checksums.

## Recovery order
Stop writes -> assess damage -> restore latest good snapshot to staging -> verify -> swap -> post-mortem note in memory.
Hinglish: 'data ud gaya' -> pehle writes roko, phir restore, panic-delete kabhi nahi.
