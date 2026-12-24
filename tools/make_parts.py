"""Split a full story into its parts. The full episode JSON holds "parts": a list, one entry per part:
  {"scenes": [0, 1, {"from": 9, "narration": "...", "level": 70}, ...], "youtube_title": "...", "instagram_caption": "...",
   "cover_scene": 0, "cover_text": "...", "thumb": {...}}
A number takes that scene unchanged; an object copies scene "from" and changes the given keys. Every other key replaces the
episode key for this part (cover_scene, bg_scene and face_scene count within the part).
Hindi: "parts" is the YouTube version (3-4 parts, _p1.json ...), "parts_instagram" the Instagram version (2 parts, _ig1.json, _ig2.json);
the end cards differ (subscribe + bell / follow, like, share).
usage: python tools/make_parts.py animation/samples/hi_x_full.json   ->  animation/samples/hi_x_p1.json, _p2.json ..."""
import copy, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pipeline.series import Episode

src = Path(sys.argv[1]); full = json.loads(src.read_text(encoding="utf-8")); hi = full.get("language", "hi") == "hi"
sets = [("p", "youtube" if hi else "", full.pop("parts")), ("ig", "instagram", full.pop("parts_instagram", []))]
for short, platform, parts, n, p in [(a, b, c, n, p) for a, b, c in sets for n, p in enumerate(c, 1)]:
    p = dict(p); ep = copy.deepcopy(full); scenes = []
    for s in p.pop("scenes"):
        if isinstance(s, int): scenes.append(copy.deepcopy(full["scenes"][s])); continue
        s = dict(s); sc = copy.deepcopy(full["scenes"][s.pop("from")]); sc.update(s)
        if "narration" in s: sc["caption_en"] = s["narration"]
        scenes.append(sc)
    ep.update(p); ep.update(scenes=scenes, part=n, total_parts=len(parts), platform=platform)
    Episode.model_validate(ep)
    for k, i in [("cover_scene", ep["cover_scene"])] + [(k, ep.get("thumb", {}).get(k, 0)) for k in ("bg_scene", "face_scene")]:
        assert 0 <= i < len(scenes), f"part {n}: {k} {i} is outside its {len(scenes)} scenes"
    out = src.with_name(src.stem.replace("_full", "") + f"_{short}{n}.json")
    out.write_text(json.dumps(ep, ensure_ascii=False, indent=1), encoding="utf-8")
    print(out.name, len(scenes), "scenes", sum(len(s["narration"].split()) for s in scenes), "words")
