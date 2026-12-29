"""Build the English Track 01, leaving the source CUE and audio alone."""

import hashlib
import io
import json
import struct
import sys
from pathlib import Path

import vcdiff
from cdsector import make_form1
from font import width
from renderer import install
from source import base, fs, raw, read, rows

VERSION = "0.1.3"
SRC = "0862a573cd43a61d83024027b1f36d9ef240ab64e5e6ed3a7d2a7192b75f84f7"
OUT = Path("work/output")
NAME = "Expert (English) v" + VERSION


def load(*names):
    result = {}
    paths = [Path("work/translation/en/" + n + ".txt") for n in names]
    if not any(p.exists() for p in paths):
        saved = json.loads(Path("work/translation/en/records.en.json").read_text())
        resource = {"card": EXE, "places": M}.get(names[0], K)
        for r in saved:
            if r["file"] != resource:
                continue
            d = read(resource)
            addr = struct.unpack_from("<I", d, r["ptr"])[0] - (
                0x8000F800 if resource == EXE else base
            )
            assert (
                hashlib.sha256(d[addr : d.index(0, addr)]).hexdigest()
                == r["fingerprint"]
            )
            idx = r["id"]
            if resource == M:
                idx = [0x26C8, *range(0x26D8, 0x2718, 12)].index(addr)
            result[idx] = r["en"]
        return result
    for name in names:
        for line in (
            Path("work/translation/en/" + name + ".txt").read_text("utf8").splitlines()
        ):
            i, _, s = line.partition(" ")
            assert int(i) not in result
            result[int(i)] = s.rstrip()
    return result


def encode(s):
    return bytes(ord(c) | 128 for c in s)


def pools(d, areas):
    for a, b in areas:
        d[a:b] = bytes(b - a)
    seen = {}

    def alloc(blob):
        if blob not in seen:
            n = len(blob)
            _, j = min((b - a - n, i) for i, (a, b) in enumerate(areas) if b - a >= n)
            a, b = areas[j]
            d[a : a + n] = blob
            areas[j] = [a + n, b]
            seen[blob] = a
        return seen[blob]

    return alloc


EXE = "SLPS_003.42"
K = "KUMA.BIN"
M = "MURA.BIN"


def compile_text():
    assert hashlib.sha256(raw).hexdigest() == SRC
    rec = json.loads(Path("work/source/rows.json").read_text("utf8"))
    assert len(rec) == len(rows) == 1344
    en = load("ui", "opening", "middle", "endings")
    assert set(en) == set(range(len(rows)))
    files = {name: bytearray(read(name)) for name in [EXE, K, M]}
    ex, ku, mu = files.values()
    # The field menu indexes the SUB.TIM alphabet directly. Keep the original
    # pointer, one full and one half space for centering, and the FF sentinel.
    grenade = 0x80103798 - base
    old = bytes.fromhex("1d 07 03 1b 06 11 00 0d 03 04 ff")
    assert mu[grenade : grenade + len(old)] == old
    label = bytes([27, 29, *(ord(c) - 65 for c in "GRENADE"), 255])
    mu[grenade : grenade + len(label)] = label
    proof = []

    def add(
        name,
        i,
        p,
        addr,
        origin,
        s,
        src,
        prefix="",
        suffix="",
        limit=256,
        category="dialogue",
    ):
        assert width(s) <= limit, (i, s, width(s))
        struct.pack_into("<I", files[name], p, addr + origin)
        proof.append(
            dict(
                file=name,
                id=i,
                ptr=p,
                offset=addr,
                origin=origin,
                px=width(s),
                limit=limit,
                en=s,
                category=category,
                fingerprint=hashlib.sha256(src.encode("cp932")).hexdigest(),
                lead=prefix,
                tail=suffix.encode("cp932").hex(),
            )
        )

    regions = [
        (v, p - 16)
        for i, (p, v, s) in enumerate(rows)
        if i >= 30 and p - rows[i - 1][0] != 20
    ]
    regions.extend([(0x7D0, 0x8C8), (0xA04, 0xCB0)])
    alloc = pools(ku, regions.copy())
    for i in sorted(range(len(rows)), key=lambda i: -len(en[i])):
        p, v, src = rows[i]
        r = rec[i]
        assert (r["id"], r["source"], r["offset"], r["pointer"]) == (i, src, v, p)
        assert r["sha256"] == hashlib.sha256(src.encode("cp932")).hexdigest()
        assert (
            src.removeprefix(r["prefix"]).removesuffix(r["suffix"]).strip() == r["jp"]
        )
        if i >= 30:
            assert bool(r["prefix"]) == (i == 30 or bool(rec[i - 1]["suffix"]))
            assert (not r["prefix"] or src.startswith(r["prefix"])) and src.endswith(
                r["suffix"]
            )
        s = en[i]
        assert bool(s) == bool(r["jp"])
        pre = r["prefix"]
        tail = r["suffix"] + ("\t" if "\t" in src else "")
        blob = pre.encode("cp932") + encode(s) + tail.encode("cp932") + b"\0"
        addr = alloc(blob)
        add(
            K,
            i,
            p,
            addr,
            base,
            s,
            src,
            pre,
            tail,
            category="dialogue" if i >= 30 else "menu",
        )
    for name, d, origin, ptrs, areas, tt, limit in [
        (
            EXE,
            ex,
            0x8000F800,
            list(range(0xDB8, 0xFEC, 20)),
            [(0xA3C, 0xCA0), (0x8438, 0x8498)],
            "card",
            240,
        ),
        (
            M,
            mu,
            base,
            list(range(0x2D3F0, 0x2D41C, 4)) + [0x2D42C, 0x2D440, 0x2D454],
            [(0x26C8, 0x271D)],
            "places",
            96,
        ),
    ]:
        strings = load(tt)
        alloc = pools(d, areas)
        for i, p in enumerate(ptrs):
            off = struct.unpack_from("<I", read(name), p)[0] - origin
            src = read(name)[off:].split(b"\0")[0].decode("cp932")
            idx = i if name == EXE else [0x26C8, *range(0x26D8, 0x2718, 12)].index(off)
            s = strings[idx]
            addr = alloc(bytes([(width(s) + 15) // 16]) + encode(s) + b"\0") + 1
            add(name, i, p, addr, origin, s, src, limit=limit, category=tt)
    install(ex, ku, set("".join(r["en"] for r in proof)))
    return files, proof


def rebuild(files):
    target = bytearray(raw)
    sectors = []
    for name, d in files.items():
        l, n = fs[name]
        assert len(d) == n
        for j in range(0, n, 2048):
            block = l + j // 2048
            a = block * 2352
            sector = raw[a : a + 2352]
            chunk = d[j : j + 2048]
            if sector[18] & 32:
                raise ValueError(name)
            out = make_form1(
                block, sector[16:20], chunk + sector[24 + len(chunk) : 2072]
            )
            if out != sector:
                assert make_form1(block, sector[16:20], sector[24:2072]) == sector
                target[a : a + 2352] = out
                sectors.append(block)
    return bytes(target), sectors


def verify(target, files, proof):
    buf = {}
    for name, d in files.items():
        l, n = fs[name]
        buf[name] = b"".join(
            target[a + 24 : a + 2072]
            for a in range(l * 2352, (l + (n + 2047) // 2048) * 2352, 2352)
        )[:n]
        assert buf[name] == d, name
    for r in proof:
        d = buf[r["file"]]
        a = struct.unpack_from("<I", d, r["ptr"])[0] - r["origin"]
        assert a == r["offset"] and 0 <= a < len(d)
        blob = d[a : d.index(0, a)]
        lead = r["lead"].encode("cp932")
        tail = bytes.fromhex(r["tail"])
        assert blob.startswith(lead) and blob.endswith(tail)
        text = bytes(c - 128 for c in blob[len(lead) : len(blob) - len(tail)]).decode(
            "ascii"
        )
        assert text == r["en"] and width(text) <= r["limit"]


def main():
    files, proof = compile_text()
    if "--text-only" not in sys.argv:
        from graphics import compile_images, manifest

        files.update(compile_images())
    print("Longest", max(proof, key=lambda r: r["px"]))
    print("Sample", next(r for r in proof if r["file"] == K and r["id"] == 30))
    assert rebuild({n: read(n) for n in files}) == (raw, [])
    target, sectors = rebuild(files)
    verify(target, files, proof)
    delta = vcdiff.make(raw, target)
    applied = io.BytesIO()
    vcdiff.apply(raw, delta, applied)
    assert applied.getvalue() == target
    print(
        len(proof),
        "entries",
        len(sectors),
        "sectors",
        len(delta),
        "patch bytes",
        hashlib.sha256(target).hexdigest(),
    )
    if "--write" not in sys.argv:
        return
    if "--text-only" in sys.argv:
        raise ValueError("Text-only builds are for dry runs")
    OUT.mkdir(exist_ok=True, parents=True)
    Path("work/ui").mkdir(exist_ok=True, parents=True)
    Path("work/ui/atlas.json").write_text(json.dumps(manifest, indent=1))
    (OUT / (NAME + ".bin")).write_bytes(target)
    (OUT / (NAME + ".xdelta")).write_bytes(delta)
    import shutil

    license_dir = Path(__file__).parent / "fusion"
    shutil.copyfile(license_dir / "OFL.txt", OUT / "Fusion-Pixel-OFL.txt")
    shutil.copytree(license_dir / "LICENSES", OUT / "LICENSES", dirs_exist_ok=True)
    cue = (
        Path("Expert (Japan).cue")
        .read_bytes()
        .replace(b"Expert (Japan) (Track 01).bin", (NAME + ".bin").encode())
    )
    for t in range(2, 22):
        track = Path(f"Expert (Japan) (Track {t:02d}).bin")
        if not (OUT / track).exists():
            shutil.copyfile(track, OUT / track)
        assert (OUT / track).read_bytes() == track.read_bytes()
    (OUT / (NAME + ".cue")).write_bytes(cue)
    Path("work/source/check.json").write_text(
        json.dumps(sorted(proof, key=lambda r: (r["file"], r["id"])), indent=1), "utf8"
    )
    Path("docs/build.json").write_text(
        json.dumps(
            dict(
                version=VERSION,
                source=SRC,
                target=hashlib.sha256(target).hexdigest(),
                patch=hashlib.sha256(delta).hexdigest(),
                files=list(files),
                sectors=sectors,
                records=len(proof),
            ),
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
