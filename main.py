"""News-image entry for make.fun (Python 3.13, standard library only).

The entry image is the entry.png beside this file. The program copies it to
/output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png outside the grader).

Run it locally with:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py

The gate takes a whole PNG or JPEG of at most 1 MiB and 1024 by 1024 pixels,
and the judge sees exactly the bytes copied. This program prints a warning to
stderr when entry.png is past a limit, so a local run shows it before you
submit; it copies the file either way.
"""

import os
import shutil
import struct
import sys

MAX_BYTES = 1048576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024


def picture_size(path):
    """Width and height in pixels from a PNG IHDR or a JPEG frame header."""
    with open(path, "rb") as f:
        # Read enough to reach the JPEG frame header, which sits past the
        # APP segments and tables (usually within the first tens of KB).
        head = f.read(1 << 20)
    if len(head) >= 24 and head[:8] == b"\x89PNG\r\n\x1a\n" and head[12:16] == b"IHDR":
        width, height = struct.unpack(">II", head[16:24])
        return width, height
    if len(head) >= 3 and head[0] == 0xFF and head[1] == 0xD8 and head[2] == 0xFF:
        at = 2
        while at + 9 <= len(head) and head[at] == 0xFF:
            marker = head[at + 1]
            if marker == 0xFF:
                at += 1
            elif marker == 0x01 or 0xD0 <= marker <= 0xD8:
                at += 2
            elif 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
                height = (head[at + 5] << 8) | head[at + 6]
                width = (head[at + 7] << 8) | head[at + 8]
                return width, height
            elif marker == 0xD9 or marker == 0xDA:
                return None
            else:
                at += 2 + ((head[at + 2] << 8) | head[at + 3])
    return None


def picture_refusals(path):
    """Each gate limit the picture is past, one line each."""
    size = os.path.getsize(path)
    dims = picture_size(path)
    found = []
    if size > MAX_BYTES:
        found.append(
            "picture cap: entry.png is {:,} bytes (max {:,})".format(size, MAX_BYTES)
        )
    if dims is None:
        found.append(
            "picture: entry.png is neither a PNG nor a JPEG whose size can be read"
        )
    elif dims[0] > MAX_WIDTH or dims[1] > MAX_HEIGHT:
        found.append(
            "picture cap: entry.png is {}x{} pixels (max {}x{})".format(
                dims[0], dims[1], MAX_WIDTH, MAX_HEIGHT
            )
        )
    return found


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    # Deterministic by construction: the same source bytes are copied on every
    # run, so two runs write identical files.
    with open(src, "rb") as f:
        src_bytes = f.read()
    with open(dst, "rb") as f:
        dst_bytes = f.read()
    if src_bytes != dst_bytes:
        print("main.py: copy mismatch: output differs from entry.png", file=sys.stderr)
        return 1
    refusals = picture_refusals(src)
    if refusals:
        print("main.py: copied entry.png, but the gate refuses it:", file=sys.stderr)
        for line in refusals:
            print("  " + line, file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
