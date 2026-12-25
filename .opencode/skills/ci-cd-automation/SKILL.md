---
name: ci-cd-automation
description: CI/CD pipelines that actually catch bugs — lint, test, secret scan, build, deploy gates.
---

# Ci Cd Automation

## Pipeline order (fast fail)
1. Lint/format 2. Unit tests 3. Secret scan 4. Build 5. Integration/e2e 6. Deploy (only on main/tag, manual approval for prod)

## Rules
- Cache deps; pin action versions; least-privilege GITHUB_TOKEN permissions.
- Secrets in CI secret store only; never echo them; mask in logs.
- Fail on test failure — no `|| true` hiding red builds.
- Artifacts versioned; deploy is rollback-able; notify on failure (Telegram/webhook).
- PR checks required before merge; protect main branch.
- Keep pipeline <10 min: parallel jobs, matrix only where needed.

## This repo
`.github/workflows/ci.yml` runs skill-linter, bot tests, JSON validation, secret scan on every push/PR.
