"""Writes animation/samples/hi_violet_full.json (Violet Jessop: Olympic 1911, Titanic 1912, Britannic 1916)."""
import json
from pathlib import Path
G = 1480
S = []
def sc(n, setting, cam, chars=(), props=(), time="day", mood="normal", view=None, card=None, bubble=None, effects=(), show=(), speaker="narrator"):
    cs = []
    for c in chars:
        c = dict(c); c.setdefault("to_x", None); c.setdefault("facing", "right"); c.setdefault("expression", "neutral"); cs.append(c)
    S.append(dict(narration=n, caption_en=n, setting=setting, time=time, weather="none", camera=cam, focus=cs[0]["id"] if cs else "violet", characters=cs,
        props=[dict(type=t, x=x) for t, x in props], effects=list(effects), card=card, bubble=bubble, headline=None, speaker=speaker, mood=mood, view=view, level=None, must_show=list(show)))
def c(id, x, action="stand", ex="neutral", **k): return dict(id=id, x=x, action=action, expression=ex, **k)
SEA = [1050, G - 230, .84, 1080, G - 220, .92]
# 0-2 who she was
sc("एक औरत... और तीन बड़े जहाज़ों के हादसे! फिर भी वो हर बार बच गई।", "liner_deck", "crane_up", [c("violet", .5, "stand", "determined")], [("three_ships", .5)], mood="suspense", view=[1080, G - 330, 1.42, 1080, G - 320, 1.56])
sc("बचपन में वो इतनी बीमार हुईं कि डॉक्टरों ने कहा... ये ज़्यादा दिन नहीं बचेगी।", "hospital", "wide", [c("kid", .6, "sit", "sad", facing="left", y=190), c("doctor", .39, "talk", "sad")], [("hospital_bed", .58)], mood="sad", view=[1040, G - 230, 1.6, 1050, G - 210, 1.75])
sc("पर वायलेट जेसप बच गईं! और बड़ी होकर जहाज़ों पर यात्रियों की देखभाल करने लगीं।", "liner_deck", "wide", [c("violet", .43, "talk", "happy"), c("guest", .57, "stand", "happy", facing="left")], [], mood="happy", view=[1080, G - 250, 1.5, 1080, G - 230, 1.68], show=["deck"])
# 3-4 Olympic
sc("साल उन्नीस सौ ग्यारह। वो ओलंपिक पर थीं, जो उस समय का सबसे बड़ा जहाज़ था!", "liner_sea", "wide", [], [("olympic", .5)], mood="wonder", view=SEA, card="साल 1911")
sc("तभी एक जंगी जहाज़ ओलंपिक से टकरा गया! पर वो किसी तरह बंदरगाह लौट आया।", "liner_sea", "wide", [], [("olympic", .58), ("warship", .32)], mood="excited", view=[1040, G - 200, .84, 1040, G - 190, .92])
# 5-11 Titanic
sc("अगले ही साल वो एक नए जहाज़ पर चढ़ीं... और उसका नाम था, टाइटैनिक!", "liner_sea", "wide", [], [("titanic", .5)], mood="suspense", view=SEA, card="साल 1912")
sc("चौदह अप्रैल की रात... टाइटैनिक बर्फ़ के पहाड़ से टकरा गया!", "liner_sea", "wide", [], [("titanic", .37), ("iceberg", .76)], time="night", mood="excited", view=[1090, G - 270, .8, 1130, G - 260, .88])
sc("वायलेट को डेक पर बुलाया गया... ताकि उन्हें देखकर बाकी लोग भी नाव में बैठें।", "liner_deck", "wide", [c("violet", .4, "point", "determined"), c("guest", .31, "scared", "scared")], [("deck_boat", .66)], time="night", mood="suspense", view=[1080, G - 280, 1.16, 1110, G - 270, 1.25])
sc("वो नाव में बैठीं... और एक अफ़सर ने उनकी गोद में एक छोटा सा बच्चा दे दिया!", "liner_sea", "medium", [c("violet", .47, "stand", "shocked", gear="baby"), c("officer", .57, "point", "scared", facing="left")], [("lifeboat", .5)], time="night", mood="excited", view=[1080, G - 210, 1.6, 1080, G - 200, 1.85])
sc("फिर उनकी आँखों के सामने... टाइटैनिक समुद्र में डूब गया।", "liner_sea", "wide", [c("violet", .64, "stand", "sad", gear="baby", facing="left")], [("lifeboat", .7), ("titanic", .36), ("liner_sink", .5)], time="night", mood="sad", view=[1070, G - 230, .96, 1070, G - 220, 1.03])
sc("पूरी रात कड़ाके की ठंड में... वो उस बच्चे को सीने से लगाए बैठी रहीं।", "liner_sea", "medium", [c("violet", .5, "stand", "sad", gear="baby")], [("lifeboat", .5)], time="night", mood="sad", view=[1080, G - 200, 1.75, 1080, G - 190, 2.0], bubble=dict(by="violet", text="तुम्हें कुछ नहीं होगा", kind="think"))
sc("सुबह दूसरे जहाज़ पर एक औरत आई... और बच्चा लेकर, बिना कुछ कहे चली गई!", "liner_deck", "wide", [c("violet", .4, "stand", "shocked"), c("mother", .5, "walk", "scared", to_x=.64, gear="baby")], [], mood="excited", view=[1060, G - 230, 1.4, 1120, G - 220, 1.5], show=["deck"])
# 12-17 Britannic
sc("चार साल बाद, पहले विश्व युद्ध में... वो ब्रिटैनिक पर थीं, जो अब अस्पताल वाला जहाज़ था।", "liner_sea", "wide", [], [("britannic", .5)], mood="suspense", view=SEA, card="साल 1916")
sc("अचानक ज़ोर का धमाका हुआ! जहाज़ समुद्र में छिपी बारूदी सुरंग से टकरा गया था।", "liner_sea", "wide", [], [("britannic", .46), ("mine_blast", .5)], mood="excited", view=[1100, G - 220, .84, 1120, G - 210, .92])
sc("वायलेट नाव में उतरीं... पर नाव जहाज़ के घूमते पंखे की तरफ़ खिंचने लगी!", "liner_sea", "wide", [c("violet2", .38, "scared", "scared")], [("lifeboat", .36), ("stern_prop", .74)], mood="scary", view=[1130, G - 270, .98, 1170, G - 260, 1.05], bubble=dict(by="violet2", text="अरे बाप रे!", kind="say"))
sc("जान बचाने के लिए... वो सीधे समुद्र में कूद गईं!", "liner_sea", "wide", [c("violet2", .52, "falling", "scared", y=[230, -150])], [("lifeboat", .26), ("stern_prop", .8)], mood="excited", view=[1040, G - 230, 1.15, 1060, G - 180, 1.25])
sc("पानी के अंदर उनका सिर जहाज़ से टकराया... पर वो फिर भी ऊपर आ गईं!", "under_keel", "medium", [c("violet2", .5, "swim", "scared", y=[60, 190])], [], mood="suspense", view=[1080, G - 330, 1.3, 1080, G - 350, 1.42], show=["keel", "bump"])
sc("करीब पचपन मिनट में ब्रिटैनिक भी डूब गया... पर वायलेट फिर बच गईं!", "liner_sea", "wide", [c("violet2", .64, "stand", "happy", facing="left")], [("lifeboat", .7), ("britannic", .36), ("liner_sink", .5)], mood="excited", view=[1070, G - 230, .96, 1070, G - 220, 1.03])
# 18-20 after
sc("कई साल बाद सिर दर्द हुआ, तो डॉक्टर ने बताया... उनकी खोपड़ी की हड्डी टूटी थी!", "hospital", "wide", [c("violet3", .58, "stand", "shocked", facing="left"), c("doctor", .4, "point", "shocked")], [("xray", .48)], mood="excited", view=[1040, G - 330, 1.3, 1040, G - 320, 1.42])
sc("और सबसे बड़ी बात... वो फिर से जहाज़ों पर काम करने लौट गईं!", "liner_deck", "wide", [c("violet", .42, "walk", "happy", to_x=.54)], [], mood="happy", view=[1040, G - 240, 1.5, 1100, G - 230, 1.65], show=["deck"])
sc("वायलेट तिरासी साल तक जीं। लोग उन्हें कहते हैं... कभी न डूबने वाली औरत!", "room", "zoom_in", [c("violet4", .5, "stand", "happy")], [("three_ships", .5)], mood="happy", view=[1080, G - 330, 1.42, 1080, G - 320, 1.56])

def look(gender="female", age="young", hair="bun", outfit="navy", pants="black", clothes="dress", col="#7a3f22", skin="light", beard=False, style=None, mus=False, glasses=False):
    return dict(gender=gender, age=age, skin=skin, hair=hair, outfit=outfit, pants=pants, mustache=mus, beard=beard, glasses=glasses, clothes=clothes, beard_style=style, hair_color=col)
def P(id, name, l): return dict(id=id, name=name, kind="person", look=l)
cast = [P("violet", "वायलेट", look()), P("violet2", "वायलेट", look(outfit="blue")), P("violet3", "वायलेट", look(age="adult", outfit="teal")), P("violet4", "वायलेट", look(age="old", outfit="purple", col="#e8e4e0")), P("kid", "वायलेट", look(age="child", hair="long", outfit="pink")),
        P("guest", "यात्री", look(outfit="maroon", hair="long", col="#c98f3e")), P("mother", "औरत", look(outfit="green", hair="long", col="#33241c")),
        P("officer", "अफ़सर", look("male", "adult", "cap", "navy", "black", "suit", None)), P("doctor", "डॉक्टर", look("male", "adult", "short", "white", "grey", "suit", None, mus=True, glasses=True))]
YT, IG = "आगे क्या होता है, देखने के लिए सब्सक्राइब कीजिए!", "आगे क्या होता है, देखने के लिए फॉलो कीजिए!"
FOOT = "\n\nएक किस्सा सुनो (Ek Kissa Suno) पर सुनिए सच्ची घटनाओं पर बनी hindi kahani, animated story के रूप में। नई कहानियों के लिए Subscribe करें।"
TAGS = ["violet jessop", "वायलेट जेसप", "violet jessop story in hindi", "titanic story in hindi", "टाइटैनिक की कहानी", "titanic survivor", "britannic ship", "olympic ship", "hindi kahani", "हिंदी कहानी", "animated story in hindi", "true story in hindi", "ek kissa suno"]
def thumb(l1, l2, badge, bg, face, fid, ex, shift=0): return dict(lines=[l1, l2], badge=badge, face_pos=37, bg_shift=shift, arrow=False, bg_scene=bg, face_scene=face, face_id=fid, face_expression=ex)
def fr(i, n=None, **k): return {"from": i, **({"narration": n} if n else {}), **k}
parts = [
 dict(scenes=[0, 1, 2, 3, 4, 5, 6, fr(7, "वायलेट डेक पर थीं... और सामने लाइफ़ बोट उतारी जा रही थी। " + YT)],
      youtube_title="एक औरत, 3 जहाज़ हादसे! वायलेट जेसप 🚢 Part 1", cover_scene=6, cover_text="3 हादसे, 1 औरत!", thumb=thumb("3 जहाज़ हादसे", "1 औरत!", "वायलेट • PART 1", 6, 7, "violet", "scared"),
      description="वायलेट जेसप (Violet Jessop) की सच्ची कहानी, Part 1। 1911 में वो ओलंपिक जहाज़ पर थीं, जब एक जंगी जहाज़ उससे टकराया। अगले साल वो टाइटैनिक (Titanic) पर चढ़ीं।\n\nआप होते तो दोबारा जहाज़ पर चढ़ते? कमेंट में बताइए।" + FOOT)]
parts += [
 dict(scenes=[fr(6, "टाइटैनिक बर्फ़ के पहाड़ से टकरा चुका था... और वायलेट उसी जहाज़ पर थीं!"), 7, 8, 9, 10, 11, 12, fr(13, "अचानक ज़ोर का धमाका हुआ... अब वायलेट का क्या होगा? " + YT)],
      youtube_title="टाइटैनिक की रात गोद में किसका बच्चा था? 👶 Part 2", cover_scene=3, cover_text="टाइटैनिक की रात!", thumb=thumb("टाइटैनिक की", "वो रात!", "वायलेट • PART 2", 0, 2, "violet", "scared"),
      description="वायलेट जेसप (Violet Jessop) की सच्ची कहानी, Part 2। टाइटैनिक (Titanic) की रात एक अफ़सर ने उन्हें एक छोटा बच्चा थमाया, ऐसा उन्होंने अपनी यादों में लिखा। चार साल बाद वो ब्रिटैनिक जहाज़ पर थीं।\n\nआप उनकी जगह होते तो क्या करते? कमेंट में बताइए।" + FOOT),
 dict(scenes=[fr(13, "ब्रिटैनिक पर ज़ोर का धमाका हुआ था... और वायलेट उसी जहाज़ पर थीं!"), 14, 15, 16, 17, 18, 19, fr(20, "वायलेट तिरासी साल तक जीं। लोग उन्हें कहते हैं... कभी न डूबने वाली औरत! ऐसी और कहानियों के लिए सब्सक्राइब कीजिए!")],
      youtube_title="नाव घूमते पंखे की तरफ़ खिंचने लगी! वायलेट जेसप 😱 Part 3", cover_scene=1, cover_text="मौत का पंखा!", thumb=thumb("तीसरा जहाज़", "भी डूबा!", "वायलेट • PART 3", 1, 1, "violet2", "scared"),
      description="वायलेट जेसप (Violet Jessop) की सच्ची कहानी, Part 3, आख़िरी पार्ट। 1916 में ब्रिटैनिक (Britannic) बारूदी सुरंग से टकराकर करीब 55 मिनट में डूब गया। वायलेट समुद्र में कूदकर बचीं, और बाद में फिर जहाज़ों पर काम करने लौट गईं।\n\nआप होते तो क्या समुद्र में कूदते? कमेंट में बताइए।" + FOOT)]
for p in parts: p["tags"] = TAGS; p["instagram_caption"] = ""
ig = [
 dict(scenes=[0, fr(4, "साल उन्नीस सौ ग्यारह। वायलेट जेसप के जहाज़ से... एक जंगी जहाज़ टकरा गया!", card="साल 1911"), fr(5, "वो बच गईं... और अगले साल चढ़ीं टाइटैनिक पर!"), 6, fr(8, "वो नाव में बैठीं... और एक अफ़सर ने उन्हें एक छोटा बच्चा थमा दिया!"), 9, fr(11, "सुबह दूसरे जहाज़ पर एक औरत बच्चा लेकर... बिना कुछ कहे चली गई!"), fr(13, "चार साल बाद वो ब्रिटैनिक पर थीं... और फिर हुआ धमाका! " + IG, card="साल 1916")],
      cover_scene=3, cover_text="3 हादसे, 1 औरत!", thumb=parts[0]["thumb"] | dict(bg_scene=3, face_scene=0, face_expression="scared"),
      instagram_caption="Part 1: टाइटैनिक समेत 3 जहाज़ों के हादसे... और वो हर बार बच गई! 🚢\n\nवायलेट जेसप 1911 में ओलंपिक पर थीं, 1912 में टाइटैनिक पर... और फिर आया तीसरा जहाज़। आगे क्या होता है, देखने के लिए फॉलो कीजिए।\n\nआप होते तो दोबारा जहाज़ पर चढ़ते? कमेंट में बताओ 👇"),
 dict(scenes=[fr(9, "वायलेट टाइटैनिक से बच निकली थीं!"), fr(12, "चार साल बाद, युद्ध में... वो ब्रिटैनिक पर थीं, एक अस्पताल वाला जहाज़।"), fr(13, "अचानक धमाका हुआ! जहाज़ एक बारूदी सुरंग से टकरा गया।"), fr(14, "उनकी नाव... जहाज़ के घूमते पंखे की तरफ़ खिंचने लगी!"), 15, fr(16, "पानी में उनका सिर जहाज़ से टकराया... पर वो ऊपर आ गईं!"), fr(17, "ब्रिटैनिक भी डूब गया... पर वायलेट फिर बच गईं!"), fr(18, "सालों बाद डॉक्टर ने बताया... उनकी खोपड़ी की हड्डी टूटी थी!"), fr(19, "फिर भी... वो जहाज़ों पर काम करने लौट गईं!"), fr(20, "लोग उन्हें कहते हैं... कभी न डूबने वाली औरत! ऐसी और कहानियों के लिए फॉलो कीजिए!")],
      cover_scene=3, cover_text="मौत का पंखा!", thumb=thumb("तीसरा जहाज़", "भी डूबा!", "वायलेट • PART 2", 3, 3, "violet2", "scared"),
      instagram_caption="Part 2: नाव सीधे जहाज़ के घूमते पंखे की तरफ़ खिंच रही थी! 😱\n\nटाइटैनिक के बाद ब्रिटैनिक... वायलेट जेसप तीसरे हादसे से भी बच निकलीं। और उसके बाद भी वो जहाज़ों पर काम करने लौट गईं!\n\nआप होते तो क्या समुद्र में कूदते? कमेंट में बताओ 👇")]
ep = dict(language="hi", style="human", series_type="true_story", story_title="3 जहाज़, 1 औरत", part=1, total_parts=1, is_fiction=False, cast=cast, scenes=S,
    youtube_title="एक औरत, 3 जहाज़ हादसे! वायलेट जेसप 🚢", description=parts[0]["description"], tags=TAGS, hashtags=["#animation", "#storytime", "#hindikahani", "#animatedstories", "#titanic"],
    instagram_caption=ig[0]["instagram_caption"], cover_scene=6, cover_text="3 हादसे, 1 औरत!", story_so_far="", next_part_plan="",
    sources=["https://en.wikipedia.org/wiki/Violet_Jessop", "http://www.todayifoundout.com/index.php/2014/01/woman-survived-sinking-titanic-britannic-collision-olympic/"], thumb=parts[0]["thumb"], parts=parts, parts_instagram=ig)
Path("animation/samples/hi_violet_full.json").write_text(json.dumps(ep, ensure_ascii=False, indent=1), encoding="utf-8")
