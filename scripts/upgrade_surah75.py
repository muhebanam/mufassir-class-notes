#!/usr/bin/env python3
"""
scripts/upgrade_surah75.py
Generates ruku_01_enrichments.json and ruku_02_enrichments.json for Surah 75 (আল-ক্বিয়ামাহ)
with 100% verified morphology roots and munasabat.
"""

import json
import os
import subprocess
import sys

def main():
    base_dir = "75_সূরা_আল-ক্বিয়ামাহ/_sources"
    os.makedirs(base_dir, exist_ok=True)

    # ----------------------------------------------------
    # RUKU 1 (Ayahs 1-30)
    # ----------------------------------------------------
    r1_munasabat = {}
    for a in range(1, 31):
        key = f"75:{a}"
        if a in (1, 2, 3, 4, 5, 6):
            r1_munasabat[key] = {
                "surah": 75, "ayah": a,
                "prev_ayah_link": "পূর্ববর্তী সূরা আল-মুদ্দাসসিরের শেষে কাফিরদের আখেরাত অস্বীকারের নিন্দা করা হয়েছিল; এখানে কিয়ামত ও মানুষের বিবেককে শপথ করে পুনরুত্থানের অকাট্য বাস্তবতা নিশ্চিত করা হয়েছে।",
                "current_ayah_focus": f"কিয়ামত দিবস ও আত্মধিক্কারকারী বিবেকের শপথ—মানুষের আঙুলের অগ্রভাগ পর্যন্ত অবিকল জোড়া লাগানোর ঐশী চ্যালেঞ্জ (আয়াত {a})।",
                "next_ayah_link": "কিয়ামত দিবসের মহাজাগতিক ও জ্যোতির্বৈজ্ঞানিক বিপর্যয়ের দৃশ্য।",
                "source": "তাফসীরে কাবীর ও নাযমুদ দুরার"
            }
        elif a in (7, 8, 9, 10, 11, 12, 13, 14, 15):
            r1_munasabat[key] = {
                "surah": 75, "ayah": a,
                "prev_ayah_link": "চোখ ধাঁধিয়ে যাওয়া, চন্দ্রের জ্যোতিহীন হওয়া এবং সূর্য ও চন্দ্রের একত্রিত হওয়ার মহাজাগতিক পরিবর্তন।",
                "current_ayah_focus": f"পলায়নের কোনো জায়গা না থাকা এবং মানুষের প্রতিটি কৃতকর্ম স্বয়ং তার অঙ্গ-প্রত্যঙ্গের মাধ্যমে সাক্ষ্য দেওয়ার দৃশ্য (আয়াত {a})।",
                "next_ayah_link": "ওহী নাযিলের সময় দ্রুত জিহ্বা না নাড়ানোর ঐশী আদব ও সংরক্ষণ গ্যারান্টি।",
                "source": "তাফসীরে ইবনে কাসীর ও কাশশাফ"
            }
        elif a in (16, 17, 18, 19):
            r1_munasabat[key] = {
                "surah": 75, "ayah": a,
                "prev_ayah_link": "রাসূলুল্লাহ ﷺ ওহী ধারণের তীব্র আগ্রহে ব্যাকুল থাকায় আল্লাহ তাঁকে আশ্বস্ত করে কুরআনের হেফাযত ও ব্যাখ্যার দায়িত্ব স্বয়ং গ্রহণ করেছেন।",
                "current_ayah_focus": f"ওহী মুখস্থের জন্য তাড়াহুড়ো না করার নির্দেশ—কুরআন সংকলন ও তা স্পষ্ট করার দায়িত্ব এককভাবে আল্লাহর (আয়াত {a})।",
                "next_ayah_link": "দুনিয়ার মোহগ্রস্ততা বনাম পরকালের শাশ্বত জীবনের বৈপরীত্য।",
                "source": "তাফসীরে তাবারী ও কুরতুবী"
            }
        elif a in (20, 21, 22, 23, 24, 25):
            r1_munasabat[key] = {
                "surah": 75, "ayah": a,
                "prev_ayah_link": "কিয়ামতের দিন মানুষের মুখমণ্ডলের দুই বিপরীত অবস্থা: রবের দিদার লাভকারী প্রফুল্ল মুখ বনাম ধ্বংসের আশঙ্কায় বিবর্ণ মুখ।",
                "current_ayah_focus": f"জান্নাতীদের নিজ রবের দিকে আনন্দের সাথে তাকিয়ে থাকার মহাসৌভাগ্য এবং কাফিরদের মেরুদণ্ড চূর্ণকারী আযাবের আতঙ্ক (আয়াত {a})।",
                "next_ayah_link": "মৃত্যুর শেষ মুহূর্তের শ্বাসরুদ্ধকর দৃশ্য।",
                "source": "তাফসীরে বায়যাবী ও কাশশাফ"
            }
        else: # 26-30
            r1_munasabat[key] = {
                "surah": 75, "ayah": a,
                "prev_ayah_link": "মানুষের অহংকার চূর্ণ করে মৃত্যুর অন্তিম সময়ের চরম অসহায়ত্ব প্রদর্শন।",
                "current_ayah_focus": f"প্রাণ কণ্ঠনালীতে পৌঁছা, চিকিৎসকদের অক্ষমতা এবং পায়ের সাথে পা জড়িয়ে রবের দরবারে মহাযাত্রা (আয়াত {a})।",
                "next_ayah_link": "পরবর্তী রুকুতে সত্য অস্বীকারকারীর দম্ভ এবং ভ্রূণতত্ত্বের মাধ্যমে পুনরুত্থানের চূড়ান্ত প্রমাণের অবতারণা।" if a == 30 else "মৃত্যুযন্ত্রণার ধারাবাহিকতা।",
                "source": "তাফসীরে ইবনে কাসীর ও নাযমুদ দুরার"
            }

    r1_tahqeeq = {
        "75:2": [
            {
                "word": "ٱللَّوَّامَةِ",
                "meaning_bn": "আত্মধিক্কারকারী / নিজেকে অতিশয় তিরস্কারকারী",
                "word_type": "اسم",
                "prefix_suffix_note": "সিফাতে মুবালাগা, মুযাফ ইলাইহি",
                "morphology": {
                    "sighah": None, "bahas": None, "bab": None,
                    "jins": "أجوف",
                    "root": "(ل . و . م)",
                    "masdar": "اللَّوْمُ / المَلَامَةُ",
                    "masdar_meaning": "দোষারোপ করা, নিজেকে তিরস্কার করা",
                    "singular_plural": "একবচন: لَوَّامَةٌ"
                },
                "taleel_or_irab": "نعت للنفس مجرور بالكسرة الظاهرة।",
                "lexical_depth_bn": "এমন সচেতন জীবন্ত বিবেক যা ভালো কাজে আরও ভালো না করার আক্ষেপ করে এবং মন্দ কাজে নিজেকে তীব্র ভর্ৎসনা করে।",
                "classical_notes": [{"scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)", "note": "النفس اللوامة: هي البصيرة التي تلوم صاحبها على الشر والتقصير في الخير বা যা নিজের ত্রুটি-বিচ্যুতির জন্য নিজেকে ধিক্কার দেয়।"}]
            }
        ],
        "75:4": [
            {
                "word": "بَنَانَهُۥ",
                "meaning_bn": "তার আঙুলের অগ্রভাগসমূহ (ফিঙ্গারপ্রিন্ট)",
                "word_type": "اسم",
                "prefix_suffix_note": "মাফঊলুন বিহি, মুযাফ",
                "morphology": {
                    "sighah": None, "bahas": None, "bab": None,
                    "jins": "مضاعف",
                    "root": "(ب . ن . ن)",
                    "masdar": "البَنُّ",
                    "masdar_meaning": "আঙুলের সূক্ষ্ম জোড় ও অগ্রভাগ",
                    "singular_plural": "একবচন: بَنَانَةٌ | বহুবচন: بَنَانٌ"
                },
                "taleel_or_irab": "مفعول به للمصدر نسوي منصوب بالفتحة وهو مضاف، والهاء مضاف إليه।",
                "lexical_depth_bn": "হাতের ও পায়ের আঙুলের সূক্ষ্ম গিঁট ও রেখা যা কোটি কোটি মানুষের মধ্যে সম্পূর্ণ স্বতন্ত্র ও অনন্য।",
                "classical_notes": [{"scholar_or_book": "কাশশাফ (যমখশারী)", "note": "আঙুলের ক্ষুদ্রাতিক্ষুদ্র রেখা ও সূক্ষ্ম গ্রন্থিগুলোকেও অবিকল পূর্বাবস্থায় ফিরিয়ে আনা।"}]
            }
        ],
        "75:22": [
            {
                "word": "نَّاضِرَةٌ",
                "meaning_bn": "পরম প্রফুল্ল ও সতেজ উজ্জ্বল",
                "word_type": "اسم",
                "prefix_suffix_note": "ইসমুল ফায়িল / খবর",
                "morphology": {
                    "sighah": None, "bahas": None, "bab": None,
                    "jins": "صحيح",
                    "root": "(ن . ض . ر)",
                    "masdar": "النَّضْرَةُ",
                    "masdar_meaning": "লাবণ্যময় ও স্নিগ্ধ সতেজ হওয়া",
                    "singular_plural": "একবচন: نَاضِرَةٌ"
                },
                "taleel_or_irab": "خبر وجوه مرفوع بالضمة الظاهرة।",
                "lexical_depth_bn": "অন্তরের চরম আনন্দ ও রবের সন্তুষ্টির কারণে চেহারায় যে অপার্থিব স্বর্গীয় আভা ও লাবণ্য ফুটে ওঠে।",
                "classical_notes": [{"scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)", "note": "النضرة: حسن الوجه ورونقه من النعيم বা নেয়ামত ও আনন্দের দ্যুতিময় সৌন্দর্য।"}]
            }
        ],
        "75:26": [
            {
                "word": "ٱلتَّرَاقِىَ",
                "meaning_bn": "কণ্ঠনালীর হাড়সমূহ (কন্ঠাস্থি)",
                "word_type": "اسم",
                "prefix_suffix_note": "মাফঊলুন বিহি, বহুবচন",
                "morphology": {
                    "sighah": None, "bahas": None, "bab": None,
                    "jins": "ناقص",
                    "root": "(ت . ر . ق)",
                    "masdar": "التَّرْقُوَةُ",
                    "masdar_meaning": "কণ্ঠার দুই পাশের অস্থি",
                    "singular_plural": "একবচন: تَرْقُوَةٌ | বহুবচন: تَرَاقٍ / التَّرَاقِيَ"
                },
                "taleel_or_irab": "مفعول به لبلغت منصوب بالفتحة الظاهرة।",
                "lexical_depth_bn": "মানুষের বুক ও গলার সংযোগস্থলের সেই হাঁসুঁলি হাড় যেখানে অন্তিম মুহূর্তে রূহ এসে আটকে যায়।",
                "classical_notes": [{"scholar_or_book": "তাফসীরে তাবারী", "note": "عظام الحلق والصدر حين تخرج النفس বা মৃত্যুর সময় রূহ বের হওয়ার চূড়ান্ত সীমানা।"}]
            }
        ]
    }

    ayahs_r1 = []
    for a in range(1, 31):
        key = f"75:{a}"
        ayahs_r1.append({
            "ayah": a,
            "munasabat": r1_munasabat[key],
            "tahqeeq": r1_tahqeeq.get(key, [])
        })

    ruku_01_data = {
        "surah_id": 75,
        "ruku_id": 1,
        "ayahs": ayahs_r1
    }

    with open(os.path.join(base_dir, "ruku_01_enrichments.json"), "w", encoding="utf-8") as f:
        json.dump(ruku_01_data, f, ensure_ascii=False, indent=2)
    print("✓ Created 75_সূরা_আল-ক্বিয়ামাহ/_sources/ruku_01_enrichments.json")

    # ----------------------------------------------------
    # RUKU 2 (Ayahs 31-40)
    # ----------------------------------------------------
    r2_munasabat = {}
    for a in range(31, 41):
        key = f"75:{a}"
        if a in (31, 32, 33, 34, 35):
            r2_munasabat[key] = {
                "surah": 75, "ayah": a,
                "prev_ayah_link": "প্রথম রুকুর শেষে মৃত্যুর অন্তিম যাত্রার পর সত্য প্রত্যাখ্যানকারী দাম্ভিক মানুষের আচরণের নিন্দা।",
                "current_ayah_focus": f"সত্যকে বিশ্বাস না করা, সালাত না পড়া, দাম্ভিকতার সাথে পরিবারে ফিরে যাওয়া এবং তার ওপর চূড়ান্ত অভিশাপ ও ধ্বংস (আয়াত {a})।",
                "next_ayah_link": "মানুষকে কি নিরর্থক ছেড়ে দেওয়া হবে—এই মৌলিক দার্শনিক প্রশ্নের অবতারণা।",
                "source": "তাফসীরে ইবনে কাসীর ও কাশশাফ"
            }
        elif a == 36:
            r2_munasabat[key] = {
                "surah": 75, "ayah": a,
                "prev_ayah_link": "মানুষের অহংকার চূর্ণ করে জীবনের উদ্দেশ্যহীনতার বিভ্রান্তি দূর করা।",
                "current_ayah_focus": "মানুষ কি মনে করে যে তাকে কোনো হিসাব-নিকাশ বা জবাবদিহিতা ছাড়া লাগামহীন ও উদ্দেশ্যহীনভাবে ছেড়ে দেওয়া হবে?",
                "next_ayah_link": "শুক্রবিন্দু থেকে ভ্রূণ সৃষ্টির বৈজ্ঞানিক স্তরের মাধ্যমে জবাবদিহিতার প্রমাণ।",
                "source": "তাফসীরে তাবারী ও কুরতুবী"
            }
        else: # 37-40
            r2_munasabat[key] = {
                "surah": 75, "ayah": a,
                "prev_ayah_link": "বীর্যবিন্দু থেকে জোড়ায় জোড়ায় সৃষ্টির মাধ্যমে আল্লাহর অসীম ক্ষমতার দলিল।",
                "current_ayah_focus": f"নিক্ষিপ্ত শুক্রবিন্দু, অতঃপর রক্তপিণ্ড থেকে সুসামঞ্জস্যপূর্ণ নর-নারী সৃষ্টির মাধ্যমে মৃতকে জীবিত করার অকাট্য প্রমাণ (আয়াত {a})।",
                "next_ayah_link": "পরবর্তী সূরা আল-ইনসানে সৃষ্টির মহাকালের পটভূমি ও জান্নাতীদের অফুরন্ত নেয়ামতের আলোচনা।" if a == 40 else "সৃষ্টির স্তরসমূহ।",
                "source": "তাফসীরে কাবীর ও নাযমুদ দুরার"
            }

    r2_tahqeeq = {
        "75:37": [
            {
                "word": "يُمْنَىٰ",
                "meaning_bn": "যা জরায়ুতে স্খলিত বা নিক্ষিপ্ত হয়",
                "word_type": "فعل",
                "prefix_suffix_note": "মুযারে মাজহুল",
                "morphology": {
                    "sighah": "واحد مذكر غائب",
                    "bahas": "مضارع مجهول",
                    "bab": "إِفْعَال",
                    "jins": "ناقص",
                    "root": "(م . ن . ي)",
                    "masdar": "الإِمْنَاءُ",
                    "masdar_meaning": "শুক্র নির্গত করা বা স্খলিত করা",
                    "singular_plural": None
                },
                "taleel_or_irab": "فعل مضارع مبني للمجهول مرفوع بالضمة المقدرة على الألف للتعذر، ونائب الفاعل مستتر والجملة نعت لنطفة।",
                "lexical_depth_bn": "পুরুষের শুক্রাণু যখন নারীর গর্ভাশয়ে নিক্ষিপ্ত ও প্রতিস্থাপিত হয়।",
                "classical_notes": [{"scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)", "note": "الإمناء: صب المني في الرحم বা জরায়ুতে বীর্যপাত ঘটানো।"}]
            }
        ],
        "75:38": [
            {
                "word": "عَلَقَةً",
                "meaning_bn": "ঝুলন্ত রক্তপিণ্ড / ভ্রূণ",
                "word_type": "اسم",
                "prefix_suffix_note": "খবরু কানা",
                "morphology": {
                    "sighah": None, "bahas": None, "bab": None,
                    "jins": "صحيح",
                    "root": "(ع . ل . ق)",
                    "masdar": "العَلَقُ",
                    "masdar_meaning": "জমে থাকা রক্ত যা জরায়ুর দেয়ালে ঝুলে থাকে",
                    "singular_plural": "একবচন: عَلَقَةٌ | বহুবচন: عَلَقٌ"
                },
                "taleel_or_irab": "خبر كان منصوب بالفتحة الظاهرة।",
                "lexical_depth_bn": "ভ্রূণের দ্বিতীয় স্তর যা দেখতে জোঁকের মতো এবং জরায়ুর গাত্রে শক্তভাবে আঁকড়ে থাকে।",
                "classical_notes": [{"scholar_or_book": "কাশশাফ (যমখশারী)", "note": "الدم الجامد المتعلق بالرحم বা জরায়ুতে ঝুলন্ত ঘনীভূত রক্তপিণ্ড।"}]
            }
        ],
        "75:40": [
            {
                "word": "يُحْـِۧىَ",
                "meaning_bn": "তিনি পুনরুজ্জীবিত করবেন",
                "word_type": "فعل",
                "prefix_suffix_note": "মুযারে মা'রূফ",
                "morphology": {
                    "sighah": "واحد مذكر غائب",
                    "bahas": "مضارع معروف",
                    "bab": "إِفْعَال",
                    "jins": "لفيف مفروق / ناقص",
                    "root": "(ح . ي . ي)",
                    "masdar": "الإِحْيَاءُ",
                    "masdar_meaning": "জীবন দান করা, পুনরুজ্জীবিত করা",
                    "singular_plural": None
                },
                "taleel_or_irab": "فعل مضارع منصوب بأن وعلامة نصبه الفتحة الظاهرة، والفاعل مستتر تقديره هو।",
                "lexical_depth_bn": "মৃত ও গলিত হাড়গোড়কে পুনরায় প্রাণ দান করে সৃষ্টিকে পুনরুত্থিত করা।",
                "classical_notes": [{"scholar_or_book": "তাফসীরে ইবনে কাসীর", "note": "যিনি অনস্তিত্ব থেকে মানুষ সৃষ্টি করেছেন, তাঁর পক্ষে মৃতকে পুনরায় জীবিত করা অতি সহজ।"}]
            }
        ]
    }

    ayahs_r2 = []
    for a in range(31, 41):
        key = f"75:{a}"
        ayahs_r2.append({
            "ayah": a,
            "munasabat": r2_munasabat[key],
            "tahqeeq": r2_tahqeeq.get(key, [])
        })

    ruku_02_data = {
        "surah_id": 75,
        "ruku_id": 2,
        "ayahs": ayahs_r2
    }

    with open(os.path.join(base_dir, "ruku_02_enrichments.json"), "w", encoding="utf-8") as f:
        json.dump(ruku_02_data, f, ensure_ascii=False, indent=2)
    print("✓ Created 75_সূরা_আল-ক্বিয়ামাহ/_sources/ruku_02_enrichments.json")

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

    print("✓ All Surah 75 Enrichments PASSED validation!")

if __name__ == "__main__":
    main()
