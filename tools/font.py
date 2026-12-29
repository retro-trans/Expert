"""Fusion Pixel proportional Latin. See fusion/OFL.txt and import_fusion.py."""

import json
import struct
from pathlib import Path

FACES = {
    size: json.loads((Path(__file__).parent / "fusion" / f"latin-{size}.json").read_text())
    for size in (10, 12)
}


def glyph(c, size=12):
    # Curly braces are translation tokens for controller buttons, never text.
    if c in "{}":
        rows = ("1c22414141221c" if c == "{" else "41221408142241")
        return [v << ((size - 7) // 2) for v in bytes.fromhex(rows)] + [0]
    return FACES[size][c]


def width(s, size=12, tracking=0):
    return sum(len(glyph(c, size)) + tracking for c in s)


def bitmap(s, size=12, tracking=0):
    from PIL import Image

    im = Image.new("L", (width(s, size, tracking), size))
    x = 0
    for c in s:
        for column in glyph(c, size):
            for y in range(size):
                if column >> y & 1:
                    im.putpixel((x, y), 255)
            x += 1
        x += tracking
    return im


def pack_font(chars):
    """95 descriptor words, a dictionary of 12-bit columns, then byte indices."""
    chars = sorted(set(chars) | {" "})
    assert all(32 <= ord(c) <= 126 for c in chars)
    columns = sorted({v for c in chars for v in glyph(c)})
    assert len(columns) <= 256 and max(columns) < 4096
    directory = bytearray(95 * 2)
    data = bytearray(struct.pack(f"<{len(columns)}H", *columns))
    for c in chars:
        pixels = glyph(c)
        assert 0 < len(pixels) < 16
        offset = len(directory) + len(data)
        word = (len(pixels) << 12) | offset
        struct.pack_into("<H", directory, 2 * (ord(c) - 32), word)
        data.extend(columns.index(v) for v in pixels)
    # Unused ASCII slots are safe blanks. Any new build includes its own repertoire.
    for i in range(0, len(directory), 2):
        if not directory[i + 1]:
            directory[i : i + 2] = directory[:2]
    return bytes(directory + data)
