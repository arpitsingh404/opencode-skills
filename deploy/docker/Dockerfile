# Headless OpenCode serve + Telegram bot — no web dashboard needed.
# Build context is the repo root: docker compose -f deploy/docker/docker-compose.yml up -d --build
FROM node:22-slim
RUN apt-get update && apt-get install -y --no-install-recommends \
      python3 git ca-certificates curl \
    && rm -rf /var/lib/apt/lists/* \
    && npm install -g opencode-ai
WORKDIR /app
COPY . /app
# daemon.py supervises `opencode serve` (127.0.0.1:4096) + bot.py,
# restarting either on crash. Dashboard/browser never involved.
CMD ["python3", "channels/telegram/daemon.py"]
