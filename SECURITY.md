# Security

- Never commit tokens/API keys. Bot token and GitHub token live in env/.env (gitignored) only.
- Telegram bot: numeric-ID allowlist is mandatory — an open bot wired to a coding agent is remote code execution.
- Report vulnerabilities privately via GitHub Security Advisories or https://insafelabs.in — do not open a public issue with exploit details.
- If a token was ever pasted in chat/issues, revoke and rotate it immediately.
