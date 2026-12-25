#!/usr/bin/env python3
"""Offline tests for bot.py — no network, no token needed.
Run: python3 -m pytest test_bot.py   (or: python3 test_bot.py)
"""
import importlib.util
import os

spec = importlib.util.spec_from_file_location(
    "bot", os.path.join(os.path.dirname(__file__), "bot.py"))
bot = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bot)


def test_command_registry():
    names = [c[0] for c in bot.COMMANDS]
    assert len(names) == len(set(names)), "duplicate command names"
    for name, en, hi, usage, _cat in bot.COMMANDS:
        assert name.islower() and 1 <= len(name) <= 32
        assert 1 <= len(en) <= 256 and 1 <= len(hi) <= 256
        assert usage.startswith("/" + name)


def test_reactions_are_telegram_legal():
    # ✅/❌ are NOT valid bot reactions; lifecycle must use the allowed set.
    for state, emoji in bot.REACTION_STATES.items():
        assert emoji in bot.ALLOWED_REACTION_EMOJI, (state, emoji)
    for emoji in bot.USER_REACTION_ACTIONS:
        assert emoji in bot.ALLOWED_REACTION_EMOJI, emoji


def test_parse_command():
    assert bot.parse_command("/run fix the bug") == ("run", "fix the bug")
    assert bot.parse_command("/status") == ("status", "")
    assert bot.parse_command("hello there") == (None, "hello there")
    bot.BOT_USERNAME = "MyBot"
    assert bot.parse_command("/run@MyBot do x") == ("run", "do x")
    assert bot.parse_command("/run@OtherBot do x") == ("ignore", "")


def test_chunking():
    parts = bot.chunk("x" * 9000)
    assert all(len(p) <= 3900 for p in parts) and "".join(parts) == "x" * 9000
    assert bot.chunk("short") == ["short"]


def test_display_name_and_escape():
    user = {"id": 42, "first_name": "Arpit", "last_name": "Singh", "username": "arpit"}
    assert bot.display_name(user) == "Arpit Singh (@arpit, id 42)"
    assert bot.esc("<b>&") == "&lt;b&gt;&amp;"


def test_extract_text():
    result = {"parts": [{"type": "text", "text": "done"}, {"type": "tool"}]}
    assert bot.extract_text(result) == "done"




def test_duration_and_safe_path():
    assert bot.parse_duration("10m") == 600
    assert bot.parse_duration("2h") == 7200
    assert bot.parse_duration("bogus") is None
    assert bot.safe_workspace_path("../etc/passwd") is None
    assert bot.safe_workspace_path(".env") is None
    assert bot.safe_workspace_path("README.md").endswith("README.md")




def _load_sync():
    spec2 = importlib.util.spec_from_file_location(
        "sync_profile", os.path.join(os.path.dirname(__file__), "sync_profile.py"))
    mod = importlib.util.module_from_spec(spec2)
    spec2.loader.exec_module(mod)
    return mod


def test_bot_profile_config_matches_bot_defaults():
    import json
    here = os.path.dirname(__file__)
    profile = json.load(open(os.path.join(here, "bot-profile.json"), encoding="utf-8"))
    commands = json.load(open(os.path.join(here, "commands.json"), encoding="utf-8"))
    assert 1 <= len(profile["name"]) <= 64
    assert len(profile["short_description"]) <= 120
    assert len(profile["description"]) <= 512
    # bot.py defaults come from bot-profile.json (env may override in CI)
    if "TELEGRAM_BOT_NAME" not in os.environ:
        assert bot.BOT_NAME == profile["name"]
        assert bot.BOT_SHORT_DESCRIPTION == profile["short_description"]
        assert bot.BOT_DESCRIPTION == profile["description"]
    # commands.json stays in sync with the bot.py registry
    assert [c["command"] for c in commands["commands"]] == [c[0] for c in bot.COMMANDS]


def test_sync_profile_plan_and_idempotency():
    import json, tempfile
    sync = _load_sync()
    here = os.path.dirname(__file__)
    raw = json.load(open(os.path.join(here, "bot-profile.json"), encoding="utf-8"))
    commands = json.load(open(os.path.join(here, "commands.json"), encoding="utf-8"))["commands"]
    profile = sync.effective_profile(raw, env={})
    plan = sync.build_plan(profile, commands)
    methods = [m for m, _ in plan]
    assert methods[:3] == ["setMyName", "setMyShortDescription", "setMyDescription"]
    assert methods.count("setMyCommands") == 6  # default+en+hi, each x2 scopes
    # profile photo auto-set from the dedicated square bot image, last call
    assert methods[-2] == "setChatMenuButton"
    assert methods[-1] == "setMyProfilePhoto"
    assert plan[-1][1]["photo_path"].endswith("assets/telegram-bot-profile.webp")
    assert os.path.exists(sync.resolve_photo_path(plan[-1][1]["photo_path"]))
    prepared = sync.prepare_photo(plan[-1][1]["photo_path"])
    assert prepared.lower().endswith((".jpg", ".jpeg", ".png"))
    assert os.path.getsize(prepared) > 0
    # no email anywhere in the bot profile
    assert "owner_email" not in raw and "@" not in raw["description"]
    assert "email" not in raw.get("auto_update", {})
    hi = [p for m, p in plan if m == "setMyCommands" and p.get("language_code") == "hi"][0]
    assert hi["commands"][0]["description"] == commands[0]["description_hi"]
    # env override wins and limits are enforced
    over = sync.effective_profile(raw, env={"TELEGRAM_BOT_NAME": "X" * 100})
    assert over["name"] == "X" * 64
    # hash stable for same plan, changes when profile changes
    assert sync.plan_hash(plan) == sync.plan_hash(sync.build_plan(profile, commands))
    changed = sync.build_plan(sync.effective_profile(raw, env={"TELEGRAM_BOT_NAME": "New Name"}), commands)
    assert sync.plan_hash(changed) != sync.plan_hash(plan)
    # no token -> skip with exit 0, never fail the install
    lines = []
    with tempfile.TemporaryDirectory() as td:
        rc = sync.sync(state_file=os.path.join(td, "state.json"),
                       env={}, log=lines.append)
    assert rc == 0 and any("skipped" in l for l in lines)
    # dry-run lists every call without a token
    lines = []
    assert sync.sync(dry_run=True, env={}, log=lines.append) == 0
    assert sum("would call" in l for l in lines) == len(plan)


if __name__ == "__main__":
    for fn in [v for k, v in sorted(globals().items()) if k.startswith("test_")]:
        fn()
        print("ok", fn.__name__)
    print("all telegram bot tests passed")


def test_serve_cmd_headless_localhost_only():
    # Dashboard band ho tab bhi bot headless serve autostart karega,
    # lekin public URL par kabhi server spawn nahi karega.
    assert bot.OPENCODE_MODE == "auto"
    assert bot.OPENCODE_AUTOSTART is True
    cmd = bot.serve_cmd()
    assert cmd[1:] == ["serve", "--hostname", "127.0.0.1", "--port", "4096"]
    old = bot.OPENCODE_URL
    try:
        bot.OPENCODE_URL = "http://0.0.0.0:4096"
        assert bot.serve_cmd() is None
    finally:
        bot.OPENCODE_URL = old
