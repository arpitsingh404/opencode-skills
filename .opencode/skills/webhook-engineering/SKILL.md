---
name: webhook-engineering
description: Webhooks vs polling: secret verification, idempotency, tunnels, health checks.
---

# Webhook Engineering

Webhooks vs polling: secret verification, idempotency, tunnels, health checks.

## Rules
- Polling for NAT/home setups; webhook for instant delivery with a public HTTPS URL.
- Verify the secret-token header on every request; reject before parsing the body.
- Ack fast (200), process in a thread/queue; dedupe by update/event id — deliveries repeat.
- Expose GET / health for tunnels and load balancers; drop_pending_updates on mode switches.
- Reverse proxy (Caddy/nginx/cloudflared) terminates TLS; app listens on localhost port.

## Anti-patterns
- Enabling everything by default
- Putting secrets in the repo
- Claiming done without verifying the result
