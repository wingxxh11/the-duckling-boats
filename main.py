"""Copy artwork.png (beside this script) to /output/entry.png after validating it as a PNG."""

import os
import struct
import sys
from pathlib import Path

MAX_FILE_SIZE = 1048576
MAX_DIMENSION = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
OUTPUT_PATH = Path("/output/entry.png")


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    sys.exit(1)


def source_path():
    return Path(__file__).resolve().parent / "artwork.png"


def check_source_exists(path):
    if not path.is_file():
        fail(f"source file not found: {path}")


def check_source_size(path):
    size = path.stat().st_size
    if size > MAX_FILE_SIZE:
        fail(f"source file size {size} exceeds maximum {MAX_FILE_SIZE}")


def check_png_signature(data):
    if len(data) < 8 or data[:8] != PNG_SIGNATURE:
        fail("source is not a PNG (bad signature)")


def parse_ihdr(data):
    if len(data) < 8 + 8 + 13:
        fail("source is truncated (no IHDR chunk)")
    length = struct.unpack(">I", data[8:12])[0]
    chunk_type = data[12:16]
    if chunk_type != b"IHDR":
        fail("first chunk is not IHDR")
    if length != 13:
        fail(f"IHDR chunk length is {length}, expected 13")
    width, height = struct.unpack(">II", data[16:24])
    for name, value in (("width", width), ("height", height)):
        if not 1 <= value <= MAX_DIMENSION:
            fail(f"{name} {value} is outside 1..{MAX_DIMENSION}")
    return width, height


def main():
    src = source_path()
    check_source_exists(src)
    check_source_size(src)
    data = src.read_bytes()
    check_png_signature(data)
    width, height = parse_ihdr(data)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = OUTPUT_PATH.with_suffix(".tmp")
    with open(tmp_path, "wb") as f:
        f.write(data)
    out_size = os.path.getsize(tmp_path)
    if out_size != len(data):
        fail(f"written size {out_size} != source size {len(data)}")
    os.replace(tmp_path, str(OUTPUT_PATH))
    print(f"{OUTPUT_PATH}: {width}x{height}, {len(data)} bytes")


if __name__ == "__main__":
    main()
