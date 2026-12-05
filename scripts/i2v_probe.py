"""Temporary: check the AIReiter Coding Plan answers for the story writing."""
import importlib.util, time
spec = importlib.util.spec_from_file_location("pl", "scripts/pipeline.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
print("coding key set:", bool(m.CODING_KEY), "model:", m.CODING_MODEL)
t = time.time()
try:
    print(m.ask_coding_plan('Return JSON {"title": "<a 6-word Hindi folk-tale title>", "ok": true}')[:300])
except Exception as e:
    print("FAILED:", type(e).__name__, str(e)[:400])
print(f"{time.time() - t:.0f} s")
