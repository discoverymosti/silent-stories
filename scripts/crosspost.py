"""
Cross-post the video that was just uploaded to YouTube.

- Instagram: the Short as a Reel (caption + hashtags)
- Facebook Page: the Short as a Page Reel, a weekly film as a Page video
- X: a post with title, hashtags and the YouTube link

Runs after pipeline.py. Only posts when the YouTube upload is public (YT_PRIVACY=public),
so private review uploads never leak elsewhere. Each platform is optional: it is skipped
when its credentials are missing, and a failure on one never fails the run.

Credentials:
  Meta: meta_token.enc, made by the "Connect Facebook & Instagram" workflow (connect_meta.py),
        decrypted with the META_APP_SECRET secret.
  X:    X_API_KEY, X_API_SECRET, X_ACCESS_TOKEN, X_ACCESS_SECRET secrets (app with Read and Write).
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
CHANNEL = os.getenv("CHANNEL", "main").strip().lower()
GRAPH = f"https://graph.facebook.com/{os.getenv('META_GRAPH_VERSION', 'v23.0')}"
RUPLOAD = "https://rupload.facebook.com"


def caption(meta: dict, limit: int) -> str:
    # no YouTube link on Facebook and Instagram: the post stands on its own there
    text = f"{meta['title']}\n\n{meta.get('social_caption') or ' '.join(meta['hashtags'])}"
    return text[:limit]


def meta_credentials() -> dict | None:
    enc = ROOT / "meta_token.enc" if CHANNEL == "main" else ROOT / "channels" / CHANNEL / "meta_token.enc"
    if not (enc.exists() and os.getenv("META_APP_SECRET")):
        return None
    out = subprocess.run(["openssl", "enc", "-d", "-aes-256-cbc", "-pbkdf2", "-a",
                          "-pass", "env:META_APP_SECRET"], input=enc.read_bytes(),
                         capture_output=True, check=True).stdout
    cred = json.loads(out)
    if os.getenv("GITHUB_ACTIONS"):  # the log is public: GitHub hides the Page key wherever it would be printed
        for k, v in cred.items():
            if "token" in k and v:
                print(f"::add-mask::{v}")
    return cred


def no_key(e: object) -> str:
    """An error's text without any key in it (a dropped connection quotes the whole address)."""
    return re.sub(r"((?:access_token|input_token|client_secret|appsecret_proof)=)[^&\s'\")]+", r"\1***", str(e))


def _ok(r: requests.Response, what: str) -> dict:
    if r.status_code >= 400:
        raise RuntimeError(f"{what} -> {r.status_code}: {r.text[:300]}")
    return r.json()


def _rupload(url: str, token: str, video: Path) -> None:
    data = video.read_bytes()
    _ok(requests.post(url, data=data, timeout=600, headers={
        "Authorization": f"OAuth {token}", "offset": "0", "file_size": str(len(data))}), "upload")


def instagram_reel(cred: dict, video: Path, text: str, video_url: str | None = None) -> str:
    """Post a Reel. With video_url, Instagram fetches the file itself instead of us uploading it."""
    ig, token = cred["ig_id"], cred["page_token"]
    fields = {"media_type": "REELS", "caption": text, "share_to_feed": "true", "access_token": token}
    fields.update({"video_url": video_url} if video_url else {"upload_type": "resumable"})
    c = _ok(requests.post(f"{GRAPH}/{ig}/media", timeout=60, data=fields), "IG container")
    if not video_url:
        _rupload(c.get("uri") or f"{RUPLOAD}/ig-api-upload/{GRAPH.rsplit('/', 1)[-1]}/{c['id']}", token, video)
    for _ in range(60):  # Instagram transcodes before it can publish
        st = _ok(requests.get(f"{GRAPH}/{c['id']}", timeout=30, params={
            "fields": "status_code,status", "access_token": token}), "IG status")
        if st.get("status_code") == "FINISHED":
            break
        if st.get("status_code") == "ERROR":
            raise RuntimeError(f"IG processing failed: {st.get('status')}")
        time.sleep(10)
    else:
        raise RuntimeError("IG processing timed out")
    if os.getenv("IG_PROBE"):
        return "accepted by Instagram (test only, not published)"
    pub = _ok(requests.post(f"{GRAPH}/{ig}/media_publish", timeout=60, data={
        "creation_id": c["id"], "access_token": token}), "IG publish")
    return pub["id"]


def facebook_reel(cred: dict, video: Path, text: str) -> str:
    page, token = cred["page_id"], cred["page_token"]
    start = _ok(requests.post(f"{GRAPH}/{page}/video_reels", timeout=60, data={
        "upload_phase": "start", "access_token": token}), "FB reel start")
    vid = start["video_id"]
    _rupload(start.get("upload_url") or f"{RUPLOAD}/video-upload/{GRAPH.rsplit('/', 1)[-1]}/{vid}", token, video)
    _ok(requests.post(f"{GRAPH}/{page}/video_reels", timeout=60, data={
        "upload_phase": "finish", "video_id": vid, "video_state": "PUBLISHED",
        "description": text, "access_token": token}), "FB reel finish")
    return vid


def facebook_source(cred: dict, title: str, fb_id: str | None) -> str | None:
    """Download link of the same video already on the Facebook Page (found by id, else by title)."""
    token = cred["page_token"]
    if not fb_id:
        vids = requests.get(f"{GRAPH}/{cred['page_id']}/videos", timeout=30, params={
            "fields": "id,description", "limit": 50, "access_token": token}).json().get("data", [])
        fb_id = next((v["id"] for v in vids if (v.get("description") or "").startswith(title)), None)
    if not fb_id:
        return None
    for _ in range(30):  # a just-posted Reel gets its link once Facebook has processed it
        src = requests.get(f"{GRAPH}/{fb_id}", timeout=30, params={
            "fields": "source", "access_token": token}).json().get("source")
        if src:
            return src
        time.sleep(10)
    return None


def facebook_video(cred: dict, video: Path, title: str, text: str) -> str:
    page, token = cred["page_id"], cred["page_token"]
    with video.open("rb") as f:
        r = requests.post(f"https://graph-video.facebook.com/{GRAPH.rsplit('/', 1)[-1]}/{page}/videos",
                          timeout=900, files={"source": (video.name, f, "video/mp4")},
                          data={"title": title, "description": text, "access_token": token})
    return _ok(r, "FB video")["id"]


def x_post(meta: dict) -> str:
    from requests_oauthlib import OAuth1
    auth = OAuth1(os.environ["X_API_KEY"], os.environ["X_API_SECRET"],
                  os.environ["X_ACCESS_TOKEN"], os.environ["X_ACCESS_SECRET"])
    tags = " ".join(meta["hashtags"][:3])
    room = 280 - 24 - len(tags) - 4  # a link always counts as 23 characters on X
    text = f"{meta['title'][:room]}\n\n{meta['youtube_url']}\n{tags}"
    r = requests.post("https://api.x.com/2/tweets", json={"text": text}, auth=auth, timeout=30)
    return _ok(r, "X post")["data"]["id"]


def probe(cred: dict, video: Path, text: str) -> None:
    """Upload variants without publishing, to find what Instagram objects to."""
    variants = {"original": video}
    for name, args in (("no sound", ["-an"]), ("sound only, plain picture",
                       ["-filter_complex", "color=c=gray:s=1080x1920:r=30[v]", "-map", "[v]", "-map", "0:a",
                        "-shortest"])):
        dest = video.with_name(name.replace(" ", "_").replace(",", "") + ".mp4")
        cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(video), *args]
        if name == "no sound":
            cmd += ["-c:v", "copy"]
        else:
            cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "copy"]
        subprocess.run(cmd + ["-movflags", "+faststart", str(dest)], check=True, capture_output=True)
        variants[name] = dest
    for name, path in variants.items():
        try:
            print(f"  test '{name}': {instagram_reel(cred, path, text)}")
        except Exception as e:  # noqa: BLE001
            print(f"  test '{name}': REFUSED - {str(e)[:200]}")


def main() -> int:
    meta_file = OUT / "metadata.json"
    if not meta_file.exists():
        print("No metadata.json - nothing to cross-post.")
        return 0
    meta = json.loads(meta_file.read_text(encoding="utf-8"))
    if not meta.get("youtube_url"):
        print("Video was not uploaded to YouTube - nothing to cross-post.")
        return 0
    privacy = meta.get("privacy") or os.getenv("YT_PRIVACY", "private")  # what YouTube really set
    if privacy != "public" and os.getenv("CROSSPOST_PRIVATE") != "true":
        print(f"YouTube upload is {privacy} - skipping cross-posting.")
        return 0
    film = meta.get("format") == "film"
    video = OUT / "short.mp4"
    text = caption(meta, 2200)

    jobs = []
    cred = None
    try:
        cred = meta_credentials()
    except Exception as e:  # noqa: BLE001
        print(f"Meta credentials unreadable: {e}")
    if os.getenv("IG_PROBE") and cred and cred.get("ig_id"):
        probe(cred, video, text)
        return 0
    only = os.getenv("SHARE_TO", "all").strip().lower()  # all | instagram | facebook
    posted: dict[str, str] = {}
    if cred and cred.get("page_id") and only in ("all", "facebook"):
        def fb_job():
            posted["fb"] = (facebook_video(cred, video, meta["title"], text) if film
                            else facebook_reel(cred, video, text))
            return posted["fb"]
        jobs.append(("Facebook Page " + ("video" if film else "Reel"), fb_job))
    if cred and cred.get("ig_id") and not film and only in ("all", "instagram"):  # Reels are vertical; films stay on YouTube/Facebook
        def ig_job():
            try:
                return instagram_reel(cred, video, text)
            except RuntimeError as e:
                # Instagram's upload server refuses some files that Facebook takes: let Instagram
                # fetch the copy already on the Facebook Page instead
                print(f"Instagram Reel: direct upload failed ({no_key(e)[:160]}); using the Facebook copy")
                src = facebook_source(cred, meta["title"], posted.get("fb"))
                if not src:
                    raise
                return instagram_reel(cred, video, text, video_url=src)
        jobs.append(("Instagram Reel", ig_job))
    if only == "all" and all(os.getenv(k) for k in ("X_API_KEY", "X_API_SECRET", "X_ACCESS_TOKEN", "X_ACCESS_SECRET")):
        jobs.append(("X post", lambda: x_post(meta)))
    if not jobs:
        print("No social accounts connected - skipping cross-posting.")
    for name, job in jobs:
        try:
            print(f"{name}: posted ({job()})")
        except Exception as e:  # noqa: BLE001 - one platform failing must not stop the others
            print(f"{name}: FAILED - {no_key(e)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
