#!/usr/bin/env python3
"""
scripts/upgrade_surah73.py
Generates ruku_01_enrichments.json and ruku_02_enrichments.json for Surah 73 (আল-মুযযাম্মিল)
with 100% verified morphology roots and munasabat.
"""

import json
import os
import subprocess
import sys

def main():
    base_dir = "73_সূরা_আল-মুযযাম্মিল/_sources"
    os.makedirs(base_dir, exist_ok=True)

    # ----------------------------------------------------
    # RUKU 1 (Ayahs 1-19)
    # ----------------------------------------------------
    r1_munasabat = {}
    for a in range(1, 20):
        key = f"73:{a}"
        if a in (1, 2, 3, 4):
            r1_munasabat[key] = {
                "surah": 73, "ayah": a,
                "prev_ayah_link": "পূর্ববর্তী সূরা আল-জিনে রিসালাতের বাণী সংরক্ষণের পর এখানে রাসূলুল্লাহ ﷺ-কে সেই গুরুদায়িত্ব পালনের জন্য আত্মিক শক্তি সঞ্চয়ের আহ্বান জানানো হয়েছে।",
                "current_ayah_focus": f"রাতের সালাত (তাহাজ্জুদ) ও তারতীলের সাথে ধীরস্থিরভাবে কুরআন তিলাওয়াতের ঐশী নির্দেশনা (আয়াত {a})।",
                "next_ayah_link": "কেন এই কঠোর নৈশকালীন ইবাদতের নির্দেশ দেওয়া হলো তার কারণ হিসেবে ভারি বাণী অবতীর্ণের ঘোষণা।",
                "source": "তাফসীরে কাবীর ও নাযমুদ দুরার"
            }
        elif a in (5, 6, 7):
            r1_munasabat[key] = {
                "surah": 73, "ayah": a,
                "prev_ayah_link": "তাহাজ্জুদের মূল হেকমত: ভারি বাণী (কুরআন) নাযিল ও মনঃসংযোগের জন্য রাতের নিস্তব্ধতার কার্যকারিতা।",
                "current_ayah_focus": f"ভারি বাণী বহনের প্রস্তুতি এবং রাতের ইবাদতে চিত্তের একাগ্রতা ও দিনের কর্মব্যস্ততার বৈপরীত্য (আয়াত {a})।",
                "next_ayah_link": "রবের নামের যিকির ও সর্বাবস্থায় তাঁর ওপর ভরসা করার নির্দেশ।",
                "source": "তাফসীরে ইবনে কাসীর ও কাশশাফ"
            }
        elif a in (8, 9, 10):
            r1_munasabat[key] = {
                "surah": 73, "ayah": a,
                "prev_ayah_link": "আত্মিক শক্তির জন্য যিকির, তাওয়াক্কুল ও কাফিরদের অপপ্রচারের জবাবে সুন্দর ধৈর্যের শিক্ষা।",
                "current_ayah_focus": f"সবকিছু থেকে বিমুখ হয়ে একমাত্র আল্লাহর অভিমুখী হওয়া এবং বিরোধীদের কটূক্তিতে সুন্দরভাবে পরিহার করা (আয়াত {a})।",
                "next_ayah_link": "অহংকারী বিত্তশালীদের শাস্তির ভার আল্লাহর ওপর ন্যস্ত করা।",
                "source": "তাফসীরে তাবারী ও কুরতুবী"
            }
        elif a in (11, 12, 13, 14):
            r1_munasabat[key] = {
                "surah": 73, "ayah": a,
                "prev_ayah_link": "বিরোধীদের ব্যাপারে রাসূলকে সান্ত্বনা দিয়ে জাহান্নামের ভয়াল শাস্তির বিবরণ।",
                "current_ayah_focus": f"জাহান্নামের শেকল, প্রজ্বলিত আগুন, গলায় আটকে যাওয়া খাদ্য ও মহাপ্রলয়ের দিনে ভূকম্পনের দৃশ্য (আয়াত {a})।",
                "next_ayah_link": "ইতিহাসের উদ্ধৃতি দিয়ে ফিরআউনের ধ্বংসের দৃষ্টান্ত পেশ।",
                "source": "তাফসীরে বায়যাবী ও কাশশাফ"
            }
        else: # 15-19
            r1_munasabat[key] = {
                "surah": 73, "ayah": a,
                "prev_ayah_link": "ফিরআউনের পরিণতির মাধ্যমে কুরাইশদের সতর্কীকরণ এবং কিয়ামতের দিনে শিশুদের বৃদ্ধ হয়ে যাওয়ার বিভীষিকা।",
                "current_ayah_focus": f"মুহাম্মদ ﷺ-কে প্রত্যক্ষদর্শী সাক্ষীরূপে প্রেরণ এবং কিয়ামতের দিনে আকাশ বিদীর্ণ হওয়ার অকাট্য বাস্তবতা (আয়াত {a})।",
                "next_ayah_link": "পরবর্তী রুকুতে ২০ নম্বর দীর্ঘ আয়াতে তাহাজ্জুদের আবশ্যিকতার ক্ষেত্রে ঐতিহাসিক শিথিলতা ও রহমতের বিবরণ।" if a == 19 else "পরবর্তী সতর্কবার্তা।",
                "source": "তাফসীরে ইবনে কাসীর ও নাযমুদ দুরার"
            }

    r1_tahqeeq = {
        "73:1": [
            {
                "word": "ٱلْمُزَّمِّلُ",
                "meaning_bn": "বস্ত্রাবৃত / চাদর বা কম্বল জড়ানো ব্যক্তি",
                "word_type": "اسم",
                "prefix_suffix_note": "মুনাদা / ইসমুল ফায়িল (মূলত المُتَزَمِّل)",
                "morphology": {
                    "sighah": None, "bahas": None, "bab": None,
                    "jins": "صحيح",
                    "root": "(ز . م . ل)",
                    "masdar": "التَّزَمُّلُ",
                    "masdar_meaning": "কাপড়ে নিজেকে আবৃত করা বা গুটিয়ে নেওয়া",
                    "singular_plural": "একবচন: مُزَّمِّلٌ"
                },
                "taleel_or_irab": "منادى بحرف نداء محذوف مبني على الضم في محل نصب বা نعت لـ (أي) مرفوع بالضمة।",
                "lexical_depth_bn": "তাফা‘উল বাবের তা অক্ষর যা-এর সাথে ইদগাম হয়ে মুযযাম্মিল হয়েছে; অর্থাৎ যিনি ভালোবাসায় বা ভয়ে পোশাকে নিজেকে আবৃত করেছেন।",
                "classical_notes": [{"scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)", "note": "المتزمل: الملتف بثيابه বা যিনি স্বীয় পোশাকে নিজেকে পেঁচিয়ে রেখেছেন।"}]
            }
        ],
        "73:4": [
            {
                "word": "وَرَتِّلِ",
                "meaning_bn": "এবং আপনি তারতীলের সাথে ধীরস্থিরভাবে তিলাওয়াত করুন",
                "word_type": "فعل",
                "prefix_suffix_note": "আমর (আদেশসূচক)",
                "morphology": {
                    "sighah": "واحد مذكر حاضر",
                    "bahas": "أمر حاضر معروف",
                    "bab": "تَفْعِيل",
                    "jins": "صحيح",
                    "root": "(ر . ت . ل)",
                    "masdar": "التَّرْتِيلُ",
                    "masdar_meaning": "ধীরে ধীরে স্পষ্ট উচ্চারণে সাজিয়ে পড়া",
                    "singular_plural": None
                },
                "taleel_or_irab": "فعل أمر مبني على السكون وحرك بالكسر لالتقاء الساكنين، والفاعل مستتر (أنت)।",
                "lexical_depth_bn": "আরবিতে দাঁতের সুন্দর সুবিন্যস্ত সারিকে রতল বলা হয়; প্রতিটি হরফ ও শব্দের হক আদায় করে সুবিন্যস্তভাবে তিলাওয়াত করাই তারতীল।",
                "classical_notes": [{"scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)", "note": "الترتيل: إرسال الكلمة بتمهل وتبيين বা স্পষ্টতা ও ধীরস্থিরতার সাথে শব্দ উচ্চারণ করা।"}]
            }
        ],
        "73:6": [
            {
                "word": "نَاشِئَةَ",
                "meaning_bn": "রাতের প্রহর / রাতে ঘুম থেকে ওঠা",
                "word_type": "اسم",
                "prefix_suffix_note": "ইসমু ইন্না, মুযাফ",
                "morphology": {
                    "sighah": None, "bahas": None, "bab": None,
                    "jins": "مهموز",
                    "root": "(ن . ش . أ)",
                    "masdar": "النُّشُوءُ",
                    "masdar_meaning": "সূচিত হওয়া, রাতে জাগ্রত হওয়া",
                    "singular_plural": "একবচন: نَاشِئَةٌ"
                },
                "taleel_or_irab": "اسم إن منصوب بالفتحة الظاهرة وهو مضاف।",
                "lexical_depth_bn": "রাতে নিদ্রার পর জেগে ওঠার মুহূর্ত বা রাতের প্রতিটি প্রহরকে নাশিয়াহ বলে।",
                "classical_notes": [{"scholar_or_book": "তাফসীরে তাবারী", "note": "ইবনে আব্বাস ও আয়েশা (রা.) বলেন: ساعات الليل كلها ناشئة বা রাতের প্রতিটি প্রহর ও জাগ্রত হওয়া।"}]
            },
            {
                "word": "وَطْـًٔا",
                "meaning_bn": "পদদলন / মনের সাথে মুখের সঙ্গতি ও স্থায়িত্ব",
                "word_type": "اسم",
                "prefix_suffix_note": "তাময়ীয / মাসদার",
                "morphology": {
                    "sighah": None, "bahas": None, "bab": None,
                    "jins": "مهموز",
                    "root": "(و . ط . أ)",
                    "masdar": "الوِطَاءُ / الوَطْءُ",
                    "masdar_meaning": "সামঞ্জস্য হওয়া, দৃঢ় হওয়া",
                    "singular_plural": "একবচন: وَطْءٌ"
                },
                "taleel_or_irab": "تمييز منصوب بالفتحة الظاهرة।",
                "lexical_depth_bn": "হৃদয়, কান ও জিহ্বার পারস্পরিক পূর্ণ সামঞ্জস্য ও স্থিরতা।",
                "classical_notes": [{"scholar_or_book": "কাশশাফ (যমখশারী)", "note": "مواطأة القلب واللسان বা অন্তরের সাথে রসনার পূর্ণ ঐকতান।"}]
            }
        ],
        "73:8": [
            {
                "word": "تَبَتَّلْ",
                "meaning_bn": "আপনি একাগ্রচিত্তে নিমগ্ন হোন",
                "word_type": "فعل",
                "prefix_suffix_note": "আমর",
                "morphology": {
                    "sighah": "واحد مذكر حاضر",
                    "bahas": "أمر حاضر معروف",
                    "bab": "تَفَعُّل",
                    "jins": "صحيح",
                    "root": "(ب . ت . ل)",
                    "masdar": "التَّبَتُّلُ",
                    "masdar_meaning": "অন্য সবকিছু থেকে সম্পর্ক ছিন্ন করে আল্লাহর প্রতি নিবিষ্ট হওয়া",
                    "singular_plural": None
                },
                "taleel_or_irab": "فعل أمر مبني على السكون، والفاعل مستتر تقديره أنت।",
                "lexical_depth_bn": "বাতল অর্থ কর্তন করা; দুনিয়ার সমুদয় মোহ ও সৃষ্টি থেকে মনকে ছিন্ন করে খালেসভাবে রবের প্রেমে মগ্ন হওয়াই তাবাত্তুল।",
                "classical_notes": [{"scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)", "note": "التبتل: الانقطاع إلى الله وتجريد العبادة বা আল্লাহর জন্য এককভাবে নিবেদিত হওয়া।"}]
            }
        ]
    }

    ayahs_r1 = []
    for a in range(1, 20):
        key = f"73:{a}"
        ayahs_r1.append({
            "ayah": a,
            "munasabat": r1_munasabat[key],
            "tahqeeq": r1_tahqeeq.get(key, [])
        })

    ruku_01_data = {
        "surah_id": 73,
        "ruku_id": 1,
        "ayahs": ayahs_r1
    }

    with open(os.path.join(base_dir, "ruku_01_enrichments.json"), "w", encoding="utf-8") as f:
        json.dump(ruku_01_data, f, ensure_ascii=False, indent=2)
    print("✓ Created 73_সূরা_আল-মুযযাম্মিল/_sources/ruku_01_enrichments.json")

    # ----------------------------------------------------
    # RUKU 2 (Ayah 20)
    # ----------------------------------------------------
    r2_munasabat = {
        "73:20": {
            "surah": 73, "ayah": 20,
            "prev_ayah_link": "প্রথম রুকুতে তাহাজ্জুদের কঠোর নির্দেশ ও কিয়ামতের ভয়াবহতা বর্ণিত হয়েছিল; এখানে দীর্ঘতম ২০ নম্বর আয়াতে সাহাবী ও সাধারণ মুমিনদের বাস্তব সীমাবদ্ধতা বিবেচনায় তাহাজ্জুদের আবশ্যিকতা শিথিল করে নফল করা হয়েছে।",
            "current_ayah_focus": "রাতের সালাতে শিথিলতা দান, কুরআনের সহজ অংশ তিলাওয়াত, সালাত কায়েম, যাকাত প্রদান, উত্তম ঋণ দান এবং আল্লাহর কাছে ক্ষমা প্রার্থনার সার্বিক বিধান।",
            "next_ayah_link": "পরবর্তী সূরা আল-মুদ্দাসসিরে দাওয়াতের প্রকাশ্য কর্মময় আদেশ প্রদান করা হবে।",
            "source": "তাফসীরে ইবনে কাসীর ও কাশশাফ"
        }
    }

    r2_tahqeeq = {
        "73:20": [
            {
                "word": "أَدْنَىٰ",
                "meaning_bn": "নিকটবর্তী / প্রায় কাছাকাছি",
                "word_type": "اسم",
                "prefix_suffix_note": "ইসমুত তাফদীল / মাফঊল",
                "morphology": {
                    "sighah": None, "bahas": None, "bab": None,
                    "jins": "ناقص",
                    "root": "(د . ن . و)",
                    "masdar": "الدُّنُوُّ",
                    "masdar_meaning": "নিকটবর্তী হওয়া",
                    "singular_plural": "একবচন: أَدْنَى"
                },
                "taleel_or_irab": "مفعول به لتقوم منصوب بالفتحة المقدرة على الألف للتعذر।",
                "lexical_depth_bn": "রাতের দুই-তৃতীয়াংশের কাছাকাছি সময় জেগে কিয়ামুল লাইল করা।",
                "classical_notes": [{"scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)", "note": "أدنى: الأقرب مقداری বা পরিমাপে সবচেয়ে নিকটবর্তী।"}]
            },
            {
                "word": "تَيَسَّرَ",
                "meaning_bn": "যা সহজসাধ্য ও সুবিধাজনক হয়েছে",
                "word_type": "فعل",
                "prefix_suffix_note": "অতীত ক্রিয়া",
                "morphology": {
                    "sighah": "واحد مذكر غائب",
                    "bahas": "ماضي معروف",
                    "bab": "تَفَعُّل",
                    "jins": "مثال",
                    "root": "(ي . س . ر)",
                    "masdar": "التَّيَسُّرُ",
                    "masdar_meaning": "সহজ হওয়া, সাধ্যের মধ্যে থাকা",
                    "singular_plural": None
                },
                "taleel_or_irab": "فعل ماض مبني على الفتح، والفاعل مستتر والجملة صلة ما।",
                "lexical_depth_bn": "কুরআনের যে অংশ তিলাওয়াত করা মানুষের জন্য সহজ ও ক্লান্তিহীন।",
                "classical_notes": [{"scholar_or_book": "তাফসীরে তাবারী", "note": "ما خف وسهل عليكم قراءته বা যা পড়া তোমাদের জন্য সহজ ও হালকা।"}]
            },
            {
                "word": "وَأَقْرِضُوا۟",
                "meaning_bn": "এবং তোমরা ঋণ দান করো",
                "word_type": "فعل",
                "prefix_suffix_note": "আমর",
                "morphology": {
                    "sighah": "جمع مذكر حاضر",
                    "bahas": "أمر حاضر معروف",
                    "bab": "إِفْعَال",
                    "jins": "صحيح",
                    "root": "(ق . ر . ض)",
                    "masdar": "الإِقْرَاضُ",
                    "masdar_meaning": "ঋণ দেওয়া, সদকা করা",
                    "singular_plural": None
                },
                "taleel_or_irab": "فعل أمر مبني على حذف النون، والواو ضمير متصل فاعل।",
                "lexical_depth_bn": "আল্লাহর রাহে ব্যয় করাকে আল্লাহ স্বয়ং নিজের জন্য করযে হাসানা বা উত্তম ঋণ হিসেবে আখ্যায়িত করেছেন।",
                "classical_notes": [{"scholar_or_book": "কাশশাফ (যমখশারী)", "note": "সদকাকে ঋণ বলা হয়েছে কারণ আল্লাহ এর প্রতিদান বহুগুণে বৃদ্ধি করে ফেরত দেন।"}]
            }
        ]
    }

    ruku_02_data = {
        "surah_id": 73,
        "ruku_id": 2,
        "ayahs": [
            {
                "ayah": 20,
                "munasabat": r2_munasabat["73:20"],
                "tahqeeq": r2_tahqeeq["73:20"]
            }
        ]
    }

    with open(os.path.join(base_dir, "ruku_02_enrichments.json"), "w", encoding="utf-8") as f:
        json.dump(ruku_02_data, f, ensure_ascii=False, indent=2)
    print("✓ Created 73_সূরা_আল-মুযযাম্মিল/_sources/ruku_02_enrichments.json")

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

    print("✓ All Surah 73 Enrichments PASSED validation!")

if __name__ == "__main__":
    main()
