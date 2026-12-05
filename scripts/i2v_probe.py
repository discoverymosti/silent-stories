"""Temporary: fetch AIReiter API reference pages (markdown) for the video step."""
import requests
from pathlib import Path
out = Path("previews/docs"); out.mkdir(parents=True, exist_ok=True)
for p in ["videos/seedance2_mini/generation", "videos/vidu-q4/generation", "videos/seedance2_fast/generation",
          "tasks/status", "tasks/balance", "videos/grok-imagine-1-5/generation"]:
    u = f"https://docs.aireiter.com/en/api-reference/{p}.md"
    r = requests.get(u, timeout=30)
    print(r.status_code, u, len(r.text))
    (out / (p.replace("/", "_") + ".md")).write_text(r.text[:80000])
