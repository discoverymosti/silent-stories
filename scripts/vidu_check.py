"""Tells whether AIReiter accepts VIDU_API_KEY for video clips, without making a clip or printing the key."""
import os

import requests

key = os.getenv("VIDU_API_KEY", "").strip()
api = (os.getenv("VIDU_API") or "https://aireiter.com/api/openapi").rstrip("/")
print(f"VIDU_API_KEY: {'set' if key else 'EMPTY'}, {len(key)} characters, starts with {key[:3]!r}")
if key:
    for name, head in (("Bearer", {"Authorization": f"Bearer {key}"}), ("x-api-key", {"x-api-key": key}),
                       ("plain", {"Authorization": key})):
        try:
            r = requests.post(f"{api}/query", headers={**head, "Content-Type": "application/json"},
                              json={"out_task_id": "key-check-0000"}, timeout=30)
            print(f"  {name}: HTTP {r.status_code} {r.text[:160].replace(key, '***')}")
        except requests.RequestException as e:
            print(f"  {name}: {str(e)[:120]}")
