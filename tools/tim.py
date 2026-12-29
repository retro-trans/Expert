import struct

import numpy as np
from PIL import Image, ImageDraw


def tims(d):
    i = 0
    while i < len(d):
        start = i
        if d[i : i + 4] != b"\x10\0\0\0":
            raise ValueError(("unparsed TIM", i, len(d)))
        mode = d[i + 4]
        i += 8
        pal = None
        if mode & 8:
            n = struct.unpack_from("<I", d, i)[0]
            pal = np.frombuffer(d[i + 12 : i + n], "<u2")
            i += n
        n, x, y, w, h = struct.unpack_from("<I4H", d, i)
        a = d[i + 12 : i + n]
        if not h or not w:
            i += n
            continue
        if mode == 8:
            u = np.frombuffer(a, "u1")
            z = np.stack((u & 15, u >> 4), 1).reshape(h, -1)
        elif mode == 9:
            z = np.frombuffer(a, "u1").reshape(h, -1)
        elif mode == 2:
            z = np.frombuffer(a, "<u2").reshape(h, -1)
        else:
            raise ValueError(("unknown mode", mode))
        c = pal[z] if pal is not None else z
        im = Image.fromarray(
            np.stack([(c >> b & 31) * 8 for b in [0, 5, 10]], 2).astype("u1")
        )
        yield start, i + 12, mode, x, y, z, pal, im
        i += n


def sheet(pairs, cols=8, W=144, H=112):
    out = Image.new("RGB", (W * cols, H * ((len(pairs) + cols - 1) // cols)), "#383838")
    dr = ImageDraw.Draw(out)
    for i, (name, im) in enumerate(pairs):
        x = i % cols * W
        y = i // cols * H
        im = im.copy()
        im.thumbnail((W - 2, H - 16))
        out.paste(im, (x, y + 14))
        dr.text((x, y), name)
    return out
