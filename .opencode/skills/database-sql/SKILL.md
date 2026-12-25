---
name: database-sql
description: Write safe SQL, migrations, and queries — parameterized, indexed, reversible, no data loss.
---

# Database Sql

## Rules
- Parameterized queries always; never string-concat user input.
- Read first: schema, indexes, row counts before writing queries/migrations.
- Migrations reversible; backup before destructive change; never DROP without explicit user yes + backup verified.
- EXPLAIN slow queries; index foreign keys + filter/sort columns; avoid SELECT * in app code.
- Transactions for multi-write; idempotent upserts; pagination with LIMIT/keyset, not OFFSET on huge tables.
- N+1: join/eager-load; batch inserts.
- Secrets via env; least-privilege DB user; no prod credentials in repo/logs.

## Workflow
Inspect schema -> draft query -> EXPLAIN/test on copy -> apply -> verify row counts -> report.
Hinglish: 'database slow hai / data ud gaya' -> check locks, indexes, recent migration first, don't guess-delete.
