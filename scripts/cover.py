#!/usr/bin/env python3
"""Gives this run's Shorts their own cover picture, after YouTube has processed them.

YouTube uses the cover of a Short only when it is set after the video has been processed (thumbnails.set,
since 3 November 2026). Set right after the upload, as for a film, it is accepted, but the Short keeps a
random middle frame. Runs after the upload has been recorded; best effort, always ends with exit code 0.
"""
from __future__ import annotations

import sys
import time

import pipeline as p

WAIT_MIN = 10


def state(item: dict) -> str:
    """ready, failed or wait"""
    done = item.get("processingDetails", {}).get("processingStatus")
    up = item.get("status", {}).get("uploadStatus")
    if done == "succeeded" or (done in (None, "terminated") and up == "processed"):
        return "ready"
    return "failed" if done == "failed" or up in ("failed", "rejected", "deleted") else "wait"


def main() -> int:
    listed = p.OUT / "covers.txt"
    waiting = dict(line.split(" ", 1) for line in listed.read_text(encoding="utf-8").splitlines()) \
        if listed.exists() else {}
    if not waiting:
        print("No Short was uploaded in this run.")
        return 0
    try:
        from googleapiclient.http import MediaFileUpload
        yt, end = p.youtube_client(), time.monotonic() + WAIT_MIN * 60
        while True:
            got = yt.videos().list(part="status,processingDetails", id=",".join(waiting)).execute()
            for item in got.get("items") or []:
                vid, now = item["id"], state(item)
                if now == "wait" or vid not in waiting:
                    continue
                thumb = waiting.pop(vid)
                if now == "failed":
                    print(f"{vid}: YouTube could not process the video")
                    continue
                try:
                    res = yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(
                        thumb, mimetype="image/jpeg")).execute()
                    used = any("shortsAspectRatio" in x for x in res.get("items") or [])
                    print(f"{vid}: cover set" + ("" if used else " (the answer does not name a Shorts cover)"))
                except Exception as e:  # noqa: BLE001
                    print(f"{vid}: cover not set ({p._http_status(e) or type(e).__name__})")
            if not waiting or time.monotonic() > end:
                break
            time.sleep(20)
        if waiting:
            print(f"Still being processed after {WAIT_MIN} minutes, no cover: {', '.join(waiting)}")
    except Exception as e:  # noqa: BLE001
        print(f"::warning::the cover was not set ({p._http_status(e) or type(e).__name__})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
