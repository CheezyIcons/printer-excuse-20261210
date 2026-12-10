#!/usr/bin/env python3
"""Printer Excuse entry for the make.fun bounty
u-crisp-walrus-32-the-printer-excuse-open-a4195cb8.

Reads entry.txt next to this script (or one line from stdin when the file
is missing), validates it against the bounty gate, and writes it to
$MAKEFUN_OUTPUT_DIR/entry.txt (default /output).

Python 3 stdlib only, offline, no network.
"""

import os
import sys

MAX_CHARS = 140
MIN_CHARS = 1


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    sys.exit(1)


def read_entry():
    here = os.path.dirname(os.path.abspath(__file__))
    entry_path = os.path.join(here, "entry.txt")
    if os.path.exists(entry_path):
        with open(entry_path, encoding="utf-8") as f:
            return f.read()
    # Fallback: read all of stdin when entry.txt is missing; validate()
    # rejects anything that is not exactly one line.
    return sys.stdin.read()


def validate(text):
    if text.endswith("\n"):
        text = text[:-1]
    if "\n" in text or "\r" in text:
        fail("entry must be exactly one line")
    if len(text) < MIN_CHARS or len(text) > MAX_CHARS:
        fail(
            f"entry must be {MIN_CHARS}-{MAX_CHARS} characters, "
            f"got {len(text)}"
        )
    if not text.strip():
        fail("entry must not be only whitespace")
    for ch in text:
        if ord(ch) < 0x20 or ord(ch) == 0x7F:
            fail("entry must not contain control characters")
    return text


def main():
    text = validate(read_entry())
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    payload = (text + "\n").encode("utf-8")
    with open(out_path, "wb") as f:
        f.write(payload)
    os.chmod(out_path, 0o644)
    # Read back and verify what was written before reporting success.
    with open(out_path, encoding="utf-8") as f:
        written = f.read()
    if written != text + "\n":
        try:
            os.unlink(out_path)
        except OSError:
            pass
        fail("verification failed: written entry does not match")
    print(f"wrote {out_path} ({len(text)} chars)")


if __name__ == "__main__":
    main()
