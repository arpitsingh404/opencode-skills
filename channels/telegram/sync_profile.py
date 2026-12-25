#!/usr/bin/env python3
"""Sync the Telegram bot profile from this repo — automatically on install.

Single source of truth: bot-profile.json (name / about / description /
menu button / photo) + commands.json (command menu, en + Hinglish).
install.sh runs this at the end of every install, so after installing
(or updating) the skills, the bot's name, about text, description,
command menu and photo on Telegram match the repo — no BotFather steps.

Token lookup (first hit wins), never printed, never committed:
  1. $TELEGRAM_BOT_TOKEN
  2. $OPENCODE_TELEGRAM_ENV (path to a .env file)
  3. channels/telegram/.env   4. ./.env   5. ~/.config/opencode/.env

No token -> prints a clear skip message and exits 0 (install never fails
because of this). Idempotent: a hash of profile+commands is kept in a
state file; if nothing changed since the last successful sync, no API
calls are made (--force overrides). Env overrides TELEGRAM_BOT_NAME /
_SHORT_DESCRIPTION / _DESCRIPTION / _PHOTO win over bot-profile.json.

Usage:
  python3 sync_profile.py [--dry-run] [--force] [--state-file PATH]
                          [--profile PATH] [--api-base URL]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_STATE = os.path.join(
    os.path.expanduser("~/.config/opencode"), ".telegram-profile-sync.json")


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def read_env_file(path):
    """Parse KEY=VALUE lines from a .env file (no shell evaluation)."""
    out = {}
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                if line.startswith("export "):
                    line = line[7:]
                key, _, val = line.partition("=")
                out[key.strip()] = val.strip().strip("'\"")
    except OSError:
        pass
    return out


def find_token(env=None):
    """Return (token, source) or (None, None). Token is never logged."""
    env = os.environ if env is None else env
    if env.get("TELEGRAM_BOT_TOKEN"):
        return env["TELEGRAM_BOT_TOKEN"], "env TELEGRAM_BOT_TOKEN"
    candidates = []
    if env.get("OPENCODE_TELEGRAM_ENV"):
        candidates.append(env["OPENCODE_TELEGRAM_ENV"])
    candidates += [
        os.path.join(HERE, ".env"),
        os.path.join(os.getcwd(), ".env"),
        os.path.expanduser("~/.config/opencode/.env"),
    ]
    for path in candidates:
        vals = read_env_file(path)
        if vals.get("TELEGRAM_BOT_TOKEN"):
            return vals["TELEGRAM_BOT_TOKEN"], path
    return None, None


def effective_profile(profile, env=None):
    """bot-profile.json values with env overrides applied + Telegram limits."""
    env = os.environ if env is None else env
    return {
        "name": env.get("TELEGRAM_BOT_NAME", profile.get("name", ""))[:64],
        "short_description": env.get(
            "TELEGRAM_BOT_SHORT_DESCRIPTION",
            profile.get("short_description", ""))[:120],
        "description": env.get(
            "TELEGRAM_BOT_DESCRIPTION", profile.get("description", ""))[:512],
        "photo": env.get("TELEGRAM_BOT_PHOTO", profile.get("photo", "") or ""),
        "menu_button": profile.get("menu_button") or {"type": "commands"},
        "languages": profile.get("languages") or ["en", "hi"],
    }


def resolve_photo_path(path):
    """Resolve a profile-photo path (relative to this folder first)."""
    if not path or os.path.isabs(path):
        return path
    for cand in (os.path.join(HERE, path), os.path.join(os.getcwd(), path)):
        if os.path.exists(cand):
            return os.path.normpath(cand)
    return os.path.normpath(os.path.join(HERE, path))


def prepare_photo(path):
    """Return a Telegram-ready profile photo path.

    Telegram wants a static JPG/PNG. The repo banner is a wide .webp, so
    convert it to a centre-cropped square 512x512 JPG automatically:
    Pillow if available, else ffmpeg, else the generated gradient PNG
    from make_profile_image.py (stdlib only). JPG/PNG pass through.
    """
    src = resolve_photo_path(path)
    if os.path.splitext(src)[1].lower() in (".jpg", ".jpeg", ".png"):
        return src
    out_dir = os.path.expanduser("~/.config/opencode")
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError:
        out_dir = tempfile.gettempdir()
    out = os.path.join(out_dir, "telegram-bot-profile.jpg")
    try:
        from PIL import Image
        with Image.open(src) as im:
            im = im.convert("RGB")
            side = min(im.size)
            x, y = (im.width - side) // 2, (im.height - side) // 2
            im.crop((x, y, x + side, y + side)).resize((512, 512)).save(
                out, "JPEG", quality=90)
        return out
    except Exception:
        pass
    try:
        subprocess.run(
            ["ffmpeg", "-y", "-i", src, "-vf",
             "crop='min(iw,ih)':'min(iw,ih)',scale=512:512", out],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            timeout=60)
        if os.path.exists(out):
            return out
    except Exception:
        pass
    # Last resort: generated 512x512 PNG (no dependencies).
    sys.path.insert(0, HERE)
    import make_profile_image
    out = os.path.join(out_dir, "telegram-bot-profile.png")
    make_profile_image.write_png(out)
    return out


def build_plan(profile, commands):
    """Ordered list of (method, params) Telegram API calls for this profile."""
    plan = []
    if profile["name"]:
        plan.append(("setMyName", {"name": profile["name"]}))
    if profile["short_description"]:
        plan.append(("setMyShortDescription",
                     {"short_description": profile["short_description"]}))
    if profile["description"]:
        plan.append(("setMyDescription",
                     {"description": profile["description"]}))
    for lang in [None] + list(profile["languages"]):
        cmds = [{"command": c["command"],
                 "description": (c.get("description_hi") if lang == "hi"
                                 else c["description"])[:256]}
                for c in commands]
        kw = {"commands": cmds}
        if lang:
            kw["language_code"] = lang
        plan.append(("setMyCommands", kw))
        plan.append(("setMyCommands",
                     dict(kw, scope={"type": "all_private_chats"})))
    plan.append(("setChatMenuButton", {"menu_button": profile["menu_button"]}))
    if profile["photo"]:
        plan.append(("setMyProfilePhoto", {"photo_path": profile["photo"]}))
    return plan


def plan_hash(plan):
    blob = json.dumps(plan, ensure_ascii=False, sort_keys=True).encode()
    # Photo content matters too: hash the file bytes when it exists.
    for method, params in plan:
        if method == "setMyProfilePhoto":
            path = resolve_photo_path(params["photo_path"])
            if os.path.exists(path):
                with open(path, "rb") as f:
                    blob += hashlib.sha256(f.read()).digest()
    return hashlib.sha256(blob).hexdigest()


def tg_call(api_base, token, method, params):
    req = urllib.request.Request(
        f"{api_base}/bot{token}/{method}",
        data=json.dumps(params).encode(),
        headers={"content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def tg_set_photo(api_base, token, path):
    path = prepare_photo(path)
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
        f"{api_base}/bot{token}/setMyProfilePhoto", data=body,
        headers={"content-type": f"multipart/form-data; boundary={boundary}"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def sync(profile_path=None, state_file=None, dry_run=False, force=False,
         api_base=None, env=None, log=print):
    """Returns 0 on success/skip, 1 on API failure (install still succeeds)."""
    env = os.environ if env is None else env
    profile_path = profile_path or os.path.join(HERE, "bot-profile.json")
    raw = load_json(profile_path)
    commands_path = os.path.join(
        os.path.dirname(os.path.abspath(profile_path)),
        raw.get("commands_file", "commands.json"))
    commands = load_json(commands_path).get("commands", [])
    profile = effective_profile(raw, env)
    plan = build_plan(profile, commands)
    digest = plan_hash(plan)
    state_file = state_file or DEFAULT_STATE

    if dry_run:
        log(f"[telegram-sync] dry-run: name={profile['name']!r} "
            f"about={profile['short_description'][:60]!r} "
            f"commands={len(commands)} languages={profile['languages']} "
            f"photo={profile['photo'] or '-'} hash={digest[:12]}")
        for method, params in plan:
            shown = {k: (f"<{len(v)} commands>" if k == "commands" else v)
                     for k, v in params.items()}
            log(f"[telegram-sync]   would call {method} {shown}")
        return 0

    token, source = find_token(env)
    if not token:
        log("[telegram-sync] skipped: no TELEGRAM_BOT_TOKEN found "
            "(env, channels/telegram/.env, ./.env). Bot name/about/"
            "description/commands will sync automatically on the next "
            "install once the token is set — or run: "
            "python3 channels/telegram/sync_profile.py")
        return 0

    if not force:
        try:
            prev = load_json(state_file)
        except (OSError, ValueError):
            prev = {}
        if prev.get("hash") == digest:
            log("[telegram-sync] already up to date "
                f"(name={profile['name']!r}, {len(commands)} commands) — "
                "no API calls needed. Use --force to re-sync.")
            return 0

    api_base = (api_base or env.get("TELEGRAM_API_BASE")
                or "https://api.telegram.org").rstrip("/")
    log(f"[telegram-sync] syncing bot profile from repo "
        f"(token from {source}): name={profile['name']!r}, "
        f"{len(commands)} commands, languages={profile['languages']}")
    failed = []
    for method, params in plan:
        try:
            if method == "setMyProfilePhoto":
                res = tg_set_photo(api_base, token, params["photo_path"])
            else:
                res = tg_call(api_base, token, method, params)
            if not res.get("ok"):
                failed.append(f"{method}: {res.get('description', res)}")
        except Exception as e:  # one bad call must not block the rest
            failed.append(f"{method}: {e}")
    if failed:
        for f in failed:
            log(f"[telegram-sync] FAILED {f}")
        log("[telegram-sync] profile partially synced; fix the above and "
            "re-run sync_profile.py --force")
        return 1
    try:
        os.makedirs(os.path.dirname(state_file) or ".", exist_ok=True)
        with open(state_file, "w", encoding="utf-8") as f:
            json.dump({"hash": digest, "name": profile["name"],
                       "commands": len(commands)}, f)
    except OSError:
        pass
    log("[telegram-sync] done: bot name, about, description, command "
        "menu and menu button now match the repo.")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dry-run", action="store_true",
                    help="show what would change, call nothing")
    ap.add_argument("--force", action="store_true",
                    help="sync even if the profile hash is unchanged")
    ap.add_argument("--state-file", default=None)
    ap.add_argument("--profile", default=None,
                    help="path to bot-profile.json")
    ap.add_argument("--api-base", default=None,
                    help="Bot API base (local Bot API server support)")
    args = ap.parse_args(argv)
    return sync(profile_path=args.profile, state_file=args.state_file,
                dry_run=args.dry_run, force=args.force,
                api_base=args.api_base)


if __name__ == "__main__":
    sys.exit(main())
