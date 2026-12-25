---
name: docker-devops
description: Docker, VPS, deployment and server ops safely — reproducible images, health checks, rollback.
---

# Docker Devops

## Rules
- Pin base image versions; multi-stage builds; non-root user; .dockerignore secrets/node_modules.
- Env vars for config/secrets, never bake tokens into image layers.
- Healthcheck + restart policy; log rotation; resource limits on small VPS.
- Deploy = build -> test -> tag -> deploy -> health verify -> keep previous tag for rollback.
- Firewall: only needed ports; SSH key auth; fail2ban; automatic security updates.
- Back up volumes before upgrade; test restore.
- Raw IP:port links may not open everywhere — prefer domain + HTTPS (reverse proxy + Let's Encrypt).

## Debug order
`docker ps` -> `docker logs --tail 100` -> `docker inspect` health -> disk/memory `df -h; free -h` -> network/ports. Fix cause, not restart-loop.
