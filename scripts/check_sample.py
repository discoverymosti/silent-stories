"""Runs the picture check (pose_check) on the sample poses in style-samples/, to see what it catches."""
import os
import shutil
import sys
from pathlib import Path

os.environ.setdefault("CHANNEL", "main")
sys.path.insert(0, str(Path(__file__).parent))
import pipeline as p  # noqa: E402

work = Path("check-work")
work.mkdir(exist_ok=True)
poses = {}
for n, name in enumerate(["pose-a.jpg", "pose-b.jpg", "madhubani-1.jpg"]):
    src = Path("style-samples") / name
    if src.exists():
        poses[n] = work / f"{n}.jpg"
        shutil.copy(src, poses[n])
scene = ("An old cycle-rickshaw puller in a yellow raincoat and a schoolgirl with a red school bag beside his "
         "rickshaw in the rain")
sb = {"scenes": [{"image_prompt": scene, "move": scene} for _ in range(3)], "cast": []}
p.decide_tier()  # in the paid tier Claude looks at the pictures
kept = p.pose_check(sb, poses)
print("kept:", sorted(kept), "left out:", sorted(set(poses) - set(kept)))
shutil.rmtree(work, ignore_errors=True)
