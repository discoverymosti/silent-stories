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
from contextlib import contextmanager
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
CHANNEL = os.getenv("CHANNEL", "main").strip().lower()
GRAPH = f"https://graph.facebook.com/{os.getenv('META_GRAPH_VERSION', 'v23.0')}"
RUPLOAD = "https://rupload.facebook.com"
# IG_PUBLIC_COPY=1 (the default): Instagram fetches the video from a file on this repository's own release page,
# deleted again afterwards. Sent directly, Meta works on the video while we wait and gives up after about 35 s,
# which refused 3 of 4 full-length Shorts in December 2026. 0 = always send it directly.
PUBLIC_COPY = (os.getenv("IG_PUBLIC_COPY") or "1").strip() != "0"
COPIES = "social-copies"  # the release that holds the copy for a few minutes
SOCIAL_TEASERS = (os.getenv("SOCIAL_TEASERS") or "1").strip()  # how many of a film's teasers are shared too; 0 = none


def caption(meta: dict, limit: int) -> str:
    # no YouTube link on Facebook and Instagram: the post stands on its own there
    text = f"{meta['title']}\n\n{meta.get('social_caption') or ' '.join(meta['hashtags'])}"
    return text[:limit]


def five_tags(text: str) -> str:
    """Instagram allows five hashtags per post since December 2025: the first five stay."""
    left = iter(range(5))
    return re.sub(r"[ \t]*#\S+", lambda m: m.group(0) if next(left, None) is not None else "", text).rstrip()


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


class Refused(RuntimeError):
    """Facebook or Instagram said no; `code` is Meta's own error number (10, 190 and 200-299 = no permission)."""
    def __init__(self, r: requests.Response, what: str):
        try:
            self.code = int((r.json().get("error") or {}).get("code") or 0)
        except (ValueError, TypeError, AttributeError):
            self.code = 0
        super().__init__(f"{what} -> {r.status_code}: {r.text[:300]}")


class Unsure(RuntimeError):
    """Publishing was asked for but the answer never came: the Reel may be up, so it is not sent again."""


def _ok(r: requests.Response, what: str) -> dict:
    if r.status_code >= 400:
        raise Refused(r, what)
    return r.json()


def _rupload(url: str, token: str, video: Path) -> None:
    data = video.read_bytes()
    _ok(requests.post(url, data=data, timeout=600, headers={
        "Authorization": f"OAuth {token}", "offset": "0", "file_size": str(len(data))}), "upload")


@contextmanager
def public_copy(video: Path):
    """The video as a public file on this repository's release page while Instagram fetches it; deleted again
    afterwards. Gives its direct address, or None when that is not possible (then it is sent directly)."""
    repo, key = os.getenv("GITHUB_REPOSITORY"), os.getenv("GITHUB_TOKEN")
    api, asset, link = f"https://api.github.com/repos/{repo}/releases", None, None
    head = {"Authorization": f"Bearer {key}", "Accept": "application/vnd.github+json"}
    try:
        if PUBLIC_COPY and repo and key:
            r = requests.get(f"{api}/tags/{COPIES}", headers=head, timeout=30)
            if r.status_code == 404:
                r = requests.post(api, headers=head, timeout=30, json={
                    "tag_name": COPIES, "name": "Copies for Instagram", "prerelease": True,
                    "body": "Each new video is here for a few minutes while Instagram fetches it. Nothing to download."})
            page = _ok(r, "release")
            yesterday = time.strftime("%Y-%m-%d", time.gmtime(time.time() - 86400))
            for old in page.get("assets") or []:  # left behind by a run that was stopped halfway
                if str(old.get("created_at") or "9")[:10] < yesterday:
                    requests.delete(f"{api}/assets/{old['id']}", headers=head, timeout=30)
            with video.open("rb") as f:
                asset = _ok(requests.post(page["upload_url"].split("{")[0], data=f, timeout=600, params={
                    "name": f"{CHANNEL}-{os.getenv('GITHUB_RUN_ID', '0')}-{int(time.time())}.mp4"},
                    headers={**head, "Content-Type": "video/mp4"}), "release file")
            # github.com asks robots to stay away from its download links: give Instagram the address behind it
            r = requests.head(asset["browser_download_url"], allow_redirects=True, timeout=60)
            link = r.url if r.status_code == 200 else None
    except Exception as e:  # noqa: BLE001 - without the copy the video is sent directly
        print(f"  no public copy this time ({no_key(e)[:160]})")
    try:
        yield link
    finally:
        if asset:
            try:
                gone = requests.delete(f"{api}/assets/{asset['id']}", headers=head, timeout=30).status_code
                if gone >= 400:
                    print(f"  the public copy could not be deleted ({gone})")
            except Exception as e:  # noqa: BLE001
                print(f"  the public copy could not be deleted ({type(e).__name__})")


def instagram_reel(cred: dict, video: Path, text: str, video_url: str | None = None) -> str:
    """Post a Reel. With video_url, Instagram fetches the file itself instead of us uploading it."""
    ig, token = cred["ig_id"], cred["page_token"]
    # thumb_offset (ms) = the picture shown as the cover; without it Instagram takes the very first one, and a
    # Tech Short starts with an empty page
    fields = {"media_type": "REELS", "caption": text, "share_to_feed": "true", "access_token": token,
              "thumb_offset": "2500"}
    fields.update({"video_url": video_url} if video_url else {"upload_type": "resumable"})
    c = _ok(requests.post(f"{GRAPH}/{ig}/media", timeout=60, data=fields), "IG container")
    tries = 60
    if not video_url:
        try:
            _rupload(c.get("uri") or f"{RUPLOAD}/ig-api-upload/{GRAPH.rsplit('/', 1)[-1]}/{c['id']}", token, video)
        except (RuntimeError, requests.RequestException) as e:
            # "ProcessingFailedError" after about 35 s only means Meta stopped waiting: the video is there and
            # often still becomes ready, so its state decides, not this answer
            if isinstance(e, RuntimeError) and "ProcessingFailedError" not in str(e):
                raise
            print(f"  direct upload: no clear answer ({no_key(e)[:120]}); waiting for Instagram to finish it")
            tries = 18  # a Reel that worked was ready within a minute
    for _ in range(tries):  # Instagram transcodes before it can publish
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
    try:
        r = requests.post(f"{GRAPH}/{ig}/media_publish", timeout=120, data={"creation_id": c["id"], "access_token": token})
    except requests.RequestException as e:
        raise Unsure(f"IG publish: no answer ({no_key(e)[:120]}); look on Instagram before sharing it again") from e
    if r.status_code >= 500:
        raise Unsure(f"IG publish -> {r.status_code}: {r.text[:200]}; look on Instagram before sharing it again")
    return _ok(r, "IG publish")["id"]


NO_PERMISSION = """{who} does not let the app post for this account any more ({code}). Posting starts again after:
1. Open the Instagram app with this channel's account: Settings > Account status. Clear any warning there, and check
   that the account type is Professional and that it is linked to the channel's Facebook Page.
2. developers.facebook.com > Tools > Graph API Explorer: choose the app, Generate Access Token with the six
   permissions in the README (Cross-posting, step 4). In the pop-up choose "Edit previous settings" and tick BOTH
   Pages and BOTH Instagram accounts, or the other channel stops.
3. GitHub > Settings > Secrets > Actions: save that token as META_USER_TOKEN.
4. GitHub > Actions > "Connect Facebook & Instagram" > Run workflow for channel {channel}, then for the other channel."""


def no_permission(cred: dict, who: str, e: Refused) -> None:
    """Say once, clearly and on the run's own page, what the owner has to do."""
    found = ""
    if who == "Instagram":
        try:
            page = requests.get(f"{GRAPH}/{cred['page_id']}", timeout=30, params={
                "fields": "instagram_business_account", "access_token": cred["page_token"]}).json()
            linked = (page.get("instagram_business_account") or {}).get("id")
            if "error" not in page:
                found = ("No Instagram account is linked to the Facebook Page now: link it again first (step 1)." if not linked
                         else "The Facebook Page is now linked to a different Instagram account." if linked != cred["ig_id"]
                         else "The account is still linked to the Page, so it is the permission or a limit on the account.")
        except (requests.RequestException, ValueError):
            pass
    text = NO_PERMISSION.format(who=who, code=f"error {e.code}", channel=CHANNEL)
    print(f"{who}: NOT CONNECTED (error {e.code}). {found}")
    print("::warning title=" + f"{who} is not connected::" + f"{found} {text}".strip().replace("%", "%25").replace("\n", "%0A"))
    if os.getenv("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(f"### {who} is not connected ({CHANNEL})\n\n{found}\n\n{text}\n")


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


FB_ONE_REQUEST = 90_000_000  # bytes; the films of 27 and 30 Dec 2026 (over 400 MB) got "413 too large", 93 MB went through


def _small_copy(video: Path) -> Path:
    """The film in 720p, small enough for one request to Facebook."""
    seconds = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                    str(video)], capture_output=True, text=True, check=True).stdout)
    rate = min(3000, int(FB_ONE_REQUEST * 8 * 0.95 / seconds / 1000) - 128)
    small = video.with_name("facebook.mp4")
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(video), "-vf", "scale=-2:720",
                    "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-b:v", f"{rate}k",
                    "-maxrate", f"{rate}k", "-bufsize", f"{2 * rate}k", "-c:a", "aac", "-b:a", "128k",
                    "-movflags", "+faststart", str(small)], check=True, timeout=1500)
    return small


def facebook_video(cred: dict, video: Path, title: str, text: str) -> str:
    page, token = cred["page_id"], cred["page_token"]
    if video.stat().st_size > FB_ONE_REQUEST:
        video = _small_copy(video)
    if video.stat().st_size > 90_000_000:  # in one request Facebook takes up to 100 MB (413 above it)
        url = f"https://graph-video.facebook.com/{GRAPH.rsplit('/', 1)[-1]}/{page}/videos"
        st = _ok(requests.post(url, timeout=120, data={
            "upload_phase": "start", "file_size": video.stat().st_size, "access_token": token}), "FB video start")
        vid, session, last = st["video_id"], st["upload_session_id"], -1
        with video.open("rb") as f:
            while int(st["start_offset"]) < int(st["end_offset"]):  # Facebook says which piece it wants next
                if int(st["start_offset"]) <= last:  # never an endless loop: it would hold up the next upload
                    raise RuntimeError("FB video: Facebook asks for the same piece again")
                last = int(st["start_offset"])
                f.seek(last)
                piece = f.read(int(st["end_offset"]) - int(st["start_offset"]))
                for again in range(4):
                    try:
                        r = requests.post(url, timeout=300, files={"video_file_chunk": ("piece", piece)}, data={
                            "upload_phase": "transfer", "upload_session_id": session,
                            "start_offset": st["start_offset"], "access_token": token})
                        if r.status_code < 500:
                            break
                    except requests.RequestException:
                        if again == 3:
                            raise
                    time.sleep(2 ** again)
                st = _ok(r, "FB video piece")
        _ok(requests.post(url, timeout=300, data={
            "upload_phase": "finish", "upload_session_id": session, "title": title, "description": text,
            "access_token": token}), "FB video finish")
        return vid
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


def is_permission(e: Exception) -> bool:
    return isinstance(e, Refused) and (e.code in (10, 190) or 200 <= e.code < 300)


def probe(cred: dict, video: Path, text: str) -> None:
    """Both ways to Instagram, tried without publishing ("Share to Facebook & Instagram" > test_only)."""
    with public_copy(video) as link:
        for name, url in (("public copy", link), ("sent directly", None)):
            if name == "public copy" and not link:
                continue
            try:
                print(f"  test '{name}': {instagram_reel(cred, video, text, video_url=url)}")
            except Exception as e:  # noqa: BLE001
                print(f"  test '{name}': REFUSED - {no_key(e)[:200]}")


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
    videos = [(OUT / "short.mp4", meta, film)]
    if film and SOCIAL_TEASERS.isdigit():  # a film's teasers are vertical Shorts: they go out as Reels
        for d in [OUT / "teaser", OUT / "teaser2", OUT / "teaser3"][:int(SOCIAL_TEASERS)]:
            try:
                t = json.loads((d / "metadata.json").read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            if t.get("youtube_url") and t.get("privacy") == "public" and (d / "work" / "short.mp4").exists():
                more = ("पूरी फ़िल्म YouTube पर देखें" if re.search("[\u0900-\u097f]", t["title"])
                        else "Watch the full film on YouTube")  # the teaser says "on the channel": here that is elsewhere
                t["social_caption"] = f"▶ {more}: {meta['title']}\n\n{t.get('social_caption') or ' '.join(t['hashtags'])}"
                videos.append((d / "work" / "short.mp4", t, False))

    jobs = []
    cred = None
    try:
        cred = meta_credentials()
    except Exception as e:  # noqa: BLE001
        print(f"Meta credentials unreadable: {e}")
    if os.getenv("IG_PROBE") and cred and cred.get("ig_id"):
        probe(cred, OUT / "short.mp4", caption(meta, 2200))
        return 0
    only = os.getenv("SHARE_TO", "all").strip().lower()  # all | instagram | facebook
    for video, m, wide in videos:
        text = caption(m, 2200)
        if cred and cred.get("page_id") and only in ("all", "facebook"):
            jobs.append(("Facebook", "Facebook Page " + ("video" if wide else "Reel"),
                         (lambda v=video, m=m, t=text: facebook_video(cred, v, m["title"], t)) if wide
                         else (lambda v=video, t=text: facebook_reel(cred, v, t))))
        if cred and cred.get("ig_id") and not wide and only in ("all", "instagram"):  # Reels are vertical
            def ig_job(v=video, t=five_tags(text)):
                with public_copy(v) as link:
                    if link:
                        try:
                            return instagram_reel(cred, v, t, video_url=link)
                        except Unsure:
                            raise
                        except (RuntimeError, requests.RequestException) as e:
                            if is_permission(e):
                                raise
                            print(f"  Instagram could not use the public copy ({no_key(e)[:160]}); sending the file directly")
                    return instagram_reel(cred, v, t)
            jobs.append(("Instagram", "Instagram Reel", ig_job))
    if only == "all" and all(os.getenv(k) for k in ("X_API_KEY", "X_API_SECRET", "X_ACCESS_TOKEN", "X_ACCESS_SECRET")):
        jobs.append(("X", "X post", lambda: x_post(meta)))
    if not jobs:
        print("No social accounts connected - skipping cross-posting.")
    closed = set()  # a platform without permission is asked once, not for every video
    for who, name, job in jobs:
        if who in closed:
            continue
        try:
            print(f"{name}: posted ({job()})")
        except Exception as e:  # noqa: BLE001 - one platform failing must not stop the others
            print(f"{name}: FAILED - {no_key(e)}")
            if is_permission(e) and who in ("Instagram", "Facebook"):
                closed.add(who)
                no_permission(cred, who, e)
    return 0


if __name__ == "__main__":
    sys.exit(main())
