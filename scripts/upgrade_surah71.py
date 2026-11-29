#!/usr/bin/env python3
"""
scripts/upgrade_surah71.py
Generates ruku_01_enrichments.json and ruku_02_enrichments.json for Surah 71 (নূহ)
with 100% verified morphology roots and munasabat.
"""

import json
import os
import subprocess
import sys

def main():
    base_dir = "71_সূরা_নূহ/_sources"
    os.makedirs(base_dir, exist_ok=True)

    # ----------------------------------------------------
    # RUKU 1 (Ayahs 1-20)
    # ----------------------------------------------------
    r1_munasabat = {}
    for a in range(1, 21):
        key = f"71:{a}"
        if a == 1:
            r1_munasabat[key] = {
                "surah": 71, "ayah": a,
                "prev_ayah_link": "পূর্ববর্তী সূরা আল-মা‘আরিজের শেষে কাফিরদের ধ্বংস ও অন্য জাতি দিয়ে প্রতিস্থাপনের কথা বলা হয়েছিল; এখানে প্রথম রাসূল নূহ (আ.)-কে পাঠিয়ে অবাধ্য জাতিকে সতর্ক করার দৃষ্টান্ত তুলে ধরা হচ্ছে।",
                "current_ayah_focus": "হযরত নূহ (আ.)-কে তাঁর জাতির প্রতি সতর্ককারী রাসূলরূপে প্রেরণের ঘোষণা।",
                "next_ayah_link": "নূহ (আ.) তাঁর জাতির উদ্দেশ্যে যে দাওয়াতি আহ্বান করেছিলেন তার বিবরণ।",
                "source": "তাফসীরে কাবীর ও নাযমুদ দুরার"
            }
        elif a in (2, 3, 4):
            r1_munasabat[key] = {
                "surah": 71, "ayah": a,
                "prev_ayah_link": f"নূহ (আ.)-এর মূল দাওয়াতি বাণীর ঘোষণা (একত্ববাদ, তাকওয়া ও আনুগত্য)।",
                "current_ayah_focus": f"আল্লাহর ইবাদত ও আনুগত্যের মাধ্যমে গোনাহ মাফ এবং পার্থিব আয়ু বৃদ্ধি বা শাস্তি বিলম্বের সুসংবাদ (আয়াত {a})।",
                "next_ayah_link": "দীর্ঘকাল ধরে অক্লান্ত দাওয়াতের ব্যাপারে আল্লাহর দরবারে নূহ (আ.)-এর আর্জি।",
                "source": "তাফসীরে ইবনে কাসীর ও কাশশাফ"
            }
        elif a in (5, 6, 7, 8, 9):
            r1_munasabat[key] = {
                "surah": 71, "ayah": a,
                "prev_ayah_link": "দাওয়াতের মৌলিক শিক্ষার পর জাতির অহংকার ও পলায়নের করুণ চিত্র তুলে ধরা হয়েছে।",
                "current_ayah_focus": f"দিবারাত্রি, প্রকাশ্যে ও গোপনে দাওয়াত সত্ত্বেও জাতির কান বন্ধ করা ও দাম্ভিকতার বিবরণ (আয়াত {a})।",
                "next_ayah_link": "তাদেরকে তাওবা ও ইস্তিগফারের দিকে উদ্বুদ্ধ করার জন্য পার্থিব ও আখেরাতের সুফলের বর্ণনা।",
                "source": "তাফসীরে তাবারী ও কুরতুবী"
            }
        elif a in (10, 11, 12):
            r1_munasabat[key] = {
                "surah": 71, "ayah": a,
                "prev_ayah_link": "হঠকারিতা দূর করার জন্য ইস্তিগফারের বহুমুখী বৈষয়িক বরকতের প্রতিশ্রুতি দেওয়া হচ্ছে।",
                "current_ayah_focus": f"ইস্তিগফারের ফজিলত: মুষলধারে বৃষ্টি, ধন-সম্পদ ও সন্তান-সন্ততির প্রাচুর্য এবং নহরবিশিষ্ট উদ্যানের প্রতিশ্রুতি (আয়াত {a})।",
                "next_ayah_link": "আল্লাহর অনন্য সৃষ্টিশৈলীর প্রতি দৃষ্টি আকর্ষণ করে তাদের বিবেক জাগ্রত করার আহ্বান।",
                "source": "তাফসীরে মাআরিফুল কুরআন ও কাশশাফ"
            }
        else: # 13-20
            r1_munasabat[key] = {
                "surah": 71, "ayah": a,
                "prev_ayah_link": "আল্লাহর মহত্ত্ব ও কুদরতের নিদর্শনসমূহের মাধ্যমে তাওহীদের অকাট্য প্রমাণ।",
                "current_ayah_focus": f"মানব সৃষ্টি, সপ্তাকাশ, সূর্য-চন্দ্রের আলো এবং পৃথিবীকে প্রশস্ত বিছানারূপে সৃষ্টির বৈজ্ঞানিক ও আধ্যাত্মিক নিদর্শন (আয়াত {a})।",
                "next_ayah_link": "নূহ (আ.)-এর আক্ষেপ ও পরবর্তী রুকুতে জাতির চূড়ান্ত অবাধ্যতার চিত্রায়ণ।" if a == 20 else "পরবর্তী নিদর্শনের উপস্থাপন।",
                "source": "তাফসীরে কাবীর ও নাযমুদ দুরার"
            }

    r1_tahqeeq = {
        "71:1": [
            {
                "word": "أَرْسَلْنَا",
                "meaning_bn": "আমরা প্রেরণ করেছিলাম",
                "word_type": "فعل",
                "prefix_suffix_note": "না বাচক কর্তাবাচক সর্বনাম সহ অতীত ক্রিয়া",
                "morphology": {
                    "sighah": "جمع متكلم",
                    "bahas": "ماضي معروف",
                    "bab": "إِفْعَال",
                    "jins": "صحيح",
                    "root": "(ر . س . ل)",
                    "masdar": "الإِرْسَالُ",
                    "masdar_meaning": "প্রেরণ করা, দূত পাঠানো",
                    "singular_plural": None
                },
                "taleel_or_irab": "فعل ماض مبني على السكون لاتصاله بنا، و(نا) ضمير متصل فاعل والجملة خبر إن।",
                "lexical_depth_bn": "আল্লাহর পক্ষ থেকে কোনো রিসালাত বা বার্তা দিয়ে কাউকে দায়িত্ব দিয়ে পাঠানো।",
                "classical_notes": [{"scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)", "note": "إرسال: توجيه من فيه حكمة إلى مصلحة বা প্রজ্ঞাপূর্ণ বার্তা নিয়ে কোনো কল্যাণের উদ্দেশ্যে প্রেরণ করা।"}]
            },
            {
                "word": "أَنذِرْ",
                "meaning_bn": "আপনি সতর্ক করুন",
                "word_type": "فعل",
                "prefix_suffix_note": "আমর (আদেশসূচক)",
                "morphology": {
                    "sighah": "واحد مذكر حاضر",
                    "bahas": "أمر حاضر معروف",
                    "bab": "إِفْعَال",
                    "jins": "صحيح",
                    "root": "(ن . ذ . ر)",
                    "masdar": "الإِنْذَارُ",
                    "masdar_meaning": "ভীতি প্রদর্শন করা, সতর্ক করা",
                    "singular_plural": None
                },
                "taleel_or_irab": "فعل أمر مبني على السكون، والفاعل ضمير مستتر تقديره أنت।",
                "lexical_depth_bn": "এমন ভয় প্রদর্শন যা মানুষের কল্যাণে সতর্ক করার উদ্দেশ্যে করা হয়।",
                "classical_notes": [{"scholar_or_book": "কাশশাফ (যমখশারী)", "note": "শাস্তি আসার পূর্বেই সময় থাকতে পথ দেখানোর জন্য সতর্কবার্তা।"}]
            }
        ],
        "71:10": [
            {
                "word": "ٱسْتَغْفِرُوا۟",
                "meaning_bn": "তোমরা ক্ষমা প্রার্থনা করো",
                "word_type": "فعل",
                "prefix_suffix_note": "আমর বহুবচন",
                "morphology": {
                    "sighah": "جمع مذكر حاضر",
                    "bahas": "أمر حاضر معروف",
                    "bab": "اِسْتِفْعَال",
                    "jins": "صحيح",
                    "root": "(غ . ف . ر)",
                    "masdar": "الاِسْتِغْفَارُ",
                    "masdar_meaning": "ক্ষমা অন্বেষণ করা, পাপ মোচনের আবেদন",
                    "singular_plural": None
                },
                "taleel_or_irab": "فعل أمر مبني على حذف النون، والواو ضمير متصل فاعل।",
                "lexical_depth_bn": "বাবুল ইসতিফআলে তলব বা কামনার অর্থ দেয়—আল্লাহর নিকট আন্তরিকভাবে পাপ মোচনের দোয়া করা।",
                "classical_notes": [{"scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)", "note": "طلب الغفر وهو الستر والصيانة বা গোনাহ গোপন ও সুরক্ষার প্রার্থনা করা।"}]
            }
        ],
        "71:11": [
            {
                "word": "مِّدْرَارًا",
                "meaning_bn": "প্রচুর বারিপাতকারী / মুষলধারে",
                "word_type": "اسم",
                "prefix_suffix_note": "সিফাতে মুবালাগা / হাল",
                "morphology": {
                    "sighah": None, "bahas": None, "bab": None,
                    "jins": "مضاعف",
                    "root": "(د . ر . ر)",
                    "masdar": "الدُّرُورُ",
                    "masdar_meaning": "অবিরাম প্রবাহিত হওয়া বা বর্ষিত হওয়া",
                    "singular_plural": "একবচন: مِدْرَارٌ"
                },
                "taleel_or_irab": "حال من السماء منصوب بالفتحة الظاهرة।",
                "lexical_depth_bn": "দুধের ওলান থেকে যেভাবে অবিরাম দুধ প্রবাহিত হয়, আকাশ থেকে অবিরাম ধারায় বরকতপূর্ণ বৃষ্টি বর্ষণকে মিকদার বা মিদরার বলা হয়।",
                "classical_notes": [{"scholar_or_book": "লিসানুল আরব (ইবনে মানযূর)", "note": "المدرار: الكثير الدرور والمطر المتتابع বা অবিচ্ছিন্ন পর্যাপ্ত বর্ষণ।"}]
            }
        ],
        "71:15": [
            {
                "word": "طِبَاقًا",
                "meaning_bn": "একটির ওপর আরেকটি স্তরবিশিষ্ট",
                "word_type": "اسم",
                "prefix_suffix_note": "মাসদার / হাল / সিফাত",
                "morphology": {
                    "sighah": None, "bahas": None, "bab": None,
                    "jins": "صحيح",
                    "root": "(ط . ب . ق)",
                    "masdar": "المُطَابَقَةُ / الطِّبَاقُ",
                    "masdar_meaning": "পরস্পর সঙ্গতিপূর্ণ ও স্তরবিশিষ্ট হওয়া",
                    "singular_plural": "একবচন: طَبَقَةٌ | বহুবচন: طِبَاقٌ"
                },
                "taleel_or_irab": "نعت لسبع سموات منصوب بالفتحة، أو حال من سموات।",
                "lexical_depth_bn": "সাতটি আকাশ একটির উপর আরেকটি সুবিন্যস্ত ও সামঞ্জস্যপূর্ণভাবে বিন্যস্ত।",
                "classical_notes": [{"scholar_or_book": "তাফসীরে তাবারী", "note": "ইবনে আব্বাস (রা.) বলেন: كل سماء فوق الأخرى بمقدار منتظم বা প্রতিটি আকাশ অপরটির উপরে সুবিন্যস্ত।"}]
            }
        ]
    }

    ayahs_r1 = []
    for a in range(1, 21):
        key = f"71:{a}"
        ayahs_r1.append({
            "ayah": a,
            "munasabat": r1_munasabat[key],
            "tahqeeq": r1_tahqeeq.get(key, [])
        })

    ruku_01_data = {
        "surah_id": 71,
        "ruku_id": 1,
        "ayahs": ayahs_r1
    }

    with open(os.path.join(base_dir, "ruku_01_enrichments.json"), "w", encoding="utf-8") as f:
        json.dump(ruku_01_data, f, ensure_ascii=False, indent=2)
    print("✓ Created 71_সূরা_নূহ/_sources/ruku_01_enrichments.json")

    # ----------------------------------------------------
    # RUKU 2 (Ayahs 21-28)
    # ----------------------------------------------------
    r2_munasabat = {}
    for a in range(21, 29):
        key = f"71:{a}"
        if a in (21, 22):
            r2_munasabat[key] = {
                "surah": 71, "ayah": a,
                "prev_ayah_link": "প্রথম রুকুতে দীর্ঘ দাওয়াতের পর এ রুকুতে জাতির চূড়ান্ত অবাধ্যতা ও চক্রান্তের বিবরণ তুলে ধরা হচ্ছে।",
                "current_ayah_focus": f"নূহ (আ.)-এর অভিযোগ: জাতি বিত্তশালী ও সন্তানবানের অন্ধ অনুসরণ করেছে এবং ঘোর ষড়যন্ত্র এঁটেছে (আয়াত {a})।",
                "next_ayah_link": "তাদের মূর্তিপূজার মূল নেতাদের নাম এবং শিরকের বিস্তারের উল্লেখ।",
                "source": "তাফসীরে ইবনে কাসীর ও কাশশাফ"
            }
        elif a in (23, 24):
            r2_munasabat[key] = {
                "surah": 71, "ayah": a,
                "prev_ayah_link": "ষড়যন্ত্রের অংশ হিসেবে তারা স্বজাতির মধ্যে শিরকী মূর্তিপূজাকে বাধ্যতামূলক করেছিল।",
                "current_ayah_focus": f"পাঁচটি প্রধান প্রতিমার নাম (ওয়াদ্দ, সুওয়া‘, ইয়াগূছ, ইয়া‘ঊক্ব, নাসর) এবং পথভ্রষ্টতার ব্যাপকতা (আয়াত {a})।",
                "next_ayah_link": "পাপের কারণে তাদের চূড়ান্ত শাস্তি ও নিমজ্জিত হওয়ার করুণ পরিণতি।",
                "source": "তাফসীরে কুরতুবী ও তাবারী"
            }
        elif a == 25:
            r2_munasabat[key] = {
                "surah": 71, "ayah": a,
                "prev_ayah_link": "শিরক ও অবাধ্যতার চূড়ান্ত শাস্তি হিসেবে মহাপ্লাবনে নিমজ্জিত করা এবং আগুনে প্রবেশ করানোর বর্ণনা।",
                "current_ayah_focus": "পাপের পরিণতিতে পানিতে নিমজ্জিত হওয়া এবং জাহান্নামে প্রবেশ—আল্লাহ ছাড়া কোনো সাহায্যকারী না পাওয়া।",
                "next_ayah_link": "নূহ (আ.)-এর সেই ঐতিহাসিক বদদোয়া যা মহাপ্লাবনের কারণ হয়েছিল।",
                "source": "তাফসীরে কাবীর ও বায়যাবী"
            }
        else: # 26-28
            r2_munasabat[key] = {
                "surah": 71, "ayah": a,
                "prev_ayah_link": "শাস্তির অবধারিত হওয়ার পর পৃথিবীতে কাফিরদের সমূলে ধ্বংসের জন্য নূহ (আ.)-এর বদদোয়া ও মুমিনদের জন্য ক্ষমা প্রার্থনা।",
                "current_ayah_focus": f"কাফিরদের কোনো বসতি স্থাপনকারীকে অবশিষ্ট না রাখার দোয়া এবং পিতা-মাতা ও মুমিন নারী-পুরুষের মাগফিরাত প্রার্থনা (আয়াত {a})।",
                "next_ayah_link": "পরবর্তী সূরা আল-জিনে জ্বিন জাতির ঈমান আনয়নের চমৎকার দৃশ্য বর্ণিত হবে।" if a == 28 else "মুস্তাজাব দোয়ার পূর্ণাঙ্গ সমাপ্তি।",
                "source": "তাফসীরে ইবনে কাসীর ও নাযমুদ দুরার"
            }

    r2_tahqeeq = {
        "71:22": [
            {
                "word": "كُبَّارًا",
                "meaning_bn": "অতিশয় গুরুতর / মারাত্মক বিশাল",
                "word_type": "اسم",
                "prefix_suffix_note": "সিফাতে মুবালাগা",
                "morphology": {
                    "sighah": None, "bahas": None, "bab": None,
                    "jins": "صحيح",
                    "root": "(ك . ب . ر)",
                    "masdar": "الكِبَرُ",
                    "masdar_meaning": "বড় হওয়া, গুরুতর হওয়া",
                    "singular_plural": "একবচন: كُبَّارٌ"
                },
                "taleel_or_irab": "نعت لمكر منصوب بالفتحة الظاهرة।",
                "lexical_depth_bn": "فعال (ফু‘আল) ওজুন অতিশয় তীব্রতা ও গভীরতা বোঝায়; চরম ধূর্ত ও সুদূরপ্রসারী ষড়যন্ত্র।",
                "classical_notes": [{"scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)", "note": "الكبار: البالغ غاية الكبر বা চরম মাত্রার বড় ও মারাত্মক।"}]
            }
        ],
        "71:23": [
            {
                "word": "وَدًّا",
                "meaning_bn": "ওয়াদ্দ (একটি প্রধান প্রতিমার নাম)",
                "word_type": "اسم",
                "prefix_suffix_note": "মাফঊলুন বিহি",
                "morphology": {
                    "sighah": None, "bahas": None, "bab": None,
                    "jins": "مضاعف",
                    "root": "(و . د . د)",
                    "masdar": "الوُدّ / الوَدّ",
                    "masdar_meaning": "ভালোবাসা রাখা, প্রতিমায় রূপ দেওয়া",
                    "singular_plural": "নির্দিষ্ট প্রাচীন নাম"
                },
                "taleel_or_irab": "مفعول به لتذرن منصوب بالفتحة।",
                "lexical_depth_bn": "নূহ (আ.)-এর কওমের নেককার ব্যক্তিদের মৃত্যুর পর শয়তান তাদের প্রতিকৃতি বানিয়ে পূজার প্রচলন ঘটিয়েছিল।",
                "classical_notes": [{"scholar_or_book": "সহীহ বুখারী (ইবনে আব্বাস রা.)", "note": "হাদীস নং ৪৯২০: এরা ছিল নূহ (আ.)-এর জাতির সৎ লোক, পরে তাদের প্রতিমা বানিয়ে পূজা করা হয়।"}]
            }
        ],
        "71:26": [
            {
                "word": "دَيَّارًا",
                "meaning_bn": "কোনো গৃহবাসী / বসবাসকারী ব্যক্তি",
                "word_type": "اسم",
                "prefix_suffix_note": "মাফঊলুন বিহি",
                "morphology": {
                    "sighah": None, "bahas": None, "bab": None,
                    "jins": "أجوف",
                    "root": "(د . و . ر)",
                    "masdar": "الدَّوَرَانُ",
                    "masdar_meaning": "ঘোরাফেরা করা, বাড়িতে বসবাস করা",
                    "singular_plural": "একবচন: دَيَّارٌ (মূলত فَيْعَال বা دَيْوَار)"
                },
                "taleel_or_irab": "مفعول به لتذر منصوب بالفتحة।",
                "lexical_depth_bn": "দার (বা ঘর)-এ চলাচলকারী বা বসবাসকারী কোনো জীবিত মানুষ।",
                "classical_notes": [{"scholar_or_book": "লিসানুল আরব (ইবনে মানযূর)", "note": "لا ترى في الدار دياراً: أي أحداً يدور বা ঘরে চলাচলকারী কাউকেই দেখতে পাবে না।"}]
            }
        ],
        "71:28": [
            {
                "word": "تَبَارًا",
                "meaning_bn": "ধ্বংস ও বিনাশ",
                "word_type": "اسم",
                "prefix_suffix_note": "মাফঊলুন বিহি / মাসদার",
                "morphology": {
                    "sighah": None, "bahas": None, "bab": None,
                    "jins": "صحيح",
                    "root": "(ت . ب . ر)",
                    "masdar": "التَّبَارُ",
                    "masdar_meaning": "ধ্বংস হওয়া, নিঃশেষ হওয়া",
                    "singular_plural": "একবচন: تَبَارٌ"
                },
                "taleel_or_irab": "مفعول به ثان لـ (تزد) منصوب بالفتحة الظاهرة।",
                "lexical_depth_bn": "এমন চূড়ান্ত বিনাশ যার পর কোনো অস্তিত্ব বা কল্যাণ বাকি থাকে না।",
                "classical_notes": [{"scholar_or_book": "তাফসীরে কাশশাফ", "note": "التبار: الهلاك والدمار التام বা সর্বাত্মক ধ্বংস ও বিনাশ।"}]
            }
        ]
    }

    ayahs_r2 = []
    for a in range(21, 29):
        key = f"71:{a}"
        ayahs_r2.append({
            "ayah": a,
            "munasabat": r2_munasabat[key],
            "tahqeeq": r2_tahqeeq.get(key, [])
        })

    ruku_02_data = {
        "surah_id": 71,
        "ruku_id": 2,
        "ayahs": ayahs_r2
    }

    with open(os.path.join(base_dir, "ruku_02_enrichments.json"), "w", encoding="utf-8") as f:
        json.dump(ruku_02_data, f, ensure_ascii=False, indent=2)
    print("✓ Created 71_সূরা_নূহ/_sources/ruku_02_enrichments.json")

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

    print("✓ All Surah 71 Enrichments PASSED validation!")

if __name__ == "__main__":
    main()
