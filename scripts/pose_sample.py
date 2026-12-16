"""Character movement in the channel's look: one picture, the same picture a moment later drawn from it
(as second_poses does in a video), and the short clip the two make. Writes style-samples/pose-*.jpg/.mp4."""
import os
import sys
from pathlib import Path

os.environ.setdefault("CHANNEL", "main")
sys.path.insert(0, str(Path(__file__).parent))
import pipeline as p  # noqa: E402

out = Path("style-samples")
out.mkdir(exist_ok=True)
sb = {"style": p.STYLE, "cast": [{"id": "A", "name": "old rickshaw puller", "look": "thin old man of about 70, "
      "white stubble, grey hair, torn yellow raincoat over a faded brown kurta"},
      {"id": "B", "name": "schoolgirl", "look": "girl of about 12, two black plaits, white shirt, navy skirt, red "
      "school bag, holding an exam board"}], "scenes": []}
scene = {"shot": "medium shot", "cast": ["A", "B"], "seconds": 4.0,
         "image_prompt": "A stands beside his cycle-rickshaw in pouring rain, looking down at B, who holds up her exam "
                         "board with a worried face",
         "move": "A lifts B's red school bag onto the rickshaw seat and smiles; B climbs up, her worried face "
                 "turning into a relieved smile, rain still falling"}
sb["scenes"].append(scene)
a, b = out / "pose-a.png", out / "pose-b.png"
assert p.gen_image_cloudflare(p.full_prompt(sb, scene), a, 777), "first picture failed"
moves = p.second_poses(sb, [a], {0: "cloudflare"}, 777)
assert 0 in moves, "second pose failed"
moves[0].replace(b)
clip = out / "pose-clip.mp4"
p.two_looks(a, 4.0, "zoom_in", 0, out / "pose-tmp.mp4", b)
tmp = out / "pose-tmp.mp4"
p.ff("-i", str(tmp), "-vf", "scale=432:-2", "-c:v", "libx264", "-crf", "26", "-pix_fmt", "yuv420p",
     "-movflags", "+faststart", str(clip))
for x in (a, b):
    p.ff("-i", str(x), "-vf", "scale=432:-2", "-q:v", "3", str(x.with_suffix(".jpg")))
p.ff("-i", str(a.with_suffix(".jpg")), "-i", str(b.with_suffix(".jpg")), "-filter_complex", "hstack", "-q:v", "3",
     str(out / "pose-pair.jpg"))
for x in out.glob("pose-tmp*.mp4"):
    x.unlink()
print("pose sample made")
