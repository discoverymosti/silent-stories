"""Temporary: run the pipeline's Vidu step on a real picture."""
import importlib.util
from pathlib import Path
spec = importlib.util.spec_from_file_location("pl", "scripts/pipeline.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
print("key length:", len(m.VIDU_KEY), "starts:", m.VIDU_KEY[:3], "model:", m.VIDU_MODEL)
img = Path("previews/i2v_input.jpg")
sb = {"scenes": [{"move": "the merchant lifts the golden scale and shakes it, surprised", "seconds": 5.0}]}
clips = m.vidu_clips(sb, [img], [0])
print(clips)
for i, c in clips.items():
    Path(c).rename(f"previews/vidu_raw_{i}.mp4")
    m.action_scene(Path(f"previews/vidu_raw_{i}.mp4"), 5.4, Path(f"previews/vidu_scene_{i}.mp4"))
    print("scene made")
