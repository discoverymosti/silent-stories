"""Temporary: is the 403 about the key or about GitHub's network?"""
import os, requests
k = os.environ.get("VIDU_API_KEY", "").strip()
print("key shape:", k[:3] + "..." if False else "", "len", len(k), "chars:", "".join(sorted(set("a" if c.isalpha() else "9" if c.isdigit() else c for c in k))))
for url, h in [("https://api.vidu.com/ent/v2/tasks/1/creations", {}),
               ("https://api.vidu.com/ent/v2/tasks/1/creations", {"Authorization": "Token wrongkey123"}),
               ("https://api.vidu.com/ent/v2/tasks/1/creations", {"Authorization": f"Token {k}"}),
               ("https://api.vidu.com/", {}), ("https://www.vidu.com/", {})]:
    try:
        r = requests.get(url, headers=h, timeout=30)
        print(url, list(h.values())[:1] and list(h.values())[0][:10], r.status_code, dict(r.headers)["Content-Type"] if "Content-Type" in r.headers else "", r.text[:200].replace("\n", " "))
    except requests.RequestException as e:
        print(url, "error", str(e)[:150])
print("runner ip:", requests.get("https://api.ipify.org", timeout=20).text)
