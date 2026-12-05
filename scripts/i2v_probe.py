"""Temporary: fetch AIReiter's public API docs so the video step can be written against them."""
import re, requests
from pathlib import Path
out = Path("previews/docs"); out.mkdir(parents=True, exist_ok=True)
seen, queue = set(), ["https://aireiter.com/", "https://aireiter.com/llms.txt", "https://aireiter.com/docs",
                      "https://docs.aireiter.com/", "https://aireiter.com/api", "https://aireiter.com/api-docs",
                      "https://aireiter.com/pricing", "https://aireiter.com/sitemap.xml"]
UA = {"User-Agent": "Mozilla/5.0 (docs reader)"}
while queue and len(seen) < 45:
    u = queue.pop(0)
    if u in seen: continue
    seen.add(u)
    try:
        r = requests.get(u, headers=UA, timeout=30)
    except Exception as e:
        print("ERR", u, str(e)[:100]); continue
    print(r.status_code, u, len(r.text))
    if r.status_code != 200: continue
    t = r.text
    name = re.sub(r"[^a-z0-9]+", "_", u.split("//", 1)[1].lower()).strip("_")[:80]
    text = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", " ", t)
    text = re.sub(r"<[^>]+>", " ", text); text = re.sub(r"[ \t]+", " ", text); text = re.sub(r"\n\s*\n+", "\n", text)
    (out / f"{name}.txt").write_text(text[:60000])
    for link in re.findall(r'(?:href="|<loc>)([^"<]+)', t):
        if link.startswith("/"): link = "https://" + u.split("/")[2] + link
        link = link.split("#")[0]
        if "aireiter.com" in link and re.search(r"doc|api|reference|video|seedance|vidu|guide|quick|task|llms", link, re.I) \
                and not re.search(r"\.(png|jpg|svg|css|js|ico|webp)", link) and link not in seen:
            queue.append(link)
