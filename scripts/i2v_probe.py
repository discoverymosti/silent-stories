"""Temporary: run the pipeline's action_clips on a real picture."""
import importlib.util, json, sys
from pathlib import Path
spec = importlib.util.spec_from_file_location("pl", "scripts/pipeline.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
img = Path("previews/i2v_input.jpg")
sb = {"scenes": [{"move": "the merchant lifts the golden scale and shakes it, surprised", "seconds": 5.0}]}
clips = m.action_clips(sb, [img], {0: "test"})
print(clips)
for i, c in clips.items():
    m.action_scene(c, 5.4, Path(f"previews/action_test_{i}.mp4"))
    print("scene made")
