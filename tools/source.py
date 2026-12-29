import hashlib
import re
import struct
from pathlib import Path

raw = Path("Expert (Japan) (Track 01).bin").read_bytes()
data = b"".join(raw[i + 24 : i + 2072] for i in range(0, len(raw), 2352))


def walk(r, name=""):
    l, n = struct.unpack_from("<I4xI", r, 2)
    d = data[l * 2048 : l * 2048 + n]
    i = 0
    while i < n:
        if not d[i]:
            i = (i // 2048 + 1) * 2048
            continue
        e = d[i : i + d[i]]
        i += len(e)
        if e[33] < 2:
            continue
        k = name + e[33 : 33 + e[32]].decode().split(";")[0]
        if e[25] & 2:
            yield from walk(e, k + "/")
        else:
            yield k, struct.unpack_from("<I4xI", e, 2)


fs = dict(walk(data[32924:32958]))


def read(k):
    l, n = fs[k]
    return data[l * 2048 : l * 2048 + n]


k = read("KUMA.BIN")
m = read("MURA.BIN")
e = read("SLPS_003.42")


def lines(d, a, b):
    for match in re.finditer(b"[^\\x00]+", d[a:b]):
        print(
            "%05x" % (a + match.start()),
            match[0].decode("cp932", "replace").rstrip()[:100],
        )


base = 0x800D8264
rows = []
for p in range(0x8D8, 0x1478C + 4, 4):
    v = struct.unpack_from("<I", k, p)[0] - base
    if k[p - 12 : p - 8] == b"\x10\0\x01\0" and 0x7D0 <= v < 0x14780:
        s = k[v : k.index(0, v)].decode("cp932")
        rows.append((p, v, s))


def extra_rows():
    for name, d, origin, ptrs in [
        ("SLPS_003.42", e, 0x8000F800, range(0xDB8, 0xFEC, 20)),
        (
            "MURA.BIN",
            m,
            base,
            list(range(0x2D3F0, 0x2D41C, 4)) + [0x2D42C, 0x2D440, 0x2D454],
        ),
    ]:
        for i, p in enumerate(ptrs):
            v = struct.unpack_from("<I", d, p)[0] - origin
            assert 0 <= v < len(d)
            src = d[v : d.index(0, v)]
            yield dict(
                file=name,
                id=i,
                pointer=p,
                offset=v,
                source=src.decode("cp932"),
                sha256=hashlib.sha256(src).hexdigest(),
            )


if __name__ == "__main__":
    import json
    import sys

    assert len(rows) == 1344
    scene = 0
    records = []
    for i, (p, v, s) in enumerate(rows):
        if i and p - rows[i - 1][0] != 20:
            scene += 1
        a, j, b = re.fullmatch(
            r"([0-9]{4}　)?([^\x00-\x7f\t]*\t?[^\x00-\x7f]*)(E\d　K\d{3})?", s
        ).groups()
        records.append(
            dict(
                id=i,
                scene=scene,
                pointer=p,
                offset=v,
                source=s,
                jp=j.strip(),
                prefix=a or "",
                suffix=b or "",
                sha256=hashlib.sha256(s.encode("cp932")).hexdigest(),
            )
        )
    extra = list(extra_rows())
    print(len(records), records[30], records[-1], len(extra), extra[0])
    if "--write" in sys.argv:
        Path("work/source").mkdir(exist_ok=True, parents=True)
        Path("work/source/rows.json").write_text(
            json.dumps(records, ensure_ascii=False, indent=1), "utf8"
        )
        Path("work/source/system.json").write_text(
            json.dumps(extra, ensure_ascii=False, indent=1), "utf8"
        )
