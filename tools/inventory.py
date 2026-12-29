"""Scan the supplied pressing and audit the built data track at the sector level."""

import hashlib
import io
import json
import re
import sys
from pathlib import Path

import vcdiff
from build import NAME, OUT, compile_text, rebuild, verify
from source import data, fs, raw, read
from tim import tims


def digest(d):
    return hashlib.sha256(d).hexdigest()


def scan():
    assets = []
    for name, (l, n) in fs.items():
        d = read(name)
        entry = dict(file=name, lba=l, size=n, sha256_form1_view=digest(d))
        if name.endswith((".ALL", ".TIM")):
            entry["textures"] = [
                dict(offset=a, mode=mode, xy=[x, y], wh=list(im.size))
                for a, b, mode, x, y, z, pal, im in tims(d)
            ]
        if name.endswith(".STR"):
            entry["sha256_raw"] = digest(raw[l * 2352 : (l + n // 2048) * 2352])
        assets.append(entry)
    tracks = {
        a.name: digest(a.read_bytes())
        for a in sorted(Path(".").glob("Expert (Japan)*.*"))
    }
    print(
        len(assets),
        "files",
        sum(len(a.get("textures", [])) for a in assets),
        "nonempty TIMs",
        len(tracks),
        "inputs",
        assets[0],
    )
    if "--write" in sys.argv:
        Path("docs/disc.json").write_text(
            json.dumps(
                {
                    "disc": "SLPS-00342",
                    "timestamps": data[33581:33597].decode(),
                    "tracks": tracks,
                    "files": assets,
                },
                indent=1,
            )
        )


def audit():
    target = (OUT / (NAME + ".bin")).read_bytes()
    files, proof = compile_text()
    from graphics import compile_images, manifest

    files.update(compile_images())
    expected, changes = rebuild(files)
    assert target == expected
    verify(target, files, proof)
    buf = io.BytesIO()
    vcdiff.apply(raw, (OUT / (NAME + ".xdelta")).read_bytes(), buf)
    assert buf.getvalue() == target
    assert digest(target) == json.loads(Path("docs/build.json").read_text())["target"]
    for a in re.findall(r'FILE "([^"]+)"', (OUT / (NAME + ".cue")).read_text()):
        assert (OUT / a).exists()
        if a.startswith("Expert (Japan)"):
            assert (OUT / a).read_bytes() == Path(a).read_bytes()
    print(
        "Verified",
        digest(target),
        len(changes),
        "sectors",
        len(proof),
        "pointers",
        len(manifest),
        "labels",
    )


if __name__ == "__main__":
    if "--audit" in sys.argv:
        audit()
    else:
        scan()
