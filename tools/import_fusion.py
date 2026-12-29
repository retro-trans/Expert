"""Regenerate the bundled Latin bitmaps from verified upstream BDF archives."""

import hashlib
import json
import sys
from pathlib import Path
from zipfile import ZipFile

DEST = Path(__file__).parent / "fusion"
TAG = "2026.11.10"
HASHES = {
    10: "3ec138be29a4f4ad5869d19360a28cf50f91484a75c282fc8883c0998b8b8c8d",
    12: "a578bd89ef70f7b17dd8208046de12e70925a4fbda7142242c03de6d8334a275",
}


def latin(stream, size):
    glyphs = {}
    for line in stream:
        if not line.startswith(b"ENCODING "):
            continue
        code = int(line.split()[1])
        if not 32 <= code <= 126:
            continue
        metrics = {}
        for field in stream:
            if field.strip() == b"BITMAP":
                break
            key, value = field.split(maxsplit=1)
            metrics[key] = list(map(int, value.split()))
        advance, _ = metrics[b"DWIDTH"]
        width, height, left, bottom = metrics[b"BBX"]
        top = size - 2 - bottom - height
        assert 0 <= top <= size - height and 0 <= left <= advance - width
        # Preserve the BDF origin, advance and two pixels below the baseline.
        columns = [0] * advance
        for y in range(top, top + height):
            row = bytes.fromhex(next(stream).decode("ascii"))
            for x in range(width):
                if row[x // 8] & (128 >> (x % 8)):
                    columns[left + x] |= 1 << y
        assert next(stream).strip() == b"ENDCHAR"
        assert any(columns) or code == 32
        glyphs[chr(code)] = columns
        if len(glyphs) == 95:
            return glyphs
    raise ValueError("Incomplete ASCII coverage")


def main(folder):
    DEST.mkdir(exist_ok=True)
    for size, expected in HASHES.items():
        archive = folder / f"fusion-pixel-font-{size}px-proportional-bdf-v{TAG}.zip"
        assert hashlib.sha256(archive.read_bytes()).hexdigest() == expected
        with ZipFile(archive) as z:
            for name in z.namelist():
                if name == "OFL.txt" or name.startswith("LICENSES/") and name.endswith(".txt"):
                    path = DEST / name
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(z.read(name))
            with z.open(f"fusion-pixel-{size}px-proportional-latin.bdf") as f:
                data = latin(f, size)
            (DEST / f"latin-{size}.json").write_text(
                "{\n" + ",\n".join(
                    f"  {json.dumps(c)}: {data[c]}" for c in sorted(data)
                ) + "\n}\n", encoding="ascii"
            )


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path("incoming"))
