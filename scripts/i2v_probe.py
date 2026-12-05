"""Temporary: find free image-to-video Spaces that answer, and try one clip."""
import json, os, shutil, sys, time
import requests
from PIL import Image, ImageDraw
from gradio_client import Client, handle_file

r = requests.get("https://huggingface.co/api/spaces", params={"search": "image-to-video", "sort": "likes",
                 "direction": -1, "limit": 40, "full": "true"}, timeout=30)
cands = []
for s in r.json():
    rt = (s.get("runtime") or {})
    print(f"{s['id']:60s} likes={s.get('likes')} stage={rt.get('stage')} hw={(rt.get('hardware') or {}).get('current')}")
    if rt.get("stage") == "RUNNING":
        cands.append(s["id"])
extra = [x.strip() for x in open("previews/i2v_request.txt").read().split() if "/" in x]
img = Image.new("RGB", (480, 832), (240, 200, 150)); d = ImageDraw.Draw(img)
d.ellipse((170, 200, 310, 340), fill=(250, 220, 180)); d.rectangle((180, 340, 300, 600), fill=(30, 140, 80))
img.save("probe.png")
tried = 0
for sid in extra + [c for c in cands if c not in extra]:
    if tried >= 6:
        break
    try:
        try:
            c = Client(sid, token=os.environ.get("HF_TOKEN") or None, verbose=False)
        except TypeError:
            c = Client(sid, verbose=False)
        api = c.view_api(return_format="dict", print_info=False)
    except Exception as e:
        print(f"\n## {sid}: no client ({str(e)[:150]})"); continue
    tried += 1
    print(f"\n## {sid}")
    for name, ep in (api.get("named_endpoints") or {}).items():
        params = [(p.get("parameter_name"), p.get("python_type", {}).get("type"), p.get("parameter_default")) for p in ep.get("parameters", [])]
        print(f"  {name}: {json.dumps(params, default=str)[:700]}")

        # try one clip on the first endpoint that takes an image
        if any(p.get("python_type", {}).get("type", "").startswith("filepath") or "image" in str(p.get("parameter_name")).lower()
               for p in ep.get("parameters", [])):
            kw = {}
            for p in ep.get("parameters", []):
                n = p.get("parameter_name") or ""
                if "image" in n.lower() and "neg" not in n.lower():
                    kw[n] = handle_file("probe.png")
                elif "prompt" in n.lower() and "neg" not in n.lower():
                    kw[n] = "the cartoon man waves his hand and smiles, gentle camera push in"
            t0 = time.time()
            try:
                out = c.predict(api_name=name, **kw)
                print(f"  TRY {name}: OK in {time.time()-t0:.0f}s -> {str(out)[:300]}")
                path = out[0] if isinstance(out, (list, tuple)) else out
                if isinstance(path, dict):
                    path = path.get("video") or path.get("path")
                if path and os.path.exists(str(path)):
                    shutil.copy(str(path), f"previews/clip_{sid.replace('/', '_')}.mp4")
            except Exception as e:
                print(f"  TRY {name}: FAILED in {time.time()-t0:.0f}s ({str(e)[:300]})")
            break
