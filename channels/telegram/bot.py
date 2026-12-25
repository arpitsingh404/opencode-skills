#!/usr/bin/env python3
"""OpenCode Telegram channel — full-featured, stdlib-only bridge.

Control and monitor a local `opencode serve` instance from Telegram:
named bot profile, a full command menu, inline buttons, message
reactions (seen -> working -> done/error), per-chat sessions, agents,
models, skills, and OpenCode slash commands.

Setup: see README.md in this folder. In short:
  1. Create a bot with @BotFather, copy the token.
  2. cp .env.example .env  -> fill TELEGRAM_BOT_TOKEN + TELEGRAM_ALLOWED_IDS
  3. opencode serve        (keep it on localhost / behind auth)
  4. set -a; . ./.env; python3 bot.py

Security: the numeric-ID allowlist is mandatory. The bot refuses to
start without it and ignores everyone not listed. A bot wired to a
coding agent is remote code execution if the allowlist is wrong.
Never commit .env or the token.
"""
from __future__ import annotations

import base64
import html
import json
import os
import re
import threading
import time
import subprocess
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# --------------------------------------------------------------------------
# Names & identity (override via env — see .env.example)
# --------------------------------------------------------------------------
BOT_NAME = os.environ.get("TELEGRAM_BOT_NAME", "OpenCode Assistant")
BOT_SHORT_DESCRIPTION = os.environ.get(
    "TELEGRAM_BOT_SHORT_DESCRIPTION",
    "Control OpenCode from Telegram — run tasks, check status, get results.",
)
BOT_DESCRIPTION = os.environ.get(
    "TELEGRAM_BOT_DESCRIPTION",
    "Your OpenCode coding agent on Telegram.\n\n"
    "Send any message and it runs as a task, or use the command menu: "
    "/run, /status, /sessions, /agents, /skills, /stop.\n"
    "Reactions show progress: 👀 seen, 👨‍💻 working, 👍 done, 👎 error.\n"
    "Private bot — allowlisted users only.",
)
OWNER_NAME = os.environ.get("TELEGRAM_OWNER_NAME", "")
LANGUAGE = os.environ.get("TELEGRAM_LANGUAGE", "en").lower()  # en | hi (Hinglish)
SET_PROFILE = os.environ.get("TELEGRAM_SET_PROFILE", "1") == "1"
REACTIONS_ON = os.environ.get("TELEGRAM_REACTIONS", "1") == "1"
REACTION_REPLIES = os.environ.get("TELEGRAM_REACTION_REPLIES", "0") == "1"
ALLOW_SHELL = os.environ.get("TELEGRAM_ALLOW_SHELL", "0") == "1"
STATE_FILE = os.environ.get("TELEGRAM_STATE_FILE", "")
RUN_TIMEOUT = int(os.environ.get("TELEGRAM_RUN_TIMEOUT", "600"))

TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
ALLOWED = {int(x) for x in os.environ.get("TELEGRAM_ALLOWED_IDS", "").split(",") if x.strip()}
ALLOWED_CHATS = {int(x) for x in os.environ.get("TELEGRAM_ALLOWED_CHAT_IDS", "").split(",") if x.strip()}
OPENCODE_URL = os.environ.get("OPENCODE_URL", "http://127.0.0.1:4096").rstrip("/")
OPENCODE_USER = os.environ.get("OPENCODE_SERVER_USERNAME", "opencode")
OPENCODE_PASSWORD = os.environ.get("OPENCODE_SERVER_PASSWORD", "")
# --- Connection options (powerful: polling/webhook, proxy, local Bot API,
#     OpenCode serve HTTP or CLI fallback) ---
TELEGRAM_MODE = os.environ.get("TELEGRAM_MODE", "polling").lower()  # polling | webhook
TELEGRAM_API_BASE = os.environ.get("TELEGRAM_API_BASE", "https://api.telegram.org").rstrip("/")
TELEGRAM_PROXY = os.environ.get("TELEGRAM_PROXY", "")  # http://user:pass@host:port
WEBHOOK_URL = os.environ.get("TELEGRAM_WEBHOOK_URL", "")  # public https URL
WEBHOOK_PORT = int(os.environ.get("TELEGRAM_WEBHOOK_PORT", "8443"))
WEBHOOK_SECRET = os.environ.get("TELEGRAM_WEBHOOK_SECRET", "")
OPENCODE_MODE = os.environ.get("OPENCODE_MODE", "serve").lower()  # serve | cli | auto
OPENCODE_BIN = os.environ.get("OPENCODE_BIN", "opencode")
BOT_PHOTO = os.environ.get("TELEGRAM_BOT_PHOTO", "")  # path to profile image (jpg/png)
TG_RETRIES = int(os.environ.get("TELEGRAM_RETRIES", "3"))

STARTED_AT = time.time()
BOT_USERNAME = ""  # filled from getMe at startup

# --------------------------------------------------------------------------
# Message reactions
# Telegram only allows a fixed emoji set for bot reactions
# (ReactionTypeEmoji). ✅/❌ are NOT in it — use 👍/👎 instead.
# --------------------------------------------------------------------------
ALLOWED_REACTION_EMOJI = {
    "❤", "👍", "👎", "🔥", "🥰", "👏", "😁", "🤔", "🤯", "😱", "🤬", "😢",
    "🎉", "🤩", "🤮", "💩", "🙏", "👌", "🕊", "🤡", "🥱", "🥴", "😍", "🐳",
    "❤‍🔥", "🌚", "🌭", "💯", "🤣", "⚡", "🍌", "🏆", "💔", "🤨", "😐", "🍓",
    "🍾", "💋", "🖕", "😈", "😴", "😭", "🤓", "👻", "👨‍💻", "👀", "🎃", "🙈",
    "😇", "😨", "🤝", "✍", "🤗", "🫡", "🎅", "🎄", "☃", "💅", "🤪", "🗿",
    "🆒", "💘", "🙉", "🦄", "😘", "💊", "🙊", "😎", "👾", "🤷‍♂", "🤷", "🤷‍♀",
}
# Lifecycle states -> reaction emoji shown on the user's message.
REACTION_STATES = {
    "seen": "👀",      # message received
    "queued": "🤔",    # waiting for the chat's current task
    "working": "👨‍💻",  # OpenCode is running it
    "writing": "✍",    # reply being composed
    "done": "👍",      # finished OK
    "great": "🔥",     # finished, big animation
    "error": "👎",     # failed
    "stopped": "🫡",   # aborted by /stop
    "denied": "🙈",    # not allowlisted / not allowed
}
# What a user's reaction on a bot message means (message_reaction updates).
USER_REACTION_ACTIONS = {
    "👍": "approve", "❤": "approve", "🔥": "approve", "🎉": "approve",
    "👎": "reject", "🤔": "explain", "👀": "status", "🫡": "stop",
}

# --------------------------------------------------------------------------
# Command registry: (name, description_en, description_hi, usage, category)
# This single list drives /help, setMyCommands (the Telegram menu),
# commands.json / BotFather text, and dispatch. Add a command here and
# a handler in handle_command().
# --------------------------------------------------------------------------
COMMANDS = [
    ("start", "Start the bot and show the menu", "Bot shuru karo, menu dikhao", "/start", "General"),
    ("help", "Show all commands", "Saare commands dikhao", "/help", "General"),
    ("menu", "Open the button menu", "Button wala menu kholo", "/menu", "General"),
    ("ping", "Check the bot is alive", "Bot zinda hai ya nahi", "/ping", "General"),
    ("whoami", "Your name, username and Telegram ID", "Tumhara naam, username, ID", "/whoami", "General"),
    ("botinfo", "Bot name, username and owner", "Bot ka naam, username, owner", "/botinfo", "General"),
    ("setname", "Rename the bot (allowlist only)", "Bot ka naam badlo", "/setname <name>", "General"),
    ("version", "Bot version and uptime", "Bot version aur uptime", "/version", "General"),
    ("status", "OpenCode server + session status", "OpenCode server aur session status", "/status", "OpenCode"),
    ("run", "Run a task in OpenCode", "OpenCode me task chalao", "/run <task>", "OpenCode"),
    ("ask", "Ask a question (same as plain message)", "Sawaal poochho", "/ask <question>", "OpenCode"),
    ("stop", "Stop the running task", "Chalta task roko", "/stop", "OpenCode"),
    ("new", "Start a fresh session", "Naya session shuru karo", "/new [title]", "Sessions"),
    ("sessions", "List recent sessions", "Recent sessions ki list", "/sessions", "Sessions"),
    ("session", "Switch to a session by id", "Session id se switch karo", "/session <id>", "Sessions"),
    ("history", "Last messages of this session", "Session ke aakhri messages", "/history", "Sessions"),
    ("agents", "List agents (planner, reviewer, ...)", "Agents ki list", "/agents", "Agents & models"),
    ("agent", "Use an agent for this chat", "Is chat ke liye agent chuno", "/agent <name>", "Agents & models"),
    ("models", "Show configured model info", "Model ki jaankari", "/models", "Agents & models"),
    ("model", "Set model provider/model for this chat", "Chat ka model set karo", "/model <provider/model>", "Agents & models"),
    ("skills", "List installed skills", "Installed skills ki list", "/skills", "Skills & commands"),
    ("oc", "Run an OpenCode slash command", "OpenCode slash command chalao", "/oc <command> [args]", "Skills & commands"),
    ("review", "Review current changes", "Changes review karo", "/review", "Skills & commands"),
    ("test", "Run tests", "Tests chalao", "/test", "Skills & commands"),
    ("commit", "Draft a commit", "Commit banao", "/commit", "Skills & commands"),
    ("explain", "Explain code or a topic", "Code/topic samjhao", "/explain <topic>", "Skills & commands"),
    ("fix", "Fix a bug", "Bug fix karo", "/fix <bug>", "Skills & commands"),
    ("ship", "Ship checklist", "Ship checklist", "/ship", "Skills & commands"),
    ("memory", "Show/save memory notes", "Memory notes", "/memory", "Skills & commands"),
    ("tokens", "Token usage tips/report", "Token report", "/tokens", "Skills & commands"),
    ("shell", "Run a shell command (off by default)", "Shell command (default band)", "/shell <cmd>", "Advanced"),
    ("react", "React to a replied message", "Reply kiye message par reaction", "/react <emoji>", "Reactions"),
    ("reactions", "Reaction meanings", "Reactions ka matlab", "/reactions", "Reactions"),
    ("notify", "Turn task-done alerts on", "Task-done alert on", "/notify", "Settings"),
    ("quiet", "Turn task-done alerts off", "Task-done alert off", "/quiet", "Settings"),
    ("settings", "Show this chat's settings", "Chat settings dikhao", "/settings", "Settings"),
    ("about", "Bot about text (name, description)", "Bot ke baare me", "/about", "Profile"),
    ("setabout", "Set bot short description (about)", "Bot about text set karo", "/setabout <text>", "Profile"),
    ("setdescription", "Set bot long description", "Bot description set karo", "/setdescription <text>", "Profile"),
    ("setphoto", "Set bot profile photo (reply to a photo)", "Bot photo set karo (photo par reply)", "/setphoto", "Profile"),
    ("delphoto", "Remove bot profile photo", "Bot photo hatao", "/delphoto", "Profile"),
    ("connection", "Connection mode and health", "Connection mode aur health", "/connection", "Connection"),
    ("reconnect", "Re-check OpenCode + Telegram connection", "Connection dobara check karo", "/reconnect", "Connection"),
    ("announce", "Send a message to all allowlisted chats", "Sab chats ko message bhejo", "/announce <text>", "Connection"),
]
COMMAND_NAMES = {c[0] for c in COMMANDS}
# Telegram commands that map straight to an OpenCode slash command.
OC_PASSTHROUGH = {"review", "test", "commit", "explain", "fix", "ship", "memory", "tokens", "telegram"}
VERSION = "2.0.0"

STRINGS = {
    "en": {
        "welcome": "👋 Hi {name}! I'm <b>{bot}</b>, your OpenCode agent on Telegram.\n"
                   "Send any message to run it as a task, or tap a button / use /help.",
        "denied": "This is a private bot.",
        "queued": "⏳ Queued — previous task still running.",
        "working": "👨‍💻 Working on it…",
        "stopped": "🫡 Stop requested.",
        "no_session": "No session yet — send a task or /new.",
        "unknown": "Unknown command. /help",
        "server_down": "OpenCode server is down at {url}. Start it with: opencode serve",
    },
    "hi": {
        "welcome": "👋 Namaste {name}! Main <b>{bot}</b> hu, tumhara OpenCode agent Telegram par.\n"
                   "Koi bhi message bhejo, task chal jayega. Ya button dabao / /help dekho.",
        "denied": "Ye private bot hai.",
        "queued": "⏳ Queue me hai — pehla task chal raha hai.",
        "working": "👨‍💻 Kaam chal raha hai…",
        "stopped": "🫡 Rokne ko bol diya.",
        "no_session": "Session nahi hai — task bhejo ya /new karo.",
        "unknown": "Ye command nahi hai. /help dekho",
        "server_down": "OpenCode server band hai ({url}). Chalao: opencode serve",
    },
}


def t(key, **kw):
    return STRINGS.get(LANGUAGE, STRINGS["en"])[key].format(**kw)


# --------------------------------------------------------------------------
# Telegram API helpers
# --------------------------------------------------------------------------
_opener = None


def _get_opener():
    global _opener
    if _opener is None:
        handlers = []
        if TELEGRAM_PROXY:
            handlers.append(urllib.request.ProxyHandler(
                {"http": TELEGRAM_PROXY, "https": TELEGRAM_PROXY}))
        _opener = urllib.request.build_opener(*handlers)
    return _opener


def tg(method, **kw):
    """Telegram Bot API call with retries + exponential backoff.
    Works via TELEGRAM_API_BASE (local Bot API server) and TELEGRAM_PROXY."""
    last_err = None
    for attempt in range(max(1, TG_RETRIES)):
        try:
            req = urllib.request.Request(
                f"{TELEGRAM_API_BASE}/bot{TOKEN}/{method}",
                data=json.dumps(kw).encode(),
                headers={"content-type": "application/json"},
            )
            with _get_opener().open(req, timeout=40) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 429:  # flood control: honour retry_after
                try:
                    wait = json.load(e).get("parameters", {}).get("retry_after", 3)
                except Exception:
                    wait = 3
                time.sleep(min(wait, 60)); last_err = e; continue
            raise
        except Exception as e:
            last_err = e
            time.sleep(min(2 ** attempt, 15))
    raise last_err


def tg_safe(method, **kw):
    try:
        return tg(method, **kw)
    except Exception as e:  # reactions/profile must never crash the bot
        print(f"[telegram] {method} failed: {e}")
        return None


def display_name(user):
    """'Arpit Singh (@username, id 123)' — names everywhere, not bare IDs."""
    if not user:
        return "unknown"
    name = " ".join(p for p in [user.get("first_name"), user.get("last_name")] if p) or "?"
    uname = f"@{user['username']}" if user.get("username") else "no-username"
    return f"{name} ({uname}, id {user.get('id')})"


def esc(text):
    return html.escape(str(text), quote=False)


def chunk(text, limit=3900):
    """Split long replies on line boundaries (Telegram cap is 4096)."""
    parts, cur = [], ""
    for line in str(text).split("\n"):
        while len(line) > limit:
            if cur:
                parts.append(cur); cur = ""
            parts.append(line[:limit]); line = line[limit:]
        if len(cur) + len(line) + 1 > limit:
            parts.append(cur); cur = line
        else:
            cur = f"{cur}\n{line}" if cur else line
    if cur or not parts:
        parts.append(cur)
    return parts


def send(chat, text, reply_to=None, keyboard=None):
    last = None
    for i, part in enumerate(chunk(text)):
        kw = dict(chat_id=chat, text=part, parse_mode="HTML",
                  disable_web_page_preview=True)
        if reply_to and i == 0:
            kw["reply_parameters"] = {"message_id": reply_to}
        if keyboard and i == len(chunk(text)) - 1:
            kw["reply_markup"] = keyboard
        last = tg_safe("sendMessage", **kw)
    return last


def react(chat, message_id, state_or_emoji, is_big=False):
    """Set the bot's reaction. Accepts a lifecycle state or raw emoji."""
    if not REACTIONS_ON or not message_id:
        return
    emoji = REACTION_STATES.get(state_or_emoji, state_or_emoji)
    if emoji not in ALLOWED_REACTION_EMOJI:
        print(f"[telegram] reaction {emoji!r} not in Telegram's allowed set, skipped")
        return
    tg_safe("setMessageReaction", chat_id=chat, message_id=message_id,
            reaction=[{"type": "emoji", "emoji": emoji}], is_big=is_big)


def clear_reaction(chat, message_id):
    if REACTIONS_ON and message_id:
        tg_safe("setMessageReaction", chat_id=chat, message_id=message_id, reaction=[])


def typing(chat):
    tg_safe("sendChatAction", chat_id=chat, action="typing")


def menu_keyboard():
    return {"inline_keyboard": [
        [{"text": "📊 Status", "callback_data": "cmd:status"},
         {"text": "🆕 New session", "callback_data": "cmd:new"}],
        [{"text": "💬 Sessions", "callback_data": "cmd:sessions"},
         {"text": "🤖 Agents", "callback_data": "cmd:agents"}],
        [{"text": "🧩 Skills", "callback_data": "cmd:skills"},
         {"text": "🛑 Stop", "callback_data": "cmd:stop"}],
        [{"text": "❓ Help", "callback_data": "cmd:help"}],
    ]}


def set_bot_profile():
    """Names + descriptions + command menu, set from code on every start.

    Equivalent BotFather steps: /setname, /setdescription,
    /setabouttext, /setcommands. Env vars override the defaults.
    """
    me = tg_safe("getMe")
    global BOT_USERNAME
    if me and me.get("ok"):
        BOT_USERNAME = me["result"].get("username", "")
        print(f"[telegram] bot: {me['result'].get('first_name')} (@{BOT_USERNAME})")
    if not SET_PROFILE:
        return
    tg_safe("setMyName", name=BOT_NAME[:64])
    tg_safe("setMyShortDescription", short_description=BOT_SHORT_DESCRIPTION[:120])
    tg_safe("setMyDescription", description=BOT_DESCRIPTION[:512])
    for lang in (None, "en", "hi"):
        cmds = [{"command": name,
                 "description": (hi if lang == "hi" else en)[:256]}
                for name, en, hi, _usage, _cat in COMMANDS]
        kw = {"commands": cmds}
        if lang:
            kw["language_code"] = lang
        tg_safe("setMyCommands", **kw)
        tg_safe("setMyCommands", scope={"type": "all_private_chats"}, **kw)
    tg_safe("setChatMenuButton", menu_button={"type": "commands"})
    if BOT_PHOTO and os.path.exists(BOT_PHOTO):
        update_bot_profile(photo_path=BOT_PHOTO)
        print(f"[telegram] profile photo set from {BOT_PHOTO}")


def set_bot_photo(path):
    """Upload a profile photo via setMyProfilePhoto (multipart).
    Accepts a local .jpg/.png path. Generate one with make_profile_image.py."""
    ext = os.path.splitext(path)[1].lower()
    mime = "image/png" if ext == ".png" else "image/jpeg"
    with open(path, "rb") as f:
        data = f.read()
    boundary = "----opencode-telegram-boundary"
    photo = json.dumps({"type": "static", "photo": "attach://photo_file"})
    body = (
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"photo\"\r\n\r\n{photo}\r\n"
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"photo_file\"; "
        f'filename="profile{ext}"\r\nContent-Type: {mime}\r\n\r\n'
    ).encode() + data + f"\r\n--{boundary}--\r\n".encode()
    req = urllib.request.Request(
        f"{TELEGRAM_API_BASE}/bot{TOKEN}/setMyProfilePhoto", data=body,
        headers={"content-type": f"multipart/form-data; boundary={boundary}"})
    with _get_opener().open(req, timeout=60) as r:
        return json.load(r)


def download_telegram_file(file_id):
    """Download a Telegram file (e.g. a photo sent to the bot) to bytes."""
    info = tg("getFile", file_id=file_id)
    file_path = info["result"]["file_path"]
    req = urllib.request.Request(f"{TELEGRAM_API_BASE}/file/bot{TOKEN}/{file_path}")
    with _get_opener().open(req, timeout=60) as r:
        return r.read(), file_path


def update_bot_profile(name=None, short_description=None, description=None,
                       photo_path=None):
    """Update bot name / about / description / photo in one call.
    This is the programmatic equivalent of BotFather /setname,
    /setabouttext, /setdescription and /setuserpic."""
    global BOT_NAME, BOT_SHORT_DESCRIPTION, BOT_DESCRIPTION
    results = {}
    if name:
        BOT_NAME = name[:64]
        results["name"] = tg_safe("setMyName", name=BOT_NAME)
    if short_description:
        BOT_SHORT_DESCRIPTION = short_description[:120]
        results["about"] = tg_safe("setMyShortDescription",
                                   short_description=BOT_SHORT_DESCRIPTION)
    if description:
        BOT_DESCRIPTION = description[:512]
        results["description"] = tg_safe("setMyDescription",
                                         description=BOT_DESCRIPTION)
    if photo_path:
        try:
            results["photo"] = set_bot_photo(photo_path)
        except Exception as e:
            print(f"[telegram] setMyProfilePhoto failed: {e}")
            results["photo"] = None
    return results


# --------------------------------------------------------------------------
# OpenCode serve client
# --------------------------------------------------------------------------
def oc(method, path, body=None, timeout=30):
    headers = {"content-type": "application/json"}
    if OPENCODE_PASSWORD:
        cred = base64.b64encode(f"{OPENCODE_USER}:{OPENCODE_PASSWORD}".encode()).decode()
        headers["authorization"] = f"Basic {cred}"
    req = urllib.request.Request(
        OPENCODE_URL + path, method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers=headers,
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = r.read()
        return json.loads(raw) if raw else {}


def oc_health():
    try:
        return oc("GET", "/global/health", timeout=5)
    except Exception:
        return None


def extract_text(result):
    """Pull assistant text out of an OpenCode message response."""
    if not isinstance(result, dict):
        return str(result)
    parts = result.get("parts") or []
    texts = [p.get("text", "") for p in parts
             if isinstance(p, dict) and p.get("type") == "text" and p.get("text")]
    if texts:
        return "\n".join(texts).strip()
    info = result.get("info") or {}
    if info.get("error"):
        return f"⚠️ {json.dumps(info['error'])[:500]}"
    return "(no text in response — check /history)"


# --------------------------------------------------------------------------
# Per-chat state (session, agent, model, notify), optional JSON persistence
# --------------------------------------------------------------------------
_state_lock = threading.Lock()
_chats = {}
_chat_locks = {}


def chat_state(chat):
    with _state_lock:
        if chat not in _chats:
            _chats[chat] = {"session": None, "agent": None, "model": None, "notify": True}
            _chat_locks[chat] = threading.Lock()
        return _chats[chat]


def save_state():
    if not STATE_FILE:
        return
    try:
        with _state_lock:
            data = {str(k): v for k, v in _chats.items()}
        with open(STATE_FILE, "w") as f:
            json.dump(data, f)
    except Exception as e:
        print(f"[state] save failed: {e}")


def load_state():
    if not STATE_FILE or not os.path.exists(STATE_FILE):
        return
    try:
        with open(STATE_FILE) as f:
            for k, v in json.load(f).items():
                _chats[int(k)] = v
                _chat_locks[int(k)] = threading.Lock()
    except Exception as e:
        print(f"[state] load failed: {e}")


def ensure_session(chat, title=None):
    st = chat_state(chat)
    if st["session"]:
        return st["session"]
    created = oc("POST", "/session", {"title": title or f"Telegram {chat}"})
    st["session"] = created.get("id")
    save_state()
    return st["session"]


# --------------------------------------------------------------------------
# Task execution
# --------------------------------------------------------------------------
def run_via_cli(prompt, st):
    """Fallback: `opencode run` subprocess when no serve instance is up.
    OPENCODE_MODE=cli forces this; =auto uses it only if serve is down."""
    cmd = [OPENCODE_BIN, "run"]
    if st.get("agent"):
        cmd += ["--agent", st["agent"]]
    if st.get("model"):
        cmd += ["--model", st["model"]]
    cmd.append(prompt)
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=RUN_TIMEOUT)
    out = (proc.stdout or proc.stderr or "").strip()
    return out or f"(opencode run exited {proc.returncode} with no output)"


def run_task(chat, message_id, prompt, user):
    """Run one prompt in the chat's session, with reaction lifecycle."""
    st = chat_state(chat)
    lock = _chat_locks[chat]
    if not lock.acquire(blocking=False):
        react(chat, message_id, "queued")
        send(chat, t("queued"), reply_to=message_id)
        lock.acquire()
    try:
        react(chat, message_id, "working")
        stop_typing = threading.Event()

        def _typing_loop():
            while not stop_typing.is_set():
                typing(chat)
                stop_typing.wait(4)

        threading.Thread(target=_typing_loop, daemon=True).start()
        try:
            if OPENCODE_MODE == "cli" or (OPENCODE_MODE == "auto" and oc_health() is None):
                send(chat, esc(run_via_cli(prompt, st)), reply_to=message_id)
                react(chat, message_id, "done")
                return
            if oc_health() is None:
                react(chat, message_id, "error")
                send(chat, t("server_down", url=OPENCODE_URL), reply_to=message_id)
                return
            session = ensure_session(chat, title=prompt[:60])
            body = {"parts": [{"type": "text", "text": prompt}]}
            if st.get("agent"):
                body["agent"] = st["agent"]
            if st.get("model") and "/" in st["model"]:
                provider, model = st["model"].split("/", 1)
                body["model"] = {"providerID": provider, "modelID": model}
            result = oc("POST", f"/session/{session}/message", body, timeout=RUN_TIMEOUT)
            react(chat, message_id, "writing")
            send(chat, esc(extract_text(result)), reply_to=message_id)
            react(chat, message_id, "done")
        except Exception as e:
            react(chat, message_id, "error")
            send(chat, f"⚠️ {esc(e)}", reply_to=message_id)
        finally:
            stop_typing.set()
    finally:
        lock.release()


def run_oc_command(chat, message_id, command, arguments):
    st = chat_state(chat)
    react(chat, message_id, "working")
    typing(chat)
    try:
        if oc_health() is None:
            react(chat, message_id, "error")
            send(chat, t("server_down", url=OPENCODE_URL), reply_to=message_id)
            return
        session = ensure_session(chat)
        body = {"command": command, "arguments": arguments or ""}
        if st.get("agent"):
            body["agent"] = st["agent"]
        result = oc("POST", f"/session/{session}/command", body, timeout=RUN_TIMEOUT)
        send(chat, esc(extract_text(result)), reply_to=message_id)
        react(chat, message_id, "done")
    except Exception as e:
        react(chat, message_id, "error")
        send(chat, f"⚠️ {esc(e)}", reply_to=message_id)


# --------------------------------------------------------------------------
# Command handlers
# --------------------------------------------------------------------------
def help_text():
    lines, cat = ["<b>Commands</b> — plain message bhi task ban jata hai\n"], None
    for name, en, hi, usage, category in COMMANDS:
        if category != cat:
            lines.append(f"\n<b>{esc(category)}</b>")
            cat = category
        desc = hi if LANGUAGE == "hi" else en
        lines.append(f"{esc(usage)} — {esc(desc)}")
    lines.append("\nReactions: 👀 seen · 👨‍💻 working · 👍 done · 👎 error · 🫡 stopped")
    return "\n".join(lines)


def list_local(kind):
    """Names of installed skills/agents/commands from ~/.config/opencode
    or ./.opencode (whichever exists)."""
    for base in (os.path.expanduser("~/.config/opencode"), ".opencode"):
        path = os.path.join(base, kind)
        if os.path.isdir(path):
            names = sorted(
                e[:-3] if e.endswith(".md") else e
                for e in os.listdir(path) if not e.startswith("."))
            if names:
                return names
    return []


def handle_command(chat, message_id, user, name, args, msg):
    global BOT_NAME
    st = chat_state(chat)
    if name in ("start", "menu"):
        send(chat, t("welcome", name=esc(user.get("first_name", "")), bot=esc(BOT_NAME)),
             reply_to=message_id, keyboard=menu_keyboard())
    elif name == "help":
        send(chat, help_text(), reply_to=message_id, keyboard=menu_keyboard())
    elif name == "ping":
        send(chat, "🏓 pong", reply_to=message_id)
    elif name == "whoami":
        send(chat, f"👤 {esc(display_name(user))}\nChat ID: <code>{chat}</code>",
             reply_to=message_id)
    elif name == "botinfo":
        owner = f"\nOwner: {esc(OWNER_NAME)}" if OWNER_NAME else ""
        send(chat, f"🤖 <b>{esc(BOT_NAME)}</b> (@{esc(BOT_USERNAME)})\n"
                   f"{esc(BOT_SHORT_DESCRIPTION)}{owner}", reply_to=message_id)
    elif name == "setname":
        if not args:
            send(chat, "Usage: /setname &lt;new bot name&gt;", reply_to=message_id)
        else:
            BOT_NAME = args[:64]
            tg_safe("setMyName", name=BOT_NAME)
            send(chat, f"🤖 Bot name set: <b>{esc(BOT_NAME)}</b>", reply_to=message_id)
    elif name == "version":
        up = int(time.time() - STARTED_AT)
        send(chat, f"{esc(BOT_NAME)} v{VERSION} · uptime {up // 3600}h {(up % 3600) // 60}m",
             reply_to=message_id)
    elif name == "status":
        health = oc_health()
        server = "🟢 up" if health is not None else "🔴 down"
        send(chat, f"OpenCode server: {server} ({esc(OPENCODE_URL)})\n"
                   f"Session: <code>{esc(st['session'] or 'none')}</code>\n"
                   f"Agent: {esc(st['agent'] or 'default')} · Model: {esc(st['model'] or 'default')}\n"
                   f"Alerts: {'on' if st['notify'] else 'off'}", reply_to=message_id)
    elif name in ("run", "ask"):
        if args:
            run_task(chat, message_id, args, user)
        else:
            send(chat, f"Usage: /{name} &lt;task&gt;", reply_to=message_id)
    elif name == "stop":
        react(chat, message_id, "stopped")
        if st["session"]:
            try:
                oc("POST", f"/session/{st['session']}/abort", {}, timeout=10)
            except Exception as e:
                send(chat, f"⚠️ {esc(e)}", reply_to=message_id)
                return
        send(chat, t("stopped"), reply_to=message_id)
    elif name == "new":
        st["session"] = None
        try:
            sid = ensure_session(chat, title=args or None)
            send(chat, f"🆕 New session: <code>{esc(sid)}</code>", reply_to=message_id)
        except Exception as e:
            send(chat, f"⚠️ {esc(e)}\n{t('server_down', url=OPENCODE_URL)}", reply_to=message_id)
    elif name == "sessions":
        try:
            sessions = oc("GET", "/session", timeout=10) or []
            lines = [f"<code>{esc(s.get('id'))}</code> — {esc(s.get('title') or '(untitled)')}"
                     for s in sessions[-15:]]
            send(chat, "<b>Sessions</b>\n" + ("\n".join(lines) or "none"), reply_to=message_id)
        except Exception as e:
            send(chat, f"⚠️ {esc(e)}", reply_to=message_id)
    elif name == "session":
        if args:
            st["session"] = args.split()[0]
            save_state()
            send(chat, f"💬 Session set: <code>{esc(st['session'])}</code>", reply_to=message_id)
        else:
            send(chat, f"Current: <code>{esc(st['session'] or 'none')}</code>\nUsage: /session &lt;id&gt;",
                 reply_to=message_id)
    elif name == "history":
        if not st["session"]:
            send(chat, t("no_session"), reply_to=message_id)
            return
        try:
            msgs = oc("GET", f"/session/{st['session']}/message?limit=6", timeout=15) or []
            lines = []
            for m in msgs:
                role = (m.get("info") or {}).get("role", "?")
                lines.append(f"<b>{esc(role)}:</b> {esc(extract_text(m)[:300])}")
            send(chat, "\n\n".join(lines) or "empty", reply_to=message_id)
        except Exception as e:
            send(chat, f"⚠️ {esc(e)}", reply_to=message_id)
    elif name == "agents":
        names = list_local("agents")
        if not names:
            try:
                names = [a.get("name", "?") for a in (oc("GET", "/agent", timeout=10) or [])]
            except Exception:
                names = []
        send(chat, "<b>Agents</b>\n" + ("\n".join(f"• {esc(n)}" for n in names) or "none found")
             + "\n\nUse: /agent &lt;name&gt;", reply_to=message_id)
    elif name == "agent":
        st["agent"] = args.split()[0] if args else None
        save_state()
        send(chat, f"🤖 Agent: <b>{esc(st['agent'] or 'default')}</b>", reply_to=message_id)
    elif name == "models":
        send(chat, f"Model (this chat): <b>{esc(st['model'] or 'opencode.json default')}</b>\n"
                   "Set: /model &lt;provider/model&gt; · reset: /model default",
             reply_to=message_id)
    elif name == "model":
        st["model"] = None if (not args or args == "default") else args.split()[0]
        save_state()
        send(chat, f"🧠 Model: <b>{esc(st['model'] or 'default')}</b>", reply_to=message_id)
    elif name == "skills":
        names = list_local("skills")
        send(chat, f"<b>Skills ({len(names)})</b>\n"
                   + ("\n".join(f"• {esc(n)}" for n in names) or "none found"),
             reply_to=message_id)
    elif name == "oc":
        parts = args.split(None, 1)
        if parts:
            run_oc_command(chat, message_id, parts[0].lstrip("/"),
                           parts[1] if len(parts) > 1 else "")
        else:
            send(chat, "Usage: /oc &lt;command&gt; [args] — e.g. /oc review", reply_to=message_id)
    elif name in OC_PASSTHROUGH:
        run_oc_command(chat, message_id, name, args)
    elif name == "shell":
        if not ALLOW_SHELL:
            react(chat, message_id, "denied")
            send(chat, "🔒 /shell is off. Set TELEGRAM_ALLOW_SHELL=1 in .env to enable "
                       "(allowlisted users only — still risky).", reply_to=message_id)
        elif args:
            run_task(chat, message_id, f"Run this shell command and report output: {args}", user)
        else:
            send(chat, "Usage: /shell &lt;command&gt;", reply_to=message_id)
    elif name == "react":
        target = (msg.get("reply_to_message") or {}).get("message_id")
        emoji = args.strip()
        if not target:
            send(chat, "Reply to a message with /react &lt;emoji&gt; "
                       f"(allowed: {' '.join(sorted(ALLOWED_REACTION_EMOJI)[:20])} …)",
                 reply_to=message_id)
        elif emoji in ("off", "clear", "none"):
            clear_reaction(chat, target)
        elif emoji in ALLOWED_REACTION_EMOJI or emoji in REACTION_STATES:
            react(chat, target, emoji, is_big=True)
        else:
            send(chat, f"{esc(emoji)} is not a Telegram reaction emoji. /reactions",
                 reply_to=message_id)
    elif name == "reactions":
        lines = ["<b>Bot reactions on your message</b>"]
        lines += [f"{emoji} {state}" for state, emoji in REACTION_STATES.items()]
        lines.append("\n<b>Your reaction on a bot message</b>")
        lines += [f"{emoji} → {action}" for emoji, action in USER_REACTION_ACTIONS.items()]
        lines.append("\nManual: reply to any message with /react &lt;emoji&gt;")
        send(chat, "\n".join(lines), reply_to=message_id)
    elif name in ("notify", "quiet"):
        st["notify"] = name == "notify"
        save_state()
        send(chat, f"🔔 Alerts {'on' if st['notify'] else 'off'}", reply_to=message_id)
    elif name == "settings":
        send(chat, f"<b>Settings</b>\nBot: {esc(BOT_NAME)} (@{esc(BOT_USERNAME)})\n"
                   f"Session: <code>{esc(st['session'] or 'none')}</code>\n"
                   f"Agent: {esc(st['agent'] or 'default')} · Model: {esc(st['model'] or 'default')}\n"
                   f"Alerts: {'on' if st['notify'] else 'off'} · "
                   f"Reactions: {'on' if REACTIONS_ON else 'off'} · "
                   f"Shell: {'on' if ALLOW_SHELL else 'off'} · Language: {LANGUAGE}",
             reply_to=message_id)
    elif name == "about":
        send(chat, f"🤖 <b>{esc(BOT_NAME)}</b> (@{esc(BOT_USERNAME)})\n"
                   f"<i>{esc(BOT_SHORT_DESCRIPTION)}</i>\n\n{esc(BOT_DESCRIPTION)}",
             reply_to=message_id)
    elif name == "setabout":
        if args:
            update_bot_profile(short_description=args)
            send(chat, f"📝 About set: {esc(BOT_SHORT_DESCRIPTION)}", reply_to=message_id)
        else:
            send(chat, "Usage: /setabout &lt;text, max 120 chars&gt;", reply_to=message_id)
    elif name == "setdescription":
        if args:
            update_bot_profile(description=args)
            send(chat, "📝 Description updated.", reply_to=message_id)
        else:
            send(chat, "Usage: /setdescription &lt;text, max 512 chars&gt;", reply_to=message_id)
    elif name == "setphoto":
        replied = msg.get("reply_to_message") or {}
        photos = replied.get("photo") or msg.get("photo") or []
        if not photos:
            send(chat, "🖼 Photo par reply karke /setphoto bhejo, ya caption me /setphoto likho.",
                 reply_to=message_id)
        else:
            try:
                data, _fp = download_telegram_file(photos[-1]["file_id"])
                tmp = "/tmp/opencode-bot-profile.jpg"
                with open(tmp, "wb") as f:
                    f.write(data)
                update_bot_profile(photo_path=tmp)
                react(chat, message_id, "great", is_big=True)
                send(chat, "🖼 Bot profile photo updated!", reply_to=message_id)
            except Exception as e:
                react(chat, message_id, "error")
                send(chat, f"⚠️ {esc(e)}", reply_to=message_id)
    elif name == "delphoto":
        tg_safe("deleteMyProfilePhoto")
        send(chat, "🖼 Bot profile photo removed.", reply_to=message_id)
    elif name in ("connection", "reconnect"):
        me = tg_safe("getMe")
        health = oc_health()
        send(chat, f"<b>Connection</b>\n"
                   f"Telegram: {'🟢' if me and me.get('ok') else '🔴'} @{esc(BOT_USERNAME)} "
                   f"via {esc(TELEGRAM_MODE)} ({esc(TELEGRAM_API_BASE)})"
                   f"{' + proxy' if TELEGRAM_PROXY else ''}\n"
                   f"OpenCode: {'🟢 serve ' + esc(OPENCODE_URL) if health is not None else '🔴 serve down'}"
                   f" · mode={esc(OPENCODE_MODE)}\n"
                   f"Retries: {TG_RETRIES} · Reactions: {'on' if REACTIONS_ON else 'off'}",
             reply_to=message_id)
    elif name == "announce":
        if not args:
            send(chat, "Usage: /announce &lt;text&gt;", reply_to=message_id)
        else:
            targets = ALLOWED_CHATS or {chat}
            for target in targets:
                send(target, f"📣 {esc(args)}")
            send(chat, f"📣 Sent to {len(targets)} chat(s).", reply_to=message_id)
    else:
        send(chat, t("unknown"), reply_to=message_id)


# --------------------------------------------------------------------------
# Update handling
# --------------------------------------------------------------------------
def parse_command(text):
    """'/run@MyBot do x' -> ('run', 'do x'); plain text -> (None, text)."""
    m = re.match(r"^/([a-z0-9_]+)(?:@(\w+))?(?:\s+(.*))?$", text.strip(),
                 re.IGNORECASE | re.DOTALL)
    if not m:
        return None, text.strip()
    name, addressed, args = m.group(1).lower(), m.group(2), (m.group(3) or "").strip()
    if addressed and BOT_USERNAME and addressed.lower() != BOT_USERNAME.lower():
        return "ignore", ""  # command for a different bot in a group
    return name, args


def authorised(user, chat):
    if not user or user.get("id") not in ALLOWED:
        return False
    return not ALLOWED_CHATS or chat in ALLOWED_CHATS


def handle_message(msg):
    user = msg.get("from") or {}
    chat = msg["chat"]["id"]
    message_id = msg.get("message_id")
    text = (msg.get("text") or msg.get("caption") or "").strip()
    if not authorised(user, chat):
        print(f"[telegram] ignored {display_name(user)} in chat {chat}")
        return
    print(f"[telegram] {display_name(user)}: {text[:120]!r}")
    react(chat, message_id, "seen")
    if not text:
        kind = next((k for k in ("photo", "document", "voice", "audio", "video")
                     if k in msg), "message")
        send(chat, f"📎 {kind} mila. Caption me task likh kar bhejo, main usi par kaam karunga.",
             reply_to=message_id)
        react(chat, message_id, "done")
        return
    name, args = parse_command(text)
    if name == "ignore":
        return
    if name is None:
        run_task(chat, message_id, text, user)  # plain message = task
    elif name in COMMAND_NAMES or name in OC_PASSTHROUGH:
        handle_command(chat, message_id, user, name, args, msg)
    else:
        react(chat, message_id, "denied")
        send(chat, t("unknown"), reply_to=message_id)


def handle_callback(cb):
    user = cb.get("from") or {}
    msg = cb.get("message") or {}
    chat = (msg.get("chat") or {}).get("id")
    tg_safe("answerCallbackQuery", callback_query_id=cb["id"])
    if not chat or not authorised(user, chat):
        return
    data = cb.get("data") or ""
    print(f"[telegram] button {data!r} by {display_name(user)}")
    if data.startswith("cmd:"):
        name = data[4:]
        react(chat, msg.get("message_id"), "seen")
        handle_command(chat, msg.get("message_id"), user, name, "", msg)


def handle_reaction(update):
    """User reacted to a message. message_reaction is not sent by default;
    it is requested via allowed_updates in main()."""
    user = update.get("user") or {}
    chat = (update.get("chat") or {}).get("id")
    message_id = update.get("message_id")
    new = [r.get("emoji") for r in update.get("new_reaction", []) if r.get("type") == "emoji"]
    old = [r.get("emoji") for r in update.get("old_reaction", []) if r.get("type") == "emoji"]
    print(f"[telegram] reaction by {display_name(user)} on {message_id}: {old} -> {new}")
    if not chat or not authorised(user, chat) or not new:
        return
    action = USER_REACTION_ACTIONS.get(new[-1])
    if action == "stop":
        handle_command(chat, message_id, user, "stop", "", {})
    elif REACTION_REPLIES and action:
        replies = {"approve": "👍 Approved noted.", "reject": "👎 Noted — /fix se dobara try karun?",
                   "explain": "🤔 /explain se detail deta hu.", "status": None}
        if action == "status":
            handle_command(chat, message_id, user, "status", "", {})
        elif replies.get(action):
            send(chat, replies[action], reply_to=message_id)


def dispatch(update):
    try:
        if "message" in update:
            handle_message(update["message"])
        elif "edited_message" in update:
            msg = update["edited_message"]
            if authorised(msg.get("from"), msg["chat"]["id"]):
                react(msg["chat"]["id"], msg.get("message_id"), "seen")
                send(msg["chat"]["id"], "✏️ Edited message dekha — naya task bhejna hai to /run karo.",
                     reply_to=msg.get("message_id"))
        elif "callback_query" in update:
            handle_callback(update["callback_query"])
        elif "message_reaction" in update:
            handle_reaction(update["message_reaction"])
        elif "message_reaction_count" in update:
            print(f"[telegram] reaction counts: {update['message_reaction_count']}")
    except Exception as e:
        print(f"[telegram] dispatch error: {e}")


class _WebhookHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        if WEBHOOK_SECRET and self.headers.get(
                "X-Telegram-Bot-Api-Secret-Token") != WEBHOOK_SECRET:
            self.send_response(403); self.end_headers(); return
        length = int(self.headers.get("content-length", 0))
        try:
            update = json.loads(self.rfile.read(length) or b"{}")
        except Exception:
            self.send_response(400); self.end_headers(); return
        self.send_response(200); self.end_headers()
        threading.Thread(target=dispatch, args=(update,), daemon=True).start()

    def do_GET(self):  # health check for tunnels / load balancers
        self.send_response(200); self.end_headers()
        self.wfile.write(b"ok")

    def log_message(self, *a):
        pass


def run_webhook(allowed_updates):
    """Webhook mode: Telegram pushes updates to your public HTTPS URL.
    Put a reverse proxy / tunnel (Caddy, nginx, cloudflared) in front of
    WEBHOOK_PORT; set TELEGRAM_WEBHOOK_SECRET so only Telegram can post."""
    assert WEBHOOK_URL.startswith("https://"), "TELEGRAM_WEBHOOK_URL must be https://"
    kw = {"url": WEBHOOK_URL, "allowed_updates": allowed_updates,
          "drop_pending_updates": True}
    if WEBHOOK_SECRET:
        kw["secret_token"] = WEBHOOK_SECRET
    print(f"[telegram] setWebhook -> {tg('setWebhook', **kw)}")
    server = ThreadingHTTPServer(("0.0.0.0", WEBHOOK_PORT), _WebhookHandler)
    print(f"[telegram] webhook listening on :{WEBHOOK_PORT}")
    server.serve_forever()


def main():
    assert TOKEN, "Set TELEGRAM_BOT_TOKEN (from @BotFather)"
    assert ALLOWED, "Set TELEGRAM_ALLOWED_IDS — refusing to run an open bot"
    load_state()
    set_bot_profile()
    allowed_updates = ["message", "edited_message", "callback_query",
                       "message_reaction", "message_reaction_count"]
    print(f"[telegram] {BOT_NAME} (@{BOT_USERNAME}) mode={TELEGRAM_MODE}; "
          f"allowlist={sorted(ALLOWED)}; opencode={OPENCODE_URL} ({OPENCODE_MODE})")
    if TELEGRAM_MODE == "webhook":
        run_webhook(allowed_updates)
        return
    tg_safe("deleteWebhook")  # polling and webhook are mutually exclusive
    offset = 0
    while True:
        try:
            result = tg("getUpdates", offset=offset, timeout=30,
                        allowed_updates=allowed_updates)
            for update in result.get("result", []):
                offset = update["update_id"] + 1
                # Thread per update so /stop works while a task runs.
                threading.Thread(target=dispatch, args=(update,), daemon=True).start()
        except KeyboardInterrupt:
            raise
        except Exception as e:
            print(f"[telegram] poll error: {e}")
            time.sleep(3)


if __name__ == "__main__":
    main()
