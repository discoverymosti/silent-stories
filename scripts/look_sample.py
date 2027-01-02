"""Draw scenes of stored screenplays exactly as a video would (the same picture description, the same painted
finish), so a change of the channel's look can be judged by eye before it goes live.

Pushing a changed style-samples/look-request.json to a work branch runs this on GitHub (style-samples.yml) and
commits style-samples/look-<variant>-<n>.jpg and look-sheet.jpg (top: as drawn, below: finished) back to it.
The request: {"scenes": [["bank/short/x.json", 0], ...], "variants": {"now": {}, "other": {"style": "...",
"rule": "...", "ground": "...", "light": "...", "swatch": true, "scenes": [0, 1]}}}. Each picture costs about
160 of Cloudflare's 10,000 free neurons a day (220 with a swatch).
"""
import io
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

os.environ.setdefault("CHANNEL", "main")
sys.path.insert(0, str(Path(__file__).parent))
import folk  # noqa: E402
import pipeline as p  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

OUT = Path("style-samples")
request = json.loads((OUT / "look-request.json").read_text(encoding="utf-8"))
live = {"style": p.STYLE, "rule": p.TOON_ONLY, **{k: p.ART_LOOK.get(k) for k in ("ground", "light", "place")}}


def swatch() -> bytes:
    """A small sheet of the painted motifs, as a style reference for the picture model."""
    import random
    im = Image.new("RGB", (480, 480), folk.CREAM)
    d, r = ImageDraw.Draw(im), random.Random(4)
    for i in range(16):
        x, y = 60 + i % 4 * 120, 60 + i // 4 * 120
        (folk._flower, folk._sprig, folk._fish, folk._rosette)[(i + i // 4) % 4](d, x, y, 46, r, 3)
    edge = folk.border(480, 480, thick=26)
    im.paste(edge, (0, 0), edge)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=92)
    return buf.getvalue()


jobs = []
for name, texts in request["variants"].items():
    look = {**live, **texts}
    p.TOON_ONLY = look["rule"]
    for n in texts.get("scenes", range(len(request["scenes"]))):
        p.ART_LOOK.update({k: look[k][n] if isinstance(look[k], list) else look[k] for k in ("ground", "light", "place")})
        file, scene = request["scenes"][n]
        sb = p.realify(json.loads(Path(file).read_text(encoding="utf-8"))["storyboard"])
        sb["style"] = look["style"]
        prompt = p.full_prompt(sb, sb["scenes"][scene])
        print(f"\n{name} {n + 1} ({len(prompt)} characters): {prompt}")
        jobs.append((name, n, prompt, swatch() if texts.get("swatch") else None))


def draw(job: tuple) -> tuple:
    name, n, prompt, ref = job
    dest = OUT / f"look-{name}-{n + 1}.png"
    ok = p.gen_image_cloudflare(prompt, dest, 777 + n, ref=ref)
    print(f"{name} {n + 1}: {'ok' if ok else 'FAILED'}")
    if not ok:
        return name, n, None, None
    plain = Image.open(dest).convert("RGB")
    plain.save(dest.with_suffix(".jpg"), quality=90)
    done = folk.finish(plain, seed=n + 1)
    frame = folk.border(*done.size)
    done.paste(frame, (0, 0), frame)
    dest.unlink()
    return name, n, plain.resize((432, 756)), done.resize((432, 756))


with ThreadPoolExecutor(3) as pool:
    tiles = list(pool.map(draw, jobs))
sheet = Image.new("RGB", (len(tiles) * 440 + 8, 2 * 764 + 34), "white")
text = ImageDraw.Draw(sheet)
for c, (name, n, plain, done) in enumerate(tiles):
    text.text((12 + c * 440, 10), f"{name} {n + 1}", fill="black")
    for r, im in enumerate((plain, done)):
        if im:
            sheet.paste(im, (8 + c * 440, 30 + r * 764))
sheet.save(OUT / "look-sheet.jpg", quality=84)
