#!/usr/bin/env python3
"""Headless daemon: OpenCode serve + Telegram bot, no web dashboard needed.

The dashboard/browser is only a client. This supervisor runs the two
things the bot actually needs, in the background, and restarts them:

  1. `opencode serve --hostname 127.0.0.1 --port 4096` (headless API)
  2. `bot.py` (Telegram long polling)

Close the dashboard, close the browser, log out of the web UI — the bot
keeps working. Run it directly, or under systemd/pm2/docker (deploy/).

    python3 channels/telegram/daemon.py [--no-serve]

Config comes from channels/telegram/.env (same file bot.py reads).
An already-running serve is adopted, never killed. Children that crash
restart with backoff (2s -> 60s). SIGTERM/SIGINT stops both cleanly.
"""
import os
import signal
import subprocess
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OPENCODE_URL = os.environ.get("OPENCODE_URL", "http://127.0.0.1:4096").rstrip("/")
OPENCODE_BIN = os.environ.get("OPENCODE_BIN", "opencode")
_children = {}          # name -> Popen (only ones we started)
_backoff = {}           # name -> current delay
_stop = False


def log(msg):
    print(f"[daemon] {msg}", flush=True)


def serve_health():
    try:
        with urllib.request.urlopen(OPENCODE_URL + "/global/health", timeout=3):
            return True
    except Exception:
        return False


def start(name, cmd, cwd=None):
    log(f"starting {name}: {' '.join(cmd)}")
    _children[name] = subprocess.Popen(cmd, cwd=cwd or HERE)
    return _children[name]


def serve_cmd():
    from urllib.parse import urlparse
    u = urlparse(OPENCODE_URL)
    return [OPENCODE_BIN, "serve", "--hostname", u.hostname or "127.0.0.1",
            "--port", str(u.port or 4096)]


def supervise(name, cmd, cwd=None):
    """Start if not running; restart with backoff if it exited."""
    proc = _children.get(name)
    if proc is not None and proc.poll() is None:
        _backoff[name] = 2
        return
    if proc is not None:
        delay = _backoff.get(name, 2)
        log(f"{name} exited ({proc.returncode}); restart in {delay}s")
        time.sleep(delay)
        _backoff[name] = min(delay * 2, 60)
    start(name, cmd, cwd)


def main():
    global _stop
    no_serve = "--no-serve" in sys.argv
    signal.signal(signal.SIGTERM, lambda *_: globals().__setitem__("_stop", True))
    signal.signal(signal.SIGINT, lambda *_: globals().__setitem__("_stop", True))
    adopted = serve_health()
    if adopted:
        log(f"opencode serve already up at {OPENCODE_URL} — adopting it")
    log("headless mode: web dashboard/browser NOT needed; bot stays up")
    try:
        while not _stop:
            if not no_serve and not adopted:
                supervise("opencode-serve", serve_cmd())
            supervise("telegram-bot", [sys.executable, os.path.join(HERE, "bot.py")])
            time.sleep(2)
    finally:
        for name, proc in _children.items():
            if proc.poll() is None:
                log(f"stopping {name}")
                proc.terminate()
        for proc in _children.values():
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proc.kill()


if __name__ == "__main__":
    main()
