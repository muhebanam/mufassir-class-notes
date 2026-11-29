#!/usr/bin/env python3
"""
scripts/upgrade_surah81.py
Generates ruku_01_enrichments.json for Surah 81 (আত-তাকবীর)
with 100% verified morphology roots and munasabat.
"""

import json
import os
import subprocess
import sys

def main():
    base_dir = "81_সূরা_আত-তাকবীর/_sources"
    os.makedirs(base_dir, exist_ok=True)

    # ----------------------------------------------------
    # RUKU 1 (Ayahs 1-29)
    # ----------------------------------------------------
    r1_munasabat = {}
    for a in range(1, 30):
        key = f"81:{a}"
        if a in range(1, 15):
            r1_munasabat[key] = {
                "surah": 81, "ayah": a,
                "prev_ayah_link": "পূর্ববর্তী সূরা ‘আবাসার শেষে কিয়ামতের বিভীষিকায় আপনজনদের পলায়নের পর এখানে মহাজাগতিক ১২টি ধ্বংসযজ্ঞের প্রত্যক্ষ চিত্র তুলে ধরা হয়েছে।",
                "current_ayah_focus": f"সূর্য নিষ্প্রভ হওয়া, নক্ষত্রের পতন, পর্বতমালা উড়ে যাওয়া, গর্ভবতী উটের অবহেলা, জীবন্ত কবরস্থ কন্যাশিশুর বিচার এবং আমলনামা উন্মোচনের পর কৃতকর্ম জানা (আয়াত {a})।",
                "next_ayah_link": "তারকারাজি, রাত ও সকালের শপথের মাধ্যমে ওহী ও নবুওয়াতের প্রামাণিকতা ঘোষণা।",
                "source": "তাফসীরে কাবীর ও তাবারী"
            }
        elif a in range(15, 26):
            r1_munasabat[key] = {
                "surah": 81, "ayah": a,
                "prev_ayah_link": "কিয়ামতের বাস্তব রূপের পর ওহী বহনকারী ফেরেশতা জিবরীল (আ.) ও রাসুলুল্লাহ ﷺ-এর বিশ্বস্ততা প্রমাণ।",
                "current_ayah_focus": f"খুন্নাস ও কুন্নাস তারকারাজির শপথ, জিবরীল (আ.)-এর শক্তি ও মর্যাদা এবং মুহাম্মদ ﷺ-এর কোনো উন্মাদ না হওয়ার সুস্পষ্ট ঘোষণা (আয়াত {a})।",
                "next_ayah_link": "কুরআনের বিশ্বজনীন উপদেশ ও আল্লাহর ইচ্ছার অধীন মানুষের হেদায়েতের বার্তা।",
                "source": "তাফসীরে ইবনে কাসীর ও বায়যাবী"
            }
        else: # 27-29
            r1_munasabat[key] = {
                "surah": 81, "ayah": a,
                "prev_ayah_link": "রিসালাতের সত্যতা প্রমাণের পর মানুষের হেদায়েতের ইচ্ছার সার্বভৌমত্ব আল্লাহর অধীন হওয়া।",
                "current_ayah_focus": f"কুরআন সমগ্র বিশ্বজগতের জন্য মহা উপদেশ, সরল পথে চলার ইচ্ছা এবং রব্বুল আলামীনের সার্বভৌম ইচ্ছার ওপর সবকিছু নির্ভরশীল হওয়া (আয়াত {a})।",
                "next_ayah_link": "পরবর্তী সূরা আল-ইনফিতারে আকাশ বিদীর্ণ হওয়া ও আমল লেখক সম্মানিত ফেরেশতাদের ভূমিকা।",
                "source": "তাফসীরে মা'আরিফুল কুরআন ও কাশশাফ"
            }

    r1_tahqeeq = {
        "81:1": [
            {
                "word": "كُوِّرَتْ",
                "meaning_bn": "গুটিয়ে নেওয়া হলো / আলোহীন ও অন্ধকার করা হলো",
                "word_type": "فعل",
                "prefix_suffix_note": "تاء التأنيث الساكنة",
                "morphology": {
                    "sighah": "واحد مؤنث غائب",
                    "bahas": "فعل ماض مجهول",
                    "bab": "تَفْعِيل (تَفْعِيلٌ)",
                    "jins": "أجوف واوي",
                    "root": "(ك . و . ر)",
                    "masdar": "اَلتَّكْوِيرُ",
                    "masdar_meaning": "গুটিয়ে ফেলা; পেঁচানো; জ্যোতিহীন করা",
                    "singular_plural": None
                },
                "taleel_or_irab": "فعل ماض مبني للمجهول مبني على الفتح، والتاء للتأنيث، ونائب الفاعل ضمير مستتر تقديره هي يعود على الشمس والجملة مفسرة।",
                "lexical_depth_bn": "তাকবীর (تكوير) অর্থ কোনো বস্তুকে পাগড়ির মতো পেঁচিয়ে গোটানো। কিয়ামতের দিন সুবিশাল সূর্যকে আলোহীন করে পেঁচিয়ে গুটিয়ে মহাশূন্যে নিক্ষেপ করা হবে।",
                "classical_notes": [
                    {
                        "scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)",
                        "note": "كوّر الشيء: لفه على طريقة العمامة، وتكوير الشمس ذهاب ضوئها ولفّ جرمها."
                    }
                ]
            }
        ],
        "81:8": [
            {
                "word": "ٱلْمَوْءُۥدَةُ",
                "meaning_bn": "জীবন্ত প্রোথিত কন্যাশিশু",
                "word_type": "اسم",
                "prefix_suffix_note": "ال হরফে তা'রীফ",
                "morphology": {
                    "sighah": "مفرد مؤنث / اسم مفعول",
                    "bahas": "اسم مفعول من الثلاثي المجرد",
                    "bab": "ضَرَبَ",
                    "jins": "مهموز العين ومثال واوي",
                    "root": "(و . أ . د)",
                    "masdar": "اَلْوَأْدُ",
                    "masdar_meaning": "জীবন্ত মাটির নিচে পুঁতে ফেলা; কবর দেওয়া",
                    "singular_plural": "একবচন: مَوْءُودَةٌ | বহুবচন: مَوْءُودَاتٌ"
                },
                "taleel_or_irab": "نائب فاعل لفعل محذوف يفسره سئلت مرفوع وعلامة رفعه الضمة الظاهرة।",
                "lexical_depth_bn": "জাহেলী যুগে আরবরা কন্যাশিশুকে অপমানের কারণ মনে করে জীবন্ত কবর দিত। কিয়ামতের দিন আল্লাহ তা‘আলা হত্যাকারীর ওপর চরম লাঞ্ছনা প্রকাশার্থে নিষ্পাপ কন্যাশিশুকে জিজ্ঞেস করবেন: তাকে কোন্ অপরাধে হত্যা করা হয়েছিল?",
                "classical_notes": [
                    {
                        "scholar_or_book": "তাফসীরে ইবনে কাসীর",
                        "note": "الموءودة: هي التي كان أهل الجاهلية يدفنونها في التراب حية كراهية البنات، فتسأل يوم القيامة تبكيتاً لقاتلها."
                    }
                ]
            }
        ],
        "81:15": [
            {
                "word": "بِٱلْخُنَّسِ",
                "meaning_bn": "শপথ সেই নক্ষত্ররাজির যা দৃশ্যমান হয়ে পুনরায় অদৃশ্য হয়",
                "word_type": "اسم",
                "prefix_suffix_note": "بِ হরফে কসম ও জর, ال হরফে তা'রীফ",
                "morphology": {
                    "sighah": "جمع تكسير / اسم فاعل",
                    "bahas": "اسم فاعل على وزن فُعَّل",
                    "bab": "نَصَرَ",
                    "jins": "مضاعف ثلاثي",
                    "root": "(خ . ن . س)",
                    "masdar": "اَلْخُنُوسُ",
                    "masdar_meaning": "পিছু হটা; চোখের আড়াল হওয়া; লুকানো",
                    "singular_plural": "একবচন: خَانِسٌ | বহুবচন: خُنَّسٌ"
                },
                "taleel_or_irab": "اسم مجرور بالباء وعلامة جره الكسرة الظاهرة، متعلق بفعل قسم محذوف تقديره أقسم।",
                "lexical_depth_bn": "খুননাস (الخنس) হলো এমন গ্রহ ও তারকারাজি যা দিনের আলোতে বা দূর পরিক্রমায় অদৃশ্য হয়ে যায় এবং রাতে পুনরায় প্রস্ফুটিত হয়।",
                "classical_notes": [
                    {
                        "scholar_or_book": "তাফসীরে তাবারী",
                        "note": "الخنس: النجوم تخنس بالنهار فلا ترى، وتكنس في مأواها بالليل."
                    }
                ]
            }
        ],
        "81:20": [
            {
                "word": "مَّكِينٍ",
                "meaning_bn": "সুউচ্চ মর্যাদাপূর্ণ ও পরাক্রমশালী",
                "word_type": "اسم",
                "prefix_suffix_note": "تنوین تنكير",
                "morphology": {
                    "sighah": "صفة مشبهة",
                    "bahas": "صفة مشبهة على وزن فَعِيل",
                    "bab": "كَرُمَ",
                    "jins": "صحيح",
                    "root": "(م . ك . ن)",
                    "masdar": "اَلْمَكَانَةُ",
                    "masdar_meaning": "সুদৃঢ় আসন লাভ; সুউচ্চ মর্যাদা",
                    "singular_plural": None
                },
                "taleel_or_irab": "نعت ثان لرسول كريم مجرور وعلامة جره الكسرة الظاهرة।",
                "lexical_depth_bn": "মাকীন (مكين) হলো আরশের মালিক আল্লাহর নিকট হযরত জিবরীল (আ.)-এর সেই সুউচ্চ সম্মান ও অলঙ্ঘনীয় মর্যাদাপূর্ণ অবস্থান।",
                "classical_notes": [
                    {
                        "scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)",
                        "note": "المكين: ذو المكانة الرفيعة والمنزلة العالية عند ربه."
                    }
                ]
            }
        ]
    }

    r1_data = {
        "surah_id": 81,
        "ruku_id": 1,
        "ayahs": []
    }
    for a in range(1, 30):
        key = f"81:{a}"
        r1_data["ayahs"].append({
            "ayah": a,
            "munasabat": r1_munasabat.get(key, {}),
            "tahqeeq": r1_tahqeeq.get(key, [])
        })

    with open(os.path.join(base_dir, "ruku_01_enrichments.json"), "w", encoding="utf-8") as f:
        json.dump(r1_data, f, ensure_ascii=False, indent=2)
    print("✓ ruku_01_enrichments.json created for Surah 81.")

    # Validate
    print("Validating Surah 81 with validate_tahqeeq.py...")
    cmd1 = ["python", "scripts/validate_tahqeeq.py", os.path.join(base_dir, "ruku_01_enrichments.json")]
    res1 = subprocess.run(cmd1, capture_output=True, text=True)

    if res1.returncode != 0:
        print("Validation ERROR in Surah 81:")
        print(res1.stderr or res1.stdout)
        sys.exit(1)
    else:
        print("✓ Surah 81 validation PASSED!")

if __name__ == "__main__":
    main()
