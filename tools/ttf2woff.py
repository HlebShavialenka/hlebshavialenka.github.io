#!/usr/bin/env python3
"""Packs a TTF into WOFF 1.0 without changing the font (each table is only zlib-compressed).

    python3 tools/ttf2woff.py in.ttf out.woff
"""
import struct
import sys
import zlib


def convert(src, dst):
    data = open(src, "rb").read()
    flavor, count = struct.unpack(">IH", data[:6])
    tables = []
    for i in range(count):
        tag, checksum, offset, length = struct.unpack(">4sIII", data[12 + i * 16:28 + i * 16])
        raw = data[offset:offset + length]
        packed = zlib.compress(raw, 9)
        tables.append((tag, checksum, raw, packed if len(packed) < len(raw) else raw))
    offset = 44 + 20 * count
    directory, body = b"", b""
    for tag, checksum, raw, packed in tables:
        directory += struct.pack(">4sIIII", tag, offset, len(packed), len(raw), checksum)
        padded = packed + b"\0" * (-len(packed) % 4)
        body += padded
        offset += len(padded)
    sfnt = 12 + 16 * count + sum((len(t[2]) + 3) & ~3 for t in tables)
    header = struct.pack(">4sIIHHIHHIIIII", b"wOFF", flavor, offset, count, 0, sfnt, 1, 0, 0, 0, 0, 0, 0)
    open(dst, "wb").write(header + directory + body)


if __name__ == "__main__":
    convert(sys.argv[1], sys.argv[2])
