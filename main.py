"""Entry program: hand in one square image of a flour-dusted robot baker.

Copies entry.jpg (1024x1024 JPEG, beside this file) to /output/entry.png,
the path the grader reads. The gate accepts a whole PNG or JPEG there.
Local check: MAKEFUN_OUTPUT_DIR=out python3 -P -s main.py
"""

import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


MAX_BYTES = 1_048_576  # 1 MiB gate cap
EXPECTED = (1024, 1024)


def jpeg_size(data: bytes) -> tuple[int, int]:
    """Read (width, height) from a JPEG's start-of-frame segment."""
    if data[:2] != b"\xff\xd8" or data[-2:] != b"\xff\xd9":
        raise ValueError("entry.jpg is not a whole JPEG (bad SOI/EOI markers)")
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            raise ValueError(f"corrupt JPEG segment at offset {i}")
        marker = data[i + 1]
        length = int.from_bytes(data[i + 2 : i + 4], "big")
        if marker in (0xC0, 0xC1, 0xC2):  # SOF0/1/2 carry the frame size
            height = int.from_bytes(data[i + 5 : i + 7], "big")
            width = int.from_bytes(data[i + 7 : i + 9], "big")
            return width, height
        i += 2 + length
    raise ValueError("no start-of-frame segment found in entry.jpg")


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.jpg")
    with open(source, "rb") as fh:
        data = fh.read()
    if len(data) > MAX_BYTES:
        raise ValueError(f"entry.jpg is {len(data)} bytes, over the 1 MiB cap")
    size = jpeg_size(data)
    if size != EXPECTED:
        raise ValueError(f"entry.jpg is {size[0]}x{size[1]}, expected 1024x1024")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    shutil.copyfile(source, target)
    print(f"wrote {target} ({len(data)} bytes, {size[0]}x{size[1]} JPEG)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
