"""
The living Madhubani painting: the entertainment channel's own look, painted by code.

The picture model draws people, animals and things well, but not the folk style: its pictures look like any
modern cartoon. So it is asked only for the figures, flat on plain paper, and everything that makes a Madhubani
painting is added here, the same way in every video:

  Painting       one picture as a painting: natural pigments, black ink lines, a painted ground in the colour of
                 the scene (indigo at night), the double line around every figure, and flowers, leaves, birds
                 and fish in every gap (never on people, faces or things)
  scene_video()  the painting alive: flowers open around the figures when a scene begins, then turn slowly,
                 leaves sway, fish and birds move, and the figures stand in front of them (the camera moves
                 both, the figures a little more). The first scene starts as an ink drawing and fills with colour
  frame_steps()  the channel's painted frame, drawn in ink at the start and coloured piece by piece while the
                 story is told: it is complete when the story ends
  parrot()       Rangi, the channel's storyteller, sitting on the frame; his beak moves with the voice

Only numpy, Pillow and ffmpeg; nothing here needs the network, and every caller keeps the plain picture if it
fails. Look at it by hand:  python scripts/folk.py picture.png out-folder [ground]
"""
from __future__ import annotations

import json
import math
import random
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from faces import faces as find_faces

INK, CREAM, WHITE = (24, 18, 14), (246, 232, 204), (252, 247, 236)
RED, MAROON, YELLOW, ORANGE = (200, 52, 32), (142, 30, 34), (236, 170, 40), (228, 112, 38)
INDIGO, BLUE, GREEN, LEAF, PINK = (36, 54, 118), (62, 108, 166), (58, 118, 56), (138, 170, 82), (222, 106, 136)
SKIN = ((126, 74, 42), (178, 112, 70), (224, 168, 122))
PIGMENTS = np.array([INK, CREAM, WHITE, RED, MAROON, YELLOW, (248, 212, 118), ORANGE, INDIGO, BLUE,
                     (150, 190, 204), GREEN, LEAF, PINK, *SKIN], float)
SKIN_FROM = len(PIGMENTS) - len(SKIN)
COLOURS = 28  # a painting has few colours: each picture is reduced to this many before the pigments
# the colour of the painted ground tells the time and the mood of a scene
GROUNDS = {"cream": CREAM, "sun": (246, 204, 104), "sky": (172, 206, 208), "leaf": (184, 202, 132),
           "rose": (238, 178, 160), "night": INDIGO, "fire": (196, 58, 40)}


# ---------------------------------------------------------------- small helpers

def _lab(rgb: np.ndarray) -> np.ndarray:
    c = rgb / 255.0
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    xyz = c @ np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]]).T
    xyz = xyz / np.array([0.9505, 1.0, 1.089])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def _grey(a: np.ndarray) -> Image.Image:
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def _blur(a: np.ndarray, r: int) -> np.ndarray:
    """Box blur of a 0-255 array."""
    return np.asarray(_grey(a).filter(ImageFilter.BoxBlur(r)), np.float32)


def _soft(a: np.ndarray, r: float) -> np.ndarray:
    """Soft blur of a 0-255 array, as 0-1."""
    return np.asarray(_grey(a).filter(ImageFilter.GaussianBlur(r)), np.float32) / 255


def _noise(w: int, h: int, cell: int, seed: int) -> np.ndarray:
    """Smooth random field, 0-1."""
    a = (np.random.default_rng(seed).random((h // cell + 3, w // cell + 3)) * 255).astype(np.uint8)
    big = Image.fromarray(a).resize((w + 2 * cell, h + 2 * cell), Image.Resampling.BICUBIC)
    return np.asarray(big.crop((cell, cell, w + cell, h + cell)), np.float32) / 255


def _paper(w: int, h: int, seed: int) -> np.ndarray:
    """The grain of handmade paper, added to a colour."""
    return ((_noise(w, h, 3, seed + 1) - 0.5) * 9 + (_noise(w, h, 50, seed + 2) - 0.5) * 8)[..., None]


def _spread(seeds: list, free: np.ndarray, seen: np.ndarray) -> list[tuple]:
    """Marks in `seen` everything free that is connected with the seeds; returns those cells."""
    h, w = free.shape
    for y, x in seeds:
        seen[y, x] = True
    stack, cells = list(seeds), []
    while stack:
        y, x = stack.pop()
        cells.append((y, x))
        for a, b in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
            if 0 <= a < h and 0 <= b < w and free[a, b] and not seen[a, b]:
                seen[a, b] = True
                stack.append((a, b))
    return cells


def _hangs_on_edge(free: np.ndarray) -> np.ndarray:
    """The part of a yes/no map that is connected with the picture's edge: paper, sky, wall, ground. People and
    things stand in front of it, so what they enclose (a white apron, a page) is not part of it."""
    h, w = free.shape
    seen = np.zeros_like(free, bool)
    _spread([(y, x) for y in range(h) for x in (0, w - 1) if free[y, x]] + [(y, x) for x in range(w) for y in (0, h - 1) if free[y, x]],
            free, seen)
    return seen


def _thin(a: np.ndarray, r: int) -> np.ndarray:
    """A yes/no map made r cells narrower on every side (its edge counts as outside)."""
    im = Image.new("L", (a.shape[1] + 2 * r, a.shape[0] + 2 * r), 0)
    im.paste(_grey(a * 255.0), (r, r))
    return np.asarray(im.filter(ImageFilter.MinFilter(2 * r + 1)))[r:-r, r:-r] > 127


def _wide(a: np.ndarray, r: int) -> np.ndarray:
    return np.asarray(_grey(a * 255.0).filter(ImageFilter.MaxFilter(2 * r + 1))) > 127


def _is_dark(colour: tuple) -> bool:
    return sum(colour) / 3 < 112


# ---------------------------------------------------------------- painted motifs

class _Brush:
    """Draws motifs in the colours that show on one ground: dark lines on light paper, cream lines on dark."""

    def __init__(self, d: ImageDraw.ImageDraw, ground: tuple = CREAM):
        self.d = d
        self.ink = CREAM if _is_dark(ground) else INK
        self.petals = [c for c in (RED, PINK, ORANGE, YELLOW, MAROON, BLUE, CREAM)
                       if sum(abs(a - b) for a, b in zip(c, ground)) > (200 if c != CREAM else 260)] or [YELLOW, CREAM]
        self.leaves = [c for c in (GREEN, LEAF, GREEN) if sum(abs(a - b) for a, b in zip(c, ground)) > 120] or [GREEN]

    def shape(self, pts: list, fill: tuple, lw: int) -> None:
        self.d.polygon(pts, fill=fill)
        self.d.line(pts + [pts[0]], fill=self.ink, width=lw, joint="curve")

    def dot(self, x: float, y: float, q: float, fill: tuple | None = None, lw: int = 0) -> None:
        self.d.ellipse([x - q, y - q, x + q, y + q], fill=fill or self.ink, outline=self.ink if lw else None, width=lw)

    def eye(self, x: float, y: float, q: float, lw: int) -> None:
        self.dot(x, y, q, CREAM, lw)
        self.d.ellipse([x - q * 0.42, y - q * 0.42, x + q * 0.42, y + q * 0.42], fill=INK)

    def line(self, pts: list, lw: int) -> None:
        self.d.line(pts, fill=self.ink, width=lw, joint="curve")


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


def _flower(b: _Brush, x: float, y: float, size: float, r: random.Random, lw: int) -> None:
    n, col, a0 = r.choice((6, 7, 8)), r.choice(b.petals), r.uniform(0, 6.28)
    for k in range(n):
        a = a0 + 2 * math.pi * k / n
        b.shape(_petal(x, y, a, size, size * 0.30, r, lw * 0.15), col, lw)
        b.line([(x + f * size * math.cos(a), y + f * size * math.sin(a)) for f in (0.45, 0.8)], max(1, lw // 2))
    b.dot(x, y, size * 0.27, YELLOW if col != YELLOW else RED, lw)
    b.dot(x, y, size * 0.09)


def _round_flower(b: _Brush, x: float, y: float, size: float, r: random.Random, lw: int) -> None:
    """Rings around a centre: a border of small loops, a coloured ring, a centre with an eye."""
    col, inner, n = r.choice(b.petals), r.choice(b.petals), 11
    for k in range(n):
        t = 2 * math.pi * k / n
        b.dot(x + 0.78 * size * math.cos(t), y + 0.78 * size * math.sin(t), size * 0.21, col, lw)
    b.dot(x, y, size * 0.66, CREAM if b.ink == INK else MAROON, lw)
    for k in range(16):
        t = 2 * math.pi * k / 16
        b.line([(x + f * size * math.cos(t), y + f * size * math.sin(t)) for f in (0.36, 0.62)], max(1, lw // 2))
    b.dot(x, y, size * 0.34, inner if inner != CREAM else RED, lw)
    b.dot(x, y, size * 0.10)


def _star(b: _Brush, x: float, y: float, size: float, r: random.Random, lw: int) -> None:
    col, a0 = r.choice((YELLOW, CREAM, YELLOW, ORANGE)), r.uniform(0, 0.8)
    pts = []
    for k in range(16):
        a, far = a0 + math.pi * k / 8, size * (0.34 if k % 2 else 0.96 if k % 4 == 0 else 0.68)
        pts.append((x + far * math.cos(a), y + far * math.sin(a)))
    b.shape(pts, col, max(1, lw // 2))
    b.dot(x, y, size * 0.17, RED if col != RED else CREAM, max(1, lw // 2))


def _sprig(b: _Brush, x: float, y: float, size: float, r: random.Random, lw: int) -> None:
    a, col, thin, stem = r.uniform(0, 6.28), r.choice(b.leaves), max(1, lw // 2), []
    for i in range(13):
        along, off = (i / 12 - 0.5) * 1.7 * size, 0.18 * size * math.sin(i / 2)
        stem.append((x + along * math.cos(a) - off * math.sin(a), y + along * math.sin(a) + off * math.cos(a)))
    b.line(stem, lw)
    for i in (1, 4, 7):
        for side in (1, -1):
            leaf = _petal(*stem[i], a + side * 0.9, size * 0.60, size * 0.19, r, lw * 0.15)
            b.shape(leaf, col, lw)
            b.line([stem[i], leaf[14]], thin)
    b.shape(_petal(*stem[10], a, size * 0.50, size * 0.19, r, lw * 0.15), r.choice(b.petals), lw)


def _fish(b: _Brush, x: float, y: float, size: float, r: random.Random, lw: int) -> None:
    s, tilt, col, thin = r.choice((1, -1)), r.uniform(-0.4, 0.4), r.choice(b.petals), max(1, lw // 2)

    def at(u: float, v: float) -> tuple:
        return (x + s * (u * math.cos(tilt) - v * math.sin(tilt)) * size, y + (u * math.sin(tilt) + v * math.cos(tilt)) * size)

    curve = [(-0.62 + 1.5 * i / 16, 0.40 * math.sin(math.pi * i / 16) ** 0.9) for i in range(17)]
    b.shape([at(-0.5, 0), at(-1.0, -0.40), at(-0.86, 0), at(-1.0, 0.40)], r.choice(b.petals), lw)
    b.shape([at(0.0, -0.36), at(0.16, -0.62), at(0.34, -0.33)], r.choice(b.petals), lw)
    b.shape([at(u, -v) for u, v in curve] + [at(u, v) for u, v in reversed(curve)], col, lw)
    for u in (-0.28, -0.04, 0.20):
        b.line([at(u - 0.05, -0.28), at(u + 0.07, 0), at(u - 0.05, 0.28)], thin)
    b.eye(*at(0.58, -0.06), 0.12 * size, thin)


def _bird(b: _Brush, x: float, y: float, size: float, r: random.Random, lw: int) -> None:
    s, col, wing, thin = r.choice((1, -1)), r.choice(b.petals), r.choice(b.leaves), max(1, lw // 2)

    def at(u: float, v: float) -> tuple:
        return x + s * u * size, y + v * size

    for v in (0.06, 0.24, 0.42):  # tail
        b.shape([at(-0.30, 0.05), at(-0.95, v - 0.10), at(-1.0, v), at(-0.28, 0.22)], r.choice(b.petals), lw)
    body = [(-0.42, 0.06), (-0.2, 0.34), (0.16, 0.42), (0.46, 0.22), (0.56, -0.10), (0.66, -0.34), (0.56, -0.56), (0.36, -0.56),
            (0.24, -0.34), (0.10, -0.12), (-0.16, -0.06)]
    b.shape([at(u, v) for u, v in body], col, lw)
    b.shape([at(0.66, -0.50), at(0.94, -0.40), at(0.66, -0.34)], YELLOW if col != YELLOW else RED, lw)
    b.shape([at(0.22, -0.02), at(-0.10, 0.02), at(-0.46, -0.16), at(-0.14, 0.24), at(0.20, 0.22)], wing, lw)
    for u in (-0.08, 0.06):
        b.line([at(u, 0.05), at(u + 0.03, 0.20)], thin)
    b.eye(*at(0.50, -0.42), 0.10 * size, thin)


def _leaves(b: _Brush, x: float, y: float, size: float, r: random.Random, lw: int) -> None:
    a, col = r.uniform(0, 6.28), r.choice(b.leaves + b.petals[:1])
    for k in range(3):
        leaf = _petal(x - 0.35 * size * math.cos(a), y - 0.35 * size * math.sin(a), a + (k - 1) * 0.85, size * 1.2, size * 0.28, r, lw * 0.1)
        b.shape(leaf, col, lw)
        b.line([leaf[0], leaf[11]], max(1, lw // 2))


def _rosette(b: _Brush, x: float, y: float, size: float, r: random.Random, lw: int) -> None:
    b.dot(x, y, size * 0.30, r.choice(b.petals), max(1, lw // 2))
    for k in range(6):
        t = 2 * math.pi * k / 6
        b.dot(x + 0.72 * size * math.cos(t), y + 0.72 * size * math.sin(t), size * 0.17)


def _speck(b: _Brush, x: float, y: float, size: float, r: random.Random, lw: int) -> None:
    b.dot(x, y, size * 0.5, r.choice([b.ink, *b.petals[:2]]))


# size of a motif (on a picture 768 wide), how many places are tried, and what may stand there
DAY = {"big": ((_flower, _round_flower, _sprig, _fish, _bird), (4, 3, 4, 3, 2)),
       "small": ((_flower, _round_flower, _sprig, _leaves, _fish), (4, 3, 3, 5, 1))}
NIGHT = {"big": ((_star, _flower, _round_flower, _sprig, _bird), (5, 3, 2, 3, 1)),
         "small": ((_star, _flower, _leaves), (6, 2, 3))}
TINY = ((_leaves, _rosette), (3, 4))
LAYERS = ((58, 160, "big"), (44, 420, "big"), (32, 900, "big"), (22, 1500, "small"), (14, 2600, TINY), (6, 4200, ((_speck,), (1,))))


def _places(w: int, h: int, seed: int, calm_only: bool, night: bool) -> list[tuple]:
    """Where motifs MAY go, biggest first: fixed for a size and seed, whatever the picture shows, so the two
    poses of one scene keep their flowers in the same places."""
    r, unit, out, kinds_of = random.Random(seed), min(w, h) / 768, [], NIGHT if night else DAY
    for size, tries, kinds in LAYERS:
        if calm_only:  # a drawn place with some empty sky, wall or water: a few motifs, not a carpet
            if size in (58, 6):
                continue
            tries //= 4
        names, weights = kinds_of[kinds] if isinstance(kinds, str) else kinds
        for _ in range(tries):
            out.append((r.uniform(0, w), r.uniform(0, h), size * unit, r.choices(names, weights)[0], r.randrange(10 ** 6)))
    return out


def _fill(free: np.ndarray, seen: tuple, seed: int, calm_only: bool, night: bool = False, wet: np.ndarray | None = None) -> list[tuple]:
    """The motifs (x, y, size, kind, own seed) that fit completely into the free places, in the picture's pixels.
    wet: where a drawn place is water; fish swim only there and birds fly only above it."""
    free, found, last, fits = free.copy(), [], None, None
    gh, gw = free.shape
    yy, xx = np.mgrid[0:gh, 0:gw]
    gap, room = (1.3, 1.25) if calm_only else (1.06, 0.98)
    for x, y, r, kind, own in _places(*seen, seed, calm_only, night):
        if r != last:
            reach = max(1, round(r * room / 4))
            fits, last = _blur(free * 255.0, reach) > 249, r
            fits[:reach], fits[-reach:], fits[:, :reach], fits[:, -reach:] = False, False, False, False
        gy, gx = min(int(y / 4), gh - 1), min(int(x / 4), gw - 1)
        if not fits[gy, gx]:
            continue
        if wet is not None:
            if wet[gy, gx] and r > 15:
                kind = _fish
            elif kind is _fish or (kind is _bird and gy > gh * 0.5):
                kind = _sprig
        found.append((x, y, r * 0.94, kind, own))
        full = r * gap / 4 + 1
        y0, y1, x0, x1 = (max(0, int(v)) for v in (gy - 3 * full, gy + 3 * full + 1, gx - 3 * full, gx + 3 * full + 1))
        far = np.hypot(yy[y0:y1, x0:x1] - gy, xx[y0:y1, x0:x1] - gx)
        free[y0:y1, x0:x1] &= far > full
        fits[y0:y1, x0:x1] &= far > full + r * gap / 4
    return found


# ---------------------------------------------------------------- one picture as a painting

def _plain_ground(img: Image.Image, gaps: bool = True) -> tuple[np.ndarray, np.ndarray, np.ndarray | None] | None:
    """The plain paper behind the figures, as two yes/no maps (one value per 4 x 4 pixels): all of it, and the
    part that has room for motifs; then (0-1, full size) where coloured paper shows through small gaps.
    None when the picture has a drawn background instead."""
    small = img.resize((img.width // 4, img.height // 4), Image.Resampling.BOX)
    lab = _lab(np.asarray(small, float)) * np.array([0.6, 1, 1])
    ring = np.concatenate([lab[2:5].reshape(-1, 3), lab[-5:-2].reshape(-1, 3), lab[:, 2:5].reshape(-1, 3), lab[:, -5:-2].reshape(-1, 3)])
    some = ring[::13]
    start = some[np.argmin([np.median(np.linalg.norm(ring - c, axis=1)) for c in some])]
    near = ring[np.linalg.norm(ring - start, axis=1) < 11]
    if len(near) < 0.40 * len(ring):
        return None
    paper = near.mean(0)
    if paper[0] < 27:  # lightness under 45 (of 100): the shadows of a drawn night, not paper. Hair and dark clothes are as dark
        return None
    away = np.linalg.norm(lab - paper, axis=-1)
    # thin ink lines vanish at this size, yet they are what keeps the paper out of a white shirt
    grey = np.asarray(img.convert("L").filter(ImageFilter.MinFilter(3)).resize(small.size, Image.Resampling.BOX), np.float32)
    same = (away < 13) & (grey > np.median(grey[away < 13]) - 42)
    core = _hangs_on_edge(_blur(same * 255.0, 1) > 250)  # a small gap in an outline lets nothing through
    paper_map = core | (_wide(core, 2) & same)
    margin = np.ones_like(paper_map)
    margin[9:-9, 9:-9] = False
    open_ = paper_map & (~margin | _wide(_thin(paper_map, 5), 6))  # a narrow strip along the edge is only a margin
    if open_.mean() < 0.14:
        return None
    # between leaves, or an arm and a body, the same paper shows through: it gets the ground's colour too. Only where
    # the paper has a colour of its own: white and cream are also the colours of eyes, teeth, beards and aprons
    if not gaps or math.hypot(paper[1], paper[2]) <= 30:
        return paper_map, open_, None
    rest, seen, small = (away < 10) & ~paper_map, np.zeros_like(open_), paper_map.copy()
    for y, x in zip(*np.nonzero(rest & (away < 7))):
        if not seen[y, x]:
            cells = _spread([(y, x)], rest, seen)
            if len(cells) < 0.02 * open_.size:
                small[tuple(zip(*cells))] = True
    zone = np.asarray(_grey(_wide(small, 2) * 255.0).resize(img.size, Image.Resampling.BILINEAR), np.float32) / 255
    far = np.linalg.norm(_lab(np.asarray(img, float)) * np.array([0.6, 1, 1]) - paper, axis=-1)
    return paper_map, open_, (np.clip((17 - far) / 7, 0, 1) * np.clip(zone * 2, 0, 1)).astype(np.float32)


def _flesh(img: Image.Image) -> np.ndarray:
    """Where a picture has the colours of skin (a yes/no map, full size)."""
    _, cb, cr = (np.asarray(c, np.float32) for c in img.convert("YCbCr").split())
    return (cb > 77) & (cb < 122) & (cr > 138) & (cr < 180) & (np.hypot(cb - 128, cr - 128) > 24)


def _seen_faces(img: Image.Image) -> list[tuple]:
    """Everything that may be a face, the surest first: (x0, y0, x1, y1, how sure), as shares of the picture (faces.py)."""
    try:
        return find_faces(img, 0.33)
    except Exception as e:  # noqa: BLE001 - never stops a painting
        print(f"  face finder: {' '.join(str(e).split())[:100]}")
        return []


def _faces(img: Image.Image, seen: list | None = None) -> list[tuple]:
    """Where the faces are, as shares of the picture (x0, y0, x1, y1): what the face finder is sure of, else (it found
    nobody: a head from behind, a mask) patches that look like one."""
    seen = _seen_faces(img) if seen is None else seen
    sure = [f[:4] for f in seen if f[4] >= 0.6]
    return sure or [f[:4] for f in seen[:1] if f[4] >= 0.45] or _skin_patches(img)


def _skin_patches(img: Image.Image) -> list[tuple]:
    """Patches of skin between the ink lines, of a face's size and shape, with the white and the black of eyes in them:
    most faces, but a hand, a fish or a wall now and then too."""
    k = max(2, round(min(img.size) / 256))
    rgb = np.asarray(img, np.float32)
    h, w = rgb.shape[0] // k, rgb.shape[1] // k

    def cells(a: np.ndarray) -> np.ndarray:
        return a[:h * k, :w * k].reshape(h, k, w, k).mean((1, 3), dtype=np.float32)
    grey, strong = rgb.mean(-1), rgb.max(-1) - rgb.min(-1)
    skin, white, black = cells(_flesh(img)) > 0.6, cells((grey > 185) & (strong < 45)), cells(grey < 60)
    seen, found = np.zeros_like(skin), []
    for y, x in zip(*np.nonzero(skin)):
        if seen[y, x]:
            continue
        patch = np.array(_spread([(y, x)], skin, seen))
        (y0, x0), (y1, x1) = patch.min(0), patch.max(0) + 1
        high, wide = int(y1 - y0), int(x1 - x0)
        if len(patch) < 0.0008 * h * w or wide > 0.6 * w or not 0.5 < high / wide < 3 or len(patch) < 0.25 * high * wide:
            continue
        upper = (slice(y0, y0 + max(2, high * 3 // 4)), slice(x0, x1))
        if white[upper].mean() > 0.012 and black[upper].mean() > 0.03:
            found.append((x0 / w, y0 / h, x1 / w, y1 / h))
    return found


def _no_clothes(free: np.ndarray, faces: list[tuple]) -> np.ndarray:
    """A map of empty places without the clothes: a plain shirt or kurta looks like an empty wall, but it lies below
    a face, and a flower or a fish has no business on it."""
    h, w = free.shape
    body = np.zeros_like(free, bool)
    for x0, y0, x1, y1 in faces:
        wide, high = x1 - x0, min(y1 - y0, 1.5 * (x1 - x0) * w / h)
        body[int(y0 * h):int((y0 + 6 * high) * h), max(0, int((x0 - 1.1 * wide) * w)):int((x1 + 1.1 * wide) * w)] = True
    seen, out = np.zeros_like(free, bool), free.copy()
    for y, x in zip(*np.nonzero(free & body)):
        if not seen[y, x]:
            cells = tuple(zip(*_spread([(y, x)], free, seen)))
            if body[cells].mean() > 0.5:
                out[cells] = False
    return out


def _calm(img: Image.Image, skin: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Empty sky, wall, water or ground of a drawn background, and where of it is water (one value per 4 x 4 pixels)."""
    rgb = np.asarray(img, np.float32)
    grey = np.asarray(img.convert("L"), np.float32)
    flesh = _flesh(img)
    busy = _blur(np.abs(grey - _blur(grey, 2)) * 6, 6)
    calm = (busy < 30) & (grey > 26) & ~((_blur(grey, 9) - grey) > 16) & ~skin & ~flesh  # black: a suit or hair, no wall
    blue = _blur(((rgb[..., 2] > rgb[..., 0] + 6) & (rgb[..., 1] > rgb[..., 0])) * 255.0, 4)[2::4, 2::4] > 128
    blue[:int(len(blue) * 0.42)] = False  # blue higher up is the sky
    return _hangs_on_edge(_blur(calm * 255.0, 2)[2::4, 2::4] > 153), blue


class Painting:
    """One picture as a Madhubani painting, in two layers: the painted ground with its motifs, and the figures
    with their double line in front of it. `scale`: the painting is this much larger than the picture."""

    def __init__(self, src: Path | Image.Image, ground: str = "cream", seed: int = 1, scale: float = 1.5,
                 pull: float = 0.5, flat: float = 0.6, motifs: bool = True, like: Painting | None = None,
                 shape: tuple | None = None):
        """like: the painting of another moment of the same scene; its colours are used again (much faster).
        shape: the width and height of the video; a picture of another shape is made to fit (self.fitted)."""
        img = drawn = (Image.open(src) if not isinstance(src, Image.Image) else src).convert("RGB")
        if shape:
            img = _in_shape(img, *shape)
        self.fitted = img is not drawn
        self.seed, self.up = seed, scale
        w, h = self.size = int(img.width * scale) // 2 * 2, int(img.height * scale) // 2 * 2
        rgb = np.asarray(img, np.float32)
        # 1. few, flat colours, each moved towards the nearest natural pigment (its own lightness mostly stays)
        few = (img.quantize(palette=like.few, dither=Image.Dither.NONE) if like else
               img.filter(ImageFilter.MedianFilter(5)).quantize(COLOURS, method=Image.Quantize.MEDIANCUT, kmeans=2))
        self.few, idx = few, np.asarray(few)
        table = np.array(few.getpalette()[:COLOURS * 3], float)
        table = np.concatenate([table, np.zeros(COLOURS * 3 - len(table))]).reshape(-1, 3)
        near = ((((_lab(table)[:, None] - _lab(PIGMENTS)[None]) * np.array([0.6, 1, 1])) ** 2).sum(-1)).argmin(1)
        out = rgb * (1 - flat) + table[idx].astype(np.float32) * flat
        paint = PIGMENTS[near][idx].astype(np.float32)
        paint = np.clip(paint * (0.45 + 0.55 * (out.mean(-1, keepdims=True) + 1) / (paint.mean(-1, keepdims=True) + 1)), 0, 255)
        out = out * (1 - pull) + paint * pull
        # 2. ink: what is darker than its surroundings becomes a real black line, drawn at the larger size
        big = np.asarray(_grey(out).resize((w, h), Image.Resampling.LANCZOS), np.float32)
        grey = np.asarray(img.convert("L").resize((w, h), Image.Resampling.LANCZOS), np.float32)
        self.ink = np.clip((_blur(grey, int(9 * scale)) - grey - 16) / 26, 0, 1) * np.clip((150 - grey) / 60, 0, 1)
        big = big * (1 - self.ink[..., None]) + np.array(INK, np.float32) * self.ink[..., None]
        grain = _paper(w, h, seed)
        # 3. the ground: painted paper when the figures stand on plain paper, else the drawn place stays
        plain = _plain_ground(img, gaps=like is None) if motifs else None
        self.plain, self.map = plain is not None, plain
        self.colour, self.front, self.motifs, self.onto = CREAM, None, [], []
        rest, wet = _calm(img, near[idx] >= SKIN_FROM) if motifs and not like else (None, None)
        self.faces, self.heads = [], []
        if rest is not None:
            seen = _seen_faces(img)
            self.faces = _faces(img, seen)
            self.heads = [f for f in seen if f[4] >= 0.6 or f[3] - f[1] > 0.1]  # (a large doubtful one: a wide open mouth)
            rest = _no_clothes(rest, self.faces + _skin_patches(img))  # in doubt no flower: it could be a shirt
        if plain is None:
            self.busy = ~rest if rest is not None else np.zeros((img.height // 4, img.width // 4), bool)
            self.base = _grey(big + grain)
            self.motifs = _fill(rest, img.size, seed, True, wet=wet) if motifs and not like else []
            return
        self.colour = GROUNDS.get(ground, CREAM)
        mask, room = (np.asarray(_grey(m * 255.0).resize((w, h), Image.Resampling.BICUBIC), np.float32) / 255 for m in plain[:2])
        big, band = self._double_line(big, mask, room)
        self.base = _grey(np.array(self.colour, np.float32) + grain)
        alpha = 1 - np.clip(mask * 1.7 - 0.5, 0, 1)
        if plain[2] is not None:  # not the ink lines between the gaps
            alpha *= 1 - np.asarray(_grey(plain[2] * 255).resize((w, h), Image.Resampling.BILINEAR), np.float32) / 255 * (1 - self.ink)
        alpha = np.maximum(alpha, band)
        self.ink = np.maximum(self.ink * alpha, self.pen)
        self.front = Image.fromarray(np.dstack([np.clip(big + grain, 0, 255), alpha * 255]).astype(np.uint8))
        if like:
            return
        free = plain[1] & (np.asarray(_grey(band * 255).resize(plain[1].shape[::-1], Image.Resampling.BOX)) < 40)
        self.motifs = _fill(free, img.size, seed, False, _is_dark(self.colour))
        # water, a wall or a field inside the picture gets a few motifs of its own, painted onto the figures' layer
        inside = rest & ~_wide(plain[0], 2)
        if inside.mean() > 0.04:
            self.onto = _fill(inside, img.size, seed + 5, True, wet=wet)

    def _double_line(self, big: np.ndarray, mask: np.ndarray, room: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """The double line of Madhubani painting: a second line around the figures with fine strokes between.
        Returns the picture with it and where it is (0-1). Thin things (reeds, ropes, hair) get none."""
        h, w = mask.shape
        unit = w / 1152
        figure = (mask < 0.42) * 255.0
        thick = (_soft(figure, 9 * unit) > 0.86) * 255.0
        core = np.minimum((_soft(thick, 9 * unit) > 0.14) * 255.0, figure)  # what is more than about 20 pixels wide
        grown, outside = _soft(core, 7 * unit), room >= 0.42
        band = (grown > 0.055) & outside
        edge = band & (grown < 0.115)
        yy, xx = np.mgrid[0:h, 0:w]
        strokes = band & ~edge & (np.sin((xx + 0.6 * yy) * 2 * math.pi / (9 * unit)) > 0.45) & (grown < 0.38)
        big = np.where(band[..., None], np.array(WHITE, np.float32), big)
        self.pen = np.maximum(_soft(strokes * 255.0, 0.7) * 0.8, _soft(edge * 255.0, 0.7))
        return big * (1 - self.pen[..., None]) + np.array(INK, np.float32) * self.pen[..., None], _soft(band * 255.0, 0.6)

    def focus(self, n: int) -> list[float]:
        """Where a closer shot looks: the upper part of the figures (their faces), n = 0 the middle of them, 1 and 2
        more to one side. [x, y, closer]"""
        if not self.plain:
            return [*((0.50, 0.45), (0.39, 0.57), (0.61, 0.41))[n % 3], 1.35]
        figure = ~self.map[0]
        rows = np.nonzero(figure.mean(1) > 0.04)[0]
        if not len(rows):
            return [0.5, 0.45, 1.35]
        top, low = rows[0], rows[-1]
        heads = figure[top:top + max(6, int((low - top) * 0.40))].sum(0).cumsum()
        x = np.searchsorted(heads, heads[-1] * (0.50, 0.25, 0.75)[n % 3]) / figure.shape[1]
        return [float(x), float((top + 0.34 * (low - top)) / figure.shape[0]), 1.35]

    def whole_faces(self, move: str, crop: list) -> list:
        """The same closer shot, moved a little where the edge of the picture would cut a head in two on the way."""
        heads = [(max(0.0, a - 0.2 * (c - a)), max(0.0, b - 0.4 * (d - b)), min(1.0, c + 0.2 * (c - a)), min(1.0, d + 0.1 * (d - b)),
                  min(1.0, (d - b) / 0.05) * (1.0 if sure >= 0.6 else 0.5)) for a, b, c, d, sure in self.heads]
        if not heads:
            return crop

        def cost(way: tuple) -> float:
            (dx, dy, closer), cut, none = way, 0.0, 0.0
            for k in (0.0, 0.5, 1.0):
                x, y, z = _camera(move, k, [crop[0] + dx, crop[1] + dy, closer])
                x0, y0, x1, y1 = x - 0.5 / z, y - 0.5 / z, x + 0.5 / z, y + 0.5 / z
                parts = [(max(0.0, min(x1, c) - max(x0, a)) * max(0.0, min(y1, d) - max(y0, b)) / ((c - a) * (d - b)), large)
                         for a, b, c, d, large in heads]
                cut += sum(large * min(part, 1 - part) for part, large in parts)
                none += 1 - max(part * large for part, large in parts)  # a shot without any whole face is worse than a cut one
            return 2 * cut + 1.5 * none + 0.8 * (abs(dx) + abs(dy)) + 0.5 * (crop[2] - closer)
        ways = [(dx * 0.03, dy * 0.05, closer) for closer in (crop[2], 1 + (crop[2] - 1) * 0.6) for dx in range(-9, 10) for dy in range(-3, 4)]
        dx, dy, closer = min(ways, key=cost)
        return [crop[0] + dx, crop[1] + dy, closer]

    def hides(self, box: tuple) -> float:
        """What something laid over this part of the painting (x0, y0, x1, y1 as shares of it) would hide: 0 = only
        painted ground, up to 1 = all of it figures, and 2 more for each whole face."""
        figure = ~self.map[0] if self.plain else self.busy
        h, w = figure.shape
        x0, y0, x1, y1 = box
        part = figure[max(0, int(y0 * h)):max(0, int(y1 * h) + 1), max(0, int(x0 * w)):max(0, int(x1 * w) + 1)]
        face = sum(max(0.0, min(x1, c) - max(x0, a)) * max(0.0, min(y1, d) - max(y0, b)) / ((c - a) * (d - b))
                   for a, b, c, d in self.faces)
        return (float(part.mean()) if part.size else 0.0) + 2 * face

    def seen(self, cam: tuple, box: tuple) -> float:
        """What something laid over this part of the video picture (x0, y0, x1, y1 as shares) would hide (see hides)."""
        x, y, z = cam
        left, top = x - 0.5 / z, y - 0.5 / z
        return self.hides((left + box[0] / z, top + box[1] / z, left + box[2] / z, top + box[3] / z))

    def corner(self, cam: tuple, right: bool) -> float:
        """What Rangi would hide in the upper left or right of what the camera sees."""
        return self.seen(cam, (0.72 if right else 0.03, 0.09, 0.97 if right else 0.28, 0.27))

    def board_place(self, move: str, crop: list | None) -> float:
        """Where a board of the closing line (its upper edge, as a share of the height) hides the least at the end of
        a shot: low, as long as no face is there."""
        def cost(n: int, y: float) -> float:
            return 0.1 * n + max(self.seen(_camera(move, k, crop), (0.12, y, 0.88, y + 0.11)) for k in (0.75, 1.0))
        return min(enumerate((0.645, 0.53, 0.42, 0.30)), key=lambda x: cost(*x))[1]

    # -------------------------------------------------------- drawing

    def _draw(self, motifs: list, ground: tuple) -> Image.Image:
        """A transparent layer with these motifs at rest."""
        layer = Image.new("RGBA", (self.size[0] * 2, self.size[1] * 2), (*ground, 0))
        brush = _Brush(ImageDraw.Draw(layer), ground)
        for x, y, r, kind, own in motifs:
            kind(brush, x * self.up * 2, y * self.up * 2, r * self.up * 2, random.Random(own), max(2, round(r * self.up * 2 / 17)))
        return layer.resize(self.size, Image.Resampling.LANCZOS)

    def dress(self) -> None:
        """Paint the motifs that never move (dots, rosettes, tiny leaves, those on water and walls) into the layers."""
        if self.onto and self.front is not None:
            self.front = Image.alpha_composite(self.front, self._draw(self.onto, CREAM))
        self.onto = []
        still = [m for m in self.motifs if m[2] * 768 * self.up < MOVES_FROM * min(self.size)]
        if still:
            layer = self._draw(still, self.colour)
            self.base.paste(layer, (0, 0), layer)
            self.motifs = [m for m in self.motifs if m not in still]

    def still(self) -> Image.Image:
        """The finished painting as one picture."""
        self.dress()
        out, layer = self.base.copy(), self._draw(self.motifs, self.colour)
        out.paste(layer, (0, 0), layer)
        if self.front is not None:
            out.paste(self.front, (0, 0), self.front)
        return out

    def drawing(self) -> Image.Image:
        """The painting before it has colours: black ink on cream paper."""
        ink = self.ink[..., None]
        return _grey(np.array(CREAM, np.float32) * (1 - ink) + np.array(INK, np.float32) * ink + _paper(*self.size, self.seed))


MOVES_FROM = 18  # motifs smaller than this (on a picture 768 wide) never move


def finish(src: Path | Image.Image, dest: Path | None = None, ground: str = "cream", seed: int = 1, **kw) -> Image.Image:
    """One picture as a finished Madhubani painting."""
    done = Painting(src, ground, seed, **kw).still()
    if dest:
        done.save(dest)
    return done


# ---------------------------------------------------------------- the painting alive

def _ease(t: float) -> float:
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def _pop(t: float) -> float:
    """0 to 1 with a small overshoot, like a flower that opens."""
    return 0.0 if t <= 0 else 1.0 if t >= 1 else 1 + 2.2 * (t - 1) ** 3 + 1.2 * (t - 1) ** 2


class _Sprites:
    """The moving motifs of one painting, each drawn once and then turned, moved and scaled."""

    def __init__(self, p: Painting):
        self.items, self.unit = [], min(p.size) / 1152
        cx, cy = p.size[0] / 2, p.size[1] * 0.52
        far = math.hypot(cx, cy)
        for x, y, r, kind, own in p.motifs:
            size, x, y = r * p.up, x * p.up, y * p.up
            side = int(size * 2.3) // 2 * 2 + 4
            big = Image.new("RGBA", (side * 2, side * 2), (*p.colour, 0))
            kind(_Brush(ImageDraw.Draw(big), p.colour), side, side, size * 2, random.Random(own), max(2, round(size * 2 / 17)))
            rnd = random.Random(own + 1)
            self.items.append({"im": big.resize((side, side), Image.Resampling.LANCZOS), "x": x, "y": y, "kind": kind,
                               "turn": rnd.choice((-1, 1)) * rnd.uniform(7, 15), "phase": rnd.uniform(0, 6.28),
                               "late": 0.08 + 0.50 * math.hypot(x - cx, y - cy) / far + rnd.uniform(0, 0.10), "kept": {}})

    def put(self, canvas: Image.Image, t: float, age: float) -> None:
        """All motifs at the time t; age: seconds since the scene began (they open during its first second)."""
        for m in self.items:
            k = _pop((age - m["late"]) / 0.45)
            if k <= 0.03:
                continue
            kind, s = m["kind"], math.sin(t * 1.5 + m["phase"])
            angle, dx, dy = 7 * s, 0.0, 0.0
            if kind in (_flower, _round_flower, _star):
                angle = m["turn"] * t
            elif kind is _fish:
                angle, dx, dy = 4 * s, 7 * self.unit * math.sin(t * 0.9 + m["phase"]), 3 * self.unit * s
            elif kind is _bird:
                angle, dy = 5 * s, -6 * self.unit * abs(math.sin(t * 2.1 + m["phase"]))
            step = round(angle) % 360
            im = m["kept"].get(step) if k == 1.0 else None
            if im is None:
                im = m["im"] if k == 1.0 else m["im"].resize((max(2, int(m["im"].width * k)),) * 2, Image.Resampling.BILINEAR)
                im = im.rotate(step, Image.Resampling.BILINEAR)
                if k == 1.0:
                    m["kept"][step] = im
            canvas.paste(im, (round(m["x"] + dx - im.width / 2), round(m["y"] + dy - im.height / 2)), im)


def _camera(move: str, k: float, crop: list | None) -> tuple[float, float, float]:
    """Middle of the view (0-1 of the picture) and zoom; k: 0-1 through the shot."""
    z = {"zoom_in": 1.02 + 0.13 * k, "zoom_out": 1.15 - 0.13 * k}.get(move, 1.13)
    room = 0.5 - 0.5 / z
    x = {"pan_left": 0.5 + room * (1 - 2 * k), "pan_right": 0.5 - room * (1 - 2 * k)}.get(move, 0.5)
    y = {"pan_up": 0.5 + room * (1 - 2 * k)}.get(move, 0.5)
    if crop:  # a closer shot on a part of the picture: its middle and how much closer
        cx, cy, closer = crop
        z *= closer
        edge = 0.5 / closer  # a part close to the side: the whole move has room (at the picture's edge it stood still)
        x, y = min(1 - edge, max(edge, cx)) + (x - 0.5) / closer, cy + (y - 0.5) / closer
    half = 0.5 / z
    return min(1 - half, max(half, x)), min(1 - half, max(half, y)), z


def _view(im: Image.Image, cam: tuple, out: tuple, depth: float = 1.0) -> Image.Image:
    """What the camera sees of one layer; depth under 1: a layer further away, which grows less."""
    x, y, z = cam
    z = max(1.0, 1 + (z - 1) * depth)
    half = 0.5 / z
    x, y = min(1 - half, max(half, x)), min(1 - half, max(half, y))
    return im.resize(out, Image.Resampling.BILINEAR, box=(max(0.0, (x - half) * im.width), max(0.0, (y - half) * im.height),
                                                          min(im.width, (x + half) * im.width), min(im.height, (y + half) * im.height)))


def _clip_layers(clip: Path, p: Painting, fps: int = 20) -> list[tuple]:
    """The figures of a short AI clip of this picture, cut out of their plain paper frame by frame: a list of
    (colours, where they are). Raises when the clip lost the plain paper."""
    w, h = round(p.size[0] / p.up) // 2 * 2, round(p.size[1] / p.up) // 2 * 2
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(clip), "-vf",
                          f"fps={fps},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    usual, out, bad = p.map[1].mean() if p.plain else 0, [], 0
    for n in range(len(raw) // (w * h * 3)):
        frame = Image.frombuffer("RGB", (w, h), raw[n * w * h * 3:(n + 1) * w * h * 3])
        q = Painting(frame, seed=p.seed, scale=1.0, like=p, motifs=p.plain)
        if not p.plain:
            out.append((q.base, None))
        elif q.front is None or not 0.55 * usual < q.map[1].mean() < 1.6 * usual:
            bad += 1  # this moment lost the plain paper (a flash, a shadow): the one before stays a little longer
            if out:
                out.append(out[-1])
        else:
            out.append((q.front.convert("RGB"), q.front.getchannel("A")))
    if len(out) < fps or bad > 0.2 * len(out):
        raise RuntimeError(f"the clip lost its plain paper in {bad} of {bad + len(out)} moments")
    return out


def scene_video(job: dict) -> None:
    """One scene as a living painting. job: {"dest", "w", "h", "fps", "enc": [ffmpeg encoding options], "ground",
    "seed", "opening": bool, "shots": [{"picture", "seconds", "move", "crop": [x, y, closer], a number (a closer
    shot on the figures' faces) or null, "clip": a short AI clip of the picture or null}]}. Shots follow each other
    as cuts; two shots of the same picture, or its next pose, share their flowers."""
    w, h, fps, opening = job["w"], job["h"], job["fps"], bool(job.get("opening"))
    paintings: dict[str, tuple] = {}
    for shot in job["shots"]:
        if shot["picture"] not in paintings:
            p = Painting(Path(shot["picture"]), job.get("ground", "cream"), job.get("seed", 1), shape=(w, h))
            p.dress()
            layers = (p.front.convert("RGB"), p.front.getchannel("A")) if p.front is not None else None
            paintings[shot["picture"]] = (p, _Sprites(p), layers)
    first = paintings[job["shots"][0]["picture"]][0]
    ink, order = (first.drawing(), paint_order(*first.size)) if opening else (None, None)
    clips = {shot["clip"]: _clip_layers(Path(shot["clip"]), paintings[shot["picture"]][0])
             for shot in job["shots"] if shot.get("clip") and not paintings[shot["picture"]][0].fitted}
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
                             "-r", str(fps), "-i", "-", *job["enc"], job["dest"]], stdin=subprocess.PIPE)
    at, taken = 0, [0.0, 0.0]
    try:
        for shot in job["shots"]:
            p, sprites, layers = paintings[shot["picture"]]
            n, crop = max(1, round(shot["seconds"] * fps)), shot.get("crop")
            crop = p.whole_faces(shot.get("move") or "zoom_in", p.focus(crop)) if isinstance(crop, int) else crop
            for side in (0, 1):
                taken[side] = max(taken[side], p.corner(_camera(shot.get("move") or "zoom_in", 0.5, crop), bool(side)))
            moving = clips.get(shot.get("clip")) or []
            slower = max(1.0, min(1.4, shot["seconds"] * 20 / len(moving))) if moving else 1.0
            for i in range(n):
                t = (at + i) / fps
                canvas = p.base.copy()
                sprites.put(canvas, t, t + 0.5 if opening else t)
                cam = _camera(shot.get("move") or "zoom_in", i / n, crop)
                if moving:  # the clip, slowed a little when the scene is longer, then its last moment
                    layers = moving[min(len(moving) - 1, int(i / fps * 20 / slower))]
                if moving and layers[1] is None:  # a drawn place: the clip is the whole picture
                    canvas = layers[0] if t >= OPENING or not opening else layers[0].resize(canvas.size)
                    layers = None
                if layers is None or (opening and t < OPENING):
                    if layers:
                        canvas.paste(layers[0].resize(canvas.size) if layers[0].size != canvas.size else layers[0], (0, 0),
                                     layers[1].resize(canvas.size) if layers[1].size != canvas.size else layers[1])
                    if opening and t < OPENING:  # the first scene: an ink drawing that fills with colour
                        wet = np.clip((order - 1.05 + 0.34 + _ease(t / (OPENING - 0.15)) * 0.84) * 8, 0, 1)
                        canvas = Image.composite(canvas, ink, _grey(wet * 255))
                    frame = _view(canvas, cam, (w, h))
                else:
                    frame = _view(canvas, cam, (w, h), 1.0 if opening else 0.72)
                    frame.paste(_view(layers[0], cam, (w, h)), (0, 0), _view(layers[1], cam, (w, h)))
                proc.stdin.write(frame.tobytes())
            at += n
    finally:
        proc.stdin.close()
        code = proc.wait()
    if code:
        raise RuntimeError(f"ffmpeg stopped with {code}")
    Path(job["dest"]).with_suffix(".json").write_text(json.dumps({
        "left": round(taken[0], 2), "right": round(taken[1], 2),
        "board": p.board_place(shot.get("move") or "zoom_in", crop)}))


OPENING = 1.5  # seconds until the first picture has all its colours


def paint_order(w: int, h: int, seed: int = 5) -> np.ndarray:
    """0-1: the larger, the earlier a place gets its colour (from the middle outwards, with the uneven edge of
    wet paint)."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    far = np.hypot((xx - w * 0.5) / (w * 0.62), (yy - h * 0.45) / (h * 0.62))
    late = far * 0.72 + _noise(w, h, max(w, h) // 9, seed) * 0.34 + _noise(w, h, max(w, h) // 40, seed + 1) * 0.10
    return 1 - (late - late.min()) / (late.max() - late.min())


# ---------------------------------------------------------------- pictures that are made, not drawn by the AI

def board(w: int, h: int, dest: Path) -> None:
    """A cream board on plain paper, for titles: as a painting it gets its double line and the flowers around it."""
    im = Image.new("RGB", (w, h), GROUNDS["sun"])
    d, t = ImageDraw.Draw(im), min(w, h)
    x, y = (0.13, 0.20) if w > h else (0.09, 0.34)
    for inset, fill, line, width in ((0, CREAM, INK, 5), (t * 0.022, None, RED, 3)):
        d.rounded_rectangle([w * x + inset, h * y + inset, w * (1 - x) - inset, h * (1 - y) - inset], radius=t * 0.09 - inset,
                            fill=fill, outline=line, width=width)
    im.save(dest)


def _sheet(img: Image.Image, w: int, h: int) -> Image.Image | None:
    """A picture on a larger sheet of its own paper, as large as its figures allow: as a painting it is one picture,
    with flowers in the added room. None when it has a drawn background (no plain paper), or figures that are cut off
    at both sides of a wide sheet."""
    plain = _plain_ground(img, gaps=False)
    if plain is None:
        return None
    paper = np.asarray(img.resize((img.width // 4, img.height // 4), Image.Resampling.BOX), float)[plain[0]].mean(0)
    figure = ~plain[0]
    cols, rows = np.nonzero(figure.mean(0) > 0.03)[0] * 4, np.nonzero(figure.mean(1) > 0.03)[0] * 4
    if not len(cols) or not len(rows):
        return None
    wide, high = cols[-1] + 4 - cols[0], rows[-1] + 4 - rows[0]
    cut = figure[:, :3].mean() > 0.05, figure[:, -3:].mean() > 0.05
    if w < h:  # the figures fill the width, or the height; never a seam of paper beside the picture
        k = max(w * 1.15 / img.width, min(1.7, w * 1.05 / wide, h * 0.74 / high))
    elif all(cut):
        return None
    else:
        k = max(h * 1.02 / img.height, min(1.7, w * 0.9 / wide, h * 1.02 / high))
    x, y = (cols[0] + wide / 2) * k, (rows[0] + high / 2) * k
    img = img.resize((round(img.width * k), round(img.height * k)), Image.Resampling.LANCZOS)
    sheet = Image.new("RGB", (w, h), tuple(int(v) for v in paper))
    if w < h:
        at = min(0, max(w - img.width, round(w / 2 - x))), round(h * 0.47 - y)
    else:  # a figure that is cut off at one side stands at that side of the sheet
        at = 0 if cut[0] else w - img.width if cut[1] else round(w / 2 - x), min(0, max(h - img.height, round(h / 2 - y)))
    sheet.paste(img, at)
    return sheet


def tall(src: Path, dest: Path, w: int = 768, h: int = 1344) -> bool:
    """A widescreen picture on a tall sheet of its own paper; False when that isn't possible."""
    sheet = _sheet(Image.open(src).convert("RGB"), w, h)
    if sheet is not None:
        sheet.save(dest)
    return sheet is not None


def _in_shape(img: Image.Image, w: int, h: int) -> Image.Image:
    """The picture in the shape of the video (one service draws only squares, and a stretched face looks wrong): with
    more of its own paper, or cut around the faces when its background is drawn."""
    if abs(img.width * h / (img.height * w) - 1) < 0.04:  # a few pixels: nobody sees them
        return img
    sheet = _sheet(img, 768, 1344) if w < h else _sheet(img, 1344, 768)
    if sheet is not None:
        return sheet
    k = min(img.width / w, img.height / h)
    a, b, faces = int(w * k) // 4 * 4, int(h * k) // 4 * 4, _faces(img)
    x = (sum(f[0] + f[2] for f in faces) / len(faces) * img.width - a) / 2 if faces else (img.width - a) / 2
    y = min(f[1] for f in faces) * img.height - 0.14 * b if faces else (img.height - b) / 3
    x, y = int(min(img.width - a, max(0, x))), int(min(img.height - b, max(0, y)))
    return img.crop((x, y, x + a, y + b))


# ---------------------------------------------------------------- the channel's painted frame

def _frame_parts(w: int, h: int, t: int, seed: int) -> tuple:
    """Everything that is drawn on the frame: its sides, and the pieces that get colour, clockwise from the top
    left corner."""
    r, a, b = random.Random(seed), int(t * 0.10), int(t * 0.66)
    sides = ((w, lambda u, v: (u, v)), (h, lambda u, v: (w - v, u)), (w, lambda u, v: (w - u, h - v)), (h, lambda u, v: (v, h - u)))
    corners = ((t / 2, t / 2), (w - t / 2, t / 2), (w - t / 2, h - t / 2), (t / 2, h - t / 2))
    pieces = []
    for (length, at), corner in zip(sides, corners):
        pieces.append(("corner", corner, r.randrange(10 ** 6)))
        n = round((length - 2 * t) / (t * 0.80))
        step = (length - 2 * t) / n
        for i in range(n):
            u, j = t + i * step, [r.uniform(-1.0, 1.0) * t / 44 for _ in range(6)]
            pieces.append(("triangle", ([at(u + 2 + j[0], b + j[1] * 0.3), at(u + step / 2 + j[2], a + t * 0.06 + j[3] * 0.3),
                                         at(u + step - 2 + j[4], b + j[5] * 0.3)], at(u + step / 2, b - (b - a) * 0.30),
                                        at(u, a + (b - a) * 0.30)), (RED, YELLOW, INDIGO, YELLOW)[i % 4]))
    return sides, pieces, a, b


def _frame_canvas(w: int, h: int, t: int, seed: int) -> tuple:
    """The frame in ink only, its pieces and the width of its lines."""
    sides, pieces, a, b = _frame_parts(w, h, t, seed)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, h], fill=CREAM + (255,))
    d.rectangle([t, t, w - t - 1, h - t - 1], fill=(0, 0, 0, 0))
    lw, inner = max(2, round(t / 26)), b + (t - b) * 0.28
    for length, at in sides:
        for v, width in ((a * 0.5, lw + 1), (b, lw), (inner, lw), (t - lw * 0.6, lw + 2)):
            end = 0 if v < b else v
            d.line([at(end, v), at(length - end, v)], fill=INK, width=width)
        u = float(t)
        while u < length - t:  # the double line, filled with fine strokes
            d.line([at(u, inner), at(u + t / 26, t - lw)], fill=INK, width=max(1, lw // 2))
            u += t / 10
    for kind, where, extra in pieces:
        _frame_piece(d, kind, where, extra, t, lw, False)
    return im, pieces, lw


def _frame_piece(d: ImageDraw.ImageDraw, kind: str, where: tuple, extra, t: int, lw: int, coloured: bool) -> None:
    pen = _Brush(d)
    if kind == "corner":
        q, (x, y) = t / 2, where
        d.rectangle([x - q, y - q, x + q - 1, y + q - 1], fill=CREAM + (255,), outline=INK, width=lw)
        if not coloured:
            pen.petals = [CREAM]
        _flower(pen, x, y, q * 0.80, random.Random(extra), lw)
        if not coloured:
            pen.dot(x, y, q * 0.22, CREAM, lw)
    else:
        pts, dot, green = where
        pen.shape(pts, extra if coloured else CREAM, lw)
        pen.dot(*dot, t * 0.036, CREAM if coloured else INK)
        pen.dot(*green, t * 0.042, GREEN if coloured else INK)


def _name_board(name: str, font: str, t: int, lw: int) -> Image.Image:
    """The channel's name on a small painted board; it hangs in the middle of the frame's top edge."""
    f = ImageFont.truetype(font, round(t * 0.60))
    x0, y0, x1, y1 = ImageDraw.Draw(Image.new("L", (8, 8))).textbbox((0, 0), name, font=f)
    w, h = round(x1 - x0 + t * 1.2), round(t * 1.06)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=t * 0.3, fill=CREAM + (255,), outline=INK, width=lw + 1)
    d.rounded_rectangle([lw * 2.6, lw * 2.6, w - 1 - lw * 2.6, h - 1 - lw * 2.6], radius=t * 0.2, outline=RED, width=max(1, lw // 2))
    d.text((w / 2 - (x1 + x0) / 2, h / 2 - (y1 + y0) / 2), name, font=f, fill=INK)
    return im


def _frames(w: int, h: int, name: str, font: str, thick: int | None, seed: int, stops: list[float]):
    """The frame with a part of its pieces coloured (stops: 0-1, rising), one picture after the other."""
    ss, t = 2, (thick or round(min(w, h) * 0.048))
    im, pieces, lw = _frame_canvas(w * ss, h * ss, t * ss, seed)
    d, done = ImageDraw.Draw(im), 0
    board = _name_board(name, font, t * ss, lw) if name and font else None
    for stop in stops:
        upto = round(len(pieces) * stop)
        for kind, where, extra in pieces[done:upto]:
            _frame_piece(d, kind, where, extra, t * ss, lw, True)
        done = max(done, upto)
        if board is not None:
            im.paste(board, ((w * ss - board.width) // 2, lw), board)
        yield im.resize((w, h), Image.Resampling.LANCZOS)


def border(w: int, h: int, dest: Path | None = None, thick: int | None = None, seed: int = 7, name: str = "",
           font: str = "", done: float = 1.0) -> Image.Image:
    """The painted frame (transparent inside), the same in every video: a row of triangles between ink lines, a
    hatched double line on the inside, a flower in each corner. done: how much of it has its colours."""
    im = next(_frames(w, h, name, font, thick, seed, [done]))
    if dest:
        im.save(dest)
    return im


def frame_steps(w: int, h: int, folder: Path, name: str = "", font: str = "", thick: int | None = None, seed: int = 7,
                steps: int = 100) -> int:
    """frame_000.png (ink only) ... in the folder up to the one with every piece coloured; returns how many.
    Shown one after the other over the length of a video, the frame is painted while the story is told."""
    folder.mkdir(parents=True, exist_ok=True)
    for n, im in enumerate(_frames(w, h, name, font, thick, seed, [k / steps for k in range(steps + 1)])):
        im.save(folder / f"frame_{n:03d}.png", compress_level=1)
    return steps + 1


# ---------------------------------------------------------------- Rangi, the storyteller

BIRD_W, BIRD_H = 300, 380
_DARK, _BODY, _LIGHT, _BEAK, _WOOD = (36, 84, 44), (74, 140, 62), (150, 186, 92), (206, 44, 36), (132, 84, 48)


def _smooth(pts: list, n: int = 10, closed: bool = True) -> list:
    """A smooth curve through the points."""
    m, out = len(pts), []
    for i in range(m if closed else m - 1):
        four = [pts[(i + k - 1) % m] if closed else pts[min(m - 1, max(0, i + k - 1))] for k in range(4)]
        for j in range(n):
            t = j / n
            out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
                             for a, b, c, d in zip(*four)))
    return out if closed else out + [pts[-1]]


def _turn(pts: list, c: tuple, deg: float) -> list:
    a = math.radians(deg)
    return [(c[0] + (x - c[0]) * math.cos(a) - (y - c[1]) * math.sin(a),
             c[1] + (x - c[0]) * math.sin(a) + (y - c[1]) * math.cos(a)) for x, y in pts]


def _feather(a: tuple, b: tuple, w: float, n: int = 16) -> list:
    dx, dy = b[0] - a[0], b[1] - a[1]
    far = math.hypot(dx, dy)
    ux, uy = dx / far, dy / far

    def f(t: float) -> float:
        return w * math.sin(math.pi * min(1, t ** 0.8)) ** 0.7 if 0 < t < 1 else 0.0
    return ([(a[0] + dx * t - uy * f(t), a[1] + dy * t + ux * f(t)) for t in (i / n for i in range(n + 1))]
            + [(a[0] + dx * t + uy * f(t), a[1] + dy * t - ux * f(t)) for t in (i / n for i in range(n, -1, -1))])


def parrot(beak: float = 0.0, blink: bool = False, wing: float = 0.0, tilt: float = 0.0, wide: bool = False) -> Image.Image:
    """Rangi on his branch, looking left into the story (300 x 380, transparent). beak 0-1: how far it is open;
    wing 0-1: folded to raised; tilt: degrees the head is turned; wide: eyes wide open. Drawn by code alone, so
    he looks the same in every video."""
    s = 4
    im = Image.new("RGBA", (BIRD_W * s, BIRD_H * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lw, thin = int(3.4 * s), int(1.7 * s)

    def p(pts: list) -> list:
        return [(x * s, y * s) for x, y in pts]

    def shape(pts: list, fill: tuple, w: float = lw) -> None:
        q = p(pts)
        d.polygon(q, fill=fill)
        d.line(q + [q[0], q[1]], fill=INK, width=int(w), joint="curve")

    def line(pts: list, w: float = thin) -> None:
        d.line(p(pts), fill=INK, width=int(w), joint="curve")

    def dot(x: float, y: float, r: float, c: tuple, w: float = 0) -> None:
        d.ellipse([(x - r) * s, (y - r) * s, (x + r) * s, (y + r) * s], fill=c, outline=INK if w else None, width=int(w))

    def filled(pts: list, fill: tuple, pattern) -> None:  # a shape whose inside carries a fine line pattern
        q = p(pts)
        mask = Image.new("L", im.size, 0)
        ImageDraw.Draw(mask).polygon(q, fill=255)
        layer = Image.new("RGBA", im.size, fill + (255,))
        pattern(ImageDraw.Draw(layer))
        im.paste(layer, (0, 0), mask)
        d.line(q + [q[0], q[1]], fill=INK, width=lw, joint="curve")

    for bx, by, c in ((252, 352, INDIGO), (232, 366, RED), (211, 372, YELLOW), (190, 366, RED), (172, 350, INDIGO)):  # tail
        shape(_feather((166, 226), (bx, by), 11), c, 2.6 * s)
        line([(166 + (bx - 166) * u, 226 + (by - 226) * u) for u in (0.15, 0.5, 0.92)])
        for u in (0.45, 0.58, 0.71):
            x, y = 166 + (bx - 166) * u, 226 + (by - 226) * u
            line([(x - 6, y + 2), (x, y - 3), (x + 6, y + 2)], 1.2 * s)
    branch = _smooth([(300, 206), (240, 222), (170, 238), (100, 246), (44, 242)], 8, False)
    n = len(branch)
    shape([(x, y - 8 + i / n * 3) for i, (x, y) in enumerate(branch)] + [(x, y + 9 - i / n * 4) for i, (x, y) in enumerate(branch)][::-1],
          _WOOD, 2.8 * s)
    for x, y in branch[4:-4:5]:
        line([(x - 9, y - 1), (x, y + 2), (x + 9, y)], 1.3 * s)
    for a, c in (((62, 241), (28, 262)), ((74, 246), (66, 280)), ((52, 239), (22, 226))):
        shape(_feather(a, c, 8), GREEN, 2.2 * s)
        line([a, c], 1.2 * s)

    def scales(q: ImageDraw.ImageDraw) -> None:
        for r in range(13):
            for c in range(13):
                x, y = 52 + c * 13 + (r % 2) * 6.5, 92 + r * 12.5
                q.arc([(x - 7) * s, (y - 9) * s, (x + 7) * s, (y + 6) * s], 20, 160, fill=_DARK, width=int(1.5 * s))
                q.line([(x * s, (y - 3) * s), (x * s, (y + 4) * s)], fill=_DARK, width=int(1.1 * s))
    filled(_smooth([(82, 104), (66, 138), (66, 178), (88, 216), (128, 240), (168, 244), (184, 222), (180, 178), (160, 130), (134, 92)]),
           _BODY, scales)
    filled(_smooth([(80, 128), (70, 160), (74, 190), (94, 214), (106, 204), (96, 176), (96, 144)]), _LIGHT,
           lambda q: [q.line([((60 + i * 9) * s, 230 * s), ((96 + i * 9) * s, 110 * s)], fill=_DARK, width=int(1.2 * s)) for i in range(-4, 9)])
    for x in (104, 138):  # feet on the branch
        for k in (-7, 0, 7):
            shape(_feather((x + k * 0.4, 228), (x + k * 1.25, 251), 3.4, 8), ORANGE, 1.6 * s)
    shoulder, deg = (128, 128), -wing * 118
    for a, ends, cols, w in (((132, 132), ((214, 268), (200, 278), (184, 282), (168, 280)), (INDIGO, RED, INDIGO, RED), 9),
                             ((130, 130), ((198, 238), (184, 246), (168, 248), (154, 244)), (YELLOW, RED, YELLOW, RED), 9.5)):
        for e, c in zip(ends, cols):  # long feathers; they spread when the wing is raised
            tip = _turn([e], a, (e[0] - 186) * 0.9 * wing)[0]
            shape(_turn(_feather(a, tip, w), shoulder, deg), c, 2.3 * s)
            line(_turn([a, tip], shoulder, deg), 1.2 * s)

    def fine(q: ImageDraw.ImageDraw) -> None:
        for i in range(-3, 16):
            q.line(p(_turn([(100 + i * 8, 100), (128 + i * 8, 170), (140 + i * 8, 230)], shoulder, deg)), fill=_DARK, width=int(1.3 * s), joint="curve")
    filled(_turn(_smooth([(112, 118), (122, 164), (152, 206), (182, 216), (184, 180), (164, 136), (136, 108)]), shoulder, deg), (60, 124, 58), fine)

    def head(pts: list) -> list:
        return _turn(pts, (112, 96), tilt)
    for a, b, c in (((112, 30), (134, 3), RED), ((120, 33), (150, 14), YELLOW), ((104, 29), (112, 2), INDIGO)):
        shape(head(_feather(a, b, 6)), c, 2.2 * s)
    filled(head(_smooth([(76, 104), (66, 84), (66, 58), (80, 36), (104, 27), (128, 35), (142, 58), (144, 84), (138, 108), (108, 118)])), _BODY,
           lambda q: [q.arc([(x - 5) * s, (y - 5) * s, (x + 5) * s, (y + 4) * s], 20, 160, fill=_DARK, width=int(1.4 * s))
                      for r in range(9) for x, y in head([(84 + c * 11 + (r % 2) * 5.5, 34 + r * 10) for c in range(6)])])
    hinge = (76, 88)
    if beak > 0.05:  # the open mouth between the two halves
        shape(head([(74, 84), (58, 86 + 2 * beak), (50, 92 + 8 * beak), (62, 100 + 10 * beak), (78, 100)]), (70, 16, 20), 1.2 * s)
    shape(head(_smooth(_turn([(70, 86), (54, 90), (50, 100), (62, 106), (76, 102)], hinge, -38 * beak), 6)), (150, 30, 30), 2.6 * s)
    shape(head(_smooth(_turn([(72, 56), (50, 58), (34, 74), (32, 96), (37, 104), (46, 92), (62, 88), (75, 90)], hinge, 15 * beak), 7)), _BEAK, 2.8 * s)
    dot(*head(_turn([(58, 68)], hinge, 15 * beak))[0], 2.2, INK)
    if blink:
        shape(head(_smooth([(78, 64), (96, 70), (118, 64), (98, 76)], 6)), _DARK, 2.4 * s)
    else:
        up = 1.18 if wide else 1.0
        shape(head([(99 + (x - 99) * up, 64 + (y - 64) * up) for x, y in
                    _smooth([(74, 66), (84, 52), (100, 47), (116, 54), (126, 66), (112, 76), (98, 79), (84, 75)], 6)]), WHITE, 3 * s)
        x, y = head([(97, 63)])[0]
        dot(x, y, 9.5 if not wide else 8, INK)
        dot(x - 3, y - 3.4, 3, WHITE)
    for k in range(5):
        dot(*head([(84 + k * 10, 86 + (2 - abs(k - 2)) * 2.2)])[0], 2, RED if k % 2 else YELLOW)
    for k in range(8):  # his necklace of red and yellow beads
        x, y = 74 + k * 10, 108 + 17 * math.sin(math.pi * k / 7)
        dot(x, y, 7.2, YELLOW if k % 2 else RED, 2 * s)
        dot(x - 1.8, y - 2, 1.6, WHITE)
    bird, out = Image.new("RGBA", (BIRD_W, BIRD_H)), Image.new("RGBA", (BIRD_W, BIRD_H))
    bird.paste(im.resize((BIRD_W - 12, BIRD_H - 16), Image.Resampling.LANCZOS), (12, 9))  # room for the line around him
    for far, colour in ((4.6, INK), (3.4, WHITE)):  # the double line of the art: he stands out from flowers, leaves and cloth
        edge = bird.getchannel("A").filter(ImageFilter.GaussianBlur(far)).point(lambda v: min(255, max(0, v - 8) * 14))
        out.alpha_composite(Image.merge("RGBA", (*(Image.new("L", out.size, c) for c in colour), edge)))
    out.alpha_composite(bird)
    return out


def _loudness(voice: Path, voice_at: float, n: int, fps: int) -> np.ndarray:
    """How loud the voice is during each of n pictures (0-1)."""
    pcm = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(voice), "-ac", "1", "-ar", "8000", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(pcm[:len(pcm) // 2 * 2], np.int16).astype(np.float32)
    loud, start = np.zeros(n), np.arange(n) / fps - voice_at
    for i, s in enumerate(start):
        part = a[int(max(0.0, s) * 8000):int(max(0.0, s + 1 / fps) * 8000)]
        loud[i] = np.sqrt((part ** 2).mean()) if len(part) else 0.0
    top = np.percentile(loud[loud > 0], 90) if (loud > 0).any() else 1.0
    return np.clip(loud / (top or 1.0), 0, 1)


def parrot_video(voice: Path | None, voice_at: float, seconds: float, cuts: list[float], wide: list[tuple], dest: Path,
                 size: float = 0.8, fps: int = 15, quiet: list[tuple] = ()) -> tuple[int, int]:
    """Rangi for a whole video (a .mov with transparency): the beak follows the loudness of the voice (not during
    `quiet`, when a character of the story speaks), he blinks, turns his head, flaps a wing at the scene changes in
    `cuts` and at the end, and his eyes open wide during `wide`. Returns his width and height."""
    n = math.ceil(seconds * fps) + 2
    loud = _loudness(voice, voice_at, n, fps) if voice else np.zeros(n)
    w, h = round(BIRD_W * size) // 2 * 2, round(BIRD_H * size) // 2 * 2
    kept: dict[tuple, bytes] = {}
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}", "-r", str(fps),
                             "-i", "-", "-c:v", "png", "-pix_fmt", "rgba", str(dest)], stdin=subprocess.PIPE)
    try:
        for i in range(n):
            t = i / fps
            since = min([t - c for c in cuts if c <= t] or [9.0])
            flap = math.sin(math.pi * since / 0.55) if since < 0.55 else 0.0
            if t > seconds - 1.4:
                flap = abs(math.sin((t - seconds + 1.4) * 5.5))
            talks = loud[i] > 0.14 and not any(a <= t < b for a, b in quiet)
            pose = (round(loud[i] * 3) / 3 if talks else 0.0, (t % 3.7) > 3.56, round(flap * 4) / 4,
                    round((5 * math.sin(t * 0.8) + 3 * math.sin(t * 2.3)) / 2) * 2, any(a <= t < b for a, b in wide))
            if pose not in kept:
                kept[pose] = parrot(*pose).resize((w, h), Image.Resampling.LANCZOS).tobytes()
            proc.stdin.write(kept[pose])
    finally:
        proc.stdin.close()
        code = proc.wait()
    if code:
        raise RuntimeError(f"ffmpeg stopped with {code}")
    return w, h


if __name__ == "__main__":
    if sys.argv[1] == "scene":  # a job of the video maker, in its own process
        scene_video(json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")))
    else:
        folder = Path(sys.argv[2] if len(sys.argv) > 2 else ".")
        folder.mkdir(parents=True, exist_ok=True)
        pic = finish(Path(sys.argv[1]), ground=sys.argv[3] if len(sys.argv) > 3 else "cream")
        frame = border(*pic.size)
        pic.paste(frame, (0, 0), frame)
        pic.save(folder / (Path(sys.argv[1]).stem + "-folk.jpg"), quality=92)
