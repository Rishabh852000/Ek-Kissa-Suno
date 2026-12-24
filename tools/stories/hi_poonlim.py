"""Writes animation/samples/hi_poonlim_full.json (Poon Lim, 133 days alone on a raft, 1942-43)."""
import json
from pathlib import Path
G = 1480
S = []
def sc(n, setting, cam, chars=(), props=(), time="day", weather="none", mood="normal", view=None, level=None, card=None, bubble=None, effects=(), show=(), focus=None):
    cs = []
    for c in chars:
        c = dict(c); c.setdefault("to_x", None); c.setdefault("facing", "right"); c.setdefault("expression", "neutral"); cs.append(c)
    S.append(dict(narration=n, caption_en=n, setting=setting, time=time, weather=weather, camera=cam, focus=focus or (cs[0]["id"] if cs else "poon"), characters=cs,
        props=[dict(type=t, x=x) for t, x in props], effects=list(effects), card=card, bubble=bubble, headline=None, speaker="narrator", mood=mood, view=view, level=level, must_show=list(show)))
def c(id, x, action="stand", ex="neutral", **k): return dict(id=id, x=x, action=action, expression=ex, **k)
R = ("raft", .5)
V = [1080, G - 230, 1.65, 1080, G - 190, 1.9]              # raft fills the width
# 0-1 hook
sc("चारों तरफ़ सिर्फ़ समुद्र... और लकड़ी के बेड़े पर एक अकेला आदमी!", "ocean", "crane_up", [c("poon2", .5, "stand", "scared")], [R], mood="suspense", view=[1080, G - 170, 2.0, 1080, G - 230, 1.1])
sc("न खाना बचा, न पानी... फिर भी वो एक सौ तैंतीस दिन ज़िंदा रहा!", "ocean", "wide", [c("poon2", .52, "sit", "determined")], [R, ("supplies_empty", .5), ("day_counter", .5)], mood="excited", view=[1080, G - 290, 1.45, 1080, G - 280, 1.62], level=[1, 133])
# 2-9 the sinking
sc("साल उन्नीस सौ बयालीस। दूसरा विश्व युद्ध चल रहा था, और एक जहाज़ अटलांटिक महासागर पार कर रहा था।", "ocean", "wide", [], [("cargo_ship", .5)], view=[1000, G - 250, 1.02, 1100, G - 230, 1.16], card="साल 1942")
sc("इसी जहाज़ पर चीन के पून लिम काम करते थे। उम्र... सिर्फ़ चौबीस साल।", "galley", "medium", [c("poon", .47, "stand", "happy")], [], show=["stove"])
sc("तभी एक जर्मन पनडुब्बी ने जहाज़ पर दो टॉरपीडो दाग दिए!", "ocean", "wide", [], [("cargo_ship", .56), ("uboat", .3), ("torpedo", .5)], mood="excited", view=[1010, G - 200, .88, 1040, G - 190, .95])
sc("अलार्म बजा! पून लिम ने लाइफ़ जैकेट पहनी... और बाहर की तरफ़ भागे।", "ship_cabin", "follow", [c("poon", .42, "run", "scared", to_x=.62, gear="lifejacket")], [], mood="excited", show=["alarm"], view=[1010, G - 250, 1.6, 1160, G - 230, 1.75])
sc("सिर्फ़ दो मिनट में... पूरा जहाज़ समुद्र में डूब गया!", "ocean", "wide", [], [("cargo_ship", .5), ("ship_sinking", .5)], mood="sad", view=[1080, G - 190, 1.1, 1080, G - 130, 1.2])
sc("पानी ने उन्हें नीचे खींच लिया... पर वो किसी तरह ऊपर आ गए।", "underwater", "medium", [c("poon", .47, "swim", "scared", gear="lifejacket", y=[40, 330])], [], mood="suspense", show=["sinking_ship"], view=[1100, G - 230, 1.45, 1100, G - 400, 1.5])
sc("करीब दो घंटे तक वो एक तख़्ते के सहारे लहरों में तैरते रहे।", "ocean", "medium", [c("poon", .5, "swim", "sad", gear="lifejacket", y=-215)], [("plank", .5)], mood="sad", view=[1080, G - 90, 2.0, 1080, G - 60, 2.35])
sc("फिर उन्हें एक खाली बेड़ा दिखा... और वो पूरी ताक़त से उसकी तरफ़ बढ़े!", "ocean", "wide", [c("poon", .335, "swim", "determined", gear="lifejacket", y=-215)], [("raft", .56)], mood="excited", view=[1035, G - 170, 1.25, 1045, G - 150, 1.34])
# 10-13 on the raft
sc("बेड़े पर थोड़े बिस्किट थे, चॉकलेट थी... और पीने का पानी।", "ocean", "wide", [c("poon", .47, "stand", "happy", gear="lifejacket")], [R, ("supplies", .5)], view=V)
sc("उन्हें लगा कोई बचाने आएगा... पर दिन गुज़रते गए, और कोई नहीं आया।", "ocean", "wide", [c("poon", .5, "sit", "sad")], [R], time="dusk", mood="sad", view=[1080, G - 260, 1.6, 1080, G - 230, 1.8], bubble=dict(by="poon", text="कोई तो आएगा...", kind="think"))
sc("एक दिन दूर एक जहाज़ दिखा! वो चिल्लाए, हाथ हिलाए... पर जहाज़ रुका ही नहीं।", "ocean", "wide", [c("poon2", .54, "shock", "happy", facing="left")], [R, ("freighter", .36)], mood="excited", view=[1000, G - 235, 1.42, 1010, G - 220, 1.55])
sc("फिर खाना ख़त्म हो गया... और कुछ दिन बाद पानी भी!", "ocean", "wide", [c("poon2", .5, "stand", "sad")], [R, ("supplies_empty", .5)], mood="sad", view=V)
# 14-21 survival
sc("उन्होंने टॉर्च की स्प्रिंग निकाली... और मोड़कर मछली पकड़ने का काँटा बना लिया!", "ocean", "wide", [c("poon2", .48, "stand", "determined")], [R, ("hook", .5)], mood="excited", view=[1080, G - 300, 1.5, 1080, G - 290, 1.68])
sc("रस्सी की डोर बनाई, बिस्किट का चारा लगाया... और मछली फँस गई!", "ocean", "wide", [c("poon2", .53, "point", "happy")], [R, ("fishing", .5)], mood="happy", view=[1160, G - 190, 1.5, 1180, G - 170, 1.7])
sc("बारिश आई, तो तिरपाल में पानी जमा किया... और जी भरकर पिया!", "ocean", "wide", [c("poon2", .44, "stand", "happy")], [R, ("rain_sheet", .5)], weather="rain", mood="happy", view=[1080, G - 240, 1.6, 1080, G - 210, 1.85])
sc("वो अच्छे तैराक नहीं थे, इसलिए कलाई को रस्सी से बेड़े से बाँध लेते थे।", "ocean", "wide", [c("poon2", .47, "stand", "neutral")], [R, ("tie_rope", .5)], view=[1080, G - 210, 1.7, 1100, G - 170, 2.0])
sc("फिर मछलियों की गंध से शार्क आ गईं... बेड़े के चारों तरफ़!", "ocean", "wide", [c("poon2", .5, "scared", "scared")], [R, ("fish_rack", .5), ("shark_fins", .5)], mood="scary", view=[1080, G - 170, 1.3, 1080, G - 130, 1.5], bubble=dict(by="poon2", text="अरे बाप रे!", kind="say"))
sc("पून लिम ने कील से एक बड़ा काँटा बनाया... और शार्क को ही पकड़ लिया!", "ocean", "wide", [c("poon2", .44, "point", "determined")], [R, ("nail_hook", .42), ("shark_catch", .5)], mood="excited", view=[1120, G - 270, 1.32, 1150, G - 240, 1.42])
sc("एक रात भयंकर तूफ़ान आया... लहरें बेड़े को उलटने वाली थीं!", "ocean", "wide", [c("poon2", .45, "scared", "scared")], [R, ("storm_wave", .52)], time="night", weather="rain", mood="scary", effects=["lightning"], view=[1130, G - 310, 1.1, 1130, G - 270, 1.22])
sc("एक बार ऊपर से विमान गुज़रा, और उन्हें देख भी लिया... पर मदद नहीं पहुँची।", "ocean", "wide", [c("poon2", .5, "shock", "happy")], [R, ("plane", .5)], mood="sad", view=[1080, G - 350, 1.25, 1080, G - 330, 1.36])
# 22-31 rescue
sc("सौ से भी ज़्यादा दिन बीत गए... और वो अब भी समुद्र में अकेले थे।", "ocean", "wide", [c("poon2", .46, "sit", "sad")], [R], time="night", mood="sad", view=[1150, G - 330, 1.12, 1130, G - 300, 1.25], show=["full_moon"])
sc("लहरें बेड़े को करीब बारह सौ किलोमीटर दूर... ब्राज़ील की तरफ़ ले आई थीं।", "seamap", "wide", [], [], level=2, view=[1085, 1110, .82, 1070, 1090, .88], show=["map_raft", "brazil"])
sc("फिर पानी का रंग बदलने लगा... यानी ज़मीन पास थी!", "ocean", "wide", [c("poon2", .5, "point", "happy")], [R, ("green_water", .5)], mood="wonder", view=[1080, G - 220, 1.55, 1080, G - 190, 1.75], bubble=dict(by="poon2", text="पानी हरा है!", kind="think"))
sc("पाँच अप्रैल उन्नीस सौ तैंतालीस... दूर एक छोटी सी नाव दिखी!", "ocean", "wide", [c("poon2", .56, "point", "shocked", facing="left")], [R, ("boat_far", .3), ("green_water", .5)], mood="suspense", card="5 अप्रैल 1943", view=[950, G - 230, 1.38, 960, G - 210, 1.5])
sc("उन्होंने कमीज़ हिलाई, उछले, चिल्लाए... और नाव उनकी तरफ़ मुड़ गई!", "ocean", "wide", [c("poon2", .38, "shock", "happy")], [("raft", .38), ("boat_near", .7), ("wave_shirt", .38), ("green_water", .5)], mood="excited", view=[1130, G - 230, 1.0, 1150, G - 220, 1.06])
sc("पूरे एक सौ तैंतीस दिन बाद... ब्राज़ील के मछुआरों ने उन्हें बचा लिया!", "ocean", "wide", [c("poon2", .5, "stand", "happy"), c("fisher1", .4, "talk", "happy"), c("fisher2", .6, "stand", "happy", facing="left")], [("boat_big", .5), ("coast", .5), ("green_water", .5)], mood="happy", view=[1080, G - 190, 1.3, 1080, G - 180, 1.5])
sc("तीन दिन बाद नाव बेलेम शहर पहुँची... और पून लिम अपने पैरों पर चलकर उतरे!", "port", "wide", [c("poon2", .42, "walk", "happy", to_x=.6)], [], mood="wonder", view=[1000, G - 270, 1.2, 1100, G - 230, 1.35], show=["town", "pier"])
sc("इतने दिनों में उनका वज़न सिर्फ़ नौ किलो घटा था! फिर कुछ हफ़्ते अस्पताल में रहे।", "hospital", "wide", [c("poon4", .43, "stand", "happy"), c("doctor", .32, "talk", "happy")], [("weight_scale", .56)], view=[1000, G - 260, 1.45, 1000, G - 240, 1.6])
sc("ब्रिटेन के राजा ने उन्हें मेडल दिया... और नौसेना ने उनके तरीके अपनी किताब में लिखे।", "office", "wide", [c("poon3", .5, "stand", "happy")], [("medal", .37), ("navy_manual", .64)], mood="happy", view=[1080, G - 290, 1.3, 1080, G - 280, 1.42])
sc("उस जहाज़ से सिर्फ़ वही ज़िंदा बचे। उन्होंने कहा... उम्मीद है ये रिकॉर्ड किसी को तोड़ना न पड़े!", "office", "zoom_in", [c("poon3", .5, "talk", "happy")], [], mood="happy")

def look(age="young", hair="short", outfit="white", pants="navy", clothes="shirt", beard=False, style=None, skin="light", mus=False, **k):
    return dict(gender="male", age=age, skin=skin, hair=hair, outfit=outfit, pants=pants, mustache=mus, beard=beard, glasses=False, clothes=clothes, beard_style=style, **k)
def P(id, name, l): return dict(id=id, name=name, kind="person", look=l)
cast = [P("poon", "पून लिम", look()), P("poon2", "पून लिम", look(hair="messy", beard=True, style="stubble", clothes="tshirt", outfit="white")), P("poon4", "पून लिम", look(clothes="tshirt", outfit="teal", pants="white")), P("poon3", "पून लिम", look(outfit="navy", clothes="suit")),
        P("fisher1", "मछुआरा", look(age="adult", hair="cap", outfit="yellow", pants="brown", skin="dark", mus=True)), P("fisher2", "मछुआरा", look(age="old", hair="cap", outfit="red", skin="medium", beard=True, style="short", mus=True)),
        P("doctor", "डॉक्टर", look(age="adult", outfit="white", pants="grey", clothes="suit", skin="medium", glasses=False) if False else {**look(age="adult", outfit="white", pants="grey", clothes="suit", skin="medium"), "glasses": True})]

YT, IG = "आगे क्या होता है, देखने के लिए सब्सक्राइब कीजिए!", "आगे क्या होता है, देखने के लिए फॉलो कीजिए!"
FOOT = "\n\nएक किस्सा सुनो (Ek Kissa Suno) पर सुनिए सच्ची घटनाओं पर बनी hindi kahani, animated story के रूप में। नई कहानियों के लिए Subscribe करें।"
TAGS = ["poon lim", "पून लिम", "poon lim story in hindi", "133 days at sea", "survival story in hindi", "hindi kahani", "हिंदी कहानी", "animated story in hindi", "true story in hindi", "सच्ची घटना", "समुद्र की कहानी", "world war 2 story in hindi", "ek kissa suno"]
def thumb(l1, l2, badge, bg, face, fid, ex): return dict(lines=[l1, l2], badge=badge, face_pos=37, bg_shift=0, arrow=False, bg_scene=bg, face_scene=face, face_id=fid, face_expression=ex)
def fr(i, n=None, **k): return {"from": i, **({"narration": n} if n else {}), **k}
parts = [
 dict(scenes=[0, 1, 2, 3, 4, 5, 6, 7, 8, fr(9, "फिर उन्हें एक खाली बेड़ा दिखा... पर उस पर बैठकर वो कितने दिन बचते? " + YT)],
      youtube_title="2 मिनट में डूब गया पूरा जहाज़! 133 दिन समुद्र में 🌊 Part 1", cover_scene=0, cover_text="समुद्र में अकेला!", thumb=thumb("समुद्र में", "133 दिन!", "पून लिम • PART 1", 0, 5, "poon", "scared"),
      description="पून लिम (Poon Lim) की सच्ची कहानी, Part 1। नवंबर 1942, दूसरा विश्व युद्ध। एक जर्मन पनडुब्बी ने मालवाहक जहाज़ बेनलोमंड (SS Benlomond) पर दो टॉरपीडो दागे और जहाज़ करीब दो मिनट में डूब गया। पून लिम अटलांटिक महासागर में अकेले रह गए।\n\nआप उनकी जगह होते तो क्या करते? कमेंट में बताइए।" + FOOT),
 dict(scenes=[fr(11, "समुद्र के बीच लकड़ी के बेड़े पर... पून लिम बिल्कुल अकेले थे।", bubble=None), 10, 12, 13, 14, 15, 16, 21, 18, fr(19, "पर उनके मन में कुछ और ही चल रहा था... अब शिकारी वो बनने वाले थे! " + YT, props=[dict(type="raft", x=.5), dict(type="nail_hook", x=.5), dict(type="shark_fins", x=.5)], characters=[dict(id="poon2", x=.5, action="stand", to_x=None, facing="right", expression="determined")], mood="suspense", view=[1080, G - 270, 1.2, 1080, G - 260, 1.35])],
      youtube_title="बेड़े के चारों तरफ़ शार्क ही शार्क! 133 दिन समुद्र में 🦈 Part 2", cover_scene=8, cover_text="चारों तरफ़ शार्क!", thumb=thumb("चारों तरफ़", "शार्क!", "पून लिम • PART 2", 8, 8, "poon2", "scared") | dict(bg_shift=130),
      description="पून लिम (Poon Lim) की सच्ची कहानी, Part 2। खाना और पानी ख़त्म हो चुका था। पून लिम ने टॉर्च की स्प्रिंग से मछली पकड़ने का काँटा बनाया और बारिश का पानी जमा किया। फिर बेड़े के चारों तरफ़ शार्क आ गईं।\n\nआप होते तो सबसे पहले क्या करते? कमेंट में बताइए।" + FOOT),
 dict(scenes=[fr(18, "बेड़े के चारों तरफ़ शार्क घूम रही थीं... और पून लिम अकेले थे!", bubble=None), 19, 20, 23, 24, 25, 26, 27, 28, 29, 30, fr(31, "उन्होंने कहा, उम्मीद है ये रिकॉर्ड किसी को तोड़ना न पड़े! ऐसी और कहानियों के लिए सब्सक्राइब कीजिए!")],
      youtube_title="133 दिन बाद समुद्र से ज़िंदा लौटा! पून लिम 🚣 Part 3", cover_scene=6, cover_text="133 दिन बाद...", thumb=thumb("133 दिन बाद", "ज़िंदा मिला!", "पून लिम • PART 3", 6, 7, "poon2", "happy"),
      description="पून लिम (Poon Lim) की सच्ची कहानी, Part 3, आख़िरी पार्ट। शार्क, तूफ़ान और भूख से लड़ते हुए वो 5 अप्रैल 1943 को ब्राज़ील के पास मिले, पूरे 133 दिन बाद। उनका वज़न सिर्फ़ करीब 9 किलो घटा था।\n\nआपको उनकी कौन सी तरकीब सबसे अच्छी लगी? कमेंट में बताइए।" + FOOT)]
for p in parts: p["tags"] = TAGS; p["instagram_caption"] = ""
ig = [
 dict(scenes=[0, fr(4, "साल उन्नीस सौ बयालीस। एक जर्मन पनडुब्बी ने उनके जहाज़ पर दो टॉरपीडो दाग दिए!", card="साल 1942"), 6, fr(9, "पून लिम को पानी में एक खाली बेड़ा दिखा... और उनकी जान बची।"), fr(12, "एक जहाज़ दिखा! वो चिल्लाए, हाथ हिलाए... पर जहाज़ रुका ही नहीं।"), 13, fr(14, "तब उन्होंने टॉर्च की स्प्रिंग से... मछली का काँटा बना लिया!"), fr(18, "पर मछलियों की गंध से शार्क आ गईं... बेड़े के चारों तरफ़! " + IG)],
      cover_scene=0, cover_text="समुद्र में अकेला!", thumb=parts[0]["thumb"] | dict(face_scene=0, face_id="poon2"),
      instagram_caption="Part 1: चारों तरफ़ समुद्र... और लकड़ी के बेड़े पर एक अकेला आदमी! 🌊\n\n1942 में पून लिम का जहाज़ करीब दो मिनट में डूब गया। न खाना बचा, न पानी... और फिर आ गईं शार्क! आगे क्या होता है, देखने के लिए फॉलो कीजिए।\n\nआप उनकी जगह होते तो क्या करते? कमेंट में बताओ 👇"),
 dict(scenes=[fr(18, "बेड़े के चारों तरफ़ शार्क... और बीच में अकेले पून लिम!", bubble=None), 19, 16, fr(20, "फिर भयंकर तूफ़ान आया... पर बेड़ा डूबा नहीं!"), 25, 26, 27, fr(29, "और उनका वज़न सिर्फ़ नौ किलो घटा था!"), fr(31, "उन्होंने कहा, उम्मीद है ये रिकॉर्ड किसी को तोड़ना न पड़े! ऐसी और कहानियों के लिए फॉलो कीजिए!")],
      cover_scene=0, cover_text="चारों तरफ़ शार्क!", thumb=thumb("133 दिन बाद", "ज़िंदा मिला!", "पून लिम • PART 2", 0, 0, "poon2", "scared"),
      instagram_caption="Part 2: उसने शार्क को ही पकड़ लिया! 🦈\n\nतूफ़ान, भूख और शार्क... फिर भी पून लिम समुद्र में 133 दिन ज़िंदा रहे। और उनका वज़न सिर्फ़ करीब 9 किलो घटा था!\n\nआप होते तो कितने दिन टिकते? कमेंट में बताओ 👇")]
ep = dict(language="hi", style="human", series_type="true_story", story_title="समुद्र में 133 दिन", part=1, total_parts=1, is_fiction=False, cast=cast, scenes=S,
    youtube_title="133 दिन समुद्र में अकेला! पून लिम 🌊", description=parts[0]["description"], tags=TAGS, hashtags=["#animation", "#storytime", "#hindikahani", "#animatedstories", "#survival"],
    instagram_caption=ig[0]["instagram_caption"], cover_scene=0, cover_text="समुद्र में अकेला!", story_so_far="", next_part_plan="",
    sources=["https://en.wikipedia.org/wiki/Poon_Lim", "https://www.todayifoundout.com/index.php/2014/12/man-raft-story-poon-lim/"], thumb=parts[0]["thumb"], parts=parts, parts_instagram=ig)
Path("animation/samples/hi_poonlim_full.json").write_text(json.dumps(ep, ensure_ascii=False, indent=1), encoding="utf-8")
