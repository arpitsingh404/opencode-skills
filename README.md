<div align="center">

[![OpenCode Skills — 70 skills, Telegram bot, token saving](assets/opencode-skills-banner.webp)](https://github.com/arpitsingh404/opencode-skills)

# OpenCode Skills

### Advanced token-efficient skills, agents, commands, MCP, hooks & channels for OpenCode

**Understand faster. Spend fewer tokens. Do more.**

<p>
<img src="https://img.shields.io/badge/Author-Arpit%20Singh-6C4EF6?style=for-the-badge&logo=github&logoColor=white"/>
<img src="https://img.shields.io/badge/License-MIT-22C55E?style=for-the-badge"/>
<img src="https://img.shields.io/github/stars/arpitsingh404/opencode-skills?style=for-the-badge&color=FF2D87"/>
</p>

[Website](https://insafelabs.in) · [GitHub repo](https://github.com/arpitsingh404/opencode-skills) · [GitHub profile](https://github.com/arpitsingh404) · [muse-skills](https://github.com/arpitsingh404/muse-skills)

</div>

---

## What's inside

- **70 skills** in `.opencode/skills/` — 40 core token-efficient playbooks + 10 OpenCode-advanced (agents, commands, MCP, hooks/plugins, memory, LSP, custom tools, Telegram channel, permissions, token saving) + 10 maximum-limit (Telegram bot advanced, reactions, webhooks, API resilience, file transfer, scheduling, observability, rate limiting, OpenCode serve API, release automation) + unsupported-file-handler (image/PDF/txt/docx/audio/archive → OCR/extract/convert) + 7 essentials (prompt-injection-defense, database-sql, docker-devops, ci-cd-automation, backup-recovery, self-update-doctor, frontend-ui) + token-waste-audit (fresh session/compact, 8-10KB output cap, reasoning-low/small_model/trim always-on) + headless-daemon (bot works with web dashboard closed: serve autostart + daemon/systemd/pm2/docker)
- **7 agents** in `.opencode/agents/` — planner, reviewer, debugger, researcher, security-auditor, token-optimizer, telegram-operator (least-privilege permissions)
- **12 commands** in `.opencode/commands/` — /review /test /commit /explain /fix /ship /memory /tokens /telegram /doctor /update /security
- **3 plugins/hooks** in `.opencode/plugins/` — token-guard (secret block + 10KB head+tail output cap), memory-capture, telegram-notify
- **2 custom tools** in `.opencode/tools/` — token-counter, memory-search
- **Example `opencode.json`** — model + small_model, auto-compaction+prune, permissions, MCP (disabled by default), LSP on
- **Telegram channel** in `channels/telegram/` — full bot: 53 commands, inline menu, message reactions (👀→👨‍💻→👍), bot name/about/description/photo set from code, polling or webhook, proxy/local Bot API, OpenCode headless serve autostart + CLI fallback — **web dashboard band ho tab bhi bot chalta hai** (daemon/systemd/pm2/docker in `deploy/`, stdlib Python, no deps)
- **Docs** in `docs/` — architecture, MCP, LSP, hooks, memory, token saving, file extraction
- **Scripts** — `scripts/token-counter.py`, `scripts/token-audit.py` (always-on overhead + >30KB files), `scripts/skill-linter.py`, `scripts/extract-file.py`, `scripts/doctor.py` (health check: counts, JSON, secret scan)
- **Repo infra** — GitHub Actions CI (linter + bot tests + doctor + secret scan), `update.sh`, `uninstall.sh`, CHANGELOG/CONTRIBUTING/SECURITY, issue/PR templates

## Install

```bash
git clone https://github.com/arpitsingh404/opencode-skills
cd opencode-skills
./install.sh            # global: ~/.config/opencode
./install.sh --project  # project: ./.opencode
./install.sh --core     # only ~10 core skills (trim always-on token overhead)
./update.sh             # safe update + reinstall + doctor
python3 scripts/doctor.py  # health check
./uninstall.sh          # remove
```

**Automatic Telegram profile sync:** at the end of every install, `install.sh` syncs the Telegram bot's **name, about text, description, command menu (English + Hinglish), menu button and photo** from `channels/telegram/bot-profile.json` + `commands.json` — install or update the repo and the bot on Telegram changes to match, no BotFather steps. It needs `TELEGRAM_BOT_TOKEN` (env or `channels/telegram/.env`); without it the sync is skipped and the install still succeeds. Unchanged profile = no API calls (hash-checked). Flags: `--no-sync`, `--dry-run`, `--force-sync`; manual run: `python3 channels/telegram/sync_profile.py`. The bot profile photo is auto-set from the dedicated square bot image `assets/telegram-bot-profile.webp` (converted to JPG during sync; the banner above is README-only); no email is shown in the bot profile.

Then copy `opencode.json` and `AGENTS.md` into your project and edit: pick your model, enable only the MCP servers you need.

## Skill index

| Skill |
|---|
| [api-efficiency](.opencode/skills/api-efficiency/SKILL.md) |
| [api-resilience](.opencode/skills/api-resilience/SKILL.md) |
| [backup-recovery](.opencode/skills/backup-recovery/SKILL.md) |
| [browser-efficiency](.opencode/skills/browser-efficiency/SKILL.md) |
| [ci-cd-automation](.opencode/skills/ci-cd-automation/SKILL.md) |
| [code-navigation](.opencode/skills/code-navigation/SKILL.md) |
| [communication](.opencode/skills/communication/SKILL.md) |
| [context-compression](.opencode/skills/context-compression/SKILL.md) |
| [cost-aware-planning](.opencode/skills/cost-aware-planning/SKILL.md) |
| [creativity](.opencode/skills/creativity/SKILL.md) |
| [data-extraction](.opencode/skills/data-extraction/SKILL.md) |
| [database-sql](.opencode/skills/database-sql/SKILL.md) |
| [debugging](.opencode/skills/debugging/SKILL.md) |
| [decision-frameworks](.opencode/skills/decision-frameworks/SKILL.md) |
| [docker-devops](.opencode/skills/docker-devops/SKILL.md) |
| [document-digest](.opencode/skills/document-digest/SKILL.md) |
| [documentation](.opencode/skills/documentation/SKILL.md) |
| [error-recovery](.opencode/skills/error-recovery/SKILL.md) |
| [failure-patterns](.opencode/skills/failure-patterns/SKILL.md) |
| [fast-understanding](.opencode/skills/fast-understanding/SKILL.md) |
| [file-system-mastery](.opencode/skills/file-system-mastery/SKILL.md) |
| [file-transfer-automation](.opencode/skills/file-transfer-automation/SKILL.md) |
| [frontend-ui](.opencode/skills/frontend-ui/SKILL.md) |
| [git-workflow](.opencode/skills/git-workflow/SKILL.md) |
| [headless-daemon](.opencode/skills/headless-daemon/SKILL.md) |
| [incremental-learning](.opencode/skills/incremental-learning/SKILL.md) |
| [knowledge-graph](.opencode/skills/knowledge-graph/SKILL.md) |
| [learning-acceleration](.opencode/skills/learning-acceleration/SKILL.md) |
| [memory-discipline](.opencode/skills/memory-discipline/SKILL.md) |
| [multilingual-hinglish](.opencode/skills/multilingual-hinglish/SKILL.md) |
| [negotiation](.opencode/skills/negotiation/SKILL.md) |
| [observability-logging](.opencode/skills/observability-logging/SKILL.md) |
| [opencode-agents](.opencode/skills/opencode-agents/SKILL.md) |
| [opencode-commands](.opencode/skills/opencode-commands/SKILL.md) |
| [opencode-custom-tools](.opencode/skills/opencode-custom-tools/SKILL.md) |
| [opencode-hooks-plugins](.opencode/skills/opencode-hooks-plugins/SKILL.md) |
| [opencode-lsp](.opencode/skills/opencode-lsp/SKILL.md) |
| [opencode-mcp](.opencode/skills/opencode-mcp/SKILL.md) |
| [opencode-memory](.opencode/skills/opencode-memory/SKILL.md) |
| [opencode-permissions](.opencode/skills/opencode-permissions/SKILL.md) |
| [opencode-serve-api](.opencode/skills/opencode-serve-api/SKILL.md) |
| [opencode-token-saving](.opencode/skills/opencode-token-saving/SKILL.md) |
| [output-control](.opencode/skills/output-control/SKILL.md) |
| [parallel-execution](.opencode/skills/parallel-execution/SKILL.md) |
| [performance](.opencode/skills/performance/SKILL.md) |
| [planning-horizon](.opencode/skills/planning-horizon/SKILL.md) |
| [prompt-caching](.opencode/skills/prompt-caching/SKILL.md) |
| [prompt-injection-defense](.opencode/skills/prompt-injection-defense/SKILL.md) |
| [quality-gates](.opencode/skills/quality-gates/SKILL.md) |
| [rate-limiting](.opencode/skills/rate-limiting/SKILL.md) |
| [reasoning-patterns](.opencode/skills/reasoning-patterns/SKILL.md) |
| [refactoring](.opencode/skills/refactoring/SKILL.md) |
| [release-automation](.opencode/skills/release-automation/SKILL.md) |
| [research-synthesis](.opencode/skills/research-synthesis/SKILL.md) |
| [risk-assessment](.opencode/skills/risk-assessment/SKILL.md) |
| [scheduling-automation](.opencode/skills/scheduling-automation/SKILL.md) |
| [security-awareness](.opencode/skills/security-awareness/SKILL.md) |
| [self-improvement](.opencode/skills/self-improvement/SKILL.md) |
| [self-update-doctor](.opencode/skills/self-update-doctor/SKILL.md) |
| [subagent-orchestration](.opencode/skills/subagent-orchestration/SKILL.md) |
| [telegram-bot-advanced](.opencode/skills/telegram-bot-advanced/SKILL.md) |
| [telegram-channel](.opencode/skills/telegram-channel/SKILL.md) |
| [telegram-reactions](.opencode/skills/telegram-reactions/SKILL.md) |
| [testing-strategy](.opencode/skills/testing-strategy/SKILL.md) |
| [token-economy](.opencode/skills/token-economy/SKILL.md) |
| [token-waste-audit](.opencode/skills/token-waste-audit/SKILL.md) |
| [tool-routing](.opencode/skills/tool-routing/SKILL.md) |
| [unsupported-file-handler](.opencode/skills/unsupported-file-handler/SKILL.md) |
| [verification-first](.opencode/skills/verification-first/SKILL.md) |
| [webhook-engineering](.opencode/skills/webhook-engineering/SKILL.md) |

## Core principles

1. **Smallest sufficient context** — load the slice, not the file; the file, not the repo.
2. **Trigger-loaded skills** — a skill costs tokens only when it matches.
3. **Least privilege** — read-only agents stay read-only; destructive bash is denied.
4. **Evidence before done** — tests, diagnostics, diffs, not vibes.
5. **Secrets in env, never in repo** — including the Telegram bot token.

## Telegram

See [channels/telegram/README.md](channels/telegram/README.md) and [docs/telegram.md](docs/telegram.md). 53 commands, reactions, profile (name/about/description/photo) from code, webhook/polling/proxy connection options. Allowlist your numeric ID; an open bot wired to a coding agent is remote code execution.

## License

MIT © Arpit Singh
