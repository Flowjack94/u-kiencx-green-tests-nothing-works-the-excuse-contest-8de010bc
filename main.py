#!/usr/bin/env python3
"""Green Tests, Nothing Works — one-line excuse entry generator.

Writes the entry text to the output directory (MAKEFUN_OUTPUT_DIR, default
/output) after validating it against the competition gate: exactly one line,
1-140 characters, valid UTF-8, no control characters, no leading/trailing
whitespace. Never writes into the repository directory: the grader runs this
program with the repo mounted read-only.
"""

import hashlib
import os
import sys

ENTRY = (
    "All 412 tests green. App still crashes on login. "
    "It mocks the database, the network \u2014 and since Tuesday, "
    "reality, per ticket #4821."
)

MAX_CHARS = 140


def validate(text: str) -> None:
    """Raise ValueError if the entry breaks any gate rule."""
    if not text:
        raise ValueError("entry is blank")
    if text != text.strip():
        raise ValueError("entry has leading or trailing whitespace")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    if len(text) > MAX_CHARS:
        raise ValueError(f"entry is {len(text)} chars, over the {MAX_CHARS} limit")
    for ch in text:
        if ord(ch) < 0x20 and ch != "\t":
            raise ValueError(f"entry contains control character U+{ord(ch):04X}")
    # Reject invisible characters that would change the entry without
    # changing what a reader sees: BOM, non-breaking space, zero-width
    # space, and other format characters.
    for ch in text:
        if ch in ("\ufeff", "\u00a0", "\u200b", "\u200c", "\u200d", "\u2060"):
            raise ValueError(f"entry contains invisible character U+{ord(ch):04X}")


def main() -> int:
    validate(ENTRY)
    data = ENTRY.encode("utf-8")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    with open(out_path, "wb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    # Read-back verification: the file on disk must be byte-identical to the
    # validated entry — no BOM, no trailing newline, no encoding drift.
    with open(out_path, "rb") as f:
        on_disk = f.read()
    if on_disk.startswith(b"\xef\xbb\xbf"):
        raise ValueError("output starts with a UTF-8 BOM")
    if on_disk != data:
        raise ValueError("read-back mismatch: file on disk differs from entry")
    digest = hashlib.sha256(on_disk).hexdigest()
    print(f"chars: {len(ENTRY)}")
    print(f"bytes: {len(data)}")
    print(f"sha256: {digest}")
    print(f"wrote: {out_path} (read-back verified)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
