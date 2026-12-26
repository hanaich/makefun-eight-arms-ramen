#!/usr/bin/env python3
"""Eight Arms, One Ramen Pot — copy the bundled entry.png to /output.

Validates the image against the competition gate before copying:
whole PNG, exactly 1024x1024, at most 1 MiB.
"""
import shutil
import struct
import sys
from pathlib import Path

MAX_BYTES = 1_048_576
EXPECTED = (1024, 1024)
PNG_SIG = b"\x89PNG\r\n\x1a\n"


def validate(data: bytes) -> None:
    if len(data) > MAX_BYTES:
        raise SystemExit(f"entry.png too large: {len(data)} > {MAX_BYTES}")
    if not data.startswith(PNG_SIG):
        raise SystemExit("entry.png: bad PNG signature")
    # IHDR is the first chunk: length(4) type(4) width(4) height(4)
    if data[12:16] != b"IHDR":
        raise SystemExit("entry.png: missing IHDR")
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != EXPECTED:
        raise SystemExit(f"entry.png: {width}x{height}, expected 1024x1024")
    if b"IEND" not in data[-32:]:
        raise SystemExit("entry.png: missing IEND (truncated)")


def main() -> int:
    src = Path(__file__).resolve().parent / "entry.png"
    data = src.read_bytes()
    validate(data)
    out_dir = Path("/output")
    try:
        out_dir.mkdir(parents=True, exist_ok=True)
    except OSError:
        out_dir = Path.cwd() / "output"
        out_dir.mkdir(parents=True, exist_ok=True)
    dst = out_dir / "entry.png"
    shutil.copyfile(src, dst)
    if dst.read_bytes() != data:
        raise SystemExit("copy mismatch: output is not byte-identical")
    print(f"wrote {dst} ({len(data)} bytes, 1024x1024)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
