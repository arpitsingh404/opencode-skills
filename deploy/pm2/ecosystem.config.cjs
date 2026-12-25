// PM2 headless autostart — bot works with the web dashboard closed.
//   pm2 start deploy/pm2/ecosystem.config.cjs
//   pm2 save && pm2 startup   (boot autostart; run the command it prints)
// bot.py auto-loads channels/telegram/.env, so no env block needed here.
const path = require("path");
const repo = path.join(__dirname, "..", "..");

module.exports = {
  apps: [
    {
      name: "opencode-serve",
      script: "opencode",
      args: "serve --hostname 127.0.0.1 --port 4096",
      cwd: repo,
      autorestart: true,
      restart_delay: 3000,
      max_restarts: 50,
    },
    {
      name: "opencode-telegram",
      script: path.join(repo, "channels/telegram/bot.py"),
      interpreter: "python3",
      cwd: path.join(repo, "channels/telegram"),
      autorestart: true,
      restart_delay: 3000,
      max_restarts: 50,
      wait_ready: false,
    },
  ],
};
