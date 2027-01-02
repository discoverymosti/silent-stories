"""
The living Madhubani scroll: the entertainment channel's own look, painted by code over every picture.

The picture model draws people and places well, but the folk style thins out as a description gets longer
(shaded, cartoon-like pictures with a few flowers). This module brings it back, the same way in every video:

  finish()   natural pigments, black ink lines, handmade paper, and small flowers, leaves and fish painted
             into the EMPTY background only (never on people, faces or things)
  border()   the channel's own painted frame: triangles between ink lines and a flower in each corner
  paint_order()  the order in which a picture gets its colours when it "paints itself" (the opening)

Only numpy and Pillow; nothing here needs the network, and every caller keeps the plain picture if it fails.
Look at it by hand:  python scripts/folk.py picture.png out-folder
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

INK, CREAM, WHITE = (24, 18, 14), (246, 232, 204), (252, 247, 236)
RED, MAROON, YELLOW, ORANGE = (200, 52, 32), (142, 30, 34), (236, 170, 40), (228, 112, 38)
INDIGO, BLUE, GREEN, LEAF, PINK = (36, 54, 118), (62, 108, 166), (58, 118, 56), (138, 170, 82), (222, 106, 136)
SKIN = ((126, 74, 42), (178, 112, 70), (224, 168, 122))
PIGMENTS = np.array([INK, CREAM, WHITE, RED, MAROON, YELLOW, (248, 212, 118), ORANGE, INDIGO, BLUE,
                     (150, 190, 204), GREEN, LEAF, PINK, *SKIN], float)
SKIN_FROM = len(PIGMENTS) - len(SKIN)
COLOURS = 28  # a painting has few colours: each picture is reduced to this many before the pigments


# ---------------------------------------------------------------- small helpers

def _lab(rgb: np.ndarray) -> np.ndarray:
    c = rgb / 255.0
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    xyz = c @ np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]]).T
    xyz = xyz / np.array([0.9505, 1.0, 1.089])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def _blur(a: np.ndarray, r: int) -> np.ndarray:
    """Box blur of a 0-255 array."""
    return np.asarray(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.BoxBlur(r)), np.float32)


def _noise(w: int, h: int, cell: int, seed: int) -> np.ndarray:
    """Smooth random field, 0-1."""
    a = (np.random.default_rng(seed).random((h // cell + 3, w // cell + 3)) * 255).astype(np.uint8)
    big = Image.fromarray(a).resize((w + 2 * cell, h + 2 * cell), Image.Resampling.BICUBIC)
    return np.asarray(big.crop((cell, cell, w + cell, h + cell)), np.float32) / 255


def _hangs_on_edge(free: np.ndarray) -> np.ndarray:
    """The part of a yes/no map that is connected with the picture's edge: sky, wall, ground. People and
    things stand in front of it, so what they enclose is not part of it."""
    h, w = free.shape
    seen = np.zeros_like(free, bool)
    stack = [(y, x) for y in range(h) for x in range(w) if free[y, x] and (y in (0, h - 1) or x in (0, w - 1))]
    for y, x in stack:
        seen[y, x] = True
    while stack:
        y, x = stack.pop()
        for a, b in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
            if 0 <= a < h and 0 <= b < w and free[a, b] and not seen[a, b]:
                seen[a, b] = True
                stack.append((a, b))
    return seen


# ---------------------------------------------------------------- painted motifs

def _petal(cx: float, cy: float, ang: float, length: float, width: float, r: random.Random, wob: float) -> list:
    """A pointed petal (or leaf) growing outwards from (cx, cy)."""
    n, out = 14, []
    for side, steps in ((1, range(n + 1)), (-1, range(n, -1, -1))):
        for i in steps:
            t = i / n
            x, y = t * length, side * width * math.sin(math.pi * t) ** 0.8 * (1 - 0.25 * t)
            out.append((cx + x * math.cos(ang) - y * math.sin(ang) + r.uniform(-wob, wob),
                        cy + x * math.sin(ang) + y * math.cos(ang) + r.uniform(-wob, wob)))
    return out


def _shape(d: ImageDraw.ImageDraw, pts: list, fill: tuple, lw: int) -> None:
    d.polygon(pts, fill=fill)
    d.line(pts + [pts[0]], fill=INK, width=lw, joint="curve")


def _dot(d: ImageDraw.ImageDraw, x: float, y: float, q: float, fill: tuple, lw: int = 0) -> None:
    d.ellipse([x - q, y - q, x + q, y + q], fill=fill, outline=INK if lw else None, width=lw)


def _flower(d: ImageDraw.ImageDraw, x: float, y: float, size: float, r: random.Random, lw: int) -> None:
    n, col, a0 = r.choice((6, 7, 8)), r.choice((RED, PINK, ORANGE, YELLOW)), r.uniform(0, 6.28)
    for k in range(n):
        a = a0 + 2 * math.pi * k / n
        _shape(d, _petal(x, y, a, size, size * 0.30, r, lw * 0.15), col, lw)
        d.line([(x + f * size * math.cos(a), y + f * size * math.sin(a)) for f in (0.45, 0.8)], fill=INK, width=max(1, lw // 2))
    _dot(d, x, y, size * 0.27, YELLOW if col != YELLOW else RED, lw)
    _dot(d, x, y, size * 0.09, INK)


def _sprig(d: ImageDraw.ImageDraw, x: float, y: float, size: float, r: random.Random, lw: int) -> None:
    a, col, thin = r.uniform(0, 6.28), r.choice((GREEN, LEAF, GREEN)), max(1, lw // 2)
    stem = []
    for i in range(13):
        along, off = (i / 12 - 0.5) * 2 * size, 0.18 * size * math.sin(i / 2)
        stem.append((x + along * math.cos(a) - off * math.sin(a), y + along * math.sin(a) + off * math.cos(a)))
    d.line(stem, fill=INK, width=lw, joint="curve")
    for i in (2, 5, 8):
        for side in (1, -1):
            leaf = _petal(*stem[i], a + side * 0.9, size * 0.62, size * 0.17, r, lw * 0.15)
            _shape(d, leaf, col, lw)
            d.line([stem[i], leaf[14]], fill=INK, width=thin)
    _shape(d, _petal(*stem[11], a, size * 0.55, size * 0.17, r, lw * 0.15), r.choice((RED, PINK, YELLOW)), lw)


def _fish(d: ImageDraw.ImageDraw, x: float, y: float, size: float, r: random.Random, lw: int) -> None:
    s, tilt, col, thin = r.choice((1, -1)), r.uniform(-0.5, 0.5), r.choice((ORANGE, RED, BLUE, YELLOW)), max(1, lw // 2)

    def at(u: float, v: float) -> tuple:
        return (x + s * (u * math.cos(tilt) - v * math.sin(tilt)) * size, y + (u * math.sin(tilt) + v * math.cos(tilt)) * size)

    curve = [(-0.62 + 1.5 * i / 16, 0.36 * math.sin(math.pi * i / 16) ** 0.9) for i in range(17)]
    _shape(d, [at(-0.5, 0), at(-1.0, -0.36), at(-0.86, 0), at(-1.0, 0.36)], r.choice((RED, YELLOW, GREEN)), lw)
    _shape(d, [at(u, -v) for u, v in curve] + [at(u, v) for u, v in reversed(curve)], col, lw)
    for u in (-0.25, 0.0, 0.25):
        d.line([at(u - 0.05, -0.26), at(u + 0.06, 0), at(u - 0.05, 0.26)], fill=INK, width=thin, joint="curve")
    _dot(d, *at(0.58, -0.06), 0.10 * size, CREAM, thin)
    _dot(d, *at(0.58, -0.06), 0.045 * size, INK)


def _rosette(d: ImageDraw.ImageDraw, x: float, y: float, size: float, r: random.Random, lw: int) -> None:
    col = r.choice((RED, INDIGO, GREEN, MAROON))
    _dot(d, x, y, size * 0.17, col, max(1, lw // 2))
    for k in range(8):
        t = 2 * math.pi * k / 8
        _dot(d, x + 0.55 * size * math.cos(t), y + 0.55 * size * math.sin(t), size * 0.10, INK if k % 2 else col)


def _spots(w: int, h: int, seed: int) -> list[tuple]:
    """Where motifs MAY go, biggest first: fixed for a size and seed, whatever the picture shows, so the two
    poses of one scene keep their flowers in the same places."""
    r, unit = random.Random(seed), min(w, h) / 768
    out = []
    for size, tries in ((40, 260), (30, 320), (21, 420), (12, 620)):
        for _ in range(tries):
            kind = r.choices((_flower, _sprig, _fish), (4, 4, 2))[0] if size > 13 else _rosette
            out.append((r.uniform(0, w), r.uniform(0, h), size * unit, kind, r.randrange(10 ** 6)))
    return out


# ---------------------------------------------------------------- the painted finish

def finish(src: Path | Image.Image, dest: Path | None = None, seed: int = 1, motifs: bool = True,
           scale: float = 1.5, pull: float = 0.5, flat: float = 0.6, strength: float = 0.88) -> Image.Image:
    """One picture as a Madhubani painting. scale: the result is this much larger than the picture (crisp lines)."""
    img = (Image.open(src) if not isinstance(src, Image.Image) else src).convert("RGB")
    rgb = np.asarray(img, np.float32)
    # 1. few, flat colours, each moved towards the nearest natural pigment (its own lightness mostly stays)
    few = img.filter(ImageFilter.MedianFilter(5)).quantize(COLOURS, method=Image.Quantize.MEDIANCUT, kmeans=2)
    idx = np.asarray(few)
    table = np.array(few.getpalette()[:COLOURS * 3], float)
    table = np.concatenate([table, np.zeros(COLOURS * 3 - len(table))]).reshape(-1, 3)
    near = ((((_lab(table)[:, None] - _lab(PIGMENTS)[None]) * np.array([0.6, 1, 1])) ** 2).sum(-1)).argmin(1)
    out = rgb * (1 - flat) + table[idx].astype(np.float32) * flat
    paint = PIGMENTS[near][idx].astype(np.float32)
    paint = np.clip(paint * (0.45 + 0.55 * (out.mean(-1, keepdims=True) + 1) / (paint.mean(-1, keepdims=True) + 1)), 0, 255)
    out = out * (1 - pull) + paint * pull
    # 2. ink: what is darker than its surroundings becomes a real black line, drawn at the larger size
    w, h = int(img.width * scale) // 2 * 2, int(img.height * scale) // 2 * 2
    big = np.asarray(Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).resize((w, h), Image.Resampling.LANCZOS), np.float32)
    grey = np.asarray(img.convert("L").resize((w, h), Image.Resampling.LANCZOS), np.float32)
    ink = np.clip((_blur(grey, int(9 * scale)) - grey - 16) / 26, 0, 1) * np.clip((150 - grey) / 60, 0, 1)
    big = big * (1 - ink[..., None]) + np.array(INK, np.float32) * ink[..., None]
    # 3. flowers, leaves and fish where the background is empty
    if motifs:
        layer = _motifs(img, near[idx] >= SKIN_FROM, (w, h), seed)
        if layer is not None:
            a = layer[..., 3:] / 255 * strength
            big = big * (1 - a) + layer[..., :3] * a
    # 4. handmade paper
    paper = (_noise(w, h, 3, seed + 1) - 0.5) * 9 + (_noise(w, h, 50, seed + 2) - 0.5) * 8
    done = Image.fromarray(np.clip(big + paper[..., None], 0, 255).astype(np.uint8))
    if dest:
        done.save(dest)
    return done


def _motifs(img: Image.Image, skin: np.ndarray, size: tuple, seed: int) -> np.ndarray | None:
    """The layer of painted motifs (RGBA) for the calm background of this picture, or None without room."""
    grey = np.asarray(img.convert("L"), np.float32)
    _, cb, cr = (np.asarray(c, np.float32) for c in img.convert("YCbCr").split())
    flesh = (cb > 77) & (cb < 122) & (cr > 138) & (cr < 180) & (np.hypot(cb - 128, cr - 128) > 24)
    busy = _blur(np.abs(grey - _blur(grey, 2)) * 6, 6)
    line = (_blur(grey, 9) - grey) > 16
    calm = (busy < 30) & ~line & ~skin & ~flesh
    step = 8
    free = _hangs_on_edge(_blur(calm * 255.0, step // 2)[::step, ::step] > 153)
    room, placed, layer, draw, up = {}, [], None, None, size[0] / img.width
    for x, y, r, kind, own in _spots(img.width, img.height, seed):
        if not (r < x < img.width - r and r < y < img.height - r):
            continue
        k = max(1, round(r * 1.25 / step))
        if k not in room:
            room[k] = _blur(free * 255.0, k) > 250
        gy, gx = min(int(y / step), free.shape[0] - 1), min(int(x / step), free.shape[1] - 1)
        if not room[k][gy, gx] or any((x - a) ** 2 + (y - b) ** 2 < (1.25 * (r + c) + 14) ** 2 for a, b, c in placed):
            continue
        if layer is None:
            layer = Image.new("RGBA", (size[0] * 2, size[1] * 2), (0, 0, 0, 0))
            draw = ImageDraw.Draw(layer)
        kind(draw, x * up * 2, y * up * 2, r * up * 2, random.Random(own), max(2, round(r * up * 2 / 17)))
        placed.append((x, y, r))
    return None if layer is None else np.asarray(layer.resize(size, Image.Resampling.LANCZOS), np.float32)


# ---------------------------------------------------------------- the channel's painted frame

def border(w: int, h: int, dest: Path | None = None, thick: int | None = None, seed: int = 7) -> Image.Image:
    """The painted frame (transparent inside): a row of triangles between ink lines, a hatched double line
    on the inside, a flower in each corner. The same in every video."""
    ss, thick = 2, thick or round(min(w, h) * 0.048)
    ww, hh, t, r = w * ss, h * ss, thick * ss, random.Random(seed)
    im = Image.new("RGBA", (ww, hh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, ww, hh], fill=CREAM + (255,))
    d.rectangle([t, t, ww - t, hh - t], fill=(0, 0, 0, 0))
    a, b, lw = int(t * 0.10), int(t * 0.66), int(1.6 * ss) + 1
    for side in range(4):
        length = ww if side < 2 else hh

        def at(u: float, v: float, side: int = side) -> tuple:  # u along the side, v inwards from the edge
            return ((u, v), (u, hh - v), (v, u), (ww - v, u))[side]

        n = round((length - 2 * t) / (t * 0.80))
        step = (length - 2 * t) / n
        for i in range(n):
            u = t + i * step
            j = [r.uniform(-1.2, 1.2) * ss for _ in range(6)]
            _shape(d, [at(u + 2 + j[0], b + j[1] * 0.3), at(u + step / 2 + j[2], a + 3 * ss + j[3] * 0.3),
                       at(u + step - 2 + j[4], b + j[5] * 0.3)], (RED, YELLOW, INDIGO, YELLOW)[i % 4], lw)
            _dot(d, *at(u + step / 2, b - (b - a) * 0.30), 1.9 * ss, CREAM)
            _dot(d, *at(u, a + (b - a) * 0.30), 2.2 * ss, GREEN)
        inner = b + (t - b) * 0.28
        for v, width in ((a * 0.5, lw + 1), (b, lw), (inner, lw), (t - lw * 0.6, lw + 2)):
            end = 0 if v < b else v
            d.line([at(end, v), at(length - end, v)], fill=INK, width=width)
        u = float(t)
        while u < length - t:  # the double line of Madhubani painting, filled with fine strokes
            d.line([at(u, inner), at(u + 2 * ss, t - lw)], fill=INK, width=max(1, ss))
            u += 5.2 * ss
    q = t / 2
    for cx, cy in ((q, q), (ww - q, q), (q, hh - q), (ww - q, hh - q)):
        d.rectangle([cx - q, cy - q, cx + q, cy + q], fill=CREAM + (255,), outline=INK, width=lw)
        _flower(d, cx, cy, q * 0.80, r, lw)
    im = im.resize((w, h), Image.Resampling.LANCZOS)
    if dest:
        im.save(dest)
    return im


def paint_order(w: int, h: int, dest: Path, seed: int = 5) -> None:
    """A grey map: the lighter a place, the earlier it gets its colour (from the middle outwards, with the
    uneven edge of wet paint). Used as a moving mask over the first second of a video."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    far = np.hypot((xx - w * 0.5) / (w * 0.62), (yy - h * 0.45) / (h * 0.62))
    late = far * 0.72 + _noise(w, h, max(w, h) // 9, seed) * 0.34 + _noise(w, h, max(w, h) // 40, seed + 1) * 0.10
    late = (late - late.min()) / (late.max() - late.min()) * 0.92
    Image.fromarray(np.clip((1 - late) * 255, 0, 255).astype(np.uint8)).save(dest)


if __name__ == "__main__":
    folder = Path(sys.argv[2] if len(sys.argv) > 2 else ".")
    folder.mkdir(parents=True, exist_ok=True)
    pic = finish(Path(sys.argv[1]))
    frame = border(*pic.size)
    pic.paste(frame, (0, 0), frame)
    pic.save(folder / (Path(sys.argv[1]).stem + "-folk.jpg"), quality=92)
