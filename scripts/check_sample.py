"""Runs the picture check (pose_check) on sample pictures in style-samples/, to see what it catches:
known-bad ones (a third leg, garbled writing) and good ones that must pass."""
import os
import shutil
import sys
from pathlib import Path

os.environ.setdefault("CHANNEL", "main")
sys.path.insert(0, str(Path(__file__).parent))
import pipeline as p  # noqa: E402

RICKSHAW = ("An old cycle-rickshaw puller in a yellow raincoat and a schoolgirl with a red school bag beside his "
            "rickshaw in the rain")
SAMPLES = [  # file, what it should show, expected verdict
    ("pose-a.jpg", RICKSHAW, "bad: garbled writing"),
    ("pose-b.jpg", RICKSHAW, "bad: a third leg"),
    ("host-1.jpg", "A lineman in a khaki uniform and yellow helmet climbs an electricity pole in a storm on the "
                   "coast; a green parrot sits on top of the pole", "good"),
    ("host-2.jpg", "An old woman in a red sari pours tea from a brass kettle at her stall beside a railway "
                   "platform at sunrise; a green parrot sits on the stall's roof", "good"),
    ("host-3.jpg", "A green parrot on a branch, a village festival with lamps and kites behind him", "good"),
]
work = Path("check-work")
work.mkdir(exist_ok=True)
poses, scenes, expect = {}, [], {}
for name, shows, verdict in SAMPLES:
    src = Path("style-samples") / name
    if src.exists():
        n = len(scenes)
        poses[n] = work / f"{n}.jpg"
        shutil.copy(src, poses[n])
        scenes.append({"image_prompt": shows, "move": shows})
        expect[n] = (name, verdict)
p.decide_tier()  # in the paid tier Claude looks at the pictures
kept = p.pose_check({"scenes": scenes, "cast": []}, poses)
right = 0
for n, (name, verdict) in expect.items():
    got = "kept" if n in kept else "left out"
    ok = (got == "kept") == (verdict == "good")
    right += ok
    print(f"{'OK   ' if ok else 'WRONG'} {name}: {got} (expected {verdict})")
print(f"check sample: {right} of {len(expect)} right")
shutil.rmtree(work, ignore_errors=True)
