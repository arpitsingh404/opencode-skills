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


if __name__ == "__main__":
    for fn in [v for k, v in sorted(globals().items()) if k.startswith("test_")]:
        fn()
        print("ok", fn.__name__)
    print("all telegram bot tests passed")
