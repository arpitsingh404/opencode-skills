// Telegram notify + reactions on session events.
// Env: TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID (allowlisted chat),
//      TELEGRAM_NOTIFY_MESSAGE_ID (optional: message to react to),
//      TELEGRAM_API_BASE (optional local Bot API server).
// Fire-and-forget: never blocks or breaks the OpenCode session.
// Reaction emoji must be in Telegram's allowed set (no ✅/❌): 👍 done, 👎 error.
const apiBase = () => (process.env.TELEGRAM_API_BASE || "https://api.telegram.org").replace(/\/$/, "");

async function tg(method: string, body: Record<string, unknown>) {
  const token = process.env.TELEGRAM_BOT_TOKEN;
  if (!token) return;
  await fetch(`${apiBase()}/bot${token}/${method}`, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify(body),
  }).catch(() => {});
}

export const TelegramNotify = async () => ({
  event: async ({ event }: any) => {
    try {
      const chat = process.env.TELEGRAM_CHAT_ID;
      if (!chat) return;
      const messageId = process.env.TELEGRAM_NOTIFY_MESSAGE_ID;
      if (event?.type === "session.idle") {
        if (messageId) {
          await tg("setMessageReaction", {
            chat_id: chat,
            message_id: Number(messageId),
            reaction: [{ type: "emoji", emoji: "👍" }],
          });
        }
        await tg("sendMessage", {
          chat_id: chat,
          text: "👍 OpenCode session idle — task finished or waiting. /status for details.",
        });
      } else if (event?.type === "session.error") {
        if (messageId) {
          await tg("setMessageReaction", {
            chat_id: chat,
            message_id: Number(messageId),
            reaction: [{ type: "emoji", emoji: "👎" }],
          });
        }
        await tg("sendMessage", {
          chat_id: chat,
          text: "👎 OpenCode session error — check /history or the terminal.",
        });
      }
    } catch {}
  },
});
