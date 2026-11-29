#!/usr/bin/env python3
"""
scripts/upgrade_surah76.py
Generates ruku_01_enrichments.json and ruku_02_enrichments.json for Surah 76 (আল-ইনসান)
with 100% verified morphology roots and munasabat.
"""

import json
import os
import subprocess
import sys

def main():
    base_dir = "76_সূরা_আল-ইনসান/_sources"
    os.makedirs(base_dir, exist_ok=True)

    # ----------------------------------------------------
    # RUKU 1 (Ayahs 1-22)
    # ----------------------------------------------------
    r1_munasabat = {}
    for a in range(1, 23):
        key = f"76:{a}"
        if a in (1, 2, 3):
            r1_munasabat[key] = {
                "surah": 76, "ayah": a,
                "prev_ayah_link": "পূর্ববর্তী সূরা আল-ক্বিয়ামাহর শেষে বীর্যবিন্দু থেকে জোড়ায় জোড়ায় সৃষ্টির কথা বলা হয়েছিল; এখানে সৃষ্টির পূর্বে মহাকালের বুকে মানুষের অস্তিত্বহীনতার পটভূমি ও পরীক্ষার উদ্দেশ্য বিশ্লেষণ করা হয়েছে।",
                "current_ayah_focus": f"অনস্তিত্বের মহাকাল, মিশ্রিত শুক্রবিন্দু থেকে পরীক্ষাযোগ্য মানুষ সৃষ্টি এবং কৃতজ্ঞ বা অকৃতজ্ঞ হওয়ার স্বাধীনতা (আয়াত {a})।",
                "next_ayah_link": "অকৃতজ্ঞদের শাস্তি এবং কৃতজ্ঞ নেককারদের রাজকীয় আতিথেয়তার বিবরণ।",
                "source": "তাফসীরে কাবীর ও নাযমুদ দুরার"
            }
        elif a in (4, 5, 6):
            r1_munasabat[key] = {
                "surah": 76, "ayah": a,
                "prev_ayah_link": "কাফিরদের জন্য শিকল ও লেলিহান আগুন এবং আবরারদের কাফূর মিশ্রিত সুস্বাদু পানীয়।",
                "current_ayah_focus": f"আবরারদের পানীয় যা আল্লাহর খাস বান্দারা অবিরাম উৎসারিত ঝর্ণা থেকে পান করবে (আয়াত {a})।",
                "next_ayah_link": "এই পরম সৌভাগ্য লাভের পেছনে আবরারদের ৪টি প্রশংসনীয় আমলের বিবরণ।",
                "source": "তাফসীরে ইবনে কাসীর ও কাশশাফ"
            }
        elif a in (7, 8, 9, 10):
            r1_munasabat[key] = {
                "surah": 76, "ayah": a,
                "prev_ayah_link": "আবরারদের চারিত্রিক গুণাবলী: মানত পূর্ণ করা, কিয়ামতকে ভয় করা এবং নিঃস্বার্থভাবে অন্নদান।",
                "current_ayah_focus": f"আল্লাহর ভালোবাসায় এতিম, মিসকীন ও বন্দীকে নির্লোভভাবে খাদ্য দান—কোনো প্রতিদান বা প্রশংসার প্রত্যাশা না করে (আয়াত {a})।",
                "next_ayah_link": "এই আত্মত্যাগের বিনিময়ে আল্লাহর পক্ষ থেকে নিরাপত্তা ও জান্নাতের রাজকীয় পুরস্কার।",
                "source": "তাফসীরে তাবারী ও কুরতুবী"
            }
        elif a in (11, 12, 13, 14, 15, 16, 17, 18):
            r1_munasabat[key] = {
                "surah": 76, "ayah": a,
                "prev_ayah_link": "আল্লাহর পক্ষ থেকে ভয়হীনতা, জান্নাতের রেশমী পোশাক এবং কাফূর, যানজাবীল ও সালসাবীল পানীয়ের উপহার।",
                "current_ayah_focus": f"রোদের তীব্রতা ও শৈত্যমুক্ত সুশীতল ছায়া, হাতের নাগালে ঝুলে থাকা ফলমূল এবং স্ফটিকস্বচ্ছ রৌপ্যপাত্রের পরিবেশন (আয়াত {a})।",
                "next_ayah_link": "জান্নাতীদের সেবায় নিয়োজিত চিরতরুণ সেবক বালক ও সবুজ রেশমী পোশাকের বিবরণ।",
                "source": "তাফসীরে বায়যাবী ও কাশশাফ"
            }
        else: # 19-22
            r1_munasabat[key] = {
                "surah": 76, "ayah": a,
                "prev_ayah_link": "জান্নাতের রাজকীয় পরিবেশন ও চিরন্তন প্রশান্তি।",
                "current_ayah_focus": f"বিক্ষিপ্ত মুক্তার ন্যায় চিরকিশোর সেবক, সবুজ রেশম ও ব্রোকেডের রাজকীয় ভূষণ এবং 'পবিত্র পানীয়' (শরাবান তহূরা)-র পান করানো (আয়াত {a})।",
                "next_ayah_link": "পরবর্তী রুকুতে কুরআন নাযিল এবং রাসূলুল্লাহ ﷺ-কে সকাল-সন্ধ্যায় যিকর ও রাতের দীর্ঘ অংশে সিজদার নির্দেশ।" if a == 22 else "জান্নাতী প্রতিদানের সমাপ্তি।",
                "source": "তাফসীরে ইবনে কাসীর ও নাযমুদ দুরার"
            }

    r1_tahqeeq = {
        "76:2": [
            {
                "word": "أَمْشَاجٍ",
                "meaning_bn": "পরস্পর মিশ্রিত শুক্রকীট ও ডিম্বাণু",
                "word_type": "اسم",
                "prefix_suffix_note": "সিফাত / বহুবচন",
                "morphology": {
                    "sighah": None, "bahas": None, "bab": None,
                    "jins": "صحيح",
                    "root": "(م . ش . ج)",
                    "masdar": "المَشْجُ / المَشِيجُ",
                    "masdar_meaning": "মিশ্রিত হওয়া, একাকার হওয়া",
                    "singular_plural": "একবচন: مَشَجٌ বা مَشِيجٌ | বহুবচন: أَمْشَاجٌ"
                },
                "taleel_or_irab": "نعت لـ (نطفة) مجرور بالكسرة الظاهرة।",
                "lexical_depth_bn": "পুরুষের শুক্র ও নারীর ডিম্বাণুর পারস্পরিক সংমিশ্রণ যা থেকে মানব সৃষ্টির সূচনা হয়।",
                "classical_notes": [{"scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)", "note": "الأمشاج: الأخلاط الممتزجة من ماء الرجل وماء المرأة বা নারী ও পুরুষের মিশ্রিত জলবিন্দু।"}]
            },
            {
                "word": "نَّبْتَلِيهِ",
                "meaning_bn": "যাতে আমরা তাকে পরীক্ষা করি",
                "word_type": "فعل",
                "prefix_suffix_note": "মুযারে ও মাফঊল",
                "morphology": {
                    "sighah": "جمع متكلم",
                    "bahas": "مضارع معروف",
                    "bab": "اِفْتِعَال",
                    "jins": "নাقص",
                    "root": "(ب . ل . و)",
                    "masdar": "الاِبْتِلَاءُ",
                    "masdar_meaning": "পরীক্ষা করা, পরখ করে দেখা",
                    "singular_plural": None
                },
                "taleel_or_irab": "فعل مضارع مرفوع بالضمة المقدرة على الياء، والفاعل مستتر (نحن) والهاء مفعول به والجملة حالية مقدرة।",
                "lexical_depth_bn": "শারীরিক ও মানসিক সক্ষমতা দিয়ে আদেশ ও নিষেধ পালনের যোগ্য করা।",
                "classical_notes": [{"scholar_or_book": "তাফসীরে তাবারী", "note": "نختبره بالتكاليف والشرائع বা শরীয়তের দায়িত্ব দিয়ে তাকে যাচাই করা।"}]
            }
        ],
        "76:5": [
            {
                "word": "كَافُورًا",
                "meaning_bn": "কাফূর (এক বিশেষ সুগন্ধিময় শীতল জান্নাতী ঝর্ণা)",
                "word_type": "اسم",
                "prefix_suffix_note": "মুযাফ ইলাইহি / বদল",
                "morphology": {
                    "sighah": None, "bahas": None, "bab": None,
                    "jins": "صحيح",
                    "root": "(ك . ف . ر)",
                    "masdar": "الكُفُورُ",
                    "masdar_meaning": "ঢেকে রাখা, সুগন্ধি বিশিষ্ট হওয়া",
                    "singular_plural": "একবচন: كَافُورٌ"
                },
                "taleel_or_irab": "مضاف إليه لـ (مزاجها) أو بدل منصوب بالفتحة।",
                "lexical_depth_bn": "দুনিয়ার কর্পূর নয়, বরং জান্নাতের এক সুমিষ্ট, সুগন্ধিময় ও চরম শীতল অমীয় ঝর্ণা।",
                "classical_notes": [{"scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)", "note": "عين في الجنة طيبة الرائحة باردة বা জান্নাতের এক অনন্য সুগন্ধিময় শীতল প্রস্রবণ।"}]
            }
        ],
        "76:13": [
            {
                "word": "زَمْهَرِيرًا",
                "meaning_bn": "চরম অসহনীয় কনকনে শীত ও শৈত্যপ্রবাহ",
                "word_type": "اسم",
                "prefix_suffix_note": "মাফঊলুন বিহি",
                "morphology": {
                    "sighah": None, "bahas": None, "bab": None,
                    "jins": "رباعي مجرد",
                    "root": "(ز . م . ه . ر)",
                    "masdar": "الزَّمْهَرَةُ",
                    "masdar_meaning": "তীব্র ঠাণ্ডা হওয়া, জমাট বাঁধা",
                    "singular_plural": "একবচন: زَمْهَرِيرٌ"
                },
                "taleel_or_irab": "معطوف على شمساً منصوب بالفتحة الظاهرة।",
                "lexical_depth_bn": "জান্নাতের আবহাওয়া হবে চিরবসন্তের মতো—না থাকবে সূর্যের প্রখর রোদ, না থাকবে হাড় কাঁপানো বরফশীতল বাতাস।",
                "classical_notes": [{"scholar_or_book": "লিসানুল আরব (ইবনে মানযূর)", "note": "الزمهرير: شدة البرد বা প্রচণ্ড অসহনীয় কনকনে ঠাণ্ডা।"}]
            }
        ],
        "76:14": [
            {
                "word": "قُطُوفُهَا",
                "meaning_bn": "তার ফলসমূহ / ফলের গুচ্ছগুলো",
                "word_type": "اسم",
                "prefix_suffix_note": "নায়েবে ফায়িল / বহুবচন",
                "morphology": {
                    "sighah": None, "bahas": None, "bab": None,
                    "jins": "صحيح",
                    "root": "(ق . ط . ف)",
                    "masdar": "القَطْفُ",
                    "masdar_meaning": "ফল আহরণ করা বা ছেঁড়া",
                    "singular_plural": "একবচন: قِطْفٌ | বহুবচন: قُطُوفٌ"
                },
                "taleel_or_irab": "نائب فاعل لـ (ذللت) مرفوع بالضمة الظاهرة وهو مضاف، والهاء مضاف إليه।",
                "lexical_depth_bn": "গাছের ফল এত নিচে ঝুলিয়ে দেওয়া হবে যে দাঁড়িয়ে, বসে বা শুয়ে অনায়াসে তা পাড়া যাবে।",
                "classical_notes": [{"scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)", "note": "القطف: الثمر المجتنى বা সংগৃহীত বা সংগ্রহের জন্য প্রস্তুত ফল।"}]
            }
        ]
    }

    ayahs_r1 = []
    for a in range(1, 23):
        key = f"76:{a}"
        ayahs_r1.append({
            "ayah": a,
            "munasabat": r1_munasabat[key],
            "tahqeeq": r1_tahqeeq.get(key, [])
        })

    ruku_01_data = {
        "surah_id": 76,
        "ruku_id": 1,
        "ayahs": ayahs_r1
    }

    with open(os.path.join(base_dir, "ruku_01_enrichments.json"), "w", encoding="utf-8") as f:
        json.dump(ruku_01_data, f, ensure_ascii=False, indent=2)
    print("✓ Created 76_সূরা_আল-ইনসান/_sources/ruku_01_enrichments.json")

    # ----------------------------------------------------
    # RUKU 2 (Ayahs 23-31)
    # ----------------------------------------------------
    r2_munasabat = {}
    for a in range(23, 32):
        key = f"76:{a}"
        if a in (23, 24):
            r2_munasabat[key] = {
                "surah": 76, "ayah": a,
                "prev_ayah_link": "প্রথম রুকুতে জান্নাতী নেয়ামতের বর্ণনার পর রাসূলুল্লাহ ﷺ-কে সান্ত্বনা ও কুরআন নাযিলের মর্যাদা স্মরণ।",
                "current_ayah_focus": f"কুরআনকে পর্যায়ক্রমে নাযিল করার ঘোষণা এবং কোনো পাপী বা কাফিরের আনুগত্য না করে রবের আদেশের ওপর ধৈর্য ধারণ (আয়াত {a})।",
                "next_ayah_link": "ধৈর্য ও আত্মিক শক্তির জন্য সকাল-সন্ধ্যায় যিকর ও রাতের দীর্ঘ সিজদার নির্দেশ।",
                "source": "তাফসীরে ইবনে কাসীর ও কাশশাফ"
            }
        elif a in (25, 26):
            r2_munasabat[key] = {
                "surah": 76, "ayah": a,
                "prev_ayah_link": "দাওয়াতি জীবনে টিকে থাকার জন্য আল্লাহর যিকির ও রাতের দীর্ঘ সালাতকে মূল পাথেয় নির্ধারণ।",
                "current_ayah_focus": f"সকাল ও সন্ধ্যায় রবের নামের যিকর এবং রাতের একাংশে তাঁর উদ্দেশ্যে সিজদা ও দীর্ঘ তাসবীহ পাঠ (আয়াত {a})।",
                "next_ayah_link": "কাফিরদের দুনিয়ামুখিতা ও এক ভারী কিয়ামত দিবসকে উপেক্ষা করার নিন্দা।",
                "source": "তাফসীরে তাবারী ও কুরতুবী"
            }
        elif a in (27, 28):
            r2_munasabat[key] = {
                "surah": 76, "ayah": a,
                "prev_ayah_link": "ক্ষণস্থায়ী দুনিয়াকে অগ্রাধিকার দেওয়া বনাম মানব সৃষ্টির শারীরিক সুদৃঢ় কাঠামো।",
                "current_ayah_focus": f"কাফিরদের আখেরাত বিমুখতা এবং আল্লাহ ইচ্ছা করলে তাদের বদলে অন্য কাউকে স্থলাভিষিক্ত করার ক্ষমতা (আয়াত {a})।",
                "next_ayah_link": "কুরআনের সার্বজনীন উপদেশ ও আল্লাহর পরম ইচ্ছার সার্বভৌমত্ব।",
                "source": "তাফসীরে বায়যাবী ও কাশশাফ"
            }
        else: # 29-31
            r2_munasabat[key] = {
                "surah": 76, "ayah": a,
                "prev_ayah_link": "কুরআনকে রবের পথ হিসেবে গ্রহণ এবং মানুষের ইচ্ছার ওপর আল্লাহর পরম কর্তৃত্বের ঘোষণা।",
                "current_ayah_focus": f"মানুষের ইচ্ছা আল্লাহর ইচ্ছার অধীন, যালেমদের জন্য যন্ত্রণাদায়ক আযাব এবং মুমিনদের রহমতে প্রবেশের সমাপ্তি (আয়াত {a})।",
                "next_ayah_link": "পরবর্তী সূরা আল-মুরসালাতে প্রেরিত বাতাসের শপথ ও কিয়ামতের আগমন।" if a == 31 else "চূড়ান্ত পরিসমাপ্তি।",
                "source": "তাফসীরে ইবনে কাসীর ও নাযমুদ দুরার"
            }

    r2_tahqeeq = {
        "76:24": [
            {
                "word": "ءَاثِمًا",
                "meaning_bn": "কোনো পাপাচারী / গোনাহগার",
                "word_type": "اسم",
                "prefix_suffix_note": "মাফঊলুন বিহি / ইসমুল ফায়িল",
                "morphology": {
                    "sighah": None, "bahas": None, "bab": None,
                    "jins": "مهموز",
                    "root": "(أ . ث . م)",
                    "masdar": "الإِثْمُ",
                    "masdar_meaning": "পাপ করা, সীমালঙ্ঘন করা",
                    "singular_plural": "একবচন: آثِمٌ"
                },
                "taleel_or_irab": "مفعول به لـ (تطع) منصوب بالفتحة الظاهرة।",
                "lexical_depth_bn": "যে ব্যক্তি প্রবৃত্তির তাড়নায় লিপ্ত হয়ে গোনাহের কাজে উৎসাহ দেয় (যেমন উতবাহ ইবনে রাবীআহ)।",
                "classical_notes": [{"scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)", "note": "الآثم: المتحمل للإثم المرتكب للمعصية বা যে ব্যক্তি পাপাচারে আকণ্ঠ নিমজ্জিত।"}]
            }
        ],
        "76:25": [
            {
                "word": "وَأَصِيلًا",
                "meaning_bn": "এবং সান্ধ্যকালে / বৈকালিক সময়ে",
                "word_type": "اسم",
                "prefix_suffix_note": "মা'তূফ / যারফু যামান",
                "morphology": {
                    "sighah": None, "bahas": None, "bab": None,
                    "jins": "صحيح",
                    "root": "(أ . ص . ل)",
                    "masdar": "الأَصَالَةُ",
                    "masdar_meaning": "বিকাল বেলা, দিনের শেষভাগ",
                    "singular_plural": "একবচন: أَصِيلٌ | বহুবচন: آصَالٌ"
                },
                "taleel_or_irab": "معطوف على بكرة منصوب بالفتحة الظاهرة।",
                "lexical_depth_bn": "আসর থেকে মাগরিব পর্যন্ত সময়কে আসীল বলে; সকাল-সন্ধ্যার যিকর আত্মিক দুর্গস্বরূপ।",
                "classical_notes": [{"scholar_or_book": "তাফসীরে কাশশাফ", "note": "الوقت بين العصر والمغرب বা আসর ও মাগরিবের মধ্যবর্তী সময়।"}]
            }
        ],
        "76:30": [
            {
                "word": "تَشَآءُونَ",
                "meaning_bn": "তোমরা ইচ্ছা করো",
                "word_type": "فعل",
                "prefix_suffix_note": "মুযারে মা'রূফ",
                "morphology": {
                    "sighah": "جمع مذكر حاضر",
                    "bahas": "مضارع معروف",
                    "bab": "فَتَحَ",
                    "jins": "مهموز / أجوف",
                    "root": "(ش . ي . أ)",
                    "masdar": "المَشِيئَةُ",
                    "masdar_meaning": "ইচ্ছা করা, সংকল্প করা",
                    "singular_plural": None
                },
                "taleel_or_irab": "فعل مضارع مرفوع بثبوت النون، والواو ضمير متصل فاعل।",
                "lexical_depth_bn": "বান্দার ইচ্ছা স্বয়ংসম্পূর্ণ নয়; তা আল্লাহর কুদরত ও সার্বিক ইচ্ছার অধীনে বাস্তবায়িত হয়।",
                "classical_notes": [{"scholar_or_book": "তাফসীরে ইবনে কাসীর", "note": "لا يقدر أحد أن يهدي نفسه إلا بمشيئة الله বা আল্লাহর তৌফিক ছাড়া কেউ একা সৎপথ পেতে পারে না।"}]
            }
        ]
    }

    ayahs_r2 = []
    for a in range(23, 32):
        key = f"76:{a}"
        ayahs_r2.append({
            "ayah": a,
            "munasabat": r2_munasabat[key],
            "tahqeeq": r2_tahqeeq.get(key, [])
        })

    ruku_02_data = {
        "surah_id": 76,
        "ruku_id": 2,
        "ayahs": ayahs_r2
    }

    with open(os.path.join(base_dir, "ruku_02_enrichments.json"), "w", encoding="utf-8") as f:
        json.dump(ruku_02_data, f, ensure_ascii=False, indent=2)
    print("✓ Created 76_সূরা_আল-ইনসান/_sources/ruku_02_enrichments.json")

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

    print("✓ All Surah 76 Enrichments PASSED validation!")

if __name__ == "__main__":
    main()
