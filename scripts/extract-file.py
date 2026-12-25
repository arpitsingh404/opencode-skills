#!/usr/bin/env python3
"""Extract text/metadata from files a model may not support natively.

Stdlib only — no pip install. Handles txt/md/csv/json/xml/html/code,
PDF text layer (FlateDecode), docx/xlsx/pptx/odt/epub (zip+XML),
image size/metadata (png/jpeg/gif/webp/bmp), archives (list), binary
strings. For scanned PDFs/images it tells you the OCR command to run.

Usage:
  python3 scripts/extract-file.py FILE [--format markdown|json|text]
                                        [--max-chars N] [--ocr]
Exit codes: 0 ok, 2 usage/not-found, 3 needs OCR/external tool.
"""
import argparse, csv, html, io, json, os, re, struct, subprocess, sys
import zipfile, zlib
from pathlib import Path
from xml.etree import ElementTree as ET

TEXT_EXT = {".txt", ".md", ".markdown", ".log", ".csv", ".tsv", ".json",
            ".xml", ".html", ".htm", ".yaml", ".yml", ".toml", ".ini",
            ".py", ".js", ".ts", ".java", ".c", ".cpp", ".h", ".sh",
            ".css", ".sql", ".env.example"}
ZIP_DOC = {".docx", ".xlsx", ".pptx", ".odt", ".ods", ".odp", ".epub"}


def sniff(data: bytes) -> str:
    if data.startswith(b"%PDF"): return "pdf"
    if data.startswith(b"\x89PNG"): return "png"
    if data.startswith(b"\xff\xd8\xff"): return "jpeg"
    if data.startswith((b"GIF87a", b"GIF89a")): return "gif"
    if data.startswith(b"RIFF") and data[8:12] == b"WEBP": return "webp"
    if data.startswith(b"BM"): return "bmp"
    if data.startswith(b"PK\x03\x04"): return "zip"
    if data.startswith(b"\x1f\x8b"): return "gzip"
    if data.startswith(b"ID3") or data[:2] == b"\xff\xfb": return "mp3"
    if data[4:8] == b"ftyp": return "mp4"
    if b"\x00" not in data[:4096]: return "text"
    return "binary"


def decode_text(data: bytes) -> str:
    for enc in ("utf-8-sig", "utf-16", "latin-1"):
        try:
            return data.decode(enc)
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", "replace")


def pdf_text(data: bytes) -> str:
    """Best-effort text layer: inflate streams, pull Tj/TJ strings."""
    out = []
    for m in re.finditer(rb"stream\r?\n(.*?)endstream", data, re.S):
        raw = m.group(1)
        try:
            raw = zlib.decompress(raw)
        except zlib.error:
            pass
        for s in re.findall(rb"\((?:\\.|[^()\\])*\)\s*(?:Tj|TJ|'|\")", raw):
            txt = s[1:s.rfind(b")")]
            txt = txt.replace(b"\\(", b"(").replace(b"\\)", b")") \
                     .replace(b"\\n", b"\n").replace(b"\\\\", b"\\")
            out.append(txt.decode("latin-1", "replace"))
        for arr in re.findall(rb"\[(.*?)\]\s*TJ", raw, re.S):
            parts = re.findall(rb"\((?:\\.|[^()\\])*\)", arr)
            out.append("".join(p[1:-1].decode("latin-1", "replace")
                               for p in parts))
    pages = len(re.findall(rb"/Type\s*/Page[^s]", data)) or None
    text = "\n".join(out).strip()
    return (f"[pdf pages~{pages}]\n{text}" if text else "")


def xml_text(blob: bytes) -> str:
    try:
        root = ET.fromstring(blob)
    except ET.ParseError:
        return re.sub(r"<[^>]+>", " ", decode_text(blob))
    parts = [t.strip() for t in root.itertext() if t and t.strip()]
    return "\n".join(parts)


def zip_doc_text(path: Path, ext: str) -> str:
    out = []
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        if ext == ".docx":
            targets = ["word/document.xml"] + \
                [n for n in names if n.startswith("word/header")]
        elif ext == ".pptx":
            targets = sorted(n for n in names
                             if re.match(r"ppt/slides/slide\d+\.xml", n))
        elif ext == ".xlsx":
            targets = ["xl/sharedStrings.xml"] + sorted(
                n for n in names
                if re.match(r"xl/worksheets/sheet\d+\.xml", n))
        elif ext == ".epub":
            targets = [n for n in names
                       if n.endswith((".xhtml", ".html", ".htm"))]
        else:  # odt/ods/odp
            targets = ["content.xml"]
        for name in targets:
            if name in names:
                out.append(f"--- {name} ---\n{xml_text(z.read(name))}")
    return "\n\n".join(out)


def image_info(data: bytes, kind: str) -> str:
    w = h = None
    try:
        if kind == "png":
            w, h = struct.unpack(">II", data[16:24])
        elif kind == "gif":
            w, h = struct.unpack("<HH", data[6:10])
        elif kind == "bmp":
            w, h = struct.unpack("<ii", data[18:26])
        elif kind == "jpeg":
            i = 2
            while i < len(data) - 9:
                if data[i] != 0xFF:
                    i += 1; continue
                marker = data[i + 1]
                if marker in range(0xC0, 0xD0) and marker not in (0xC4, 0xC8, 0xCC):
                    h, w = struct.unpack(">HH", data[i + 5:i + 9]); break
                i += 2 + struct.unpack(">H", data[i + 2:i + 4])[0]
        elif kind == "webp" and data[12:16] == b"VP8X":
            w = 1 + int.from_bytes(data[24:27], "little")
            h = 1 + int.from_bytes(data[27:30], "little")
    except (struct.error, IndexError):
        pass
    dims = f"{w}x{h}" if w and h else "unknown size"
    return (f"[image {kind} {dims}, {len(data)} bytes]\n"
            "No embedded text. OCR it: tesseract <file> stdout -l eng+hin\n"
            "or use a vision model / crop+upscale the region you need.")


def strings(data: bytes, limit=200) -> str:
    found = re.findall(rb"[\x20-\x7e]{4,}", data)
    return "\n".join(s.decode() for s in found[:limit])


def run_ocr(path: Path) -> str:
    try:
        r = subprocess.run(["tesseract", str(path), "stdout", "-l", "eng+hin"],
                           capture_output=True, text=True, timeout=120)
        return r.stdout.strip() or f"[ocr empty: {r.stderr.strip()[:200]}]"
    except FileNotFoundError:
        return "[tesseract not installed: apt/brew install tesseract, or use vision]"
    except subprocess.TimeoutExpired:
        return "[ocr timed out]"


def extract(path: Path, ocr: bool) -> tuple[str, str, int]:
    data = path.read_bytes()
    kind, ext = sniff(data), path.suffix.lower()
    if kind == "pdf" or ext == ".pdf":
        text = pdf_text(data)
        if text.strip().split("\n", 1)[-1].strip():
            return "pdf", text, 0
        hint = ("[pdf has no text layer — scanned. Render+OCR: "
                "ocrmypdf in.pdf out.pdf, or pdftoppm -png -r 300 in.pdf p "
                "then tesseract p-1.png stdout -l eng+hin]")
        return "pdf", hint, 3
    if kind in ("png", "jpeg", "gif", "webp", "bmp"):
        if ocr:
            return kind, run_ocr(path), 0
        return kind, image_info(data, kind), 3
    if kind == "zip" and ext in ZIP_DOC:
        return ext[1:], zip_doc_text(path, ext), 0
    if kind == "zip":
        with zipfile.ZipFile(path) as z:
            listing = "\n".join(f"{i.filename}  {i.file_size}B"
                                for i in z.infolist())
        return "zip", "[archive contents — extract only what you need]\n" + listing, 0
    if kind in ("mp3", "mp4"):
        return kind, (f"[{kind} {len(data)} bytes] Transcribe: ffprobe for "
                      "metadata, whisper/faster-whisper for text; video: "
                      "subtitles track first, then keyframes+OCR."), 3
    if kind == "text" or ext in TEXT_EXT:
        text = decode_text(data)
        if ext in (".html", ".htm"):
            text = html.unescape(re.sub(r"<(script|style)[^>]*>.*?</\1>", " ",
                                         text, flags=re.S | re.I))
            text = re.sub(r"<[^>]+>", "\n", text)
            text = re.sub(r"\n{3,}", "\n\n", text).strip()
        if ext == ".csv":
            rows = list(csv.reader(io.StringIO(text)))
            text = f"[csv {len(rows)} rows]\n" + text
        return "text", text, 0
    return kind, f"[binary/unknown, {len(data)} bytes — strings:]\n{strings(data)}", 3


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file")
    ap.add_argument("--format", choices=("markdown", "json", "text"),
                    default="markdown")
    ap.add_argument("--max-chars", type=int, default=20000)
    ap.add_argument("--ocr", action="store_true",
                    help="run tesseract on images if installed")
    a = ap.parse_args()
    path = Path(a.file)
    if not path.is_file():
        print(f"not found: {path}", file=sys.stderr); return 2
    kind, text, code = extract(path, a.ocr)
    truncated = len(text) > a.max_chars
    text = text[:a.max_chars]
    if a.format == "json":
        print(json.dumps({"file": str(path), "kind": kind,
                          "bytes": path.stat().st_size,
                          "truncated": truncated, "text": text},
                         ensure_ascii=False, indent=2))
    elif a.format == "markdown":
        print(f"# {path.name} ({kind}, {path.stat().st_size} bytes)\n\n{text}")
        if truncated:
            print(f"\n[truncated at {a.max_chars} chars — raise --max-chars or chunk]")
    else:
        print(text)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
