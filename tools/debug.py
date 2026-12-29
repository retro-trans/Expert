"""Expert SLPS-00342. Inspect records, extract states and preview English pages."""

import json
import struct
import subprocess
import sys
from pathlib import Path

from build import NAME, OUT, K, encode
from source import base, e, extra_rows, rows

DUCK = Path("work/emulator/duck/duck.py").resolve()
PAGE = 0x800F9270
INK = 0x80017B70
PAD = 0x801AAB1C


def duck(*args):
    runner = "import os,sys,runpy;sys.path.insert(0,sys.argv.pop(1));import debugger;debugger.PORT=int(os.getenv('EXPERT_GDB_PORT','24681'));runpy.run_module('duck',run_name='__main__')"
    p = subprocess.run(
        [sys.executable, "-c", runner, str(DUCK.parent), *args],
        capture_output=True,
        text=True,
    )
    if p.returncode:
        raise RuntimeError(p.stdout + p.stderr)
    return json.loads(p.stdout)


def state(path):
    import zstandard

    a = Path(path).read_bytes()
    assert a[:8] == struct.pack("<4sI", b"DUCC", 109)
    mode, n, size, off = struct.unpack_from("<4I", a, 200)
    assert mode == 2
    data = zstandard.ZstdDecompressor().decompress(
        a[off : off + n], max_output_size=size
    )
    pos = data.index(e[0x1800:0x1900]) - 0x11000
    v = data.index(b"GPU-VRAM\x00\x02") + 10
    assert 0 <= pos and pos + 2097152 <= v
    return data[pos : pos + 2097152], data[v : v + 1048576]


def rd(a, n):
    return bytes.fromhex(duck("debug", "read", hex(a), str(n))["hex"])


def inspect(r):
    src = (
        rows[r["id"]][2]
        if r["file"] == K
        else next(
            v["source"]
            for v in extra_rows()
            if v["file"] == r["file"] and v["id"] == r["id"]
        )
    )
    print(r["file"], r["id"], hex(r["ptr"] + r["origin"]), r["px"], src, "=>", r["en"])


def preview(index, write):
    # At slot 1 the next descriptor pair is still unread. Only redirect data pointers.
    # Use the saved control fields, never the target event logic.
    byid = {r["id"]: r for r in audit if r["file"] == K}
    if not byid[index]["lead"]:
        index -= 1
    page = [byid[index]]
    assert page[0]["lead"]
    if not page[0]["tail"]:
        page.append(byid[index + 1])
    assert page[-1]["tail"]
    slots = [byid[32], byid[33]]
    for r in page:
        inspect(r)
    print("Substitute at page 32 on paused slot 1. Reload slot 1 after capture.")
    if not write:
        return
    status = duck("status")
    assert status["ready"] and status["debug"]
    log = (DUCK.parent / "portable/duckstation.log").read_text("utf8")
    assert str((OUT / (NAME + ".cue")).resolve()) in log
    # Ensure the slot is the same build and has the same interpreter position.
    slot = DUCK.parent / "portable/savestates/SLPS-00342_1.sav"
    mem, _ = state(slot)
    assert rd(0x801FFCA0, 256) == mem[0x1FFCA0:0x1FFDA0]
    assert rd(INK, 16) == mem[INK & 0x1FFFFF : (INK & 0x1FFFFF) + 16]
    for r in page + slots:
        a = base + r["ptr"]
        assert rd(a, 4) == struct.pack("<I", base + r["offset"])
        original = (
            r["lead"].encode("cp932")
            + encode(r["en"])
            + bytes.fromhex(r["tail"])
            + b"\0"
        )
        assert rd(base + r["offset"], len(original)) == original
    for old, new in zip(slots, page):
        val = struct.pack("<I", base + new["offset"])
        duck("debug", "write", hex(base + old["ptr"]), val.hex())


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    audit = json.loads(Path("work/source/check.json").read_text())
    cmd, arg = sys.argv[1:3]
    if cmd == "state":
        ram, vram = state(arg)
        print(len(ram), len(vram), ram[PAD & 0x1FFFFF : (PAD & 0x1FFFFF) + 2].hex())
        if "--write" in sys.argv:
            for ext, b in [(".ram", ram), (".vram", vram)]:
                with Path(arg).with_suffix(ext).open("xb") as f:
                    f.write(b)
    elif cmd == "preview":
        preview(int(arg), "--write" in sys.argv)
    elif cmd == "id" or cmd == "find":
        for r in audit:
            if (
                cmd == "id"
                and r["id"] == int(arg)
                and r["file"] == (sys.argv[3] if len(sys.argv) > 3 else K)
            ) or (cmd == "find" and arg.lower() in r["en"].lower()):
                inspect(r)
    else:
        raise SystemExit("id N [file] | find TEXT | state PATH | preview ID [--write]")
