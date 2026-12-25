#!/usr/bin/env python3
"""Generate a bot profile image (512x512 PNG) with no dependencies.

Writes a simple gradient + terminal-prompt glyph PNG using only zlib/struct,
then point TELEGRAM_BOT_PHOTO at it (bot.py uploads it via
setMyProfilePhoto on startup), or upload it in BotFather with /setuserpic.

Usage: python3 make_profile_image.py [output.png] [initials]
"""
import struct
import sys
import zlib

SIZE = 512
# Deep violet -> teal diagonal gradient, white ">_" prompt bars.
TOP = (108, 78, 246)
BOTTOM = (20, 184, 166)


def pixel(x, y):
    t = (x + y) / (2 * SIZE)
    r = int(TOP[0] + (BOTTOM[0] - TOP[0]) * t)
    g = int(TOP[1] + (BOTTOM[1] - TOP[1]) * t)
    b = int(TOP[2] + (BOTTOM[2] - TOP[2]) * t)
    # ">" chevron: two thick diagonal bars around the centre-left.
    cx, cy = 190, SIZE // 2
    for sign in (-1, 1):
        # distance from the diagonal line through (cx,cy) with slope sign
        if 110 <= x <= 270 and abs((y - cy) - sign * (x - cx)) < 26 and x >= cx - abs(y - cy):
            return (255, 255, 255)
    # "_" underscore bar right of the chevron.
    if 300 <= x <= 410 and cy + 70 <= y <= cy + 100:
        return (255, 255, 255)
    return (r, g, b)


def write_png(path):
    raw = b""
    for y in range(SIZE):
        raw += b"\x00" + b"".join(bytes(pixel(x, y)) for x in range(SIZE))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    print(f"wrote {path} ({len(png)} bytes, {SIZE}x{SIZE})")
    print("Set TELEGRAM_BOT_PHOTO to this path, or upload via BotFather /setuserpic.")


if __name__ == "__main__":
    write_png(sys.argv[1] if len(sys.argv) > 1 else "bot-profile.png")
