"""Stock footage from Pexels (free API key: https://www.pexels.com/api/)."""
from __future__ import annotations

import os
from pathlib import Path

import requests

from .common import log

API = "https://api.pexels.com/videos/search"


def _pick_file(video: dict, portrait: bool, target_h: int) -> dict | None:
    files = [f for f in video.get("video_files", []) if f.get("width") and f.get("height") and f.get("file_type") == "video/mp4"]
    files = [f for f in files if (f["height"] > f["width"]) == portrait] or files
    if not files:
        return None
    # Closest to target resolution, preferring >= target (avoids blurry upscales and huge 4K downloads)
    return min(files, key=lambda f: (f["height"] < target_h * 0.66, abs(f["height"] - target_h)))


def find_clip(query: str, portrait: bool, target_h: int, used_ids: set[int], out_dir: Path, min_seconds: float) -> Path | None:
    key = os.environ.get("PEXELS_API_KEY", "").strip()
    if not key:
        return None
    queries = [query, " ".join(query.split()[:2]), query.split()[0]]
    for q in dict.fromkeys(queries):
        try:
            r = requests.get(
                API,
                headers={"Authorization": key},
                params={"query": q, "orientation": "portrait" if portrait else "landscape", "per_page": 15, "size": "medium"},
                timeout=30,
            )
            r.raise_for_status()
        except Exception as e:
            log.warning("pexels search '%s' failed: %s", q, e)
            continue
        videos = r.json().get("videos", [])
        # Prefer clips long enough for the scene, then the rest.
        videos.sort(key=lambda v: v.get("duration", 0) < min_seconds)
        for v in videos:
            if v["id"] in used_ids:
                continue
            f = _pick_file(v, portrait, target_h)
            if not f:
                continue
            dest = out_dir / f"pexels_{v['id']}.mp4"
            if not dest.exists():
                with requests.get(f["link"], stream=True, timeout=120) as resp:
                    resp.raise_for_status()
                    with open(dest, "wb") as fh:
                        for chunk in resp.iter_content(1 << 20):
                            fh.write(chunk)
            used_ids.add(v["id"])
            return dest
    log.warning("no footage found for '%s', using a background colour", query)
    return None
