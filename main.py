#!/usr/bin/env python3
"""Rapid BTC Call Sprint: one line calling where Bitcoin goes next.

Writes the entry line to /output/entry.txt, then re-reads the written
file and proves it is byte-identical to the intended bytes (content,
sha256, and 0644 mode) before reporting success.

The line: Bitcoin holds $44k into Sunday's close -- the flush cleared
the longs and shorts pay funding to stay short, so the next leg runs
$46k, not lower. Grounded on the live price at build time (Sat 5 Dec
2026 ~07:57 WIB): Hyperliquid mid $44,418.50, CoinGecko $44,490, after
the drop below $46,000 (down 13% in a day, 19% in a week).
Stdlib only. Deterministic: two runs produce byte-identical output.
"""

import hashlib
import os
import stat
import tempfile

ENTRY = (
    "Bitcoin holds $44k into Sunday's close \u2014 the flush cleared "
    "the longs and shorts pay funding to stay short, so the next leg "
    "runs $46k, not lower."
)

OUTPUT_DIR = "/output"
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "entry.txt")


def write_entry_atomic(data: bytes) -> str:
    """Write data to OUTPUT_PATH atomically and return its sha256 digest.

    The temp file is written, flushed and fsynced, then chmodded 0644
    before the atomic os.replace. mkstemp creates the temp file 0600,
    which the grader (a different user) could not read, so the chmod
    must happen before the replace. On any failure the temp file is
    removed and the exception propagates, leaving no partial output.
    """
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(dir=OUTPUT_DIR, prefix=".entry-")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        # The grader reads entry.txt as another user: 0600 from mkstemp
        # would be unreadable. Make it world-readable before replacing.
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, OUTPUT_PATH)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise
    return hashlib.sha256(data).hexdigest()


def verify_output(data: bytes, digest: str) -> None:
    """Re-read OUTPUT_PATH and prove it matches the intended bytes.

    Checks, in order: the bytes are identical, the sha256 of what is
    on disk matches the digest of what was written, and the file mode
    is 0644 so the grader can read it. Any mismatch raises.
    """
    with open(OUTPUT_PATH, "rb") as f:
        written = f.read()
    if written != data:
        raise AssertionError(
            "read-back mismatch: entry.txt differs from intended bytes")
    if hashlib.sha256(written).hexdigest() != digest:
        raise AssertionError(
            "read-back mismatch: sha256 of entry.txt differs from written digest")
    mode = stat.S_IMODE(os.stat(OUTPUT_PATH).st_mode)
    if mode != 0o644:
        raise AssertionError(
            "entry.txt mode is %o, expected 0644" % mode)


def main() -> None:
    text = ENTRY
    assert 1 <= len(text) <= 160, "entry must be 1-160 characters"
    data = text.encode("utf-8")
    digest = write_entry_atomic(data)
    verify_output(data, digest)
    print("wrote %s (%d chars, %d bytes, sha256 %s)"
          % (OUTPUT_PATH, len(text), len(data), digest))


if __name__ == "__main__":
    main()
