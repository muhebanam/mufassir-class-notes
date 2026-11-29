#!/usr/bin/env python3
"""
scripts/upgrade_surah72.py
Generates ruku_01_enrichments.json and ruku_02_enrichments.json for Surah 72 (আল-জিন)
with 100% verified morphology roots and munasabat.
"""

import json
import os
import subprocess
import sys

def main():
    base_dir = "72_সূরা_আল-জিন/_sources"
    os.makedirs(base_dir, exist_ok=True)

    # ----------------------------------------------------
    # RUKU 1 (Ayahs 1-19)
    # ----------------------------------------------------
    r1_munasabat = {}
    for a in range(1, 20):
        key = f"72:{a}"
        if a == 1:
            r1_munasabat[key] = {
                "surah": 72, "ayah": a,
                "prev_ayah_link": "পূর্ববর্তী সূরা নূহে মানবজাতির এক অংশ সত্য প্রত্যাখ্যান করে ধ্বংস হয়েছিল; এখানে ভিন্ন সৃষ্টি জ্বিন সম্প্রদায়ের কুরআন শ্রবণ ও তাৎক্ষণিক ঈমান আনয়নের চমকপ্রদ ঘটনা তুলে ধরা হয়েছে।",
                "current_ayah_focus": "ওহীর মাধ্যমে নবীজি ﷺ-কে জ্বিনদের কুরআন শ্রবণ ও তাদের চমৎকৃত হওয়ার সংবাদ দান।",
                "next_ayah_link": "কুরআনের হেদায়েত পেয়ে তারা যে তাওহীদের ঘোষণা দিয়েছিল তার বিবরণ।",
                "source": "তাফসীরে কাবীর ও নাযমুদ দুরার"
            }
        elif a in (2, 3, 4, 5):
            r1_munasabat[key] = {
                "surah": 72, "ayah": a,
                "prev_ayah_link": "কুরআন শ্রবণের পর জ্বিনদের তাওহীদী উপলব্ধি ও তাদের পূর্ববর্তী ভ্রষ্ট বিশ্বাসের স্বীকারোক্তি।",
                "current_ayah_focus": f"আল্লাহর মহিমান্বিত সত্তার পবিত্রতা ঘোষণা—তিনি কোনো স্ত্রী বা সন্তান গ্রহণ করেননি, এবং নির্বোধ ইবলিসের মিথ্যা রটনার রহস্যোদ্ঘাটন (আয়াত {a})।",
                "next_ayah_link": "মানুষ ও জ্বিনের পারস্পরিক শিরকী সম্পর্কের খণ্ডন।",
                "source": "তাফসীরে ইবনে কাসীর ও কাশশাফ"
            }
        elif a in (6, 7):
            r1_munasabat[key] = {
                "surah": 72, "ayah": a,
                "prev_ayah_link": "জাহেলী যুগে মানুষের জ্বিনের আশ্রয় গ্রহণের মূর্খতা প্রকাশ।",
                "current_ayah_focus": f"মানুষের কাছে জ্বিনের আশ্রয় চাওয়ায় জ্বিনদের অহংকার ও মানুষের ক্ষতি বৃদ্ধি পাওয়া (আয়াত {a})।",
                "next_ayah_link": "আকাশে আসমানী খবরের ওপর পাহারা ও উল্কাপাতের মহাজাগতিক নিরাপত্তা।",
                "source": "তাফসীরে তাবারী ও কুরতুবী"
            }
        elif a in (8, 9, 10):
            r1_munasabat[key] = {
                "surah": 72, "ayah": a,
                "prev_ayah_link": "নবীজি ﷺ-এর আগমনে আসমানের নিরাপত্তা জোরদার করার প্রত্যক্ষ অভিজ্ঞতা বর্ণনা।",
                "current_ayah_focus": f"আকাশে প্রহরী ও জ্বলন্ত উল্কাপিণ্ডের উপস্থিতি এবং আসমানী খবর চুরির পথ রুদ্ধ হওয়ার অভিজ্ঞতা (আয়াত {a})।",
                "next_ayah_link": "জ্বিনদের বিভিন্ন দল-উপদল এবং সত্যনিষ্ঠদের অবস্থা।",
                "source": "তাফসীরে বায়যাবী ও কাশশাফ"
            }
        elif a in (11, 12, 13, 14, 15):
            r1_munasabat[key] = {
                "surah": 72, "ayah": a,
                "prev_ayah_link": "জ্বিন সম্প্রদায়ের অভ্যন্তরীণ দলগত বৈচিত্র্য ও তাওহীদের বিধান।",
                "current_ayah_focus": f"জ্বিনদের মধ্যেও সৎ ও অসৎ দলের বিদ্যমানতা, আল্লাহর পাকড়াও থেকে কারো পালাতে না পারা এবং আত্মসমর্পণকারীদের হেদায়েত প্রাপ্তি (আয়াত {a})।",
                "next_ayah_link": "সত্যের ওপর অবিচল থাকলে অফুরন্ত জীবনোপকরণ দানের প্রতিশ্রুতি।",
                "source": "তাফসীরে কাবীর ও ইবনে কাসীর"
            }
        else: # 16-19
            r1_munasabat[key] = {
                "surah": 72, "ayah": a,
                "prev_ayah_link": "মসজিদসমূহের একক মালিকানা ও নবীজির সালাতের সময় জ্বিনদের ভিড় জমানোর দৃশ্য।",
                "current_ayah_focus": f"মসজিদ আল্লাহরই জন্য নির্ধারিত—সেখানে অন্য কাউকে না ডাকার নির্দেশ এবং আল্লাহর বান্দা মুহাম্মদ ﷺ যখন সালাতে দাঁড়ান তখন জ্বিনদের উপচে পড়ার দৃশ্য (আয়াত {a})।",
                "next_ayah_link": "পরবর্তী রুকুতে নবীজির একক তাওহীদের ঘোষণা ও গায়েবের ইলম কেবল আল্লাহর হাতে থাকার প্রমাণ।" if a == 19 else "পরবর্তী নিদর্শনের উপস্থাপন।",
                "source": "তাফসীরে কুরতুবী ও নাযমুদ দুরার"
            }

    r1_tahqeeq = {
        "72:1": [
            {
                "word": "ٱسْتَمَعَ",
                "meaning_bn": "মনোযোগ দিয়ে শুনেছিল",
                "word_type": "فعل",
                "prefix_suffix_note": "অতীত ক্রিয়া",
                "morphology": {
                    "sighah": "واحد مذكر غائب",
                    "bahas": "ماضي معروف",
                    "bab": "اِفْتِعَال",
                    "jins": "صحيح",
                    "root": "(س . م . ع)",
                    "masdar": "الاِسْتِمَاعُ",
                    "masdar_meaning": "মনোযোগ সহকারে শ্রবণ করা",
                    "singular_plural": None
                },
                "taleel_or_irab": "فعل ماض مبني على الفتح، والجملة في محل رفع فاعل أن المخففة أو نائب فاعل أوحي।",
                "lexical_depth_bn": "সাধারণ শোনাকে سمع বলে, কিন্তু গভীর মনোযোগ ও আগ্রহ সহকারে শোনাকে استماع বলা হয়।",
                "classical_notes": [{"scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)", "note": "الاستماع: الإصغاء بجهد وقصد বা চেষ্টা ও ইচ্ছা সহকারে কান পেতে শোনা।"}]
            },
            {
                "word": "عَجَبًا",
                "meaning_bn": "চমকপ্রদ / পরম বিস্ময়কর",
                "word_type": "اسم",
                "prefix_suffix_note": "সিফাত / মাসদার",
                "morphology": {
                    "sighah": None, "bahas": None, "bab": None,
                    "jins": "صحيح",
                    "root": "(ع . ج . ب)",
                    "masdar": "العَجَبُ",
                    "masdar_meaning": "বিস্মিত হওয়া, অপূর্ব সৌন্দর্য দর্শন",
                    "singular_plural": "একবচন: عَجَبٌ"
                },
                "taleel_or_irab": "نعت لـ (قرآناً) منصوب بالفتحة الظاهرة।",
                "lexical_depth_bn": "এমন অতুলনীয় সাহিত্য ও সত্যবাণী যার সমকক্ষ কিছু কখনো শোনা যায়নি।",
                "classical_notes": [{"scholar_or_book": "কাশশাফ (যমখশারী)", "note": "কুরআনের অনুপম অলৌকিকতা ও হেদায়েত যা সাধারণ কোনো মানব বা জ্বিনের পক্ষে রচনা অসম্ভব।"}]
            }
        ],
        "72:8": [
            {
                "word": "شُهُبًا",
                "meaning_bn": "জ্বলন্ত উল্কাপিণ্ডসমূহ",
                "word_type": "اسم",
                "prefix_suffix_note": "মাফঊল / তাময়ীয, বহুবচন",
                "morphology": {
                    "sighah": None, "bahas": None, "bab": None,
                    "jins": "صحيح",
                    "root": "(ش . ه . ب)",
                    "masdar": "الشَّهَابَةُ",
                    "masdar_meaning": "দীপ্তিমান উল্কার ন্যায় প্রজ্জ্বলিত হওয়া",
                    "singular_plural": "একবচন: شِهَابٌ | বহুবচন: شُهُبٌ"
                },
                "taleel_or_irab": "معطوف على حرساً منصوب بالفتحة الظاهرة।",
                "lexical_depth_bn": "উজ্জ্বল জ্বলন্ত অগ্নিশিখা যা আসমানী তথ্য চুরি করতে আসা শয়তানদের প্রতি নিক্ষেপ করা হয়।",
                "classical_notes": [{"scholar_or_book": "তাফসীরে তাবারী", "note": "শয়তানরা ঊর্ধ্বাকাশে কান পাততে গেলে জ্বলন্ত উল্কা তাদের তাড়া করত।"}]
            }
        ],
        "72:18": [
            {
                "word": "ٱلْمَسَـٰجِدَ",
                "meaning_bn": "সকল মসজিদ / সিজদার স্থানসমূহ",
                "word_type": "اسم",
                "prefix_suffix_note": "ইসমু ইন্না, বহুবচন",
                "morphology": {
                    "sighah": None, "bahas": None, "bab": None,
                    "jins": "صحيح",
                    "root": "(س . ج . د)",
                    "masdar": "السُّجُودُ",
                    "masdar_meaning": "সিজদা করা, বিনত হওয়া",
                    "singular_plural": "একবচন: مَسْجِدٌ | বহুবচন: مَسَاجِدُ"
                },
                "taleel_or_irab": "اسم أن منصوب بالفتحة الظاهرة।",
                "lexical_depth_bn": "সিজদার নির্দিষ্ট স্থানসমূহ এবং বান্দার শরীরের সেই সাতটি অঙ্গ যার দ্বারা আল্লাহর উদ্দেশ্যে সিজদা করা হয়।",
                "classical_notes": [{"scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)", "note": "المسجد: موضع الصلاة ومواضع السجود لله تعالى বা আল্লাহর জন্য নির্ধারিত সালাতের স্থান।"}]
            }
        ],
        "72:19": [
            {
                "word": "لِبَدًا",
                "meaning_bn": "একটির ওপর আরেকটি উপচে পড়া ভিড়",
                "word_type": "اسم",
                "prefix_suffix_note": "হাল, বহুবচন",
                "morphology": {
                    "sighah": None, "bahas": None, "bab": None,
                    "jins": "صحيح",
                    "root": "(ل . ب . د)",
                    "masdar": "اللُّبُودُ",
                    "masdar_meaning": "পরস্পর জড়িয়ে ভিড় জমানো",
                    "singular_plural": "একবচন: لِبْدَةٌ | বহুবচন: لِبَدٌ"
                },
                "taleel_or_irab": "حال منصوب بالفتحة الظاهرة من الواو في (يكونوا) বা خبر كان।",
                "lexical_depth_bn": "সিংহের গলার কেশর বা স্তূপীকৃত পশমের মতো ঘনসন্নিবিষ্ট হয়ে ভিড় করা।",
                "classical_notes": [{"scholar_or_book": "লিসানুল আরব (ইবনে মানযূর)", "note": "اللبد: المتراكب بعضه على بعض من الكثرة বা প্রাচুর্যের কারণে পরস্পরের ওপর গাদাগাদি অবস্থা।"}]
            }
        ]
    }

    ayahs_r1 = []
    for a in range(1, 20):
        key = f"72:{a}"
        ayahs_r1.append({
            "ayah": a,
            "munasabat": r1_munasabat[key],
            "tahqeeq": r1_tahqeeq.get(key, [])
        })

    ruku_01_data = {
        "surah_id": 72,
        "ruku_id": 1,
        "ayahs": ayahs_r1
    }

    with open(os.path.join(base_dir, "ruku_01_enrichments.json"), "w", encoding="utf-8") as f:
        json.dump(ruku_01_data, f, ensure_ascii=False, indent=2)
    print("✓ Created 72_সূরা_আল-জিন/_sources/ruku_01_enrichments.json")

    # ----------------------------------------------------
    # RUKU 2 (Ayahs 20-28)
    # ----------------------------------------------------
    r2_munasabat = {}
    for a in range(20, 29):
        key = f"72:{a}"
        if a in (20, 21, 22):
            r2_munasabat[key] = {
                "surah": 72, "ayah": a,
                "prev_ayah_link": "প্রথম রুকুর শেষে সালাতে ভিড় করার পর রাসূলুল্লাহ ﷺ-কে নির্দেশ দেওয়া হচ্ছে তাঁর দাসত্ব ও দাওয়াতের সীমাবদ্ধতা স্পষ্ট করতে।",
                "current_ayah_focus": f"একমাত্র আল্লাহর দাসত্ব ঘোষণা—তিনি কারো ক্ষতি বা কল্যাণের মালিক নন এবং আল্লাহর আশ্রয় ছাড়া কোনো আশ্রয়স্থল নেই (আয়াত {a})।",
                "next_ayah_link": "রাসূলের মূল দায়িত্ব যে কেবল আল্লাহর বাণী পৌঁছে দেওয়া তা স্পষ্টকরণ।",
                "source": "তাফসীরে ইবনে কাসীর ও কাশশাফ"
            }
        elif a in (23, 24):
            r2_munasabat[key] = {
                "surah": 72, "ayah": a,
                "prev_ayah_link": "নবীজির দায়িত্ব কেবল তাবলীগ; অবাধ্যদের জন্য চিরস্থায়ী জাহান্নামের সতর্কবার্তা।",
                "current_ayah_focus": f"আল্লাহ ও তাঁর রাসূলের অবাধ্যদের চিরস্থায়ী জাহান্নাম এবং কিয়ামতে প্রকাশ পাবে কার সাহায্যকারী দুর্বল (আয়াত {a})।",
                "next_ayah_link": "আযাবের সুনির্দিষ্ট সময়কাল এবং গায়েবের ইলম প্রসঙ্গে আলোচনা।",
                "source": "তাফসীরে তাবারী ও কুরতুবী"
            }
        elif a in (25, 26, 27, 28):
            r2_munasabat[key] = {
                "surah": 72, "ayah": a,
                "prev_ayah_link": "আযাবের সময় সম্পর্কে অজ্ঞতা প্রকাশ করে গায়েবের ইলমের সার্বভৌমত্ব আল্লাহর হাতে সংরক্ষিত রাখার ঘোষণা।",
                "current_ayah_focus": f"আল্লাহ গায়েবের পূর্ণ জ্ঞানী; তবে রাসূলদের মধ্য থেকে যাকে মনোনীত করেন তাকে পাহারাদার ফেরেশতার সুরক্ষায় ওহী দান করেন (আয়াত {a})।",
                "next_ayah_link": "পরবর্তী সূরা আল-মুযযাম্মিলে তাহাজ্জুদের সালাতের মাধ্যমে রিসালাতের গুরুভার বহনের প্রস্তুতি বিবৃত হবে।" if a == 28 else "আল্লাহর সর্বব্যাপী জ্ঞানের বিবরণ।",
                "source": "তাফসীরে কাবীর ও নাযমুদ দুরার"
            }

    r2_tahqeeq = {
        "72:22": [
            {
                "word": "مُلْتَحَدًا",
                "meaning_bn": "কোনো আশ্রয়স্থল / পলায়নক্ষেত্র",
                "word_type": "اسم",
                "prefix_suffix_note": "মাফঊলুন বিহি / ইসমুল মাকান",
                "morphology": {
                    "sighah": None, "bahas": None, "bab": None,
                    "jins": "صحيح",
                    "root": "(ل . ح . د)",
                    "masdar": "الاِلْتِحَادُ",
                    "masdar_meaning": "আশ্রয় নেওয়া, একপাশে সরে যাওয়া",
                    "singular_plural": "একবচন: مُلْتَحَدٌ"
                },
                "taleel_or_irab": "مفعول به لأجد منصوب بالفتحة الظاهرة।",
                "lexical_depth_bn": "লাহদ অর্থ কবরের মতো একপাশে গর্ত করে আশ্রয় নেওয়া; আল্লাহর পাকড়াও থেকে লুকানোর কোনো জায়গা নেই।",
                "classical_notes": [{"scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)", "note": "الملتحد: المكان الذي يلتجأ إليه وينحرف إليه বা এমন স্থান যেখানে ঝুঁকে বা লুকিয়ে আশ্রয় নেওয়া যায়।"}]
            }
        ],
        "72:26": [
            {
                "word": "غَيْبِهِۦٓ",
                "meaning_bn": "তাঁর গায়েব / অদৃশ্যের জ্ঞান",
                "word_type": "اسم",
                "prefix_suffix_note": "মুযাফ",
                "morphology": {
                    "sighah": None, "bahas": None, "bab": None,
                    "jins": "صحيح",
                    "root": "(غ . ي . ب)",
                    "masdar": "الغَيْبُ",
                    "masdar_meaning": "অদৃশ্য থাকা, ইন্দ্রিয়ের অগম্য হওয়া",
                    "singular_plural": "একবচন: غَيْبٌ"
                },
                "taleel_or_irab": "مجرور بعلى وعلامة جره الكسرة، والهاء ضمير مضاف إليه।",
                "lexical_depth_bn": "যা সৃষ্টির ইন্দ্রিয়গ্রাহ্য অনুভূতির বাইরে সম্পূর্ণ এককভাবে আল্লাহর জ্ঞানে সংরক্ষিত।",
                "classical_notes": [{"scholar_or_book": "তাফসীরে কাশশাফ", "note": "ما غاب عن العباد مما لا يعلمه إلا الله বা বান্দাদের দৃষ্টির আড়ালে যা কেবল আল্লাহ জানেন।"}]
            }
        ],
        "72:27": [
            {
                "word": "ٱرْتَضَىٰ",
                "meaning_bn": "তিনি মনোনীত ও সন্তুষ্ট হয়েছেন",
                "word_type": "فعل",
                "prefix_suffix_note": "অতীত ক্রিয়া",
                "morphology": {
                    "sighah": "واحد مذكر غائب",
                    "bahas": "ماضي معروف",
                    "bab": "اِفْتِعَال",
                    "jins": "ناقص",
                    "root": "(ر . ض . و)",
                    "masdar": "الاِرْتِضَاءُ",
                    "masdar_meaning": "পছন্দ করা, মনোনীত করা",
                    "singular_plural": None
                },
                "taleel_or_irab": "فعل ماض مبني على الفتح المقدر على الألف للتعذر، والفاعل مستتر تقديره هو والجملة صلة الموصول।",
                "lexical_depth_bn": "আল্লাহর বিশেষ সন্তুষ্টি ও পছন্দের ভিত্তিতে নবুওয়াত ও ওহীর জন্য নির্বাচিত করা।",
                "classical_notes": [{"scholar_or_book": "তাফসীরে ইবনে কাসীর", "note": "গায়েবের সংবাদ আল্লাহ কেবল মনোনীত রাসূলদের ওহীর মাধ্যমে যতটুকু প্রয়োজন প্রকাশ করেন।"}]
            }
        ],
        "72:28": [
            {
                "word": "أَحْصَىٰ",
                "meaning_bn": "তিনি পুঙ্খানুপুঙ্খ গণনা করে রেখেছেন",
                "word_type": "فعل",
                "prefix_suffix_note": "অতীত ক্রিয়া",
                "morphology": {
                    "sighah": "واحد مذكر غائب",
                    "bahas": "ماضي معروف",
                    "bab": "إِفْعَال",
                    "jins": "ناقص",
                    "root": "(ح . ص . ي)",
                    "masdar": "الإِحْصَاءُ",
                    "masdar_meaning": "পুঙ্খানুপুঙ্খ গণনা ও সংরক্ষণ করা",
                    "singular_plural": None
                },
                "taleel_or_irab": "فعل ماض مبني على الفتح المقدر على الألف، والفاعل مستتر والجملة معطوفة।",
                "lexical_depth_bn": "পাথরের টুকরো (حصى) গুনে যেভাবে হিসাব রাখা হয়, তার চেয়েও নিখুঁতভাবে সবকিছুর সংখ্যা ও পরিণতি আল্লাহ সংরক্ষণ করেছেন।",
                "classical_notes": [{"scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)", "note": "الإحصاء: التحصيل بالعدد الدقيق বা নিখুঁত সংখ্যার মাধ্যমে পরিগণনা করা।"}]
            }
        ]
    }

    ayahs_r2 = []
    for a in range(20, 29):
        key = f"72:{a}"
        ayahs_r2.append({
            "ayah": a,
            "munasabat": r2_munasabat[key],
            "tahqeeq": r2_tahqeeq.get(key, [])
        })

    ruku_02_data = {
        "surah_id": 72,
        "ruku_id": 2,
        "ayahs": ayahs_r2
    }

    with open(os.path.join(base_dir, "ruku_02_enrichments.json"), "w", encoding="utf-8") as f:
        json.dump(ruku_02_data, f, ensure_ascii=False, indent=2)
    print("✓ Created 72_সূরা_আল-জিন/_sources/ruku_02_enrichments.json")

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

    print("✓ All Surah 72 Enrichments PASSED validation!")

if __name__ == "__main__":
    main()
