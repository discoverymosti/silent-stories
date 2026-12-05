"""Temporary: find out why Vidu refuses."""
import os, requests
k = os.environ.get("VIDU_API_KEY", "")
print("key length:", len(k), "starts vda_:", k.startswith("vda_"), "has spaces/newlines:", k != k.strip())
k = k.strip()
body = {"model": "viduq2-pro-fast", "images": ["https://upload.wikimedia.org/wikipedia/commons/3/3f/JPEG_example_flower.jpg"],
        "prompt": "the flower sways gently", "duration": 5, "resolution": "720p"}
for host in ["https://api.vidu.com/ent/v2", "https://api.vidu.cn/ent/v2"]:
    for auth in [f"Token {k}", f"Bearer {k}"]:
        try:
            r = requests.post(f"{host}/img2video", headers={"Authorization": auth, "Content-Type": "application/json"},
                              json=body, timeout=60)
            print(host, auth.split()[0], r.status_code, dict((h, r.headers.get(h)) for h in ("server", "content-type", "cf-ray")), r.text[:300])
            if r.ok:
                print("OK: task", r.json().get("task_id")); raise SystemExit
        except requests.RequestException as e:
            print(host, auth.split()[0], "error", str(e)[:200])
