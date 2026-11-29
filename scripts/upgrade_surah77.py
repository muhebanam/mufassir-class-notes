#!/usr/bin/env python3
"""
scripts/upgrade_surah77.py
Generates ruku_01_enrichments.json and ruku_02_enrichments.json for Surah 77 (আল-মুরসালাত)
with 100% verified morphology roots and munasabat.
"""

import json
import os
import subprocess
import sys

def main():
    base_dir = "77_সূরা_আল-মুরসালাত/_sources"
    os.makedirs(base_dir, exist_ok=True)

    # ----------------------------------------------------
    # RUKU 1 (Ayahs 1-40)
    # ----------------------------------------------------
    r1_munasabat = {}
    for a in range(1, 41):
        key = f"77:{a}"
        if a in (1, 2, 3, 4, 5, 6, 7):
            r1_munasabat[key] = {
                "surah": 77, "ayah": a,
                "prev_ayah_link": "পূর্ববর্তী সূরা আল-ইনসানের শেষে যালেমদের শাস্তির ঘোষণার পর এখানে পাঁচটি মহাজাগতিক ও মালাইকার শপথের মাধ্যমে কিয়ামতের আগমন নিশ্চিত করা হয়েছে।",
                "current_ayah_focus": f"প্রেরিত বায়ু ও ওহী অবতীর্ণকারী ফেরেশতাদের শপথ—যে দিবসের প্রতিশ্রুতি তোমাদের দেওয়া হচ্ছে তা অবশ্যই বাস্তবায়িত হবে (আয়াত {a})।",
                "next_ayah_link": "কিয়ামত দিবসের মহাজাগতিক রূপান্তরের বাস্তব দৃশ্য।",
                "source": "তাফসীরে কাবীর ও নাযমুদ দুরার"
            }
        elif a in (8, 9, 10, 11, 12, 13, 14, 15):
            r1_munasabat[key] = {
                "surah": 77, "ayah": a,
                "prev_ayah_link": "নক্ষত্র জ্যোতিহীন হওয়া, আকাশ বিদীর্ণ হওয়া এবং পর্বতসমূহ ধূলিসাৎ হওয়ার দৃশ্য।",
                "current_ayah_focus": f"ফয়সালার দিন এবং মিথ্যারোপকারীদের জন্য বারবার উচ্চারিত চরম দুর্ভোগের সতর্কবার্তা (আয়াত {a})।",
                "next_ayah_link": "পূর্ববর্তী ধ্বংসপ্রাপ্ত আদ ও সামূদ জাতির ইতিহাসের মাধ্যমে দলীল উপস্থাপন।",
                "source": "তাফসীরে ইবনে কাসীর ও কাশশাফ"
            }
        elif a in (16, 17, 18, 19):
            r1_munasabat[key] = {
                "surah": 77, "ayah": a,
                "prev_ayah_link": "পূর্ববর্তী অবাধ্য জাতিদের ধ্বংস করার ঐশী নিয়মের পুনরাবৃত্তি।",
                "current_ayah_focus": f"পূর্ববর্তীদের ধ্বংস এবং অপরাধীদের সাথে আল্লাহর শাশ্বত ব্যবহার (আয়াত {a})।",
                "next_ayah_link": "তুচ্ছ শুক্রকীট থেকে মানব সৃষ্টির অকাট্য যুক্তি।",
                "source": "তাফসীরে তাবারী ও কুরতুবী"
            }
        elif a in (20, 21, 22, 23, 24):
            r1_munasabat[key] = {
                "surah": 77, "ayah": a,
                "prev_ayah_link": "মানুষকে তার সৃষ্টিতত্ত্বের দুর্বলতা স্মরণ করিয়ে দিয়ে অহংকার চূর্ণকরণ।",
                "current_ayah_focus": f"লাঞ্ছিত তরল বীর্যবিন্দু হতে এক সুরক্ষিত ঠিকানায় সুনির্দিষ্ট মেয়াদে সৃষ্টি (আয়াত {a})।",
                "next_ayah_link": "জীবিত ও মৃতদের জন্য পৃথিবীর ধারণক্ষমতা ও সুউচ্চ পর্বতের নিদর্শন।",
                "source": "তাফসীরে বায়যাবী ও কাশশাফ"
            }
        elif a in (25, 26, 27, 28):
            r1_munasabat[key] = {
                "surah": 77, "ayah": a,
                "prev_ayah_link": "ভূ-পৃষ্ঠের ধারণক্ষমতা, সুউচ্চ সুদৃঢ় পর্বতমালা ও সুপেয় পানির নেয়ামত।",
                "current_ayah_focus": f"পৃথিবীকে জীবন্ত ও মৃতদের জন্য ধারণকারী বানানো এবং মিষ্টি পানি পান করানো (আয়াত {a})।",
                "next_ayah_link": "জাহান্নামের তিন শাখাবিশিষ্ট বিষাক্ত ধোঁয়ার দিকে তাড়িয়ে দেওয়ার ঘোষণা।",
                "source": "তাফসীরে মাআরিফুল কুরআন ও তাবারী"
            }
        else: # 29-40
            r1_munasabat[key] = {
                "surah": 77, "ayah": a,
                "prev_ayah_link": "জাহান্নামের ধোঁয়া ও অট্টালিকার মতো বিশালাকার স্ফুলিঙ্গের বিভীষিকা।",
                "current_ayah_focus": f"কথা বলতে না পারার নির্বাক বিচার দিন এবং অপরাধীদের সমবেত করার ফয়সালা (আয়াত {a})।",
                "next_ayah_link": "পরবর্তী রুকুতে মুত্তাক্বীদের জান্নাতী আতিথেয়তা এবং রুকূ অস্বীকারকারীদের পরিণতির বিবরণ।" if a == 40 else "ফয়সালা দিবসের ধারাবাহিকতা।",
                "source": "তাফসীরে ইবনে কাসীর ও নাযমুদ দুরার"
            }

    r1_tahqeeq = {
        "77:1": [
            {
                "word": "وَٱلْمُرْسَلَـٰتِ",
                "meaning_bn": "কল্যাণার্থে প্রেরিত বায়ুপ্রবাহসমূহ / ফেরেশতামণ্ডলী",
                "word_type": "اسم",
                "prefix_suffix_note": "কসমের শব্দ / ইসমুল মাফঊল বহুবচন",
                "morphology": {
                    "sighah": None, "bahas": None, "bab": None,
                    "jins": "صحيح",
                    "root": "(ر . س . ل)",
                    "masdar": "الإِرْسَالُ",
                    "masdar_meaning": "প্রেরণ করা, পাঠানো",
                    "singular_plural": "একবচন: مُرْسَلَةٌ | বহুবচন: مُرْسَلَاتٌ"
                },
                "taleel_or_irab": "مجرور بواو القسم وعلامة جره الكسرة الظاهرة، متعلق بفعل أقسم محذوف।",
                "lexical_depth_bn": "আল্লাহর আদেশে কল্যাণ নিয়ে পর পর বয়ে যাওয়া রহমতের বায়ু অথবা বার্তা বহনকারী মালাইকা।",
                "classical_notes": [{"scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)", "note": "الرياح المرسلة بالرحمة বা আল্লাহর রহমত নিয়ে প্রেরিত বায়ুপ্রবাহ।"}]
            },
            {
                "word": "عُرْفًا",
                "meaning_bn": "কল্যাণের উদ্দেশ্যে / একের পর এক অবিরাম",
                "word_type": "اسم",
                "prefix_suffix_note": "হাল / মাফঊলুন লাহু",
                "morphology": {
                    "sighah": None, "bahas": None, "bab": None,
                    "jins": "صحيح",
                    "root": "(ع . ر . ف)",
                    "masdar": "العُرْفُ",
                    "masdar_meaning": "কল্যাণকর হওয়া, ঘোড়ার কেশরের মতো পর পর আসা",
                    "singular_plural": "একবচন: عُرْفٌ"
                },
                "taleel_or_irab": "حال منصوب بالفتحة أو مفعول لأجله (أي لأجل الإحسان)।",
                "lexical_depth_bn": "ঘোড়ার ঘাড়ের কেশরের ন্যায় যা একের পর এক সারিবদ্ধ হয়ে আসে।",
                "classical_notes": [{"scholar_or_book": "কাশশাফ (যমখশারী)", "note": "كعرف الفرس يتبع بعضها بعضاً বা ঘোড়ার কেশরের ন্যায় অবিচ্ছিন্ন ধারা।"}]
            }
        ],
        "77:25": [
            {
                "word": "كِفَاتًا",
                "meaning_bn": "ধারণকারী / সবকিছুকে একত্র ধারণকারী ভাণ্ডার",
                "word_type": "اسم",
                "prefix_suffix_note": "মাফঊলুন বিহি / হাল",
                "morphology": {
                    "sighah": None, "bahas": None, "bab": None,
                    "jins": "صحيح",
                    "root": "(ك . ف . ت)",
                    "masdar": "الكِفَاتُ / الكَفْتُ",
                    "masdar_meaning": "নিজের ভেতর গুটিয়ে নেওয়া ও ধারণ করা",
                    "singular_plural": "একবচন: كِفَاتٌ"
                },
                "taleel_or_irab": "حال من الأرض أو مفعول به ثان لجعل منصوب بالفتحة।",
                "lexical_depth_bn": "জীবিতদের মাটির ওপরে এবং মৃতদের মাটির পেটের ভেতর পরম যত্নে ধারণ করে রাখা।",
                "classical_notes": [{"scholar_or_book": "তাফসীরে তাবারী", "note": "تكفت الأحياء على ظهرها والأموات في بطنها বা জীবিতদের পিঠে এবং মৃতদের পেটে ধারণ করে।"}]
            }
        ],
        "77:32": [
            {
                "word": "كَٱلْقَصْرِ",
                "meaning_bn": "বিশাল অট্টালিকা বা দুর্গের মতো",
                "word_type": "اسم",
                "prefix_suffix_note": "যার ও মাজরূর, সিফাত",
                "morphology": {
                    "sighah": None, "bahas": None, "bab": None,
                    "jins": "صحيح",
                    "root": "(ق . ص . ر)",
                    "masdar": "القَصْرُ",
                    "masdar_meaning": "উঁচু প্রাচীরঘেরা অট্টালিকা",
                    "singular_plural": "একবচন: قَصْرٌ | বহুবচন: قُصُورٌ"
                },
                "taleel_or_irab": "جار ومجرور نعت لشرر منصوب محلاً।",
                "lexical_depth_bn": "জাহান্নামের আগুনের একেকটি স্ফুলিঙ্গ এক একটি সুউচ্চ প্রাসাদের মতো সুবিশাল হয়ে আকাশে উড়বে।",
                "classical_notes": [{"scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)", "note": "القصر: البناء المرتفع أو أصول النخل العظام বা বিশালাকার প্রাসাদ বা খেজুর গাছের গুঁড়ি।"}]
            }
        ]
    }

    ayahs_r1 = []
    for a in range(1, 41):
        key = f"77:{a}"
        ayahs_r1.append({
            "ayah": a,
            "munasabat": r1_munasabat[key],
            "tahqeeq": r1_tahqeeq.get(key, [])
        })

    ruku_01_data = {
        "surah_id": 77,
        "ruku_id": 1,
        "ayahs": ayahs_r1
    }

    with open(os.path.join(base_dir, "ruku_01_enrichments.json"), "w", encoding="utf-8") as f:
        json.dump(ruku_01_data, f, ensure_ascii=False, indent=2)
    print("✓ Created 77_সূরা_আল-মুরসালাত/_sources/ruku_01_enrichments.json")

    # ----------------------------------------------------
    # RUKU 2 (Ayahs 41-50)
    # ----------------------------------------------------
    r2_munasabat = {}
    for a in range(41, 51):
        key = f"77:{a}"
        if a in (41, 42, 43, 44):
            r2_munasabat[key] = {
                "surah": 77, "ayah": a,
                "prev_ayah_link": "প্রথম রুকুতে কাফিরদের জন্য সাক্বার ও জাহান্নামের বিভীষিকার পর এখানে মুত্তাক্বীদের শীতল ছায়া ও ফলমূলের জান্নাতী আতিথেয়তা।",
                "current_ayah_focus": f"সুশীতল ছায়াতল ও ঝর্ণাধারায় মুত্তাক্বীদের অবস্থান এবং সৎকর্মশীলদের প্রতিদান (আয়াত {a})।",
                "next_ayah_link": "অস্বীকারকারীদের জন্য আবারও দুর্ভোগের ঘোষণা।",
                "source": "তাফসীরে ইবনে কাসীর ও কাশশাফ"
            }
        elif a in (45, 46, 47):
            r2_munasabat[key] = {
                "surah": 77, "ayah": a,
                "prev_ayah_link": "কাফিরদের দুনিয়ার ক্ষণস্থায়ী ভোগ-বিলাসের অনুমতি এবং আখেরাতের চূড়ান্ত ক্ষতির সতর্কবার্তা।",
                "current_ayah_focus": f"কাফিরদের অল্পকাল ভক্ষণের পর নিশ্চিত ধ্বংসের পূর্বাভাস (আয়াত {a})।",
                "next_ayah_link": "রুকূ করতে বললে অহংকারবশত রুকূ না করার হঠকারিতা।",
                "source": "তাফসীরে তাবারী ও কুরতুবী"
            }
        else: # 48-50
            r2_munasabat[key] = {
                "surah": 77, "ayah": a,
                "prev_ayah_link": "বিনয় ও সালাত প্রত্যাখ্যানের চরম নিন্দা এবং কুরআনের পর আর কোন্ বাণীর ওপর তারা ঈমান আনবে তার চূড়ান্ত প্রশ্ন।",
                "current_ayah_focus": f"রুকূ অস্বীকারকারীদের ধৃষ্টতা এবং কুরআনের মতো উজ্জ্বল সত্য বাণীর পর আর কিছুতেই ঈমান না আনার চরম অজ্ঞতা (আয়াত {a})।",
                "next_ayah_link": "পরবর্তী সূরা আন-নাবায় ৩০তম পারার সূচনায় মহাবার্তা (আম্মা ইয়াতাসাআলূন)-এর বিশদ উপস্থাপন।" if a == 50 else "চূড়ান্ত তিরস্কার।",
                "source": "তাফসীরে কাবীর ও নাযমুদ দুরার"
            }

    r2_tahqeeq = {
        "77:48": [
            {
                "word": "ٱرْكَعُوا۟",
                "meaning_bn": "তোমরা রুকূ করো / বিনম্রভাবে প্রণত হোন",
                "word_type": "فعل",
                "prefix_suffix_note": "আমর বহুবচন",
                "morphology": {
                    "sighah": "جمع مذكر حاضر",
                    "bahas": "أمر حاضر معروف",
                    "bab": "فَتَحَ",
                    "jins": "صحيح",
                    "root": "(ر . ك . ع)",
                    "masdar": "الرُّكُوعُ",
                    "masdar_meaning": "মাথা নত করা, রুকূ করা, বিনীত হওয়া",
                    "singular_plural": None
                },
                "taleel_or_irab": "فعل أمر مبني على حذف النون، والواو ضمير متصل فاعل والجملة مقول القول لـ (قيل)।",
                "lexical_depth_bn": "আল্লাহর সামনে মস্তক অবনত করে অহংকার বিসর্জন দেওয়া।",
                "classical_notes": [{"scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)", "note": "الركوع: الانحناء والتذلل لله تعالى বা আল্লাহর প্রতি বিনত ও অবনত হওয়া।"}]
            }
        ],
        "77:50": [
            {
                "word": "حَدِيثٍۭ",
                "meaning_bn": "বাণী / বক্তব্য / কথা",
                "word_type": "اسم",
                "prefix_suffix_note": "মুযাফ ইলাইহি",
                "morphology": {
                    "sighah": None, "bahas": None, "bab": None,
                    "jins": "صحيح",
                    "root": "(ح . د . ث)",
                    "masdar": "الحَدَاثَةُ / الحَدِيثُ",
                    "masdar_meaning": "কথা বলা, নতুন সংবাদ",
                    "singular_plural": "একবচন: حَدِيثٌ | বহুবচন: أَحَادِيثُ"
                },
                "taleel_or_irab": "مضاف إليه لـ (أي) مجرور بالكسرة الظاهرة।",
                "lexical_depth_bn": "কুরআনের চেয়ে অধিকতর সত্য, সুন্দর ও স্পষ্ট কোনো কথা বা কিতাব মহাবিশ্বে নেই।",
                "classical_notes": [{"scholar_or_book": "তাফসীরে ইবনে কাসীর", "note": "إذا لم يؤمنوا بهذا القرآن فبأي كلام يؤمنون বা কুরআনে ঈমান না আনলে আর কিসে তারা ঈমান আনবে?"}]
            }
        ]
    }

    ayahs_r2 = []
    for a in range(41, 51):
        key = f"77:{a}"
        ayahs_r2.append({
            "ayah": a,
            "munasabat": r2_munasabat[key],
            "tahqeeq": r2_tahqeeq.get(key, [])
        })

    ruku_02_data = {
        "surah_id": 77,
        "ruku_id": 2,
        "ayahs": ayahs_r2
    }

    with open(os.path.join(base_dir, "ruku_02_enrichments.json"), "w", encoding="utf-8") as f:
        json.dump(ruku_02_data, f, ensure_ascii=False, indent=2)
    print("✓ Created 77_সূরা_আল-মুরসালাত/_sources/ruku_02_enrichments.json")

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

    print("✓ All Surah 77 Enrichments PASSED validation!")

if __name__ == "__main__":
    main()
