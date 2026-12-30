"""Draws the channel character (host.json) into three story moments, exactly as a Short's pictures are
prompted, so his look can be judged by eye. Writes style-samples/host-<n>.jpg."""
import os
import sys
from pathlib import Path

os.environ.setdefault("CHANNEL", "main")
# the request file may name another channel look ("poster | ..."); its pictures get that name
_ask = Path("style-samples/host-request.txt").read_text(encoding="utf-8").split("|")[0].split()
LOOK = _ask[0] if len(_ask) == 1 and _ask[0].isalpha() else ""
if LOOK:
    os.environ["VISUAL_STYLE"] = LOOK
sys.path.insert(0, str(Path(__file__).parent))
import pipeline as p  # noqa: E402
from PIL import Image  # noqa: E402

host = p.channel_host()
if not host:
    sys.exit("no host.json for this channel (or CHANNEL_HOST=0)")
P = host["id"]
sb = {"cast": [{"id": "A", "name": "lineman", "look": "wiry man of about 40 with a moustache, in a khaki uniform, "
                "a yellow safety helmet and a tool belt"},
               {"id": "B", "name": "tea seller", "look": "cheerful old woman in a red patterned sari with silver "
                "hair in a bun, holding a brass kettle"}],
      "scenes": [
          {"shot": "wide shot", "cast": ["A"], "image_prompt": "A climbs a tall electricity pole in a storm on the "
           f"Odisha coast, palm trees bending in the wind. {P} sits on the wire above him, feathers puffed up in fright"},
          {"shot": "medium shot", "cast": ["B"], "image_prompt": "B pours tea at her small stall beside a railway "
           f"platform at sunrise. {P} sits on the stall's roof, head tilted, watching the cups"},
          {"shot": "close-up", "cast": [], "image_prompt": f"{P} hops happily on a windowsill with both wings "
           "spread, a village festival with lamps and kites behind him"}]}
p.seat_host(sb, host)
for s in sb["scenes"]:
    if P not in s["cast"]:
        s["cast"].append(P)
out = Path("style-samples")
out.mkdir(exist_ok=True)
for n, s in enumerate(sb["scenes"], 1):
    dest = out / f"host-{LOOK + '-' if LOOK else ''}{n}.png"
    dest.unlink(missing_ok=True)
    ok = p.gen_image_cloudflare(p.full_prompt(sb, s), dest, 7300 + n)
    print(f"host {n}: {'ok' if ok else 'FAILED'}")
    if ok:
        im = Image.open(dest).convert("RGB")
        im.thumbnail((720, 1280))
        im.save(dest.with_suffix(".jpg"), quality=88)
        dest.unlink()
