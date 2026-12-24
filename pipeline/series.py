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
from pydantic.json_schema import SkipJsonSchema

from .common import DATA, log
from .llm import ask_structured, research_with_search

SERIES_FILE = DATA / "series.json"
SeriesType = Literal["true_story", "magic", "trending", "horror"]

# ---------------------------------------------------------------- episode format (what the AI writes)
Color = Literal["red", "orange", "yellow", "green", "teal", "blue", "navy", "purple", "pink", "brown", "black", "white", "grey", "maroon"]
Setting = Literal["mountain_snow", "city", "village", "haveli", "room", "forest", "office", "palace", "magic_forest", "station", "train", "cave", "sky", "plane", "hospital", "mine", "sea", "deep", "galley", "ship_toilet", "air_room", "murky", "chamber", "beach", "hill", "route", "ocean", "underwater", "ship_cabin", "port", "seamap", "liner_sea", "liner_deck", "under_keel"]
Action = Literal["stand", "walk", "run", "talk", "point", "shock", "scared", "fall", "lie", "sleep", "sit", "get_up", "kneel", "cry",
                 "look_back", "phone_call", "cast_spell", "appear", "float", "approach", "vanish", "stone", "falling", "hug", "swim", "tumble", "hammer"]
Expression = Literal["neutral", "happy", "sad", "scared", "shocked", "angry", "determined", "sleeping"]
Effect = Literal["shake", "lightning", "flicker", "heartbeat", "red_flash", "darkness", "sparkles", "magic_burst", "spell_beam", "transform", "magic_circle", "portal", "glow", "confetti", "fireworks", "freeze", "slowmo", "helmet_cam"]
PropType = Literal["tree", "dead_tree", "car", "lamp_post", "tent", "rock", "campfire", "candle", "magic_lamp", "treasure", "phone_viral", "tv_news", "trophy", "rocket", "crystal_ball", "magic_book", "potion", "magic_mirror", "magic_gem", "airplane", "airplane_crash", "river", "hospital_bed", "cake", "cake_blown", "cake_cut", "balloons", "gift_box", "banner", "phone", "laptop", "wall_clock", "sofa", "cake_small", "door", "rockfall", "tug", "coast", "crew12", "big_wave", "sinking", "candles11", "wreck", "cutaway", "depth", "dive_ship", "capsize", "mattress", "light", "light_off", "crabs", "arrows", "cola", "wife_thought", "hand", "grip", "certificate", "rockface", "hot_sun", "bullock_cart", "bicycle", "wife_photo", "manjhi_photo", "stamp", "year_counter", "broken_pot", "width_arrow", "raft", "cargo_ship", "torpedo", "ship_sinking", "uboat", "freighter", "plane", "boat_far", "boat_near", "boat_big", "storm_wave", "supplies", "supplies_empty", "rain_sheet", "fish_rack", "plank", "tie_rope", "fishing", "shark_catch", "shark_fins", "gull", "hook", "nail_hook", "day_counter", "wave_shirt", "green_water", "medal", "navy_manual", "weight_scale", "olympic", "titanic", "britannic", "liner_sink", "warship", "iceberg", "lifeboat", "mine_blast", "stern_prop", "rescue_ship", "three_ships", "deck_boat", "xray"]


class Look(BaseModel):
    gender: Literal["male", "female"]
    age: Literal["child", "young", "adult", "old"]
    skin: Literal["light", "medium", "dark"]
    hair: Literal["short", "long", "bun", "bald", "cap", "beanie", "turban", "crown", "curly", "messy", "helmet", "veil", "skullcap"]
    outfit: Color
    pants: Color
    mustache: bool
    beard: bool
    glasses: bool
    clothes: Optional[Literal["shirt", "tshirt", "suit", "vest", "hoodie", "kurta", "waistcoat", "saree", "sweater", "dress"]] = Field(None, description="what they wear; must fit the person, country and year of the story")
    beard_style: Optional[Literal["stubble", "short", "full", "long", "goatee"]] = Field(None, description="only with beard = true")
    hair_color: Optional[str] = Field(None, description="hex colour like '#8a5a2b' for blond/brown/grey hair; null = black, or white for old people")


class CastMember(BaseModel):
    id: str = Field(description="short lowercase latin id, e.g. 'ravi'")
    name: str = Field(description="name as said in the story, in Devanagari")
    kind: Literal["person", "robot", "ghost", "genie", "fairy", "wizard", "dragon", "frog"]
    look: Look


class SceneChar(BaseModel):
    id: str = Field(description="cast id")
    x: float = Field(description="horizontal position 0 (left) .. 1 (right)")
    action: Action
    to_x: Optional[float] = Field(description="for walk/run/approach: where they move to (0..1); else null")
    facing: Literal["left", "right", "auto"]
    expression: Expression
    y: float | list[float] = Field(0.0, description="height above the ground in px, or [start, end]")
    rot: float | list[float] = Field(0.0, description="turn in degrees, or [start, end]")
    s: float = Field(1, description="size factor")
    gear: Optional[Literal["diver", "mask", "chef", "headpot", "hammer", "basket", "lifejacket", "baby"]] = None


class Prop(BaseModel):
    type: PropType
    x: float


class Bubble(BaseModel):
    by: str = Field(description="cast id of the speaker")
    text: str = Field(description="max 4 words, Devanagari")
    kind: Literal["say", "think"] = Field("say", description="say = speech bubble; think = thought cloud showing what the character secretly thinks or fears")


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
    speaker: str = Field("narrator", description="'narrator', or the cast id when the narration is that character speaking in first person")
    mood: Literal["normal", "excited", "happy", "suspense", "whisper", "sad", "angry", "shout", "scary", "wonder"] = Field(
        "normal", description="how the line is spoken: sets the voice's speed, pitch and loudness")
    view: Optional[list[float]] = Field(None, description="fixed camera [cx, cy, zoom] or [start..., end...] in world px")
    level: float | list[float] | None = Field(None, description="water height in flooded rooms, px, or [start, end]")
    must_show: list[str] = Field([], description="every person and object the line names; tools/check_scenes.py proves each is on screen")


class Episode(BaseModel):
    language: Literal["hi", "de", "en"] = Field("hi", description="hi = Hindi (YouTube/Instagram); de / en = German / English (TikTok)")
    style: Literal["human", "classic"] = Field("human", description="human = detailed people with real faces (always use this); classic = the old simple figures")
    series_type: SeriesType
    story_title: str = Field(description="short story name shown on screen, Devanagari, max 18 characters")
    part: int
    total_parts: int = Field(description="planned number of parts: magic = exactly 5; true_story = 1-5, as many as the real story needs; trending 1-2")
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
    research_brief: SkipJsonSchema[str] = ""   # filled by code (trending), not by the model
    plan: SkipJsonSchema[dict] = {}            # filled by code: the whole-series plan made before part 1
    story_so_far: str = Field(description="English summary of everything that happened up to the end of THIS part (for writing the next part)")
    next_part_plan: str = Field(description="English: what happens in the next part (empty if final part)")
    sources: list[str] = Field(description="true_story/trending: where the facts are documented; horror: empty")
    end_text: Optional[str] = Field(None, description="optional text for the end card instead of समाप्त/Ende")
    platform: Literal["", "youtube", "instagram"] = Field("", description="Hindi only, set by tools/make_parts.py: decides the end card")
    buttons: bool = Field(True, description="show Follow/Like/Share on the end card")
    show_title: bool = Field(True, description="show the story title at the top")
    captions: bool = Field(True, description="burn in word-by-word captions")
    banner_text: Optional[str] = Field(None, description="text on the party banner prop")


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


class PartBeat(BaseModel):
    part: int
    what_happens: str = Field(description="2-3 sentences: the events of this part")
    reveal: str = Field(description="the surprising new thing the viewer learns or sees in this part")
    cliffhanger: str = Field(description="the last moment of this part: an open question that forces people to watch the next part (final part: the payoff)")


class StoryPlan(BaseModel):
    candidates: list[str] = Field(description="5 different one-line premises you considered, each with its twist")
    chosen_reason: str = Field(description="why the chosen one is the most binge-worthy for Indian viewers aged 16-35")
    story_title: str = Field(description="short story name, Devanagari, max 18 characters")
    logline: str = Field(description="one line: who wants what, what stands in the way, and what is at stake")
    big_question: str = Field(description="the ONE mystery the whole series keeps open until the last part, e.g. 'जादूगर असल में कौन है?'")
    hero_want_fear: str = Field(description="the hero's burning want and deepest fear (what we root for)")
    villain_or_obstacle: str
    presentation: str = Field(description="the unique storytelling device used in every part, e.g. a countdown card, the hero's thoughts in thought clouds, "
                              "'what would you do?' pauses, a recurring catchphrase, a narrator who addresses the viewer")
    catchphrase: str = Field(description="a short recurring line or signature sound/line viewers will remember, Devanagari")
    total_parts: int
    beats: list[PartBeat]


class Review(BaseModel):
    hook: int = Field(description="1-10: does scene 1 stop the scroll in 2 seconds?")
    emotion: int = Field(description="1-10: do we feel for the hero (fear, hope, love, injustice)?")
    clarity: int = Field(description="1-10: can a first-time viewer follow it without confusion?")
    surprise: int = Field(description="1-10: is there a real reveal or twist, not just events?")
    cliffhanger: int = Field(description="1-10: will people NEED the next part / feel satisfied if final?")
    language: int = Field(description="1-10: natural, correct, warm spoken Hindi, no made-up words, no slang like 'अबे'")
    visuals: int = Field(description="1-10: does every scene SHOW the line (actions, expressions, thought/speech bubbles, camera variety)?")
    fixes: list[str] = Field(description="concrete changes that would raise every score below 9; empty if none")


def record_episode(state: dict, ep: Episode, links: dict) -> None:
    state["episode_count"] += 1
    if ep.part >= ep.total_parts:
        state["active"].pop(ep.series_type, None)
        state["finished"].setdefault(ep.series_type, []).append(ep.story_title)
    else:
        state["active"][ep.series_type] = {
            "story_title": ep.story_title, "part": ep.part, "total_parts": ep.total_parts, "is_fiction": ep.is_fiction,
            "cast": [c.model_dump() for c in ep.cast], "story_so_far": ep.story_so_far, "next_part_plan": ep.next_part_plan,
            "sources": ep.sources, "research_brief": ep.research_brief, "plan": ep.plan, "updated": datetime.now(timezone.utc).isoformat(),
        }
    state.setdefault("log", []).append({"date": datetime.now(timezone.utc).isoformat(), "type": ep.series_type,
                                         "title": ep.story_title, "part": ep.part, "links": links})
    state["log"] = state["log"][-200:]


# ---------------------------------------------------------------- writing an episode
KIT = """ANIMATION KIT (you can only use these building blocks):
- settings: mountain_snow, city, village, haveli (old haunted mansion, outside), room (old bedroom interior with window, bed, door, portrait), forest, office,
  palace (fairy-tale castle outside), magic_forest (glowing mushrooms, fireflies),
  station (railway platform with a blue train, canopy, yellow name board showing the scene's card text), train (inside a moving coach: windows with scenery rushing past)
- THE SETTING MUST MATCH THE WORDS: if the line mentions a forest show forest, a station -> station, a train/coach -> train (inside)
  or station, a palace -> palace, a home/bedroom -> room, an office/orphanage/hospital/lab -> office, a street/market -> city.
  Never show a random place that the line does not imply.
- time: day | dusk | night. weather: none | rain | snow | blizzard | fog
- camera: wide (establishing), medium (slow push-in), close (face), zoom_in (slow dramatic push), zoom_out (reveal: from a face
  out to the whole scene), crash_zoom (sudden fast zoom onto the focus: shocks, twists), pan, dolly (sideways tracking with
  strong parallax), follow (moving character), crane_up (camera rises away: endings, loneliness, scale), crane_down (descends
  onto the subject: arrivals, openings), orbit (swings around the focus with a tilt: tension, big decisions)
  Use at least 6 different camera moves per episode and never the same move twice in a row. Scene 1 should usually be
  crash_zoom, crane_down or zoom_out for a strong opening.
- actions (people): stand, walk, run (use to_x), talk (mouth + gestures), point, shock (jump, arms up), scared (trembling crouch),
  fall (collapses), lie, sleep, sit, get_up, kneel, cry, look_back
- phone_call (holds a phone to the ear and talks; expression shocked = listens in shock)
- people are drawn in detail (face, beard, wrinkles, clothes with folds): give every person their own look with clothes, beard_style, hair
  and hair_color that fit their age, job, country and year, so viewers can tell them apart in one glance. The face carries the feeling:
  put the camera close (close, zoom_in, crash_zoom) on emotional lines, wide only to show the place
- cast_spell (person raises a hand, glitter swirls from it)
- cast kinds: person, robot (metal humanoid robot; uses all person actions), ghost (white faceless spirit), genie (friendly blue genie with a turban). person hair 'crown' = king/queen/prince/princess
- actions (ghost/genie only): appear (fades in), float, approach (use to_x), vanish
- expressions: neutral, happy, sad, scared, shocked, angry, determined, sleeping
- effects: shake, lightning, flicker (lights going off/on), heartbeat (red pulse), red_flash, darkness, sparkles (floating glitter), magic_burst (glowing ring + glitter at the focus character)
- props: tree, dead_tree, car, lamp_post, tent, rock, campfire, candle, magic_lamp (glowing genie lamp), treasure (glowing chest),
  phone_viral (big phone playing a video with hearts and view count: anything going viral online), tv_news (TV with BREAKING NEWS),
  trophy (wins, records, awards), rocket (space launches, ISRO)
- When speaker is a character, that character MUST be in the scene's characters (talking or reacting); the camera moves in on them.
- Keep small props (lamp, chest, candle) at least 0.1 away from any character's x so nobody stands on them.
- Show the subject of the story: if it is about a robot, use a robot; viral video -> phone_viral; launch -> rocket.
- character x positions: 0 = left .. 1 = right; keep people 0.15 apart. A character with no matching action just stands.
- bubble: tiny speech bubble (max 4 words). card: big time-jump card ("अगली सुबह...", "1996"). headline: news banner (trending only)."""

RULES = {
    "true_story": """OWNER RULE for every language: only true events, documented facts or science. Never magic, fantasy, fairy tales or horror.
TRUE STORY series: a real, well-documented story from ANYWHERE IN THE WORLD and ANY ERA: ancient, medieval, 1900s or
last year (e.g. the Titanic, Apollo 13, the Chilean miners, a famous heist, a lost explorer, an Indian legend of courage).
Vary country and era: India at most every third story; never two stories in a row from the same country or century.
Kinds: survival, mystery, heist, crime solved, disaster, rescue, unbelievable coincidence, science/space, sport, history.
Every fact must be documented (list sources). You may simplify, but never invent names, numbers, quotes or events.
Pick stories with drama and a twist. The story is told in 3-4 parts of 60-75 seconds (total_parts = 3 or 4): hook, journey, twist, payoff; every part but the last ends on an open question. Not about private individuals or minors; no graphic violence.""",
    "magic": """MAGIC series: a brand-new ORIGINAL Indian-flavoured magical story (जादुई कहानी) every time: wishes, a magic lamp
or genie, enchanted forests, kings and clever village kids, talking animals, enchanted princes, a lesson in kindness or cleverness.
Invent fresh characters and a fresh plot each time (never retell Aladdin, Alibaba, Panchatantra, Disney or any existing story;
no "genie in a lamp grants three wishes" set-up - if a genie appears, give it a new origin and a new twist).
Every magic story is told COMPLETELY in ONE video of at most 3 minutes (total_parts = 1), in 5 acts: the magic begins, the quest, the problem/villain, the darkest moment, the clever solution and a feel-good ending with a twist. Family-friendly, wonder and humour.
TONE: a FAIRY TALE (परी कथा), bright and enchanting like a bedtime story: fairies (परियाँ), kind spirits, magic gardens,
flying carpets, wise animals, golden birds, moonlit palaces. NO black magic: no tantrik, witchcraft rituals, काला जादू, voodoo,
human sacrifice, evil curses on families, possession or scary ghosts. Villains may be greedy or tricky, never gruesome.
Prefer day/dusk scenes, sparkles and magic_burst over darkness, red_flash or heartbeat.
Set is_fiction = true.""",
    "horror": """HORROR series: an ORIGINAL fictional Indian horror story (haveli, village, highway, hostel, old house...).
Build dread and end every part on a cliffhanger. Spooky, not gory. No real people, places named as real crime scenes, or religion-mocking.
Set is_fiction = true and say "काल्पनिक कहानी" in the description.""",
    "trending": """TRENDING NEWS series: an animated explainer of the real news story in the VERIFIED NEWS BRIEF below.
Use ONLY facts from that brief (you may add widely known background, e.g. what ISRO is). Phrase claims as "रिपोर्ट्स के मुताबिक"
where the brief does. Never invent numbers, quotes, dates, motives or "secret" angles, and never exaggerate danger or fear
("सबका पासवर्ड ख़तरे में" style fear-bait is forbidden). The story must be news from the last few days, not an old topic.
Usually total_parts = 1 (a complete explainer); use 2 only for a big story with genuinely more to tell.
Use the headline field on the first scene (short and factual). sources = the outlets in the brief.
Vague big numbers ("लाखों लोग", "पूरी दुनिया") are allowed only if a headline says so.""",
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
        task = f"""Start a NEW story (part 1). Do not repeat these earlier stories: {done or 'none'}."""
    plan = (active or {}).get("plan") or {}
    if not plan and series_type in ("magic", "true_story", "horror"):
        plan = plan_story(cfg, series_type, done, ch_name=ch['name'])
    if plan:
        part_no = (active['part'] + 1) if active else 1
        beat = next((b for b in plan["beats"] if b["part"] == part_no), None)
        task += f"""

SERIES PLAN (follow it):
title: {plan['story_title']} | total parts: {plan['total_parts']}
logline: {plan['logline']}
big question (keep open until the last part): {plan['big_question']}
hero want/fear: {plan['hero_want_fear']} | obstacle: {plan['villain_or_obstacle']}
presentation device (use it): {plan['presentation']} | catchphrase: {plan['catchphrase']}
THIS PART ({part_no}): {json.dumps(beat, ensure_ascii=False) if beat else 'continue the arc'}
Use story_title exactly "{plan['story_title']}" and total_parts = {plan['total_parts']}."""
    brief = ""
    if series_type == "trending":
        brief = (active or {}).get("research_brief", "") or news_brief(cfg, signals_text)
        if not brief:
            raise RuntimeError("trending: could not build a verified news brief today; refusing to write news without facts")
        signals_text = "VERIFIED NEWS BRIEF (use ONLY these facts):\n" + brief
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

BINGE-WORTHY CRAFT (the reason people follow us):
- Every part has: a hook, a hero we feel for, one REVEAL (something new and surprising), rising stakes, and the cliffhanger from the plan.
- Show the hero's mind: use bubble kind="think" at least twice per part for what a character secretly thinks, fears or plans
  (e.g. think: "अगर पकड़ी गई तो?"). Use kind="say" for spoken lines. Thoughts are what make viewers feel inside the story.
- Keep the series' big question alive; tease it, never answer it before the final part.
- Use the plan's presentation device and catchphrase in every part, so the series has a signature style.
- Contrast and surprise: calm before shock, a joke before danger, a small kindness before a big betrayal. No flat sequence of events.
- Specific beats nobody expects beat generic ones: not "a magic thing happened" but "the shadow moved, but the girl didn't".

STORYTELLER VOICE (very important): this is NOT a news bulletin. Narrate like a gripping desi storyteller talking to a friend,
full of feeling and rhythm:
- Use spoken interjections and reactions: "अरे!", "हाय राम!", "अरे बाप रे!", "ओहो!", "उफ़्फ़...", "बस फिर क्या था...",
  "और तभी... धड़ाम!", "सोचो ज़रा!", "पता है फिर क्या हुआ?". Only 2-3 per episode, where they feel natural; never "अबे" or slang,
  never two in a row. Correct, simple, warm Hindi (like a dadi-nani story), no made-up words.
- Rhythm: mix very short punchy lines ("सन्नाटा।") with flowing ones; use "..." for dramatic pauses and "!" for punch.
- Talk to the viewer sometimes ("आप ही बताओ...", "यक़ीन नहीं होगा...").
- At least 3 scenes are a CHARACTER speaking their own line in first person, full of emotion (set speaker = that cast id),
  e.g. "हाय! मेरा घर... सब ख़त्म हो गया!" or "डरो मत, मैं तुम्हारी मदद करूँगी!". In true_story these are only simple
  emotional reactions true to the facts, never invented facts or quotes presented as real statements.
- Set mood on every scene to match the line (suspense, whisper, excited, sad, shout, scary, wonder, happy, angry, normal) and vary it:
  never the same mood more than 2 scenes in a row. Build the energy up toward the cliffhanger.

ENDING (not the final part): the LAST scene's narration asks the open question and sends viewers to the next part, e.g.
"क्या सरू कभी अपनी माँ से मिल पाएगा? आगे क्या होता है, देखने के लिए सब्सक्राइब कीजिए!" (YouTube; on Instagram "... फॉलो कीजिए!"). Never "Part 2 देखिए".
Final part: end with a warm one-line moral or payoff, then "ऐसी और कहानियों के लिए सब्सक्राइब कीजिए!" (Instagram: "फॉलो कीजिए!").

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

{signals_text if series_type == 'trending' else ''}

Set series_type="{series_type}", part={(active['part'] + 1) if active else 1}."""
    ep = ask_structured(system, prompt, Episode, model=cfg["llm"]["model"], max_tokens=16000)
    # length guard: ~60 s. Too many words -> one rewrite with shorter narration
    words = sum(len(s.narration.split()) for s in ep.scenes)
    limit = int(sc["target_words"] * 1.1)
    if words > limit:
        log.info("episode has %d words (limit %d): asking for a shorter version", words, limit)
        fix = (prompt + f"\n\nYOUR PREVIOUS DRAFT WAS TOO LONG ({words} words). HARD LIMIT: {sc['target_words']} words of narration in total, "
               f"max 12 words per scene. Return the same episode (same story, scenes, cast, packaging) with shorter narration:\n"
               + ep.model_dump_json())
        shorter = ask_structured(system, fix, Episode, model=cfg["llm"]["model"], max_tokens=16000)
        if sum(len(s.narration.split()) for s in shorter.scenes) < words:
            ep = shorter
    ep = review_and_improve(cfg, system, prompt, ep)
    ep.research_brief = brief
    ep.plan = plan
    if plan:
        ep.story_title = plan["story_title"]
    if active:                                   # keep the plan made in part 1
        ep.part, ep.total_parts = active["part"] + 1, active["total_parts"]
    else:
        ep.part = 1
        ep.total_parts = 1                        # one complete video per story (max 3 min)
    log.info("episode: [%s] %s - part %d/%d, %d scenes", ep.series_type, ep.story_title, ep.part, ep.total_parts, len(ep.scenes))
    return ep


def news_brief(cfg: dict, signals_text: str) -> str:
    """Step 1 for the trending series: Gemini + Google Search picks ONE fresh Indian trending story and returns checked facts."""
    prompt = f"""Today is {datetime.now(timezone.utc):%d %B %Y}. Using Google Search, pick ONE news story that is trending in India
right now (reported in the last 72 hours). These live trend signals are hints:
{signals_text or '(none)'}

Choose a story that suits a family audience and a 60-second animated explainer: science, space, technology, sports achievements,
records, discoveries, weather/nature events, big launches, economy, viral positive stories, celebrities' public achievements.
SKIP: deaths or crimes involving private people, minors, sexual content, communal/religious conflict, elections and party politics,
ongoing court cases, medical advice, war casualties, and anything you cannot confirm from at least two reputable outlets.

Reply in English, plain text, exactly these sections:
HEADLINE: one factual line
DATE: when it happened
WHAT HAPPENED: 6-10 bullet facts, each ending with (outlet, date)
KEY NUMBERS: bullets, only numbers stated by outlets
NOT CONFIRMED: claims that are rumours or disputed (do not use them)
WHY TRENDING: one line
BACKGROUND: 2-3 bullets of well-known context"""
    text, sources = research_with_search(prompt, cfg["llm"]["model"])
    if not text or "HEADLINE" not in text:
        log.info("news brief: Google Search grounding not available (free tier); using Google Trends + Google News headlines")
        return headlines_brief(cfg)
    if sources:
        text += "\nSOURCES: " + "; ".join(sources[:8])
    log.info("news brief: %s", text.splitlines()[0][:150])
    return text


class PickTrend(BaseModel):
    index: int = Field(description="index of the chosen trend in the list, or -1 if none is suitable")
    search_query: str = Field(description="short English Google News query for this story, e.g. 'ISRO Gaganyaan test'")
    reason: str


def headlines_brief(cfg: dict) -> str:
    """Free path: Gemini picks one safe trend; the brief is the real headlines about it (outlet + date)."""
    from .research import google_news, trends_with_news
    items = []
    for geo in cfg["research"].get("news_geos", [cfg["research"]["geo"]]):
        try:
            items += trends_with_news(geo, limit=12)
        except Exception as e:
            log.warning("news brief: Google Trends %s failed: %s", geo, e)
    if not items:
        return ""
    listing = "\n".join(f"[{i}] ({it['geo']}) {it['title']} ({it['traffic']} searches) - " + " | ".join(f"{n['title']} ({n['source']})" for n in it["news"][:3])
                         for i, it in enumerate(items))
    pick = ask_structured(
        "You pick news stories for a Hindi animated explainer Short (audience: India, 16-35, family-safe).",
        f"""Today's Google Trends (country code in brackets: IN India, US, GB, AU, CA) with attached headlines:
{listing}

Pick the ONE story that makes the most interesting 60-second animated explainer for Indian viewers and that is a clear, factual
news event. It may come from ANY country: a world story (space, science, tech, a record, a wild event, a famous global name)
is as good as an Indian one if Indian viewers would find it amazing; skip purely local stories that need foreign context
(local US sports teams, local politics, TV shows only known abroad). Prefer science, space, tech, sports achievements, records, nature/weather events, launches, economy, positive viral stories,
public achievements of famous people. SKIP: gossip and 'spotted' celebrity items, TV episode recaps, film reviews, deaths or crimes of
private people, minors, sexual content, communal/religious conflict, elections/party politics, court cases, war casualties.
If nothing qualifies, index = -1.""",
        PickTrend, model=cfg["llm"]["model"], max_tokens=2000)
    if pick.index < 0 or pick.index >= len(items):
        log.warning("news brief: no suitable trend today")
        return ""
    it = items[pick.index]
    try:
        heads = google_news(pick.search_query)
    except Exception as e:
        log.warning("news brief: Google News failed: %s", e)
        heads = []
    lines = [f"- {n['title']} ({n['source']}){': ' + n['snippet'] if n['snippet'] else ''}" for n in it["news"]] + [f"- {h}" for h in heads]
    if len(lines) < 3:
        log.warning("news brief: too few headlines for '%s'", it["title"])
        return ""
    log.info("news brief: picked '%s' (%s) - %s", it["title"], pick.search_query, pick.reason[:100])
    return (f"TOPIC: {it['title']} (Google Trends {it['geo']}, {it['traffic']} searches, {it['date']})\n"
            "REPORTED HEADLINES (the ONLY source of facts; each line = one outlet's headline, with date):\n" + "\n".join(lines[:20]) +
            "\nRULE: if headlines disagree or a detail is not in them, leave it out.")


def plan_story(cfg: dict, series_type: SeriesType, done: list, ch_name: str = "") -> dict:
    """Before part 1: brainstorm 5 premises, pick the most binge-worthy, and plan every part with a reveal and a cliffhanger."""
    parts = "ONE complete video of at most 3 minutes (total_parts = 1), in 5 acts"
    prompt = f"""{RULES[series_type]}

You are planning a NEW multi-part animated Short series for a Hindi channel ({ch_name}); each part is ~60 seconds, posted every 2 days.
Earlier stories (do not repeat): {done or 'none'}.

1. Brainstorm 5 very different premises (candidates). Each must have a fresh hook and a twist nobody sees coming.
2. Choose the ONE that people would binge and follow the channel for, and explain why.
3. Plan it in {parts}: for every part, what happens, one surprising reveal, and a cliffhanger that makes the next part a must-watch.
   The last part pays off the big question with an emotional, satisfying twist.
4. Pick a unique presentation device and a catchphrase that give the series a signature style.
For true stories: every beat must be documented fact; the presentation can be creative (countdown cards, the person's thoughts as
clearly dramatised thought clouds, 'what would you do?' moments), but never invent facts."""
    p = ask_structured("You are an award-winning story editor for viral short-form series.", prompt, StoryPlan,
                       model=cfg["llm"]["model"], max_tokens=8000)
    p.total_parts = 1
    log.info("story plan: %s (%d parts) - %s", p.story_title, p.total_parts, p.logline[:120])
    return p.model_dump(exclude={"candidates", "chosen_reason"})


def review_and_improve(cfg: dict, system: str, prompt: str, ep: Episode) -> Episode:
    """A strict editor scores the episode; if anything is weak, one rewrite with the editor's notes."""
    try:
        r = ask_structured("You are a strict editor of viral Hindi animated Shorts. Be honest and specific.",
                           f"Score this episode. Brief it was written to:\n{prompt[:6000]}\n\nEPISODE:\n{ep.model_dump_json()}",
                           Review, model=cfg["llm"]["model"], max_tokens=4000)
    except Exception as e:
        log.warning("review skipped: %s", e)
        return ep
    scores = {k: getattr(r, k) for k in ("hook", "emotion", "clarity", "surprise", "cliffhanger", "language", "visuals")}
    log.info("review: %s", scores)
    if min(scores.values()) >= 8 or not r.fixes:
        return ep
    words = sum(len(s.narration.split()) for s in ep.scenes)
    try:
        better = ask_structured(system, prompt + "\n\nYOUR DRAFT:\n" + ep.model_dump_json() +
                                "\n\nEDITOR NOTES (apply all, keep the same length, about " + str(words) + " words):\n- " + "\n- ".join(r.fixes),
                                Episode, model=cfg["llm"]["model"], max_tokens=16000)
        return better
    except Exception as e:
        log.warning("rewrite after review failed, keeping draft: %s", e)
        return ep
