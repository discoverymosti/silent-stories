"""Temporary: price Magic Hour image-to-video models (free call, spends nothing)."""
import os, requests
h = {"Authorization": f"Bearer {os.getenv('I2V_API_KEY', '').strip()}"}
print("key set:", bool(os.getenv("I2V_API_KEY")), "starts mhk_:", os.getenv("I2V_API_KEY", "").strip().startswith("mhk_"))
for model, res, secs in [("default", "480p", 4), ("ltx-2.5", "480p", 4), ("ltx-2.5", "480p", 3), ("wan-2.2", "480p", 4),
                         ("wan-2.2", "480p", 3), ("wan-3.0", "480p", 4), ("seedance-2.0-mini", "480p", 4),
                         ("seedance-2.0-fast", "480p", 4), ("seedance-1.5", "480p", 4), ("minimax-h3", "480p", 4),
                         ("ltx-2.5", "720p", 4), ("wan-2.2", "720p", 4), ("seedance-2.0-mini", "720p", 4),
                         ("kling-3.0", "720p", 5)]:
    r = requests.get("https://api.magichour.ai/v1/estimate/video", headers=h, timeout=30,
                     params={"tool": "image-to-video", "end_seconds": secs, "model": model, "resolution": res})
    print(model, res, f"{secs}s ->", r.status_code, r.text[:160])
