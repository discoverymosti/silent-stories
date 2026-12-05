"""Temporary: fetch Magic Hour API docs (markdown) for the video step."""
import re, requests
from pathlib import Path
out = Path("previews/docs"); out.mkdir(parents=True, exist_ok=True)
for u in ["https://docs.magichour.ai/llms.txt", "https://docs.magichour.ai/llms-full.txt"]:
    r = requests.get(u, timeout=30); print(r.status_code, u, len(r.text))
    if r.status_code == 200:
        (out / u.rsplit("/", 1)[1]).write_text(r.text[:400000])
idx = (out / "llms.txt").read_text() if (out / "llms.txt").exists() else ""
for link in re.findall(r"\((https://docs\.magichour\.ai/[^)\s]+)\)", idx):
    if re.search(r"image-to-video|video-projects|upload|files|credit|quick|authent|pricing|introduction", link, re.I):
        r = requests.get(link if link.endswith(".md") else link + ".md", timeout=30)
        print(r.status_code, link, len(r.text))
        if r.status_code == 200:
            (out / re.sub(r"[^a-z0-9]+", "_", link.split(".ai/", 1)[1].lower())[:90]).with_suffix(".md").write_text(r.text[:60000])
