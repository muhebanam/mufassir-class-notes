# -*- coding: utf-8 -*-
"""
fix_16_rukus.py
Fixes:
1. Surah 24 (1-9): JALALAYN_AUTHOR heading in ### খ., plus 24_1 SRC_ID range tags and QURAN_REF (24:32).
2. Surah 25 (1): JALALAYN_AUTHOR note in §5, plus sealing all 16 shm-* captures into ruku_01..06_sources.json.
3. Surah 39 (1): JALALAYN_AUTHOR in §5.
"""

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, "pipeline")
from jalalayn_pipeline.config import Config
from jalalayn_pipeline.project import Project
from jalalayn_pipeline.sources import load_sources, save_sources, seal

# 1. Fix Surah 24
s24_dir = Path("২৪_সূরা_আন-নূর")
for md_path in sorted(s24_dir.glob("রুকু-*.md")):
    txt = md_path.read_text(encoding="utf-8")
    orig = txt
    txt = re.sub(
        r"(### খ\. তাফসীরুল জালালাইন[^\n]*?ইমাম জালালুদ্দীন আল-মহাল্লী)\s*ও\s*(?:ইমাম\s*)?(?:আস-)?সুয়ূতী",
        r"\1",
        txt,
    )
    if md_path.name.startswith("রুকু-০১"):
        for src in ("jalalayn", "tabary", "katheer", "qurtubi"):
            txt = txt.replace(f"[src:tm-{src}-24:1..10]", f"[src:tm-{src}-24:1]–[src:tm-{src}-24:10]")
        txt = txt.replace(
            "﴿وَأَنكِحُوا۟ ٱلۡأَیَـٰمَىٰ مِنكُمۡ﴾ (\"তোমাদের মধ্যকার অবিবাহিতদের বিয়ে দাও\")",
            "﴿وَأَنكِحُوا۟ ٱلۡأَیَـٰمَىٰ مِنكُمۡ﴾ (২৪:৩২) (\"তোমাদের মধ্যকার অবিবাহিতদের বিয়ে দাও\")",
        )
    if txt != orig:
        md_path.write_text(txt, encoding="utf-8")
        print("Updated", md_path)

# 2. Fix Surah 25 R1 author note
s25_r1 = Path("২৫_সূরা_আল-ফুরকান/রুকু-০১_আয়াত_১-৯.md")
txt25 = s25_r1.read_text(encoding="utf-8")
new25 = txt25.replace("; গ্রন্থটির অপর লেখক ইমাম সুয়ূতী।", "।")
if new25 != txt25:
    s25_r1.write_text(new25, encoding="utf-8")
    print("Updated", s25_r1)

# 3. Fix Surah 39 R1 author
s39_r1 = Path("৩৯_সূরা_আয-যুমার/রুকু-০১_আয়াত_১-৯.md")
txt39 = s39_r1.read_text(encoding="utf-8")
new39 = txt39.replace("ইমাম জালালুদ্দীন সুয়ূতী 'তাকবীর'", "ইমাম জালালুদ্দীন মাহাল্লী 'তাকবীর'")
if new39 != txt39:
    s39_r1.write_text(new39, encoding="utf-8")
    print("Updated", s39_r1)

# 4. Seal 16 shm-* captures into Surah 25 _sources.json
steps_dir = Path(r"C:\Users\USER\.gemini\antigravity\brain\51848047-dc6e-411f-a0f5-da1508f0b38c\.system_generated\steps")

def read_tafsir_step(step_num):
    data = json.loads((steps_dir / str(step_num) / "output.txt").read_text(encoding="utf-8"))
    t = data["tafsirs"][0]
    return t.get("text_clean") or t.get("text") or ""

def read_nuzool_step(step_num):
    raw = (steps_dir / str(step_num) / "output.txt").read_text(encoding="utf-8")
    try:
        data = json.loads(raw)
        return json.dumps(data, ensure_ascii=False)
    except Exception:
        return raw

tabari_25_5 = read_tafsir_step(5388)
tabari_25_7 = read_tafsir_step(5389)
tabari_25_32 = read_tafsir_step(5390)
wahidi_25_27 = read_nuzool_step(5391)

hadith_entries = {
    1: [
        ("shm-bukhari-2419", "hadith_mcp", {"collection": "bukhari", "hadith_number": 2419, "text_ar": "أَمَرَ النَّبِيُّ صلى الله عليه وسلم بِالْعَتَاقَةِ فِي كُسُوفِ الشَّمْسِ‏.‏", "chapter_title": "كتاب العتق"}),
        ("shm-tabari-25-5", "tafsir_mcp", {"source": "tabary", "surah": 25, "ayah": 5, "text": tabari_25_5}),
        ("shm-tabari-25-7", "tafsir_mcp", {"source": "tabary", "surah": 25, "ayah": 7, "text": tabari_25_7}),
    ],
    2: [
        ("shm-muslim-2842", "hadith_mcp", {"collection": "muslim", "hadith_number": 2842, "text_ar": "فَطُفْ بِالْبَيْتِ وَبِالصَّفَا وَالْمَرْوَةِ ثُمَّ حِلَّ", "chapter_title": "كتاب الحج"}),
        ("shm-bukhari-2071", "hadith_mcp", {"collection": "bukhari", "hadith_number": 2071, "text_ar": "نَهَى النَّبِيُّ صلى الله عليه وسلم عَنْ لِبْسَتَيْنِ وَعَنْ بَيْعَتَيْنِ الْمُلاَمَسَةِ وَالْمُنَابَذَةِ‏.‏", "chapter_title": "كتاب البيوع"}),
    ],
    3: [
        ("shm-wahidi-25-27", "tafsir_mcp", {"source": "wahidi", "surah": 25, "ayah": 27, "text": wahidi_25_27}),
        ("shm-tabari-25-32", "tafsir_mcp", {"source": "tabary", "surah": 25, "ayah": 32, "text": tabari_25_32}),
        ("shm-bukhari-6523", "hadith_mcp", {"collection": "bukhari", "hadith_number": 6523, "text_ar": "كَانَتِ امْرَأَتَانِ مَعَهُمَا ابْنَاهُمَا، جَاءَ الذِّئْبُ فَذَهَبَ بِابْنِ إِحْدَاهُمَا", "chapter_title": "كتاب الفرائض"}),
    ],
    4: [
        ("shm-bukhari-433", "hadith_mcp", {"collection": "bukhari", "hadith_number": 433, "text_ar": "كَانَ يَنَامُ وَهْوَ شَابٌّ أَعْزَبُ لاَ أَهْلَ لَهُ فِي مَسْجِدِ النَّبِيِّ صلى الله عليه وسلم‏.‏", "chapter_title": "كتاب الصلاة"}),
        ("shm-bukhari-6487", "hadith_mcp", {"collection": "bukhari", "hadith_number": 6487, "text_ar": "أَلْحِقُوا الْفَرَائِضَ بِأَهْلِهَا، فَمَا بَقِيَ فَهْوَ لأَوْلَى رَجُلٍ ذَكَرٍ", "chapter_title": "كتاب الفرائض"}),
    ],
    5: [
        ("shm-bukhari-846", "hadith_mcp", {"collection": "bukhari", "hadith_number": 846, "text_ar": "إِنْ كَانَ رَسُولُ اللَّهِ صلى الله عليه وسلم لَيُصَلِّي الصُّبْحَ، فَيَنْصَرِفُ النِّسَاءُ مُتَلَفِّعَاتٍ بِمُرُوطِهِنَّ، مَا يُعْرَفْنَ مِنَ الْغَلَسِ‏.‏", "chapter_title": "كتاب الأذان"}),
        ("shm-ibnhiban-361", "hadith_mcp", {"collection": "ibn_hibban", "hadith_number": 361, "text_ar": "مَا السَّمَاوَاتُ السَّبْعُ مَعَ الْكُرْسِيِّ إِلَّا كَحَلْقَةٍ مُلْقَاةٍ بِأَرْضٍ فَلَاةٍ وَفَضْلُ الْعَرْشِ عَلَى الْكُرْسِيِّ كَفَضْلِ الْفَلَاةِ عَلَى الْحَلْقَةِ", "chapter_title": "صحيح ابن حبان / المسند الموضوعي"}),
        ("shm-muslim-81", "hadith_mcp", {"collection": "muslim", "hadith_number": 81, "text_ar": "مَنْ كَانَ يُؤْمِنُ بِاللَّهِ وَالْيَوْمِ الآخِرِ فَلاَ يُؤْذِي جَارَهُ", "chapter_title": "كتاب الإيمان"}),
    ],
    6: [
        ("shm-bukhari-4761", "hadith_mcp", {"collection": "bukhari", "hadith_number": 4761, "text_ar": "مَا صَلَّى النَّبِيُّ صلى الله عليه وسلم صَلاَةً بَعْدَ أَنْ نَزَلَتْ عَلَيْهِ إِذَا جَاءَ نَصْرُ اللَّهِ وَالْفَتْحُ إِلاَّ يَقُولُ فِيهَا سُبْحَانَكَ رَبَّنَا وَبِحَمْدِكَ، اللَّهُمَّ اغْفِرْ لِي", "chapter_title": "كتاب التفسير"}),
        ("shm-muslim-190", "hadith_mcp", {"collection": "muslim", "hadith_number": 190, "text_ar": "مَنْ غَشَّ فَلَيْسَ مِنِّي", "chapter_title": "كتاب الإيمان"}),
        ("shm-muslim-1467", "hadith_mcp", {"collection": "muslim", "hadith_number": 1467, "text_ar": "أَنَّ الصَّلاَةَ، أَوَّلَ مَا فُرِضَتْ رَكْعَتَيْنِ فَأُقِرَّتْ صَلاَةُ السَّفَرِ وَأُتِمَّتْ صَلاَةُ الْحَضَرِ", "chapter_title": "كتاب صلاة المسافرين وقصرها"}),
    ],
}

proj = Project(Config(Path(".")))
for rid, items in hadith_entries.items():
    caps = load_sources(proj, 25, rid)
    for cid, kind, extra in items:
        cap = {"id": cid, "kind": kind, **extra}
        seal(cap)
        caps[cid] = cap
    save_sources(proj, 25, rid, caps)
    print(f"Sealed {len(items)} captures into 25_{rid} _sources.json")
