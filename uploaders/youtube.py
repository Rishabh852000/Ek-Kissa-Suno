"""YouTube upload via the official YouTube Data API v3.

Needs: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN (run tools/get_youtube_token.py once).
"""
from __future__ import annotations

import time
from pathlib import Path

from google.oauth2.credentials import Credentials
from httplib2 import HttpLib2Error
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload

from pipeline.common import env, log
from pipeline.script import VideoScript

SCOPES = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube"]


def _service():
    creds = Credentials(
        token=None,
        refresh_token=env("YT_REFRESH_TOKEN"),
        client_id=env("YT_CLIENT_ID"),
        client_secret=env("YT_CLIENT_SECRET"),
        token_uri="https://oauth2.googleapis.com/token",
        scopes=SCOPES,
    )
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


def upload(cfg: dict, script: VideoScript, video: Path, thumbnail: Path | None = None, publish_at: str | None = None) -> str:
    """publish_at: ISO time with zone; YouTube then publishes the video by itself (the laptop may be off)."""
    yc = cfg["publish"]["youtube"]
    title = script.title.strip()
    if script.kind == "short" and "#shorts" not in title.lower():
        title = (title[:90] + " #Shorts").strip()
    description = f"{script.description}\n\n{' '.join(script.hashtags)}"
    body = {
        "snippet": {
            "title": title[:100],
            "description": description[:4900],
            "tags": script.tags[:30],
            "categoryId": yc.get("category_id", "27"),
            "defaultLanguage": cfg["channel"].get("language", "hi"),
            "defaultAudioLanguage": cfg["channel"].get("language", "hi"),
        },
        "status": {
            "privacyStatus": yc.get("privacy", "public"),
            "selfDeclaredMadeForKids": False,
            "containsSyntheticMedia": bool(yc.get("contains_synthetic_media", False)),
        },
    }
    if publish_at:
        body["status"].update(privacyStatus="private", publishAt=publish_at)
    yt = _service()
    req = yt.videos().insert(part="snippet,status", body=body,
                             media_body=MediaFileUpload(str(video), chunksize=2 << 20, resumable=True, mimetype="video/mp4"))
    resp, broken = None, 0
    while resp is None:
        try:
            status, resp = req.next_chunk(num_retries=5)
        except (OSError, HttpLib2Error) as e:   # connection lost: go on from where YouTube has the file, never start a second video
            broken += 1
            if broken > 8:
                raise
            log.warning("youtube: connection lost (%s), trying again", type(e).__name__)
            req._in_error_state = True
            time.sleep(min(60, 5 * broken))
            continue
        if status:
            log.info("youtube upload %d%%", int(status.progress() * 100))
    vid = resp["id"]
    log.info("youtube: uploaded https://youtu.be/%s", vid)

    if thumbnail and thumbnail.exists():
        try:
            yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(thumbnail), mimetype="image/jpeg")).execute()
        except HttpError as e:  # custom thumbnails need a phone-verified channel
            log.warning("youtube: thumbnail not set (is the channel verified?): %s", e)
    return f"https://youtu.be/{vid}"
