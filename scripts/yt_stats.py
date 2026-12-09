"""Temporary diagnostic: watch-time numbers of recent uploads, written to the log only in encrypted form."""
import base64, json, os, re, secrets, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parent.parent
out = {}


def token(ch_dir: Path, use_secret: bool) -> str:
    rt = os.getenv("YT_REFRESH_TOKEN") if use_secret else ""
    if not rt:
        rt = subprocess.run(["openssl", "enc", "-d", "-aes-256-cbc", "-pbkdf2", "-a", "-pass", "env:YT_CLIENT_SECRET"],
                            input=(ch_dir / "yt_token.enc").read_bytes(), capture_output=True, check=True).stdout.decode().strip()
    r = requests.post("https://oauth2.googleapis.com/token", timeout=30, data={
        "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
        "refresh_token": rt, "grant_type": "refresh_token"}).json()
    return r.get("access_token", "")


def report(tok, **q):
    r = requests.get("https://youtubeanalytics.googleapis.com/v2/reports", timeout=60,
                     headers={"Authorization": f"Bearer {tok}"},
                     params={"ids": "channel==MINE", "startDate": "2026-11-01",
                             "endDate": datetime.now(timezone.utc).strftime("%Y-%m-%d"), **q})
    if r.status_code != 200:
        return {"error": r.status_code, "text": r.text[:300]}
    j = r.json()
    return {"cols": [c["name"] for c in j.get("columnHeaders", [])], "rows": j.get("rows", [])}


for name, d, sec in (("main", ROOT, True), ("tech", ROOT / "channels" / "tech", False)):
    try:
        tok = token(d, sec)
        ids = re.findall(r"(?:shorts/|youtu\.be/|watch\?v=)([\w-]{11})", (d / "done.txt").read_text(encoding="utf-8"))[-50:]
        v = requests.get("https://www.googleapis.com/youtube/v3/videos", timeout=60, headers={"Authorization": f"Bearer {tok}"},
                         params={"part": "snippet,contentDetails,statistics,status", "id": ",".join(ids), "maxResults": 50}).json()
        vids = [{"id": i["id"], "title": i["snippet"]["title"], "at": i["snippet"]["publishedAt"],
                 "dur": i["contentDetails"]["duration"], "stats": i.get("statistics"),
                 "lang": i["snippet"].get("defaultAudioLanguage"), "kids": i["status"].get("madeForKids"),
                 "privacy": i["status"].get("privacyStatus")} for i in v.get("items", [])]
        c = requests.get("https://www.googleapis.com/youtube/v3/channels", timeout=60, headers={"Authorization": f"Bearer {tok}"},
                         params={"part": "statistics,snippet,status", "mine": "true"}).json()
        ch = [{"stats": i.get("statistics"), "country": i["snippet"].get("country"),
               "status": i.get("status")} for i in c.get("items", [])]
        f = "video==" + ",".join(ids)
        out[name] = {
            "channel": ch, "videos": vids,
            "per_video": report(tok, metrics="views,engagedViews,averageViewDuration,averageViewPercentage,likes,shares,subscribersGained",
                                dimensions="video", filters=f, sort="-views", maxResults=200),
            "per_video_basic": report(tok, metrics="views,averageViewDuration,averageViewPercentage",
                                      dimensions="video", filters=f, sort="-views", maxResults=200),
            "traffic": report(tok, metrics="views,estimatedMinutesWatched", dimensions="insightTrafficSourceType", sort="-views"),
            "by_day": report(tok, metrics="views,engagedViews,estimatedMinutesWatched,subscribersGained", dimensions="day"),
            "country": report(tok, metrics="views,averageViewPercentage", dimensions="country", sort="-views", maxResults=8),
            "content_type": report(tok, metrics="views,averageViewPercentage", dimensions="creatorContentType"),
        }
    except Exception as e:  # noqa: BLE001
        out[name] = {"failed": type(e).__name__ + ": " + str(e)[:200]}

key = secrets.token_hex(32)
blob = subprocess.run(["openssl", "enc", "-aes-256-cbc", "-pbkdf2", "-a", "-A", "-pass", "env:K"],
                      input=json.dumps(out).encode(), capture_output=True, check=True, env={**os.environ, "K": key}).stdout.decode()
ek = subprocess.run(["openssl", "pkeyutl", "-encrypt", "-pubin", "-inkey", str(Path(__file__).with_name("stats_pub.pem"))],
                    input=key.encode(), capture_output=True, check=True).stdout
print("STATSKEY " + base64.b64encode(ek).decode())
for i in range(0, len(blob), 4000):
    print("STATSBLOB " + blob[i:i + 4000])
print("ok:", {k: list(v) for k, v in out.items()})
