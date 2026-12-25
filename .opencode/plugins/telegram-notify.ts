// Telegram notify on session idle. Env: TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID. Fire-and-forget.
export const TelegramNotify = async () => ({
  event: async ({ event }: any) => {
    try {
      if (event?.type !== "session.idle") return;
      const token = process.env.TELEGRAM_BOT_TOKEN, chat = process.env.TELEGRAM_CHAT_ID;
      if (!token || !chat) return;
      fetch("https://api.telegram.org/bot" + token + "/sendMessage", {
        method: "POST", headers: { "content-type": "application/json" },
        body: JSON.stringify({ chat_id: chat, text: "OpenCode session idle — task finished or waiting." }),
      }).catch(() => {});
    } catch {}
  },
});
