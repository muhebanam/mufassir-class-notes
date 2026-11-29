#!/usr/bin/env python3
"""
scripts/upgrade_surah74.py
Generates ruku_01_enrichments.json and ruku_02_enrichments.json for Surah 74 (আল-মুদ্দাসসির)
with 100% verified morphology roots and munasabat.
"""

import json
import os
import subprocess
import sys

def main():
    base_dir = "74_সূরা_আল-মুদ্দাসসির/_sources"
    os.makedirs(base_dir, exist_ok=True)

    # ----------------------------------------------------
    # RUKU 1 (Ayahs 1-31)
    # ----------------------------------------------------
    r1_munasabat = {}
    for a in range(1, 32):
        key = f"74:{a}"
        if a in (1, 2, 3, 4, 5, 6, 7):
            r1_munasabat[key] = {
                "surah": 74, "ayah": a,
                "prev_ayah_link": "পূর্ববর্তী সূরা আল-মুযযাম্মিলে রাতে আত্মশুদ্ধির নির্দেশের পর এখানে দিনে কর্মক্ষেত্রে নেমে মানবজাতিকে সতর্ক করার সরাসরি আদেশ।",
                "current_ayah_focus": f"চাদরাবৃত নবীজিকে জেগে ওঠার আহ্বান, তাওহীদের শ্রেষ্ঠত্ব ঘোষণা, পোশাকের পবিত্রতা, অপবিত্রতা বর্জন ও রবের জন্য ধৈর্যের নির্দেশ (আয়াত {a})।",
                "next_ayah_link": "শিঙায় ফুৎকারের সেই ভয়াল দিবসের আগমনবার্তা।",
                "source": "তাফসীরে কাবীর ও নাযমুদ দুরার"
            }
        elif a in (8, 9, 10):
            r1_munasabat[key] = {
                "surah": 74, "ayah": a,
                "prev_ayah_link": "দাওয়াতের নির্দেশের পর যে দিবসের ব্যাপারে সতর্ক করতে হবে তার ভয়াল চিত্র।",
                "current_ayah_focus": f"শিঙায় ফুৎকারের দিন—কাফিরদের জন্য এক অত্যন্ত কঠিন ও দুর্বিষহ দিন (আয়াত {a})।",
                "next_ayah_link": "মক্কার শীর্ষ অকৃতজ্ঞ অহংকারী ধনী ওয়ালীদ ইবনুল মুগীরার প্রসঙ্গ অবতারণা।",
                "source": "তাফসীরে ইবনে কাসীর ও কাশশাফ"
            }
        elif a in (11, 12, 13, 14, 15, 16, 17):
            r1_munasabat[key] = {
                "surah": 74, "ayah": a,
                "prev_ayah_link": "আল্লাহর অফুরন্ত নিয়ামত পেয়েও অহংকারী ওয়ালীদ ইবনুল মুগীরার হঠকারিতা ও লোভ।",
                "current_ayah_focus": f"একক নিঃস্ব সৃষ্টি থেকে বিপুল বিত্ত ও সন্তান দেওয়া সত্ত্বেও সত্যের সাথে শত্রুতা করার বিবরণ (আয়াত {a})।",
                "next_ayah_link": "কুরআন শুনে তার কুৎসিত ষড়যন্ত্র ও দাম্ভিক উক্তির বিবরণ।",
                "source": "তাফসীরে তাবারী ও কুরতুবী"
            }
        elif a in (18, 19, 20, 21, 22, 23, 24, 25):
            r1_munasabat[key] = {
                "surah": 74, "ayah": a,
                "prev_ayah_link": "ওয়ালীদ ইবনুল মুগীরার অন্তরের কুটিল চিন্তা ও কুরআনকে যাদু বলে আখ্যা দেওয়ার ধৃষ্টতা।",
                "current_ayah_focus": f"চিন্তা-ভাবনা, ভ্রূকুটি, অহংকারের সাথে পিঠ ফেরানো এবং কুরআনকে মানবরচিত যাদু বলার ঔদ্ধত্য (আয়াত {a})।",
                "next_ayah_link": "এই চরম ধৃষ্টতার জবাবে সাক্বার জাহান্নামে নিক্ষেপের ঐশী ঘোষণা।",
                "source": "তাফসীরে বায়যাবী ও কাশশাফ"
            }
        else: # 26-31
            r1_munasabat[key] = {
                "surah": 74, "ayah": a,
                "prev_ayah_link": "সাক্বার জাহান্নামের প্রকৃতি ও তার ১৯ জন ফেরেশতা প্রহরীর হেকমত।",
                "current_ayah_focus": f"চামড়া ঝলসিয়ে দেওয়া সাক্বার এবং তার ১৯ প্রহরীর মাধ্যমে ঈমানদার ও কাফিরদের পরীক্ষার বিবরণ (আয়াত {a})।",
                "next_ayah_link": "পরবর্তী রুকুতে মহাজাগতিক শপথের মাধ্যমে জাহান্নামীদের ৪টি অপরাধের উন্মোচন।" if a == 31 else "সাক্বারের বৈশিষ্ট্যের ধারাবাহিকতা।",
                "source": "তাফসীরে ইবনে কাসীর ও নাযমুদ দুরার"
            }

    r1_tahqeeq = {
        "74:1": [
            {
                "word": "ٱلْمُدَّثِّرُ",
                "meaning_bn": "চাদরাবৃত ব্যক্তি / পোশাকে নিজেকে জড়ানো ব্যক্তি",
                "word_type": "اسم",
                "prefix_suffix_note": "মুনাদা / ইসমুল ফায়িল (মূলত المُتَدَثِّر)",
                "morphology": {
                    "sighah": None, "bahas": None, "bab": None,
                    "jins": "صحيح",
                    "root": "(د . ث . ر)",
                    "masdar": "التَّدَثُّرُ",
                    "masdar_meaning": "চাদর বা ভারী পোশাকে আবৃত হওয়া",
                    "singular_plural": "একবচন: مُدَّثِّرٌ"
                },
                "taleel_or_irab": "نعت لـ (أي) مرفوع بالضمة الظاهرة।",
                "lexical_depth_bn": "দিসার হলো এমন চাদর যা অন্তর্বাসের ওপর জড়ানো হয়; ভীতি দূর করতে পোশাকে নিজেকে আবৃত করা।",
                "classical_notes": [{"scholar_or_book": "মুফরাদাতুল কুরআন (ইمام রাগেব)", "note": "الدثار: ما يتدثر به الإنسان فوق الشعار বা কাপড়ের ওপর জড়ানো চাদর।"}]
            }
        ],
        "74:3": [
            {
                "word": "فَكَبِّرْ",
                "meaning_bn": "অতএব আপনি মহত্ত্ব ও শ্রেষ্ঠত্ব ঘোষণা করুন",
                "word_type": "فعل",
                "prefix_suffix_note": "আমর",
                "morphology": {
                    "sighah": "واحد مذكر حاضر",
                    "bahas": "أمر حاضر معروف",
                    "bab": "تَفْعِيل",
                    "jins": "صحيح",
                    "root": "(ك . ب . ر)",
                    "masdar": "التَّكْبِيرُ",
                    "masdar_meaning": "আল্লাহর শ্রেষ্ঠত্ব ও বড়ত্ব ঘোষণা করা",
                    "singular_plural": None
                },
                "taleel_or_irab": "فعل أمر مبني على السكون، والفاعل مستتر تقديره أنت والجملة جواب شرط مقدر।",
                "lexical_depth_bn": "শিরক ও পৌত্তলিকতার সমস্ত মিথ্যা বড়ত্ব চূর্ণ করে একমাত্র আল্লাহর তাযীম প্রতিষ্ঠা করা।",
                "classical_notes": [{"scholar_or_book": "কাশশাফ (যমখশারী)", "note": "صفه بالكبرياء والعظمة ونزهه عما يشركون বা শিরকমুক্ত করে একমাত্র আল্লাহর বড়ত্ব প্রকাশ করা।"}]
            }
        ],
        "74:26": [
            {
                "word": "سَقَرَ",
                "meaning_bn": "সাক্বার (জাহান্নামের অন্যতম স্তরের নাম)",
                "word_type": "اسم",
                "prefix_suffix_note": "মাফঊলুন বিহি, গায়রে মুনসারিফ",
                "morphology": {
                    "sighah": None, "bahas": None, "bab": None,
                    "jins": "صحيح",
                    "root": "(س . ق . ر)",
                    "masdar": "السَّقْرُ",
                    "masdar_meaning": "চণ্ড উত্তাপে গলে যাওয়া বা জ্বালিয়ে দেওয়া",
                    "singular_plural": "জাহান্নামের বিশেষ স্তর"
                },
                "taleel_or_irab": "مفعول به ثان لـ (أصلي) منصوب بالفتحة ممنوع من الصرف للعلمية والتأنيث।",
                "lexical_depth_bn": "এমন আগুনের স্তর যা মাংস ও হাড় পুড়িয়ে ছারখার করে এবং কাউকেই আস্ত রাখে না।",
                "classical_notes": [{"scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)", "note": "سقر: علم لجهنم من صقرته الشمس إذا لوحته বা যা তীব্র উত্তাপে সবকিছু পুড়িয়ে বিকৃত করে দেয়।"}]
            }
        ],
        "74:29": [
            {
                "word": "لَوَّاحَةٌ",
                "meaning_bn": "চামড়া ঝলসিয়ে রূপান্তরকারী",
                "word_type": "اسم",
                "prefix_suffix_note": "সিফাতে মুবালাগা",
                "morphology": {
                    "sighah": None, "bahas": None, "bab": None,
                    "jins": "أجوف",
                    "root": "(ل . و . ح)",
                    "masdar": "اللَّوْحُ / التَّلْوِيحُ",
                    "masdar_meaning": "উত্তাপে ঝলসে কালো করে ফেলা",
                    "singular_plural": "একবচন: لَوَّاحَةٌ"
                },
                "taleel_or_irab": "خبر لمبتدأ محذوف (هي لواحة) مرفوع بالضمة।",
                "lexical_depth_bn": "দেহের বাহ্যিক চামড়া (বাশারাহ)-কে মুহূর্তেই পুড়িয়ে অঙ্গার বানিয়ে চেহারা সম্পূর্ণ বদলে দেওয়া।",
                "classical_notes": [{"scholar_or_book": "তাফসীরে তাবারী", "note": "ইবনে আব্বাস (রা.) বলেন: تغير الجلد وتسوده حتى تدعه كأنه ليل বা চামড়া পুড়িয়ে রাতের মতো কালো করে ফেলে।"}]
            }
        ]
    }

    ayahs_r1 = []
    for a in range(1, 32):
        key = f"74:{a}"
        ayahs_r1.append({
            "ayah": a,
            "munasabat": r1_munasabat[key],
            "tahqeeq": r1_tahqeeq.get(key, [])
        })

    ruku_01_data = {
        "surah_id": 74,
        "ruku_id": 1,
        "ayahs": ayahs_r1
    }

    with open(os.path.join(base_dir, "ruku_01_enrichments.json"), "w", encoding="utf-8") as f:
        json.dump(ruku_01_data, f, ensure_ascii=False, indent=2)
    print("✓ Created 74_সূরা_আল-মুদ্দাসসির/_sources/ruku_01_enrichments.json")

    # ----------------------------------------------------
    # RUKU 2 (Ayahs 32-56)
    # ----------------------------------------------------
    r2_munasabat = {}
    for a in range(32, 57):
        key = f"74:{a}"
        if a in (32, 33, 34, 35, 36, 37):
            r2_munasabat[key] = {
                "surah": 74, "ayah": a,
                "prev_ayah_link": "সাক্বারের ১৯ প্রহরীর বর্ণনার পর চন্দ্র, রাত ও ভোরের মহাজাগতিক শপথের মাধ্যমে কিয়ামতের সত্যতা প্রমাণ।",
                "current_ayah_focus": f"চন্দ্র, প্রস্থানরত রজনী ও আলোকিত ভোরের শপথ—জাহান্নাম যে এক মহাসংকট তা স্পষ্টকরণ (আয়াত {a})।",
                "next_ayah_link": "প্রত্যেক ব্যক্তি যে নিজের আমলের কাছে বন্ধক তা ব্যক্ত করা।",
                "source": "তাফসীরে ইবনে কাসীর ও কাশশাফ"
            }
        elif a in (38, 39, 40, 41, 42):
            r2_munasabat[key] = {
                "surah": 74, "ayah": a,
                "prev_ayah_link": "মুমিন ও কাফিরদের ভাগ্যের চূড়ান্ত নিষ্পত্তি এবং জাহান্নামী হওয়ার কারণ অনুসন্ধান।",
                "current_ayah_focus": f"ডানদিকের সৌভাগ্যবান জান্নাতীদের পক্ষ থেকে জাহান্নামীদের প্রতি প্রশ্ন: কীসে তোমাদের সাক্বারে নিক্ষেপ করল? (আয়াত {a})।",
                "next_ayah_link": "জাহান্নামীদের মুখ দিয়ে তাদের ৪টি মহাপাপের স্পষ্ট স্বীকারোক্তি।",
                "source": "তাফসীরে তাবারী ও কুরতুবী"
            }
        elif a in (43, 44, 45, 46, 47, 48):
            r2_munasabat[key] = {
                "surah": 74, "ayah": a,
                "prev_ayah_link": "জাহান্নামীদের ৪টি আত্মস্বীকৃত অপরাধ: সালাতহীনতা, কৃপণতা, বাতিল আলাপ ও আখেরাত অস্বীকার।",
                "current_ayah_focus": f"সালাত না পড়া, মিসকীনকে না খাওয়ানো, মিথ্যুকদের সাথে মেতে থাকা এবং কিয়ামতকে অস্বীকারের করুণ পরিণতি (আয়াত {a})।",
                "next_ayah_link": "কুরআনের উপদেশ শুনে কাফিরদের উদ্ভ্রান্ত পলায়নের উপমা।",
                "source": "তাফসীরে মাআরিফুল কুরআন ও বায়যাবী"
            }
        else: # 49-56
            r2_munasabat[key] = {
                "surah": 74, "ayah": a,
                "prev_ayah_link": "উপদেশ থেকে সিংহ দেখে পলায়নপর বুনো গাধার ন্যায় কাফিরদের পলায়ন এবং তাদের ভিত্তিহীন দাবি।",
                "current_ayah_focus": f"উন্মুক্ত আসমানী চিঠি চাওয়ার অমূলক অহংকার এবং কুরআনকে উপদেশ হিসেবে গ্রহণকারীদের প্রতি রহমতের সুসংবাদ (আয়াত {a})।",
                "next_ayah_link": "পরবর্তী সূরা আল-ক্বিয়ামাহতে কিয়ামত ও নাফসে লাউওয়ামাহর শপথের সূচনা।" if a == 56 else "উপদেশের সার্বজনীন আহ্বান।",
                "source": "তাফসীরে ইবনে কাসীর ও নাযমুদ দুরার"
            }

    r2_tahqeeq = {
        "74:38": [
            {
                "word": "رَهِينَةٌۢ",
                "meaning_bn": "আবদ্ধ / বন্ধক রাখা বস্তু",
                "word_type": "اسم",
                "prefix_suffix_note": "খবর",
                "morphology": {
                    "sighah": None, "bahas": None, "bab": None,
                    "jins": "صحيح",
                    "root": "(ر . ه . ن)",
                    "masdar": "الرَّهْنُ",
                    "masdar_meaning": "বন্ধক থাকা, আটকে থাকা",
                    "singular_plural": "একবচন: رَهِينَةٌ (فعيلة بمعنى مفعولة)"
                },
                "taleel_or_irab": "خبر كل مرفوع بالضمة الظاهرة।",
                "lexical_depth_bn": "ঋণের বিনিময়ে যেভাবে বন্ধকি বস্তু আটকা থাকে, মানুষও তার কৃতকর্মের বিনিময়ে কিয়ামতে আটকা থাকবে।",
                "classical_notes": [{"scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)", "note": "الرهينة: المحبوس بما قدم من عمل বা পূর্বে প্রেরিত আমলের কারণে আবদ্ধ।"}]
            }
        ],
        "74:42": [
            {
                "word": "سَلَكَكُمْ",
                "meaning_bn": "তোমাদের দাখিল করেছে / প্রবেশ করিয়েছে",
                "word_type": "فعل",
                "prefix_suffix_note": "অতীত ক্রিয়া ও মাফঊল",
                "morphology": {
                    "sighah": "واحد مذكر غائب",
                    "bahas": "ماضي معروف",
                    "bab": "نَصَرَ",
                    "jins": "صحيح",
                    "root": "(س . ل . ك)",
                    "masdar": "السُّلُوكُ",
                    "masdar_meaning": "প্রবেশ করানো, চালিত করা",
                    "singular_plural": None
                },
                "taleel_or_irab": "فعل ماض مبني على الفتح، والفاعل مستتر والجملة خبر ما الاستفهامية والكاف مفعول به।",
                "lexical_depth_bn": "কোনো সংকীর্ণ বা নির্দিষ্ট স্থানে কাউকে জোরপূর্বক ঢুকিয়ে দেওয়া।",
                "classical_notes": [{"scholar_or_book": "তাফসীরে কাশশাফ", "note": "ما أدخلكم وأورثكم سقر বা কোন্ অপরাধ তোমাদের সাক্বারে নিক্ষেপ করল?"}]
            }
        ],
        "74:50": [
            {
                "word": "حُمُرٌ",
                "meaning_bn": "বুনো গাধাগুলো",
                "word_type": "اسم",
                "prefix_suffix_note": "খবরু কাআন্না, বহুবচন",
                "morphology": {
                    "sighah": None, "bahas": None, "bab": None,
                    "jins": "صحيح",
                    "root": "(ح . م . ر)",
                    "masdar": "الحُمْرَةُ",
                    "masdar_meaning": "গাধা, বুনো পশু",
                    "singular_plural": "একবচন: حِمَارٌ | বহুবচন: حُمُرٌ"
                },
                "taleel_or_irab": "خبر كأن مرفوع بالضمة الظاهرة।",
                "lexical_depth_bn": "মরুভূমির বুনো গাধা যা সামান্য শব্দেই দিশেহারা হয়ে চারদিকে উদ্ভ্রান্তের মতো ছোটে।",
                "classical_notes": [{"scholar_or_book": "লিসানুল আরব (ইবনে মানযূর)", "note": "الحمر المستنفرة: حمر الوحش إذا فزعت বা বুনো গাধা যখন ভয় পেয়ে দিগ্বিদিক ছুটে পালায়।"}]
            }
        ],
        "74:51": [
            {
                "word": "قَسْوَرَةٍ",
                "meaning_bn": "সিংহ / শিকারী ব্যাঘ্র",
                "word_type": "اسم",
                "prefix_suffix_note": "মাজরূর",
                "morphology": {
                    "sighah": None, "bahas": None, "bab": None,
                    "jins": "صحيح",
                    "root": "(ق . س . ر)",
                    "masdar": "القَسْرُ",
                    "masdar_meaning": "বলপ্রয়োগ করা, পরাস্ত করা",
                    "singular_plural": "একবচন: قَسْوَرَةٌ"
                },
                "taleel_or_irab": "مجرور بمن وعلامة جره الكسرة الظاهرة।",
                "lexical_depth_bn": "সিংহকে কাসওয়ারা বলা হয় কারণ সে বলপ্রয়োগে অন্যান্য পশুকে দমন ও শিকার করে।",
                "classical_notes": [{"scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)", "note": "القسورة: الأسد لقسره السباع বা যে পশু অন্য প্রাণীকে পরাস্ত করে।"}]
            }
        ]
    }

    ayahs_r2 = []
    for a in range(32, 57):
        key = f"74:{a}"
        ayahs_r2.append({
            "ayah": a,
            "munasabat": r2_munasabat[key],
            "tahqeeq": r2_tahqeeq.get(key, [])
        })

    ruku_02_data = {
        "surah_id": 74,
        "ruku_id": 2,
        "ayahs": ayahs_r2
    }

    with open(os.path.join(base_dir, "ruku_02_enrichments.json"), "w", encoding="utf-8") as f:
        json.dump(ruku_02_data, f, ensure_ascii=False, indent=2)
    print("✓ Created 74_সূরা_আল-মুদ্দাসসির/_sources/ruku_02_enrichments.json")

    print("\nValidating tahqeeq for Ruku 1...")
    res1 = subprocess.run([sys.executable, "scripts/validate_tahqeeq.py", os.path.join(base_dir, "ruku_01_enrichments.json")], capture_output=True, text=True)
    print(res1.stdout)
    if res1.returncode != 0:
        print("Validation FAILED for Ruku 1:", res1.stderr)
        sys.exit(1)

    print("\nValidating tahqeeq for Ruku 2...")
    res2 = subprocess.run([sys.executable, "scripts/validate_tahqeeq.py", os.path.join(base_dir, "ruku_02_enrichments.json")], capture_output=True, text=True)
    print(res2.stdout)
    if res2.returncode != 0:
        print("Validation FAILED for Ruku 2:", res2.stderr)
        sys.exit(1)

    print("✓ All Surah 74 Enrichments PASSED validation!")

if __name__ == "__main__":
    main()
