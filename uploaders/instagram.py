"""Instagram Reels via the Instagram Graph API, using resumable upload
(the file is sent directly; no public video URL needed).

Needs: IG_USER_ID, IG_ACCESS_TOKEN (Instagram Business/Creator account linked to a Facebook Page).
Optional: IG_GRAPH_HOST (default graph.facebook.com; use graph.instagram.com with Instagram-Login tokens).
"""
from __future__ import annotations

import os
import time
from pathlib import Path

import requests

from pipeline.common import env, log
from pipeline.script import VideoScript

VERSION = "v23.0"


def upload(cfg: dict, script: VideoScript, video: Path) -> str:
    host = os.environ.get("IG_GRAPH_HOST", "graph.facebook.com").strip()
    user_id, token = env("IG_USER_ID"), env("IG_ACCESS_TOKEN")
    caption = f"{script.instagram_caption}\n\n{' '.join(script.hashtags)}"[:2200]
    base = f"https://{host}/{VERSION}"

    # 1) create a Reels container for resumable upload
    r = requests.post(f"{base}/{user_id}/media", data={
        "media_type": "REELS", "upload_type": "resumable", "caption": caption,
        "share_to_feed": str(cfg["publish"]["instagram"].get("share_to_feed", True)).lower(),
        "access_token": token,
    }, timeout=60)
    r.raise_for_status()
    container = r.json()["id"]

    # 2) upload the bytes
    size = video.stat().st_size
    with open(video, "rb") as f:
        up = requests.post(
            f"https://rupload.facebook.com/ig-api-upload/{VERSION}/{container}",
            headers={"Authorization": f"OAuth {token}", "offset": "0", "file_size": str(size)},
            data=f, timeout=600,
        )
    up.raise_for_status()

    # 3) wait for Instagram to process it
    for _ in range(60):
        s = requests.get(f"{base}/{container}", params={"fields": "status_code,status", "access_token": token}, timeout=30)
        s.raise_for_status()
        code = s.json().get("status_code")
        if code == "FINISHED":
            break
        if code in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Instagram processing failed: {s.json()}")
        time.sleep(10)
    else:
        raise RuntimeError("Instagram processing timed out")

    # 4) publish
    p = requests.post(f"{base}/{user_id}/media_publish", data={"creation_id": container, "access_token": token}, timeout=60)
    p.raise_for_status()
    media_id = p.json()["id"]
    link = requests.get(f"{base}/{media_id}", params={"fields": "permalink", "access_token": token}, timeout=30).json()
    url = link.get("permalink", media_id)
    log.info("instagram: published %s", url)
    return url
