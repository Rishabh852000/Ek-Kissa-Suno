"""Upload the finished parts of a Hindi story to YouTube; a whole story goes public within one day, by itself:
morning, afternoon and evening (09:00, 13:30, 19:00 Indian time; a fourth part at 21:00).
usage: python tools/post_youtube.py part1.json video1.mp4 cover1.jpg [part2.json video2.mp4 cover2.jpg ...] [--dry] [--first=2026-12-24T19:00]
--first sets the time of the first part by hand. A new story takes the first day that is still completely free. What was posted is kept in
data/youtube_posts.json, so a part is never uploaded twice.  --list shows the plan."""
import json, os, sys
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT)); os.chdir(ROOT)
import truststore; truststore.inject_into_ssl()
import yaml
for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
    if "=" in line and not line.startswith("#"):
        k, v = line.split("=", 1); os.environ.setdefault(k.strip(), v.strip())
from main import episode_meta
from pipeline.series import Episode
from uploaders import youtube

SLOTS = [(9, 0), (13, 30), (19, 0), (21, 0)]
LOG = ROOT / "data" / "youtube_posts.json"
posts = json.loads(LOG.read_text(encoding="utf-8")) if LOG.exists() else []
args = [a for a in sys.argv[1:] if not a.startswith("--")]
if "--list" in sys.argv:
    for p in posts: print(p["publish_at"], p["key"], p["link"])
    sys.exit()
assert args and len(args) % 3 == 0, __doc__
cfg = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8")); tz = ZoneInfo("Asia/Kolkata")
for js, video, cover in zip(args[::3], args[1::3], args[2::3]):
    ep = Episode.model_validate_json(Path(js).read_text(encoding="utf-8"))
    assert ep.language == "hi", "only Hindi videos belong on this channel"
    assert ep.platform == "youtube", "this is not the YouTube version (subscribe + bell); run tools/make_parts.py"
    assert Path(video).exists() and Path(cover).exists(), "video or cover is missing"
    key = Path(js).stem
    if any(p["key"] == key for p in posts): print("already uploaded:", key); continue
    story = key.rsplit("_p", 1)[0]; soon = datetime.now(tz) + timedelta(minutes=30)
    mine = [p["publish_at"] for p in posts if p["key"].rsplit("_p", 1)[0] == story]; used = {p["publish_at"][:10] for p in posts}
    day = datetime.now(tz).replace(second=0, microsecond=0)
    slots = [(day + timedelta(days=d)).replace(hour=h, minute=m) for d in range(60) for h, m in SLOTS[:max(3, ep.total_parts)]]
    first = next((a[8:] for a in sys.argv if a.startswith("--first=")), None)
    if first and not mine: day = datetime.fromisoformat(first).replace(tzinfo=tz); assert day > soon, "too late for that time"
    elif mine: day = next(x for x in slots if x > max(soon, datetime.fromisoformat(max(mine))))
    else: day = next(x for x in slots if x > soon and (x.hour, x.minute) == SLOTS[0] and x.date().isoformat() not in used)
    if "--dry" in sys.argv: link = "(dry)"
    else: link = youtube.upload(cfg, episode_meta(ep), Path(video), Path(cover), day.isoformat())
    posts.append({"key": key, "title": ep.youtube_title, "publish_at": day.isoformat(), "link": link})
    if "--dry" not in sys.argv:
        LOG.parent.mkdir(exist_ok=True); LOG.write_text(json.dumps(posts, ensure_ascii=False, indent=1), encoding="utf-8")
    print(day.isoformat(), key, link)
