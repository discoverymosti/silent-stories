"""Finds the faces of drawn and painted people, so that nothing is laid over them: the title board of a cover, the
closing line and the parrot look for a free place.

This is the small face finder YuNet (W. Wu, H. Peng, S. Yu, 2023, trained by libfacedetection), calculated with numpy
alone: nothing has to be installed, and a picture takes a fraction of a second. Its numbers are in faces.npz, its
licence (BSD) in faces-LICENSE.txt. It only says where a face is, never whose it is."""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

_net: dict = {}


def _unit(x: np.ndarray, n: int, relu: bool = True) -> np.ndarray:
    """One building block: the channels of every pixel mixed, then every channel with its eight neighbours."""
    x = np.tensordot(_net[f"a{n}"], x, 1) + _net[f"b{n}"][:, None, None]
    c, near = _net[f"c{n}"], np.pad(x, ((0, 0), (1, 1), (1, 1)))
    h, w = x.shape[1:]
    x = sum(c[:, i, j, None, None] * near[:, i:i + h, j:j + w] for i in range(3) for j in range(3))
    x += _net[f"d{n}"][:, None, None]
    return np.maximum(x, 0) if relu else x


def _half(x: np.ndarray) -> np.ndarray:
    return np.maximum(np.maximum(x[:, ::2, ::2], x[:, 1::2, ::2]), np.maximum(x[:, ::2, 1::2], x[:, 1::2, 1::2]))


def _look(img: Image.Image, longest: int) -> list[tuple]:
    """Every place that looks like a face when the picture is this large: (how sure, x0, y0, x1, y1), as shares."""
    k = longest / max(img.size)
    w, h = max(1, round(img.width * k)), max(1, round(img.height * k))
    x = np.zeros((3, (h + 31) // 32 * 32, (w + 31) // 32 * 32), np.float32)
    x[:, :h, :w] = np.asarray(img.resize((w, h), Image.Resampling.BOX), np.float32)[..., ::-1].transpose(2, 0, 1)
    near = np.pad(x, ((0, 0), (1, 1), (1, 1)))
    rows, cols = x.shape[1] // 2, x.shape[2] // 2
    x = sum(np.tensordot(_net["w"][:, :, i, j], near[:, i:i + 2 * rows:2, j:j + 2 * cols:2], 1) for i in range(3) for j in range(3))
    x = np.maximum(x + _net["b"][:, None, None], 0)
    x = _unit(_unit(_half(_unit(x, 0)), 1), 2)
    fine = _unit(_unit(_half(_unit(_unit(x, 3), 4)), 5), 6)
    middle = _unit(_unit(_half(fine), 7), 8)
    coarse = _unit(_unit(_unit(_half(middle), 9), 10), 11)
    middle = _unit(middle + coarse.repeat(2, 1).repeat(2, 2), 12)
    fine = _unit(fine + middle.repeat(2, 1).repeat(2, 2), 13)
    found = []
    for i, (x, step) in enumerate(((fine, 8), (middle, 16), (coarse, 32))):
        x = _unit(x, 14 + i)
        sure = np.sqrt(1 / ((1 + np.exp(-_unit(x, 17 + i, False)[0])) * (1 + np.exp(-_unit(x, 23 + i, False)[0]))))
        box = _unit(x, 20 + i, False)
        for r, c in zip(*np.nonzero(sure > 0.3)):
            cx, cy = (c + box[0, r, c]) * step / w, (r + box[1, r, c]) * step / h
            bw, bh = np.exp(np.minimum(box[2:, r, c], 9)) * step / (2 * w, 2 * h)
            found.append(tuple(map(float, (sure[r, c], cx - bw, cy - bh, cx + bw, cy + bh))))
    return found


def faces(img: Image.Image, sure: float = 0.5) -> list[tuple]:
    """The faces in a picture, the surest first: (x0, y0, x1, y1, how sure), as shares of its width and height."""
    if not _net:
        with np.load(Path(__file__).with_name("faces.npz")) as f:
            _net.update({k: f[k].astype(np.float32) for k in f.files})
    img = img.convert("RGB")
    out: list[tuple] = []
    for p, *box in sorted(_look(img, 640) + _look(img, 320), reverse=True):  # the smaller size sees a very large face
        a, b, c, d = (min(1.0, max(0.0, v)) for v in box)
        if p < sure or c <= a or d <= b:
            continue
        for e, f, g, h, _ in out:
            both = max(0.0, min(c, g) - max(a, e)) * max(0.0, min(d, h) - max(b, f))
            if both > 0.4 * min((c - a) * (d - b), (g - e) * (h - f)):
                break
        else:
            out.append((a, b, c, d, p))
    return out
