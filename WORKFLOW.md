# How videos are made now

Claude, in the Claude desktop app on this laptop, writes the stories itself. Gemini is no longer used. There is no daily schedule on GitHub.

1. The owner asks for a video ("video banao"), from the laptop or the phone. The laptop and the app must be on.
2. Claude decides which series is next, using `series.rotation` in `config.yaml` and `data/series.json`:
   - `true_story`: a documented true story from any country and any era.
   - `magic`: an original fairy tale (परी कथा), no black magic.
   Every story is told in 3-4 PARTS of about 60-75 seconds each (10-13 scenes, 115-140 words a part; owner, 2026-12-23).
   Each part but the last stops at an exciting open question ("आगे क्या होता है, देखने के लिए सब्सक्राइब कीजिए!", Instagram "फॉलो कीजिए!"); later parts open with a short reminder.
   Write the whole story in `<name>_full.json` with a `parts` list, then `python tools/make_parts.py <name>_full.json` writes one file per part. Hindi: `parts` = YouTube (3-4 parts, end card Subscribe + bell), `parts_instagram` = Instagram (2 parts, at most 3, each max 60 s, end card Follow, Like, Share).
   `python tools/youtube_text.py <part.json> <out.txt>` writes the YouTube title, description and tags.
3. Claude writes the episode JSON in `animation/samples/`, following the rules in `pipeline/series.py`:
   - every place shown matches the words of the line;
   - thought clouds (`bubble.kind = "think"`);
   - a mood and a speaker on every line;
   - the last line gives the payoff and "ऐसी और कहानियों के लिए Follow करें!".
   - Each true story is also made in German for TikTok: same scenes, `"language": "de"`, German narration, title and caption
     (example: `animation/samples/de_saroo_full.json`). The German voice is set in `config.yaml` under `voice.languages`.
   - every scene lists what the line names in `must_show`; `python tools/check_scenes.py <episode.json> <folder>` must pass, and the large sheets must be looked at, before rendering.
4. Claude renders it and sends the video to the owner:
   `python main.py --dry-run --episode animation/samples/<file>.json`
5. When the owner says OK, Claude posts it and the series memory moves to the next part:
   `python main.py --publish output/<run folder>`
   This needs YouTube and Instagram connected first (see README).

`data/series.json` keeps the list of stories already told, so none is repeated.

## Characters (since 2026-12-22)

All new videos use `style: "human"`: detailed people (`animation/human.js`) in detailed places (`animation/sets2.js`). Give every person `clothes`, `beard_style`, `hair` and `hair_color` that fit their age, job, country and year. Only true events, facts or science: no magic, fantasy or horror. Example: `animation/samples/style_human_test.json`.

Before rendering also run `python tools/check_smooth.py episode.json animation`: heads must not jump from frame to frame (angle under about 0.2 degrees; values near 180 or 360 are only a mirrored person). People are drawn three-quarter, head and chest always to the same side. Colours stay bright.

**Approved standard (owner, 2026-12-22):** every video, Hindi and German, uses this pipeline: human style, travelling camera, smooth movement, bright colours. The end card shows the channel logo with its name (`animation/assets/logo_hi.png` or `logo_de.png`, chosen by the episode language) and below it Follow, Like, Share. No "समाप्त" or "Ende".

## Hill kit (animation/hill.js, 2026-12-23)

Settings `hill` (`level` 0-100 or [from, to] = how far the ridge is cut open) and `route` (map; `level` 55, 70 or 15 km; village/town names are fixed for the Manjhi story, change them for another). Action `hammer` (put prop `rockface` 0.0715 to the right of the person's x). Gear `hammer`, `headpot`, `basket`. Props `hot_sun`, `bullock_cart`, `bicycle`, `wife_photo`, `manjhi_photo`, `stamp`, `year_counter`, `broken_pot`, `width_arrow`. Example: `animation/samples/hi_manjhi_full.json`.

Thumbnail options in `thumb`: `face_pos` (percent, lower = face moves down in the circle), `bg_shift`, `arrow` (true/false), `badge`.

## Ocean kit (animation/raft.js, 2026-12-24)

Settings `ocean` (water line = GROUND+62; people on the raft stand normally, swimmers get `y: -215`), `underwater`, `ship_cabin`, `port` (sign says बेलेम, ब्राज़ील: change it for another story), `seamap` (level 1 = ship's way, 2 = raft's drift, 1200 km). Night + rain in `ocean` = storm.
Props: raft, supplies, supplies_empty, rain_sheet, fish_rack, tie_rope, fishing, shark_catch, shark_fins, gull, hook, nail_hook, day_counter (`level: [1, 133]`), wave_shirt, plank, storm_wave, cargo_ship (+ torpedo, ship_sinking), uboat, freighter, plane, boat_far, boat_near, boat_big, coast, green_water, medal, navy_manual, weight_scale. Gear `lifejacket`.
The Poon Lim story is written by `tools/stories/hi_poonlim.py`: a compact way to write a full story with parts for both platforms. Do not use the effect `shake`: the owner dislikes vibration.
