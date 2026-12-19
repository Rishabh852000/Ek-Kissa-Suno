"""Three rotating story series with memory.

Day 1 true story, day 2 horror, day 3 trending news, then repeat. Each series runs
as a multi-part story; the AI gets a summary of earlier parts so the next part continues
the same story with the same characters.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Literal, Optional

from pydantic import BaseModel, Field

from .common import DATA, log
from .llm import ask_structured

SERIES_FILE = DATA / "series.json"
SeriesType = Literal["true_story", "magic", "trending", "horror"]

# ---------------------------------------------------------------- episode format (what the AI writes)
Color = Literal["red", "orange", "yellow", "green", "teal", "blue", "navy", "purple", "pink", "brown", "black", "white", "grey", "maroon"]
Setting = Literal["mountain_snow", "city", "village", "haveli", "room", "forest", "office", "palace", "magic_forest"]
Action = Literal["stand", "walk", "run", "talk", "point", "shock", "scared", "fall", "lie", "sleep", "sit", "get_up", "kneel", "cry",
                 "look_back", "cast_spell", "appear", "float", "approach", "vanish"]
Expression = Literal["neutral", "happy", "sad", "scared", "shocked", "angry", "determined", "sleeping"]
Effect = Literal["shake", "lightning", "flicker", "heartbeat", "red_flash", "darkness", "sparkles", "magic_burst"]
PropType = Literal["tree", "dead_tree", "car", "lamp_post", "tent", "rock", "campfire", "candle", "magic_lamp", "treasure"]


class Look(BaseModel):
    gender: Literal["male", "female"]
    age: Literal["child", "young", "adult", "old"]
    skin: Literal["light", "medium", "dark"]
    hair: Literal["short", "long", "bun", "bald", "cap", "beanie", "turban", "crown"]
    outfit: Color
    pants: Color
    mustache: bool
    beard: bool
    glasses: bool


class CastMember(BaseModel):
    id: str = Field(description="short lowercase latin id, e.g. 'ravi'")
    name: str = Field(description="name as said in the story, in Devanagari")
    kind: Literal["person", "ghost", "genie"]
    look: Look


class SceneChar(BaseModel):
    id: str = Field(description="cast id")
    x: float = Field(description="horizontal position 0 (left) .. 1 (right)")
    action: Action
    to_x: Optional[float] = Field(description="for walk/run/approach: where they move to (0..1); else null")
    facing: Literal["left", "right", "auto"]
    expression: Expression


class Prop(BaseModel):
    type: PropType
    x: float


class Bubble(BaseModel):
    by: str = Field(description="cast id of the speaker")
    text: str = Field(description="max 4 words, Devanagari")


class SceneSpec(BaseModel):
    narration: str = Field(description="ONE short spoken sentence, 8-14 words, Devanagari")
    caption_en: str
    setting: Setting
    time: Literal["day", "dusk", "night"]
    weather: Literal["none", "rain", "snow", "blizzard", "fog"]
    camera: Literal["wide", "medium", "close", "zoom_in", "zoom_out", "crash_zoom", "pan", "dolly", "follow",
                    "crane_up", "crane_down", "orbit"]
    focus: str = Field(description="cast id the camera focuses on")
    characters: list[SceneChar] = Field(description="1-3 characters visible in this scene")
    props: list[Prop]
    effects: list[Effect]
    card: Optional[str] = Field(description="optional time-jump card like 'अगली रात...' or a year; else null")
    bubble: Optional[Bubble]
    headline: Optional[str] = Field(description="trending series only: short factual headline banner; else null")


class Episode(BaseModel):
    series_type: SeriesType
    story_title: str = Field(description="short story name shown on screen, Devanagari, max 18 characters")
    part: int
    total_parts: int = Field(description="planned number of parts: 2 or 3 for stories (one story must finish in 2-3 parts), 1-2 for trending")
    is_fiction: bool
    cast: list[CastMember]
    scenes: list[SceneSpec]
    youtube_title: str = Field(description="see PACKAGING rules")
    description: str = Field(description="2-3 short Hindi lines teasing the story (no spoilers of the twist) + question for comments")
    tags: list[str] = Field(description="10-15 search tags, Hindi + Hinglish + English")
    hashtags: list[str] = Field(description="see PACKAGING rules")
    instagram_caption: str = Field(description="see PACKAGING rules")
    cover_scene: int = Field(description="0-based index of the most dramatic, visually striking scene: used as the cover image")
    cover_text: str = Field(description="2-4 word Devanagari cover hook, huge text on the thumbnail, e.g. 'वो ज़िंदा था!'")
    story_so_far: str = Field(description="English summary of everything that happened up to the end of THIS part (for writing the next part)")
    next_part_plan: str = Field(description="English: what happens in the next part (empty if final part)")
    sources: list[str] = Field(description="true_story/trending: where the facts are documented; horror: empty")


# ---------------------------------------------------------------- memory
def load_state() -> dict:
    if SERIES_FILE.exists():
        return json.loads(SERIES_FILE.read_text(encoding="utf-8"))
    return {"episode_count": 0, "active": {}, "finished": {"true_story": [], "horror": [], "trending": []}}


def save_state(state: dict) -> None:
    DATA.mkdir(exist_ok=True)
    SERIES_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def todays_type(cfg: dict, state: dict) -> SeriesType:
    rot = cfg["series"]["rotation"]
    return rot[state["episode_count"] % len(rot)]


def record_episode(state: dict, ep: Episode, links: dict) -> None:
    state["episode_count"] += 1
    if ep.part >= ep.total_parts:
        state["active"].pop(ep.series_type, None)
        state["finished"].setdefault(ep.series_type, []).append(ep.story_title)
    else:
        state["active"][ep.series_type] = {
            "story_title": ep.story_title, "part": ep.part, "total_parts": ep.total_parts, "is_fiction": ep.is_fiction,
            "cast": [c.model_dump() for c in ep.cast], "story_so_far": ep.story_so_far, "next_part_plan": ep.next_part_plan,
            "sources": ep.sources, "updated": datetime.now(timezone.utc).isoformat(),
        }
    state.setdefault("log", []).append({"date": datetime.now(timezone.utc).isoformat(), "type": ep.series_type,
                                         "title": ep.story_title, "part": ep.part, "links": links})
    state["log"] = state["log"][-200:]


# ---------------------------------------------------------------- writing an episode
KIT = """ANIMATION KIT (you can only use these building blocks):
- settings: mountain_snow, city, village, haveli (old haunted mansion, outside), room (old bedroom interior with window, bed, door, portrait), forest, office,
  palace (fairy-tale castle outside), magic_forest (glowing mushrooms, fireflies)
- time: day | dusk | night. weather: none | rain | snow | blizzard | fog
- camera: wide (establishing), medium (slow push-in), close (face), zoom_in (slow dramatic push), zoom_out (reveal: from a face
  out to the whole scene), crash_zoom (sudden fast zoom onto the focus: shocks, twists), pan, dolly (sideways tracking with
  strong parallax), follow (moving character), crane_up (camera rises away: endings, loneliness, scale), crane_down (descends
  onto the subject: arrivals, openings), orbit (swings around the focus with a tilt: tension, big decisions)
  Use at least 6 different camera moves per episode and never the same move twice in a row. Scene 1 should usually be
  crash_zoom, crane_down or zoom_out for a strong opening.
- actions (people): stand, walk, run (use to_x), talk (mouth + gestures), point, shock (jump, arms up), scared (trembling crouch),
  fall (collapses), lie, sleep, sit, get_up, kneel, cry, look_back
- cast_spell (person raises a hand, glitter swirls from it)
- cast kinds: person, ghost (white faceless spirit), genie (friendly blue genie with a turban). person hair 'crown' = king/queen/prince/princess
- actions (ghost/genie only): appear (fades in), float, approach (use to_x), vanish
- expressions: neutral, happy, sad, scared, shocked, angry, determined, sleeping
- effects: shake, lightning, flicker (lights going off/on), heartbeat (red pulse), red_flash, darkness, sparkles (floating glitter), magic_burst (glowing ring + glitter at the focus character)
- props: tree, dead_tree, car, lamp_post, tent, rock, campfire, candle, magic_lamp (glowing genie lamp), treasure (glowing chest)
- character x positions: 0 = left .. 1 = right; keep people 0.15 apart. A character with no matching action just stands.
- bubble: tiny speech bubble (max 4 words). card: big time-jump card ("अगली सुबह...", "1996"). headline: news banner (trending only)."""

RULES = {
    "true_story": """TRUE STORY series: a real, well-documented story (history, survival, crime solved, science, sport, India or world).
Every fact must be documented (list sources). You may simplify, but never invent names, numbers, quotes or events.
Pick stories with drama and a twist that can be told completely in 2-3 parts. Not about private individuals or minors; no graphic violence.""",
    "magic": """MAGIC series: a brand-new ORIGINAL Indian-flavoured magical story (जादुई कहानी) every time: wishes, a magic lamp
or genie, enchanted forests, kings and clever village kids, talking animals, cursed princes, a lesson in kindness or cleverness.
Invent fresh characters and a fresh plot each time (never retell Aladdin, Alibaba, Panchatantra, Disney or any existing story;
no "genie in a lamp grants three wishes" set-up - if a genie appears, give it a new origin and a new twist).
The whole story finishes in 2 or 3 parts, with a twist and a satisfying, feel-good ending. Family-friendly, wonder and humour.
Set is_fiction = true.""",
    "horror": """HORROR series: an ORIGINAL fictional Indian horror story (haveli, village, highway, hostel, old house...).
Build dread and end every part on a cliffhanger. Spooky, not gory. No real people, places named as real crime scenes, or religion-mocking.
Set is_fiction = true and say "काल्पनिक कहानी" in the description.""",
    "trending": """TRENDING NEWS series: an animated explainer of a real news story that is trending NOW (use the signals below).
Use only facts reported by major outlets; phrase allegations as "रिपोर्ट्स के मुताबिक" / "आरोप है". Never add invented details,
private conversations, or affairs/crimes that are not confirmed. Skip stories about deaths of private people, minors, sexual content,
communal/religious conflict, or elections. 1-2 parts. Use the headline field on the first scene.""",
}


def write_episode(cfg: dict, series_type: SeriesType, state: dict, signals_text: str = "") -> Episode:
    ch, sc = cfg["channel"], cfg["series"]
    active = state["active"].get(series_type)
    done = state["finished"].get(series_type, [])[-30:]
    if active:
        task = f"""Write PART {active['part'] + 1} of {active['total_parts']} of the ongoing story "{active['story_title']}".
Story so far: {active['story_so_far']}
Planned next: {active['next_part_plan']}
Reuse EXACTLY this cast (same ids, names and looks), adding new members only if the story needs them:
{json.dumps(active['cast'], ensure_ascii=False)}
Scene 1 is a 1-line fast recap starting with "पिछले भाग में..."; then continue the story."""
    else:
        task = f"""Start a NEW story (part 1). Choose total_parts. Do not repeat these earlier stories: {done or 'none'}."""
    final_rule = "If this is the final part, give a satisfying ending." if active and active['part'] + 1 >= active['total_parts'] else \
        "End on a strong cliffhanger that makes people follow for the next part."

    system = f"""You are the head writer and director of a viral Hindi animated story channel ("{ch['name']}") for {ch['audience']}.
Your episodes are FAST: a hook in the first 2 seconds, something visibly happening in every scene, no slow description.
Narration is spoken {ch.get('style', 'hinglish')} Hindi in Devanagari, like a gripping storyteller, short punchy sentences."""
    prompt = f"""{RULES[series_type]}

{task}

FORMAT: about {sc['target_seconds']} seconds total: {sc['scenes_min']}-{sc['scenes_max']} scenes, each with ONE short narration sentence
(8-14 words, ~{sc['target_words']} words in total). Every scene must SHOW what the narration says using the kit: change camera or
setting often, use actions and expressions, a bubble now and then, effects for tension. Never more than 3 characters in a scene.
VISUAL VARIETY: use at least 3 different settings (and change time of day) across the episode; never more than 4 scenes in a row
in the same setting. Characters who share a scene stand close together (x values within 0.35 of each other) so they stay big on screen.
{final_rule}

HOOK: scene 1 must stop the scroll in under 2 seconds: start mid-action or with a shocking fact/question
(e.g. "1996 में एवरेस्ट पर एक आदमी मरा हुआ मान लिया गया... फिर वो खुद चलकर लौटा।"). Never start with "आज हम..." or greetings.

PACKAGING (for maximum reach in India; videos go out on alternate days at {cfg['series'].get('post_time_ist', '7 PM')} IST,
so the next part of this story comes out in {len(cfg['series']['rotation'])} days):
- youtube_title: under 60 characters, Hindi (Devanagari) with a curiosity gap, ends with "| Part N" (English word Part), max 1 emoji.
  Do not reveal the twist. Example: "मरा हुआ आदमी बर्फ़ से उठकर चल पड़ा 😱 | Part 1"
- instagram_caption: line 1 = a hook under 90 characters; line 2-3 = teaser; then a question that invites comments
  (e.g. "आप उसकी जगह होते तो क्या करते? 👇"); then when the next part comes ("Part 2 परसों शाम 7 बजे"); no hashtags inside.
- hashtags: 6-8 total: #shorts and #reels, 2 broad Hindi ones (#hindi #hindikahani or #hindinews), 2-3 topic-specific ones
  (person/place/event, Latin letters, no spaces). No banned/spammy tags like #viral #fyp #foryou.
- cover_scene and cover_text: the single most dramatic moment and a 2-4 word hook that makes people tap.
- Facts in packaging follow the same rules as the story: true stories and news must stay accurate; never clickbait with false claims.

{KIT}

{('LIVE TREND SIGNALS:' + chr(10) + signals_text) if series_type == 'trending' else ''}

Set series_type="{series_type}", part={(active['part'] + 1) if active else 1}."""
    ep = ask_structured(system, prompt, Episode, model=cfg["llm"]["model"], max_tokens=16000)
    log.info("episode: [%s] %s - part %d/%d, %d scenes", ep.series_type, ep.story_title, ep.part, ep.total_parts, len(ep.scenes))
    return ep
