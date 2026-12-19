"""AutoReels: one 60-second animated Hindi Short per day, posted to YouTube Shorts + Instagram Reels.

  python main.py                          # normal daily run (next series in the rotation)
  python main.py --series horror          # force a series: true_story | horror | trending
  python main.py --no-upload              # render only, don't post
  python main.py --episode file.json      # render an episode you wrote/edited by hand (no AI call)
  python main.py --dry-run --series magic --model gemini-flash-latest   # test: no posting, series memory untouched
  python main.py --research-only          # print today's trend signals / ideas
  python main.py --demo                   # stock-footage sample (old mode) without any keys
"""
from __future__ import annotations

try:  # use the OS certificate store (fixes SSL errors behind antivirus/corporate proxies on Windows)
    import truststore

    truststore.inject_into_ssl()
except ImportError:
    pass

import argparse
import json
import traceback
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

from pipeline.common import OUTPUT, add_history, load_config, load_env_file, log, setup_logging


# ---------------------------------------------------------------- posting
def publish(cfg: dict, meta, result: dict) -> dict:
    links: dict[str, str] = {}
    pc = cfg["publish"]
    if pc["youtube"]["enabled"] and pc["youtube"].get("upload_shorts" if meta.kind == "short" else "upload_long", True):
        from uploaders import youtube
        try:
            links["youtube"] = youtube.upload(cfg, meta, result["video"], result.get("thumbnail"))
        except Exception:
            log.error("YouTube upload failed:\n%s", traceback.format_exc())
    if meta.kind == "short" and pc["instagram"]["enabled"]:
        from uploaders import instagram
        try:
            links["instagram"] = instagram.upload(cfg, meta, result["video"])
        except Exception:
            log.error("Instagram upload failed:\n%s", traceback.format_exc())
    return links


def episode_meta(ep) -> SimpleNamespace:
    desc = ep.description
    if ep.is_fiction and "काल्पनिक" not in desc:
        desc += "\n\n(यह एक काल्पनिक कहानी है।)"
    if ep.sources:
        desc += "\n\nSources: " + "; ".join(ep.sources)
    return SimpleNamespace(kind="short", title=ep.youtube_title, description=desc, tags=ep.tags,
                           hashtags=ep.hashtags, instagram_caption=ep.instagram_caption)


# ---------------------------------------------------------------- animated series (default)
def run_animated(cfg: dict, args, run_dir: Path, upload: bool) -> None:
    from pipeline.animate import render_episode
    from pipeline.series import Episode, load_state, record_episode, save_state, todays_type, write_episode

    state = load_state()
    limit = cfg["series"].get("stop_after_episodes", 0)
    if limit and state["episode_count"] >= limit and not (args.episode or args.dry_run):
        log.info("stop_after_episodes=%d reached (%d made): nothing to do. Raise it in config.yaml to continue.", limit, state["episode_count"])
        return
    if args.episode:
        ep = Episode.model_validate_json(Path(args.episode).read_text(encoding="utf-8"))
    else:
        stype = args.series or todays_type(cfg, state)
        signals = ""
        if stype == "trending":
            from pipeline.research import collect_signals
            sig = {k: v for k, v in collect_signals(cfg).items() if k in ("Google Trends (today)", "YouTube trending")}
            signals = "\n\n".join(f"## {k}\n" + "\n".join(f"- {i}" for i in v) for k, v in sig.items())
        ep = write_episode(cfg, stype, state, signals)
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "episode.json").write_text(ep.model_dump_json(indent=2), encoding="utf-8")

    result = render_episode(cfg, ep, run_dir)
    meta = episode_meta(ep)
    links = publish(cfg, meta, result) if upload else {}
    if args.episode or args.dry_run:  # tests don't advance the series or touch history
        log.info("test run: %s", result["video"])
        return
    record_episode(state, ep, links)
    save_state(state)
    add_history({"topic": f"{ep.story_title} part {ep.part}", "kind": f"short/{ep.series_type}", "title": ep.youtube_title, "links": links})
    log.info("done: %s  %s", result["video"], links or "(not posted)")


# ---------------------------------------------------------------- stock-footage mode (original)
def publish_approved(cfg: dict, run: Path) -> None:
    """Post a video the user has approved: run = an output folder holding episode.json, final_short.mp4 and cover.jpg.
    Then the series memory moves forward (next part / next story)."""
    from pipeline.series import Episode, load_state, record_episode, save_state
    ep = Episode.model_validate_json((run / "episode.json").read_text(encoding="utf-8"))
    video, cover = run / "final_short.mp4", run / "cover.jpg"
    if not video.exists():
        raise SystemExit(f"no video in {run}")
    links = publish(cfg, episode_meta(ep), {"video": video, "thumbnail": cover if cover.exists() else None})
    log.info("posted: %s", links or "nothing (check accounts / publish settings)")
    if not links:
        raise SystemExit("nothing was posted; series memory not changed")
    state = load_state()
    record_episode(state, ep, links)
    save_state(state)
    add_history({"topic": f"{ep.story_title} part {ep.part}", "kind": f"short/{ep.series_type}", "title": ep.youtube_title, "links": links})


def queue_approved(run: Path, day: str | None = None) -> None:
    """Put an approved video in the posting queue: a GitHub release named queue-<YYYY-MM-DD> holding the episode,
    the video and the cover. The 'Post queued video' workflow posts the oldest one each morning at ~10 AM IST."""
    import shutil
    import subprocess
    from datetime import date, timedelta
    for f in ("episode.json", "final_short.mp4", "cover.jpg"):
        if not (run / f).exists():
            raise SystemExit(f"missing {f} in {run}")
    gh = shutil.which("gh") or r"C:\Program Files\GitHub CLI\gh.exe"
    tags = subprocess.run([gh, "release", "list", "--limit", "100", "--json", "tagName", "--jq", ".[].tagName"],
                          capture_output=True, text=True, check=True).stdout.split()
    if not day:   # next free day starting tomorrow
        d = date.today() + timedelta(days=1)
        while f"queue-{d.isoformat()}" in tags:
            d += timedelta(days=1)
        day = d.isoformat()
    tag = f"queue-{day}"
    subprocess.run([gh, "release", "create", tag, str(run / "episode.json"), str(run / "final_short.mp4"), str(run / "cover.jpg"),
                    "--title", f"Post on {day}", "--notes", "Approved video waiting to be posted (autoreels queue)."], check=True)
    log.info("queued for %s (%s)", day, tag)


def run_stock(cfg: dict, args, run_dir: Path, upload: bool) -> None:
    from pipeline.render import cleanup, render
    from pipeline.research import pick_topics
    from pipeline.script import write_script

    ideas = pick_topics(cfg)
    if args.research_only or not ideas:
        return
    results = []
    if cfg["videos"]["short"]["enabled"]:
        script = write_script(cfg, ideas[0], "short")
        run_dir.mkdir(parents=True, exist_ok=True)
        (run_dir / "script_short.json").write_text(script.model_dump_json(indent=2), encoding="utf-8")
        result = render(cfg, script, run_dir)
        links = publish(cfg, script, result) if upload else {}
        results.append({"title": script.title, "video": str(result["video"]), "links": links})
        add_history({"topic": ideas[0].topic, "kind": "short", "title": script.title, "links": links})
    (run_dir / "summary.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    cleanup(run_dir)


def run_demo(cfg: dict, run_dir: Path) -> None:
    from pipeline.render import render
    from pipeline.script import Scene, VideoScript
    s = VideoScript(
        kind="short", title="आपका दिल रोज़ कितना काम करता है?", hook="",
        scenes=[Scene(narration="आपका दिल हर दिन इतना खून पंप करता है कि एक छोटा टैंकर भर जाए।",
                      caption_en="Every day your heart pumps enough blood to fill a small tanker.", visual_query="heart"),
                Scene(narration="ऐसे ही facts के लिए follow करो।", caption_en="Follow for more facts.", visual_query="stars")],
        description="", tags=[], hashtags=[], instagram_caption="", thumbnail_text="दिल का कमाल", sources=[])
    log.info("demo done: %s", render(cfg, s, run_dir)["video"])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--series", choices=["true_story", "magic", "trending", "horror"])
    ap.add_argument("--episode", help="render this episode JSON instead of asking the AI")
    ap.add_argument("--no-upload", action="store_true")
    ap.add_argument("--dry-run", action="store_true", help="render only: no posting, series memory not updated")
    ap.add_argument("--model", help="override llm.model for this run, e.g. gemini-flash-latest")
    ap.add_argument("--research-only", action="store_true")
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--queue", metavar="RUN_DIR", help="approved video: queue it on GitHub to be posted at ~10 AM IST")
    ap.add_argument("--day", help="with --queue: posting date YYYY-MM-DD (default: next free day)")
    ap.add_argument("--publish", metavar="RUN_DIR", help="post an approved, already rendered video (output/<run>) and advance the series")
    args = ap.parse_args()

    setup_logging()
    load_env_file()
    cfg = load_config()
    if args.model:
        cfg["llm"]["model"] = args.model
    run_dir = OUTPUT / datetime.now().strftime("%Y-%m-%d_%H%M")
    upload = cfg["publish"].get("auto_post", True) and not args.no_upload and not args.dry_run

    if args.demo:
        return run_demo(cfg, run_dir)
    if args.publish:
        return publish_approved(cfg, Path(args.publish))
    if args.queue:
        return queue_approved(Path(args.queue), args.day)
    if args.research_only:
        from pipeline.research import pick_topics
        pick_topics(cfg)
        return
    if cfg.get("style", "animated") == "animated":
        run_animated(cfg, args, run_dir, upload)
    else:
        run_stock(cfg, args, run_dir, upload)


if __name__ == "__main__":
    main()
