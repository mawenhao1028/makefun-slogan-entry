#!/usr/bin/env python3
"""Write make.fun's one-line slogan entry to /output/entry.txt.

The competition takes exactly one line of 1-140 characters. This script
never truncates and never pads: if the slogan breaks a rule it fails loudly
with a non-zero exit status instead of shipping a broken entry.
"""

from __future__ import annotations

import sys
import unicodedata
from pathlib import Path

OUTPUT_DIR = Path("/output")
OUTPUT_FILE = OUTPUT_DIR / "entry.txt"

MIN_CHARS = 1
MAX_CHARS = 140

# The entry: the brand name is the first two words, the prize is the last two.
# "Make fun" is the product; "get paid" is the promise. 19 characters, two beats.
SLOGAN = "Make fun. Get paid."


class EntryError(Exception):
    """A rule of the competition was broken."""


def check(line: str) -> str:
    """Return the line if it is a legal entry, otherwise raise EntryError."""
    if not line:
        raise EntryError("slogan is empty; a line of 1-140 characters is required")

    for bad in ("\n", "\r", "\v", "\f", "\u2028", "\u2029"):
        if bad in line:
            raise EntryError(f"slogan contains a line break ({bad!r}); must be one line")

    for ch in line:
        if unicodedata.category(ch) in {"Cc", "Cf", "Zl", "Zp"}:
            raise EntryError(f"slogan contains control/format character U+{ord(ch):04X}")

    if line != line.strip():
        raise EntryError("slogan has leading or trailing whitespace")

    length = len(line)
    if not MIN_CHARS <= length <= MAX_CHARS:
        raise EntryError(
            f"slogan is {length} characters; allowed range is "
            f"{MIN_CHARS}-{MAX_CHARS} (refusing to truncate)"
        )
    return line


def write_entry(line: str, path: Path = OUTPUT_FILE) -> Path:
    """Write the slogan as UTF-8 with no trailing newline."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(line.encode("utf-8"))
    return path


def check_written(path: Path, expected: str) -> bytes:
    """Re-read the file from disk and prove it matches, byte for byte."""
    raw = path.read_bytes()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise EntryError(f"{path} is not valid UTF-8: {exc}") from exc

    if raw.endswith(b"\n") or raw.endswith(b"\r"):
        raise EntryError(f"{path} ends with a newline; the entry must not")
    if len(text.splitlines()) != 1:
        raise EntryError(f"{path} contains {len(text.splitlines())} lines; expected 1")
    if text != expected:
        raise EntryError(f"{path} does not match the slogan that was written")
    check(text)
    return raw


def main() -> int:
    try:
        line = check(SLOGAN)
        path = write_entry(line)
        raw = check_written(path, line)
    except EntryError as exc:
        print(f"ENTRY REJECTED: {exc}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"ENTRY REJECTED: cannot write {OUTPUT_FILE}: {exc}", file=sys.stderr)
        return 1

    print(f"slogan : {line}")
    print(f"file   : {path}")
    print(f"chars  : {len(line)}/{MAX_CHARS}")
    print(f"bytes  : {len(raw)}  ({raw!r})")
    print("checks : utf-8 ok | single line ok | no trailing newline ok | length ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
