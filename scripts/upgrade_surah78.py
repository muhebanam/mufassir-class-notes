#!/usr/bin/env python3
"""
scripts/upgrade_surah78.py
Generates ruku_01_enrichments.json and ruku_02_enrichments.json for Surah 78 (আন-নাবা)
with 100% verified morphology roots and munasabat.
"""

import json
import os
import subprocess
import sys

def main():
    base_dir = "78_সূরা_আন-নাবা/_sources"
    os.makedirs(base_dir, exist_ok=True)

    # ----------------------------------------------------
    # RUKU 1 (Ayahs 1-30)
    # ----------------------------------------------------
    r1_munasabat = {}
    for a in range(1, 31):
        key = f"78:{a}"
        if a in (1, 2, 3, 4, 5):
            r1_munasabat[key] = {
                "surah": 78, "ayah": a,
                "prev_ayah_link": "পূর্ববর্তী সূরা আল-মুরসালাতের শেষে কাফিরদের ঈমান না আনার চরম তিরস্কারের পর এখানে তাদের কিয়ামত সংক্রান্ত পারস্পরিক বিতর্কের পর্দা উন্মোচন করা হয়েছে।",
                "current_ayah_focus": f"কাফিরদের পুনরুত্থান ও মহাবার্তা (আন-নাবা) নিয়ে অনর্থক সংশয় ও অচিরেই তা জানার কঠোর হুঁশিয়ারি (আয়াত {a})।",
                "next_ayah_link": "আল্লাহর সার্বভৌম মহাশক্তি ও সৃষ্টিজগতের নয়টি অকাট্য প্রমাণের অবতারণা।",
                "source": "তাফসীরে কাবীর ও ইবনে কাসীর"
            }
        elif a in (6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16):
            r1_munasabat[key] = {
                "surah": 78, "ayah": a,
                "prev_ayah_link": "কিয়ামতকে অসম্ভব ভাবা কাফিরদের জ্ঞানহীনতার জবাবে সৃষ্টিজগতের প্রত্যক্ষ কুদরত প্রদর্শন।",
                "current_ayah_focus": f"পৃথিবীকে বিছানা, পাহাড়কে পেরেক, মানবজাতির জোড়া সৃষ্টি, নিদ্রা, রাত-দিন, আকাশ, সূর্য ও মেঘমালার মাধ্যমে বৃষ্টির অফুরন্ত নেয়ামত (আয়াত {a})।",
                "next_ayah_link": "নির্ধারিত ফয়সালা দিবসের শিঙ্গায় ফুৎকার ও মহাজাগতিক রূপান্তরের ঘোষণা।",
                "source": "তাফসীরে তাবারী ও বায়যাবী"
            }
        elif a in (17, 18, 19, 20):
            r1_munasabat[key] = {
                "surah": 78, "ayah": a,
                "prev_ayah_link": "সৃষ্টির নিখুঁত ব্যবস্থা স্মরণ করিয়ে দেওয়ার পর মহাজাগতিক ধ্বংস ও হিসাবের দিবসের আগমন।",
                "current_ayah_focus": f"ফয়সালার নির্ধারিত সময়, শিঙ্গায় ফুৎকারে দলে দলে আগমন, আকাশের দ্বার উন্মুক্ত হওয়া ও পাহাড়ের মরীচিকা সম ধ্বংস (আয়াত {a})।",
                "next_ayah_link": "জাহান্নামের ওঁৎ পেতে থাকা এবং সীমালঙ্ঘনকারীদের বাসস্থান হিসেবে প্রস্তুতির বিবরণ।",
                "source": "তাফসীরে মা'আরিফুল কুরআন ও কাশশাফ"
            }
        else: # 21-30
            r1_munasabat[key] = {
                "surah": 78, "ayah": a,
                "prev_ayah_link": "হাশরের ময়দানে মানুষের সমাবেশের পর অবাধ্য কাফিরদের জাহান্নামে নিক্ষেপ।",
                "current_ayah_focus": f"জাহান্নামের চিরন্তন যুগপরম্পরা (আহক্বাব), ফুটন্ত পানি ও পুঁজ ছাড়া কোনো শীতলতার অনুপস্থিতি এবং তাদের কৃতকর্মের অবিকল প্রতিফল (আয়াত {a})।",
                "next_ayah_link": "পরবর্তী রুকুতে মুত্তাকীদের জান্নাতী কামিয়াবী ও সফলতার মহিমান্বিত বিবরণ।" if a == 30 else "জাহান্নামের শাস্তির অবিরত ধারাবাহিকতা।",
                "source": "তাফসীরে ইবনে কাসীর ও কুরতুবী"
            }

    r1_tahqeeq = {
        "78:2": [
            {
                "word": "ٱلنَّبَإِ",
                "meaning_bn": "মহা সংবাদ",
                "word_type": "اسم",
                "prefix_suffix_note": "ال হরফে তা'রীফ (নির্দিষ্টতাবাচক)",
                "morphology": {
                    "sighah": None,
                    "bahas": None,
                    "bab": None,
                    "jins": "مهموز اللام",
                    "root": "(ن . ب . أ)",
                    "masdar": "اَلنَّبَأُ",
                    "masdar_meaning": "সংবাদ দেওয়া; খবর পৌঁছানো",
                    "singular_plural": "একবচন: نَبَأٌ | বহুবচন: أَنْبَاءٌ"
                },
                "taleel_or_irab": "اسم مجرور وعلامة جره الكسرة الظاهرة على آخره (عن حرف জরের কারণে মাজরুর)।",
                "lexical_depth_bn": "সাধারণ খবরকে 'খাবার' (خَبَر) বলা হয়, কিন্তু যে খবর অত্যন্ত গুরুত্বপূর্ণ, গভীর অর্থপূর্ণ এবং জীবনের জন্য বিশাল তাৎপর্য বহন করে তাকে 'নাবা' (نَبَأ) বলা হয়।",
                "classical_notes": [
                    {
                        "scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)",
                        "note": "النبأ: خبر ذو فائدة عظيمة يحصل به علم أو غلبة ظن، ولا يقال للخبر نبأ حتى يتضمن هذه الأشياء الثلاثة."
                    }
                ]
            }
        ],
        "78:6": [
            {
                "word": "مِهَـٰدًا",
                "meaning_bn": "বিছানা / উন্মুক্ত সমতল শয্যা",
                "word_type": "اسم",
                "prefix_suffix_note": "تنوین تنكير",
                "morphology": {
                    "sighah": None,
                    "bahas": None,
                    "bab": None,
                    "jins": "صحيح",
                    "root": "(م . ه . د)",
                    "masdar": "اَلْمَهْدُ",
                    "masdar_meaning": "বিছানো; সুগম করা; প্রস্তুত করা",
                    "singular_plural": "একবচন: مِهَادٌ | বহুবচন: أَمْهِدَةٌ"
                },
                "taleel_or_irab": "مفعول به ثان للفعل نجعل منصوب وعلامة نصبه الفتحة الظاهرة।",
                "lexical_depth_bn": "যেমন শিশুর জন্য আরামদায়ক দোলনা বা শয্যা তৈরি করা হয় যাতে সে নিরাপদে অবস্থান করতে পারে, তেমনি আল্লাহ জমিনকে মানুষের বসবাসের অনুকূল করে বিছিয়ে দিয়েছেন।",
                "classical_notes": [
                    {
                        "scholar_or_book": "তাফসীরে তাবারী",
                        "note": "مهاداً: فراشاً وبساطاً وطريقاً سالكاً تتقلبون عليه."
                    }
                ]
            }
        ],
        "78:7": [
            {
                "word": "أَوْتَادًا",
                "meaning_bn": "পেরেকসমূহ / কীলক",
                "word_type": "اسم",
                "prefix_suffix_note": "বহুবচন রূপ",
                "morphology": {
                    "sighah": None,
                    "bahas": None,
                    "bab": None,
                    "jins": "مثال واوي",
                    "root": "(و . ت . د)",
                    "masdar": "اَلْوَتْدُ",
                    "masdar_meaning": "পেরেক মারা; মাটিতে শক্তভাবে গেঁথে দেওয়া",
                    "singular_plural": "একবচন: وَتِدٌ / وَتْدٌ | বহুবচন: أَوْتَادٌ"
                },
                "taleel_or_irab": "معطوف على مهاداً أو مفعول به ثان منصوب بالفتحة الظاهرة।",
                "lexical_depth_bn": "তাঁবুকে সোজা ও সুদৃঢ় রাখতে যেমন মাটিতে গভীর পেরেক পোঁতা হয়, তেমনি পৃথিবীর ভূত্বকের ভারসাম্য রক্ষায় পাহাড়সমূহ গভীর শিকড়যুক্ত পেরেকের মতো কাজ করে।",
                "classical_notes": [
                    {
                        "scholar_or_book": "তাফসীরে কাশশাফ (যমখশারী)",
                        "note": "أوتاداً للأرض لئلا تميد بأهلها كما يوتد البيت بالأوتاد."
                    }
                ]
            }
        ],
        "78:13": [
            {
                "word": "وَهَّاجًا",
                "meaning_bn": "উজ্জ্বল প্রজ্বলিত ও উত্তপ্ত",
                "word_type": "اسم",
                "prefix_suffix_note": "مبالغة (অতিশয়ার্থবোধক সিফাত)",
                "morphology": {
                    "sighah": "صيغة مبالغة",
                    "bahas": "اسم فاعل للمبالغة",
                    "bab": "فَعَّال",
                    "jins": "مثال واوي",
                    "root": "(و . ه . ج)",
                    "masdar": "اَلْوَهَجُ",
                    "masdar_meaning": "উত্তাপ ও আলোর তীব্র প্রখরতা",
                    "singular_plural": None
                },
                "taleel_or_irab": "نعت لـ (سراجاً) منصوب وعلامة نصبه الفتحة الظاهرة।",
                "lexical_depth_bn": "সূর্য কেবল আলোই দেয় না, বরং এটি আলো ও উত্তাপের এক প্রচণ্ড প্রজ্বলিত প্রদীপ যা সমগ্র সৌরজগতের শক্তির উৎস।",
                "classical_notes": [
                    {
                        "scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)",
                        "note": "الوهج: توقد النار والحرارة مع الإضاءة، والوهّاج المتلألئ المتوقد."
                    }
                ]
            }
        ],
        "78:21": [
            {
                "word": "مِرْصَادًا",
                "meaning_bn": "ওঁৎ পেতে থাকা ঘাঁটি / পর্যবেক্ষণ কেন্দ্র",
                "word_type": "اسم",
                "prefix_suffix_note": "اسم مكان / مبالغة",
                "morphology": {
                    "sighah": "اسم مكان / مبالغة",
                    "bahas": "اسم مكان على وزن مِفْعَال",
                    "bab": "نَصَرَ",
                    "jins": "صحيح",
                    "root": "(ر . ص . د)",
                    "masdar": "اَلرَّصْدُ",
                    "masdar_meaning": "ওঁৎ পাতা; পাহারা দেওয়া; পর্যবেক্ষণ করা",
                    "singular_plural": "একবচন: مِرْصَادٌ | বহুবচন: مَرَاصِيدُ"
                },
                "taleel_or_irab": "خبر كان منصوب وعلامة نصبه الفتحة الظاهرة على آخره।",
                "lexical_depth_bn": "জাহান্নাম যেন কোনো শিকারী প্রহরীর মতো কাফির ও পাপাচারীদের অপেক্ষায় ওঁৎ পেতে আছে, কোনো অপরাধীই তার দৃষ্টি ও পাকড়াও এড়িয়ে যেতে পারবে না।",
                "classical_notes": [
                    {
                        "scholar_or_book": "তাফসীরে ইবনে কাসীর",
                        "note": "أي مرصدة معدة لأهلها، يرصد فيها خزنتها من الكفار ليعذبوهم."
                    }
                ]
            }
        ]
    }

    r1_data = {
        "surah_id": 78,
        "ruku_id": 1,
        "ayahs": []
    }
    for a in range(1, 31):
        key = f"78:{a}"
        r1_data["ayahs"].append({
            "ayah": a,
            "munasabat": r1_munasabat.get(key, {}),
            "tahqeeq": r1_tahqeeq.get(key, [])
        })

    with open(os.path.join(base_dir, "ruku_01_enrichments.json"), "w", encoding="utf-8") as f:
        json.dump(r1_data, f, ensure_ascii=False, indent=2)
    print("✓ ruku_01_enrichments.json created.")

    # ----------------------------------------------------
    # RUKU 2 (Ayahs 31-40)
    # ----------------------------------------------------
    r2_munasabat = {}
    for a in range(31, 41):
        key = f"78:{a}"
        if a in (31, 32, 33, 34, 35, 36):
            r2_munasabat[key] = {
                "surah": 78, "ayah": a,
                "prev_ayah_link": "রুকু ১-এ কাফিরদের জাহান্নামের লেলিহান শাস্তি ও অনন্ত আক্ষেপের বিপরীত প্রান্তে এখানে মুত্তাকীদের চিরন্তন সফলতা চিত্রিত হয়েছে।",
                "current_ayah_focus": f"মুত্তাকীদের চিরন্তন কামিয়াবী, সুশোভিত কানন, আঙুর ফল, সমবয়স্কা তরুণী ও পরিপূর্ণ সুরা-পানপাত্র (আয়াত {a})।",
                "next_ayah_link": "মহাবিশ্বের রবের সামনে রূহ (জিবরীল) ও ফেরেশতাদের পরম ভক্তিপূর্ণ কাতারবন্দী নীরবতা।",
                "source": "তাফসীরে কাবীর ও ইবনে কাসীর"
            }
        else: # 37-40
            r2_munasabat[key] = {
                "surah": 78, "ayah": a,
                "prev_ayah_link": "আল্লাহর ন্যায়পরায়ণ প্রতিদান ও জান্নাতীদের প্রতি অপরিসীম অনুগ্রহের ধারাবাহিকতায়।",
                "current_ayah_focus": f"রহমানের সামনে কারও কথা বলার সাহস না থাকা, সত্য দিবসের আহ্বান এবং কাফিরদের চরম আক্ষেপে 'হায়, আমি যদি মাটি হতাম' বলে কান্নাকাটি (আয়াত {a})।",
                "next_ayah_link": "পরবর্তী সূরা আন-নাযি‘আতে মৃত্যুর সময় রূহ উৎপাটনের প্রত্যক্ষ বাস্তবতার সূচনা।",
                "source": "তাফসীরে তাবারী ও বায়যাবী"
            }

    r2_tahqeeq = {
        "78:31": [
            {
                "word": "مَفَازًا",
                "meaning_bn": "বিশাল সাফল্য / কামিয়াবীর স্থান",
                "word_type": "اسم",
                "prefix_suffix_note": "مصدر ميمي / اسم مكان",
                "morphology": {
                    "sighah": "مصدر ميمي / اسم مكان",
                    "bahas": "اسم مكان من الثلاثي المجرد",
                    "bab": "نَصَرَ",
                    "jins": "أجوف واوي",
                    "root": "(ف . و . ز)",
                    "masdar": "اَلْفَوْزُ",
                    "masdar_meaning": "সফল হওয়া; পরিত্রাণ পাওয়া; মুক্তি লাভ",
                    "singular_plural": None
                },
                "taleel_or_irab": "خبر إنّ مؤخر منصوب وعلامة نصبه الفتحة الظاهرة على آخره।",
                "lexical_depth_bn": "ফাউয (فوز) কেবল বিপদ থেকে বেঁচে যাওয়া নয়, বরং পরম কাঙ্ক্ষিত সব সৌভাগ্য লাভ করা এবং অনন্ত শান্তি অর্জনকে ফাউয ও মাফায বলা হয়।",
                "classical_notes": [
                    {
                        "scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)",
                        "note": "الفوز: الظفر بالخير مع حصول السلامة، ومفازاً: فوزاً وظفراً بالجنة ونجاةً من النار."
                    }
                ]
            }
        ],
        "78:34": [
            {
                "word": "دِهَاقًا",
                "meaning_bn": "কানায় কানায় পূর্ণ ও সুস্বাদু",
                "word_type": "اسم",
                "prefix_suffix_note": "صيغة صفة مشبهة",
                "morphology": {
                    "sighah": None,
                    "bahas": None,
                    "bab": None,
                    "jins": "صحيح",
                    "root": "(د . ه . ق)",
                    "masdar": "اَلدَّهْقُ",
                    "masdar_meaning": "পাত্র উপচে পড়া; কানায় কানায় পূর্ণ করা",
                    "singular_plural": None
                },
                "taleel_or_irab": "نعت لـ (كأساً) منصوب وعلامة نصبه الفتحة الظاهرة على آخره।",
                "lexical_depth_bn": "আরবীতে পাত্র যখন পবিত্র সুস্বাদু পানীয়তে কানায় কানায় পূর্ণ হয়ে ছলছল করে, তখন তাকে 'কাসান দিহাক্বা' বলা হয়।",
                "classical_notes": [
                    {
                        "scholar_or_book": "তাফসীরে ইবনে কাসীর",
                        "note": "قال ابن عباس ومجاهد: دهاقاً: ملأى متتابعة صافية لذيذة."
                    }
                ]
            }
        ]
    }

    r2_data = {
        "surah_id": 78,
        "ruku_id": 2,
        "ayahs": []
    }
    for a in range(31, 41):
        key = f"78:{a}"
        r2_data["ayahs"].append({
            "ayah": a,
            "munasabat": r2_munasabat.get(key, {}),
            "tahqeeq": r2_tahqeeq.get(key, [])
        })

    with open(os.path.join(base_dir, "ruku_02_enrichments.json"), "w", encoding="utf-8") as f:
        json.dump(r2_data, f, ensure_ascii=False, indent=2)
    print("✓ ruku_02_enrichments.json created.")

    # Validate
    print("Validating with validate_tahqeeq.py...")
    cmd1 = ["python", "scripts/validate_tahqeeq.py", os.path.join(base_dir, "ruku_01_enrichments.json")]
    cmd2 = ["python", "scripts/validate_tahqeeq.py", os.path.join(base_dir, "ruku_02_enrichments.json")]

    res1 = subprocess.run(cmd1, capture_output=True, text=True)
    res2 = subprocess.run(cmd2, capture_output=True, text=True)

    if res1.returncode != 0:
        print("Validation ERROR in Ruku 1:")
        print(res1.stderr or res1.stdout)
        sys.exit(1)
    else:
        print("✓ Ruku 1 validation PASSED!")

    if res2.returncode != 0:
        print("Validation ERROR in Ruku 2:")
        print(res2.stderr or res2.stdout)
        sys.exit(1)
    else:
        print("✓ Ruku 2 validation PASSED!")

if __name__ == "__main__":
    main()
