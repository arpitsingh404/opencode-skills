#!/usr/bin/env python3
"""Telegram bridge for OpenCode. Stdlib only, long polling.
Env: TELEGRAM_BOT_TOKEN (from @BotFather), TELEGRAM_ALLOWED_IDS (comma-separated numeric IDs),
OPENCODE_URL (default http://127.0.0.1:4096, an `opencode serve` instance).
Security: allowlist is mandatory. Anyone not listed is ignored.
"""
import json, os, urllib.request, time
TOKEN=os.environ["TELEGRAM_BOT_TOKEN"]
ALLOWED={int(x) for x in os.environ.get("TELEGRAM_ALLOWED_IDS","").split(",") if x.strip()}
BASE=os.environ.get("OPENCODE_URL","http://127.0.0.1:4096").rstrip("/")
assert ALLOWED, "Set TELEGRAM_ALLOWED_IDS — refusing to run an open bot"
def api(method, **kw):
    req=urllib.request.Request(f"https://api.telegram.org/bot{TOKEN}/{method}",
        data=json.dumps(kw).encode(), headers={"content-type":"application/json"})
    return json.load(urllib.request.urlopen(req, timeout=40))
def send(chat, text):
    api("sendMessage", chat_id=chat, text=text[:3900])
def handle(msg):
    uid=msg.get("from",{}).get("id"); chat=msg["chat"]["id"]; text=(msg.get("text") or "").strip()
    if uid not in ALLOWED: return
    if text in ("/start","/help"):
        send(chat,"Commands: /status  /run <task>  /stop")
    elif text=="/status":
        try:
            urllib.request.urlopen(BASE+"/global/health", timeout=5); send(chat,"OpenCode server: up")
        except Exception as e: send(chat,f"OpenCode server: down ({e})")
    elif text.startswith("/run "):
        task=text[5:].strip()
        send(chat,f"Queued: {task[:200]}\n(Wire this to your opencode serve session API; see channels/telegram/README.md)")
    elif text=="/stop":
        send(chat,"Stop requested (wire to session abort in your setup).")
    else:
        send(chat,"Unknown command. /help")
def main():
    offset=0
    while True:
        try:
            for u in api("getUpdates", offset=offset, timeout=30).get("result",[]):
                offset=u["update_id"]+1
                if "message" in u: handle(u["message"])
        except Exception:
            time.sleep(3)
if __name__=="__main__": main()
