#!/usr/bin/env python3
"""Rapid BTC Call Sprint: one line calling where Bitcoin goes next.

Publishes the entry line to /output/entry.txt, then proves the file on
disk is exactly the intended bytes (content, sha256, and 0644 mode)
before reporting success.

The call: Bitcoin holds $44k into Sunday's close -- the flush cleared
the longs and shorts pay funding to stay short, so the next leg runs
$46k, not lower. Grounded on the live price at build time (Sat 5 Dec
2026 ~07:57 WIB): Hyperliquid mid $44,418.50, CoinGecko $44,490, after
the drop below $46,000 (down 13% in a day, 19% in a week).

One line, one sentence, 144 characters: a direction (holds, then up
through $46k), a level ($44k, then $46k), a timeframe (Sunday's close),
and a real signal (the flush cleared the longs; shorts pay funding).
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


def publish_entry(payload):
    """Atomically publish payload as OUTPUT_PATH; return its sha256.

    Writes to a temp file in the same directory, flushes and fsyncs,
    chmods it 0644, then renames it over the destination. The temp
    file starts 0600 (mkstemp), unreadable to the grader running as
    another user, so the chmod must happen before the rename. Any
    failure removes the temp file and propagates, leaving no partial
    output behind.
    """
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=OUTPUT_DIR, prefix=".entry-")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(tmp, 0o644)
        os.replace(tmp, OUTPUT_PATH)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    return hashlib.sha256(payload).hexdigest()


def confirm_entry(payload, digest):
    """Re-read OUTPUT_PATH and prove it is exactly the payload.

    Fails unless the bytes match, their sha256 matches the digest
    returned when the payload was published, and the file mode is
    0644 so the grader can read it.
    """
    with open(OUTPUT_PATH, "rb") as handle:
        on_disk = handle.read()
    if on_disk != payload:
        raise AssertionError("entry.txt differs from the intended bytes")
    if hashlib.sha256(on_disk).hexdigest() != digest:
        raise AssertionError("entry.txt sha256 differs from the published digest")
    if stat.S_IMODE(os.stat(OUTPUT_PATH).st_mode) != 0o644:
        raise AssertionError("entry.txt mode is not 0644")


def main():
    line = ENTRY
    if not 1 <= len(line) <= 160:
        raise ValueError("entry must be 1-160 characters, got %d" % len(line))
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")
    payload = line.encode("utf-8")
    digest = publish_entry(payload)
    confirm_entry(payload, digest)
    print("wrote %s (%d chars, %d bytes, sha256 %s)"
          % (OUTPUT_PATH, len(line), len(payload), digest))


if __name__ == "__main__":
    main()
