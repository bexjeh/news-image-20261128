"""Entry runner for news-image-20261128 (standard library only).

Copies the pre-built entry.png byte-for-byte into the directory named by
MAKEFUN_OUTPUT_DIR (or the current directory when it is unset), then
re-reads the copy and checks it: PNG magic bytes, exact size and SHA-256
must all match the values recorded when the image was built. The program
touches no network and writes the same bytes on every run.
"""

import hashlib
import os
import sys

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
EXPECTED_SHA256 = "f3dc3dd01af093209a836d33b6907fe231b8296238fd97d501c6fef2c19bfdb5"
EXPECTED_SIZE = 395417
SOURCE = "entry.png"


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    return 1


def check_bytes(data, label):
    """Check one blob of bytes against the recorded PNG facts."""
    if not data.startswith(PNG_MAGIC):
        return fail(f"{label} is not a PNG file")
    if len(data) != EXPECTED_SIZE:
        return fail(f"{label} size mismatch: {len(data)} != {EXPECTED_SIZE}")
    if hashlib.sha256(data).hexdigest() != EXPECTED_SHA256:
        return fail(f"{label} sha256 mismatch")
    return 0


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, SOURCE)
    with open(src, "rb") as fh:
        data = fh.read()
    rc = check_bytes(data, "entry.png")
    if rc:
        return rc
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "."
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    with open(dest, "wb") as fh:
        fh.write(data)
    with open(dest, "rb") as fh:
        written = fh.read()
    rc = check_bytes(written, "output entry.png")
    if rc:
        return rc
    print(f"wrote {dest} ({len(written)} bytes, sha256 {EXPECTED_SHA256})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
