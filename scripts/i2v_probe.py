"""Temporary: run the pipeline's Magic Hour step on a real picture (one 4 s clip)."""
import importlib.util
from pathlib import Path
spec = importlib.util.spec_from_file_location("pl", "scripts/pipeline.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
print("key set:", bool(m.MH_KEY), "model:", m.MH_MODEL, m.MH_RES)
img = Path("previews/i2v_input.jpg")
sb = {"scenes": [{"move": "the old man raises his stick and shakes it at the merchant, who leans back surprised", "seconds": 5.0}]}
clips = m.magichour_clips(sb, [img], [0])
print(clips)
for i, c in clips.items():
    Path(c).rename(f"previews/paid_raw_{i}.mp4")
    m.action_scene(Path(f"previews/paid_raw_{i}.mp4"), 5.4, Path(f"previews/paid_scene_{i}.mp4"))
    print("scene made")
