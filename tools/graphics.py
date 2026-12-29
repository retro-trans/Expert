"""Compile translated labels into original VRAM rectangles, without reallocating TIMs."""

import hashlib
import json
from pathlib import Path

import numpy as np
from font import bitmap, width
from PIL import Image
from source import fs, read
from tim import sheet, tims

labels = json.loads(Path("work/translation/en/art.en.json").read_text())
manifest = []
white = (248, 248, 240)
black = (8, 8, 8)
gold = (248, 218, 106)


def compile_images(preview=False):
    files = {}
    pictures = []
    manifest.clear()
    for key in fs:
        if not key.endswith((".TIM", ".ALL")):
            continue
        stem = Path(key).stem
        if stem not in (
            "M3TIM",
            "COMOTIM",
            "LOGO2_OK",
            "HANTIM",
            "S_CLRTIM",
            "GM_OVER",
            "PASS1",
            "DATA_CHK",
            "CONFGTXT",
            "CNFGTXT2",
            "KANRYOU",
            "S_L_KAZU",
            "S_L_KAIC",
            "BIL_PNE1",
            "BIL_PNE2",
            "JYANRU",
            "KOJINN_A",
            "KOJINN_B",
            "KOJINN_C",
            "KOJINN_D",
        ):
            continue
        rawfile = bytearray(read(key))
        for idx, (_, off, mode, tx, ty, z, pal, im) in enumerate(tims(read(key))):
            assert mode == 9
            z = z.copy()
            rgb = np.stack([(pal >> b & 31) * 8 for b in (0, 5, 10)], 1).astype(int)
            used = np.unique(z)

            def nearest(c):
                options = used[pal[used] != 0]
                return int(options[np.argmin(((rgb[options] - c) ** 2).sum(1))])

            def put(
                box,
                s,
                fg=white,
                bg=None,
                scale=1,
                shadow=False,
                align="center",
                bold=False,
            ):
                x, y, w, h = box
                slot = z[y : y + h, x : x + w]
                assert slot.shape == (h, w), (stem, idx, box, s)
                if bg == "flat":
                    slot[:] = 0
                elif bg == "stats":
                    slot[:] = np.tile(z[y : y + h, x + 84 : x + 88], (1, (w + 3) // 4))[
                        :, :w
                    ]
                elif bg is not None:
                    c0, c1 = bg
                    for j in range(h):
                        slot[j] = nearest(
                            (np.array(c0) * (h - j) + np.array(c1) * j) / h
                        )
                if not s:
                    return
                # Use the compact native face for doubled headings, short
                # slots and the 30-pixel zodiac scraps. Trim only empty pixels.
                size = 10 if h < 12 or w == 30 or (scale == 2 and width(s, 10) <= 55) else 12
                tracking = int(bold)
                mask = np.array(bitmap(s, size, tracking)) != 0
                ys, xs = np.nonzero(mask)
                mask = mask[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
                if (
                    scale > 1
                    and mask.shape[1] * scale + int(shadow) <= w
                    and mask.shape[0] * scale + int(shadow) <= h
                ):
                    mask = mask.repeat(scale, 0).repeat(scale, 1)
                if bold:
                    mask = np.pad(mask, ((0, 0), (0, 1)))
                    mask[:, 1:] |= mask[:, :-1].copy()
                sh, sw = mask.shape
                assert sw + int(shadow) <= w and sh + int(shadow) <= h, (
                    stem,
                    s,
                    sw,
                    sh,
                    box,
                )
                dx = (w - sw - int(shadow)) // 2 if align == "center" else 1
                dy = (h - sh - int(shadow)) // 2
                assert dx >= 0 and dx + sw + int(shadow) <= w
                if shadow:
                    slot[dy + 1 : dy + sh + 1, dx + 1 : dx + sw + 1][mask] = nearest(
                        black
                    )
                slot[dy : dy + sh, dx : dx + sw][mask] = nearest(fg)
                manifest.append(
                    dict(
                        file=key,
                        tim=idx,
                        xywh=box,
                        en=s,
                        advance=width(s, size, tracking),
                        fontSize=size,
                        ink=[x + dx, y + dy, sw, sh],
                        id=f"{stem}-{idx}-{x}-{y}",
                        crc=hashlib.sha256(
                            im.crop((x, y, x + w, y + h)).tobytes()
                        ).hexdigest()[:16],
                    )
                )

            brass = ((108, 98, 66), (40, 34, 19))
            blue = ((43, 51, 177), (4, 5, 61))
            if stem == "LOGO2_OK":
                for (x, y), s in zip(((0, 0), (0, 32), (112, 0)), labels["title"]):
                    put((x + 1, y + 1, 110, 29), s, white, blue, 2, True)
            if stem == "CONFGTXT":
                for (x, y, w), s in zip(
                    [
                        (2, 10, 115),
                        (2, 34, 115),
                        (2, 58, 115),
                        (2, 82, 99),
                        (122, 34, 115),
                        (122, 58, 115),
                    ],
                    labels["settings"],
                ):
                    put(
                        (x, y, w, 20),
                        s,
                        white,
                        brass if y < 82 else ((52, 70, 82), (21, 30, 42)),
                        shadow=True,
                        bold=True,
                    )
                for (x, y, w), s in zip(
                    [
                        (33, 121, 70),
                        (103, 121, 72),
                        (33, 137, 70),
                        (108, 137, 60),
                        (175, 137, 41),
                        (33, 153, 70),
                        (108, 153, 60),
                        (175, 153, 41),
                        (33, 169, 70),
                        (108, 169, 60),
                    ],
                    labels["bindings"],
                ):
                    put((x, y, w, 14), s, white, "flat")
            if stem in ("DATA_CHK", "S_CLRTIM") and idx == 0:
                for c, col in enumerate(labels["results"]):
                    for j, s in enumerate(col):
                        put(
                            (2 + c * 128, 2 + j * 20, 82, 16),
                            s,
                            black,
                            "stats",
                            align="left",
                            bold=True,
                        )
            if stem == "S_CLRTIM" and idx == 2:
                put((40, 112, 54, 24), "Exit", gold, "flat", 2)
            if stem in ("GM_OVER", "S_CLRTIM") and idx == 4:
                put((7, 4, 242, 16), labels["save"][6], white, "flat")
            if (stem in ("GM_OVER", "S_CLRTIM") and idx == 3) or stem == "S_L_KAZU":
                for j, s in enumerate(labels["places"][:4]):
                    put((48 * (j % 2), 16 + j // 2 * 16, 48, 16), s, white, "flat")
                put((0, 48, 96, 8), "Office", white, "flat", align="left")
            if stem == "S_L_KAIC":
                put((0, 0, 48, 16), "Chair", white, "flat")
            if stem in ("BIL_PNE1", "BIL_PNE2"):
                put(
                    (106, 16, 65, 14),
                    "OFFICE",
                    white,
                    ((8, 6, 64), (8, 6, 52)),
                    align="left",
                    bold=True,
                )
            if (stem == "HANTIM" and idx == 2) or stem in ("CNFGTXT2", "KANRYOU"):
                for j, i in enumerate(
                    {"HANTIM": [0, 1, 2, 3], "CNFGTXT2": [4, 1], "KANRYOU": [2]}[stem]
                ):
                    put(
                        (1, j * 32 + 1, 110, 30),
                        labels["save"][i],
                        white,
                        brass,
                        2,
                        True,
                    )
            if stem == "PASS1":
                put(
                    (138, 133, 52, 13),
                    "TRIES",
                    (248, 248, 16),
                    ((44, 39, 6), (16, 14, 2)),
                    bold=True,
                )
                put((120, 168, 48, 16), "CHECK", white, "flat", bold=True)
                put((176, 168, 64, 16), "DISARMED", (0, 240, 245), "flat", bold=True)
            if stem == "M3TIM" and idx == 8:
                put(
                    (0, 18, 32, 13),
                    "RISK",
                    gold,
                    ((42, 48, 48), (10, 14, 14)),
                    shadow=True,
                )
            if stem == "COMOTIM" and idx in (25, 26, 27):
                z[5:23, 8:27] = nearest((210, 210, 210))
                put(
                    (1, 7, 30, 16),
                    labels["bomb"][idx - 22],
                    black,
                    ((226, 222, 218), (188, 184, 180)),
                )
            if stem == "JYANRU":
                for j, s in enumerate(labels["roles"]):
                    put(
                        (1, 2 + 18 * j, 78, 14),
                        s,
                        black,
                        ((246, 242, 221), (246, 242, 221)),
                    )
            if stem.startswith("KOJINN_"):
                for j, s in enumerate(labels["staff"]["ABCD".index(stem[-1])]):
                    put(
                        (
                            2 + 120 * (j % (im.width // 120)),
                            2 + 18 * (j // (im.width // 120)),
                            116,
                            14,
                        ),
                        s,
                        black,
                        ((210, 206, 205), (230, 227, 226)),
                    )
            if z.tobytes() != rawfile[off : off + z.size]:
                rawfile[off : off + z.size] = z.tobytes()
                pictures.append((stem + str(idx), Image.fromarray(rgb[z].astype("u1"))))
        if rawfile != read(key):
            files[key] = rawfile
    if preview:
        sheet(pictures, 4, 265, 260).save("work/source/labels.png")
    return files


if __name__ == "__main__":
    import sys

    files = compile_images("--preview" in sys.argv)
    print(len(files), "files", len(manifest), "labels", manifest[:1])
