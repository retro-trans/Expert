"""Execute the patched R3000 routines in isolation against all rebuilt records.
Stubs replace GPU transfers and timing. This tests CPU output, not scene logic."""

import hashlib
import json
import struct
from pathlib import Path

import numpy as np
import unicorn as uc
from build import EXE, NAME, OUT, K, M
from font import bitmap
from source import base, fs
from unicorn.mips_const import *


def test():
    target = (OUT / (NAME + ".bin")).read_bytes()
    assert (
        hashlib.sha256(target).hexdigest()
        == json.loads(Path("docs/build.json").read_text())["target"]
    )
    machine = uc.Uc(uc.UC_ARCH_MIPS, uc.UC_MODE_MIPS32 | uc.UC_MODE_LITTLE_ENDIAN)
    machine.mem_map(0, 0x200000)

    def upload(name, start):
        l, n = fs[name]
        b = b"".join(
            target[i + 24 : i + 2072]
            for i in range(l * 2352, (l + (n + 2047) // 2048) * 2352, 2352)
        )[:n]
        machine.mem_write(start & 0x1FFFFF, b)

    def read(a, n):
        return machine.mem_read(a & 0x1FFFFF, n)

    upload(EXE, 0xF800)
    upload(K, base)
    for a in [0x403AC, 0x40184, 0xF88D0]:
        machine.mem_write(a, struct.pack("<II", 0x03E00008, 0))
    rects = []

    def capture(u, pc, size, user):
        x, y, w, h = struct.unpack("<4H", read(u.reg_read(UC_MIPS_REG_A0), 8))
        assert (w, h) == (8, 16)
        rects.append((x, y, read(u.reg_read(UC_MIPS_REG_A1), 256)))

    machine.hook_add(uc.UC_HOOK_CODE, capture, begin=0x800403AC, end=0x800403AC)
    audit = json.loads(Path("work/source/check.json").read_text())

    def run(pc, r):
        rects.clear()
        machine.reg_write(UC_MIPS_REG_RA, 0x80008000)
        machine.reg_write(UC_MIPS_REG_SP, 0x801FFF00)
        machine.reg_write(UC_MIPS_REG_A0, r["origin"] + r["ptr"] - 16)
        machine.emu_start(pc, 0x80008000, count=400000)
        assert machine.reg_read(UC_MIPS_REG_PC) == 0x80008000, (
            r["id"],
            hex(machine.reg_read(UC_MIPS_REG_PC)),
        )

    def check(r, x, y, tiles):
        seg = [(a, b, c) for a, b, c in rects if b == y]
        assert [a for a, b, c in seg] == list(range(x, x + tiles * 8, 8)), (
            r["id"],
            tiles,
            [(a, b) for a, b, c in rects],
        )
        if not tiles:
            return
        got = np.hstack([np.frombuffer(c, "u1").reshape(16, 16) for _, _, c in seg])
        color, paper, gradient = read(r["origin"] + r["ptr"] - 12, 3)
        want = np.full_like(got, paper)
        if r["en"]:
            ink = np.array(bitmap(r["en"])) > 0
            for j, mask in enumerate(ink):
                want[2 + j, : ink.shape[1]][mask] = color + j * gradient
        assert np.array_equal(want, got), (
            r["id"],
            r["en"],
            np.count_nonzero(got != want),
        )

    pages = 0
    for name in [K, EXE, M]:
        if name == M:
            upload(M, base)
        entries = [r for r in audit if r["file"] == name]
        for i, r in enumerate(entries):
            if name == M and i == 11:
                upload(M, base)
            if name == M and i < 11:
                # MURA copies the selected floor pointer to a live save slot.
                machine.mem_write(0x105690, bytes(read(base + r["ptr"], 4)))
                r = {**r, "ptr": 0x2D42C}
            if r["category"] == "dialogue":
                if r["lead"]:
                    run(0x800F9270, r)
                    pages += 1
                check(r, 768, 480 if r["lead"] else 496, (r["px"] + 15) // 16)
                if r["tail"]:
                    assert read(0x8017AF5C, 1)[0] == int(
                        bytes.fromhex(r["tail"])[1:2]
                    ), r["id"]
            else:
                run(0x800104A0 if name == K else 0x800104A8, r)
                yy = read(r["origin"] + r["ptr"] - 4, 1)[0]
                check(
                    r,
                    768 if name == K else 896,
                    (480 if name == K else 256) + yy,
                    16 if name == K else (r["px"] + 15) // 16,
                )
    print("Pixel comparisons passed:", len(audit), "records,", pages, "story pages")


if __name__ == "__main__":
    test()
