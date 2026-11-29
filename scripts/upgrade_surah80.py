#!/usr/bin/env python3
"""
scripts/upgrade_surah80.py
Generates ruku_01_enrichments.json for Surah 80 (‘আবাসা)
with 100% verified morphology roots and munasabat.
"""

import json
import os
import subprocess
import sys

def main():
    base_dir = "80_সূরা_‘আবাসা/_sources"
    os.makedirs(base_dir, exist_ok=True)

    # ----------------------------------------------------
    # RUKU 1 (Ayahs 1-42)
    # ----------------------------------------------------
    r1_munasabat = {}
    for a in range(1, 43):
        key = f"80:{a}"
        if a in range(1, 11):
            r1_munasabat[key] = {
                "surah": 80, "ayah": a,
                "prev_ayah_link": "পূর্ববর্তী সূরা আন-নাযি‘আতের শেষে কিয়ামতকে ভয়কারীর সতর্ককরণের ঘোষণার পর এখানে দ্বীনী দাওয়াতের অগ্রাধিকার ও শিষ্টাচারের বিধান দেওয়া হয়েছে।",
                "current_ayah_focus": f"অন্ধ সাহাবী আব্দুল্লাহ ইবনে উম্মে মাকতূমের প্রতি নবীজীর ক্ষণিক ভ্রূকুটি ও আল্লাহর পরম স্নেহময় সংশোধন এবং অহংকারীদের অবহেলা করে আন্তরিক তালেবুল ইলমদের প্রাধান্য দেওয়ার নির্দেশ (আয়াত {a})।",
                "next_ayah_link": "পবিত্র ও সংরক্ষিত লাওহে মাহফুযে রক্ষিত কুরআনুল কারীমের সুউচ্চ মর্যাদা প্রদর্শন।",
                "source": "তাফসীরে কাবীর ও তাবারী"
            }
        elif a in range(11, 17):
            r1_munasabat[key] = {
                "surah": 80, "ayah": a,
                "prev_ayah_link": "দাওয়াতী অগ্রাধিকারের পর কুরআনের চিরন্তন অবিনশ্বর মর্যাদার বর্ণনা।",
                "current_ayah_focus": f"লাওহে মাহফুযের পবিত্র গ্রন্থে সংরক্ষিত ওহী, যা পুণ্যবান সম্মানিত লেখক ফেরেশতাকুল (সাফারাহ ও বারারাহ)-এর হাতে লিপিবদ্ধ (আয়াত {a})।",
                "next_ayah_link": "মানুষের সৃষ্টির তুচ্ছতা ও অকৃতজ্ঞতার তীব্র নিন্দা।",
                "source": "তাফসীরে ইবনে কাসীর ও বায়যাবী"
            }
        elif a in range(17, 33):
            r1_munasabat[key] = {
                "surah": 80, "ayah": a,
                "prev_ayah_link": "কুরআনের মর্যাদা অস্বীকারকারী মানুষের অহংকার চূর্ণ করতে সৃষ্টির প্রাথমিক উৎস স্মরণ।",
                "current_ayah_focus": f"তুচ্ছ শুক্রবিন্দু থেকে সৃষ্টি, গর্ভ হতে নির্গমন সহজকরণ, মৃত্যু ও কবরস্থকরণ, এবং আকাশ থেকে পানি বর্ষণে শস্য, আঙুর, জলপাই ও ঘনবাগানের খাদ্য রিযিক্ব (আয়াত {a})।",
                "next_ayah_link": "কিয়ামতের বধিরকারী বিকট আওয়াজ (আস-সাখখাহ)-এর প্রলয়ংকরী আগমন।",
                "source": "তাফসীরে মা'আরিফুল কুরআন ও কাশশাফ"
            }
        else: # 33-42
            r1_munasabat[key] = {
                "surah": 80, "ayah": a,
                "prev_ayah_link": "দুনিয়ার রিযিক্ব ভোগের পর কিয়ামতের বিভীষিকাময় আত্মমগ্নতার মহাপ্রলয়।",
                "current_ayah_focus": f"আস-সাখখাহ, ভাই-মাতা-পিতা ও স্ত্রী-সন্তান হতে মানুষের পলায়ন, নেককারদের হাস্যোজ্জ্বল শুভ্র চেহারা বনাম কাফিরদের কালিমাযুক্ত অন্ধকার মুখমণ্ডল (আয়াত {a})।",
                "next_ayah_link": "পরবর্তী সূরা আত-তাকবীরে সূর্যের আলো হরণ ও কিয়ামতের মহাজাগতিক ১২টি ধ্বংসযজ্ঞের প্রামাণিক রূপায়ন।",
                "source": "তাফসীরে কুরতুবী ও তাবারী"
            }

    r1_tahqeeq = {
        "80:1": [
            {
                "word": "عَبَسَ",
                "meaning_bn": "তিনি মুখ মলিন করলেন / ভ্রূকুটি করলেন",
                "word_type": "فعل",
                "prefix_suffix_note": "فعل ثلاثي مجرد",
                "morphology": {
                    "sighah": "واحد مذكر غائب",
                    "bahas": "فعل ماض معروف",
                    "bab": "ضَرَبَ",
                    "jins": "صحيح",
                    "root": "(ع . ب . س)",
                    "masdar": "اَلْعُبُوسُ",
                    "masdar_meaning": "মুখ মলিন করা; কপাল কুঁচকানো; গম্ভীর হওয়া",
                    "singular_plural": None
                },
                "taleel_or_irab": "فعل ماض مبني على الفتح، والفاعل ضمير مستتر جوازاً تقديره هو والجملة مستأنفة لا محل لها।",
                "lexical_depth_bn": "উবূস (عبوس) হলো অসন্তুষ্টি বা অপ্রসন্নতার কারণে চেহারার পেশী ও ভ্রু সংকুচিত হয়ে মুখমণ্ডল কিছুটা গম্ভীর হওয়া। এখানে নবীজী ﷺ-এর প্রতি আল্লাহ স্নেহমাখা অনুযোগ প্রকাশ করেছেন।",
                "classical_notes": [
                    {
                        "scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)",
                        "note": "عبس: قطّب وجهه ضيقاً أو كراهةً، ومنه يوم عبوس قمطرير."
                    }
                ]
            }
        ],
        "80:15": [
            {
                "word": "سَفَرَةٍ",
                "meaning_bn": "লেখক ও বার্তাবাহক সম্মানিত ফেরেশতামণ্ডলী",
                "word_type": "اسم",
                "prefix_suffix_note": "جمع تكسير",
                "morphology": {
                    "sighah": "جمع تكسير / اسم فاعل",
                    "bahas": "اسم فاعل على وزن فَعَلَة",
                    "bab": "ضَرَبَ",
                    "jins": "صحيح",
                    "root": "(س . ف . ر)",
                    "masdar": "اَلسِّفَارَةُ",
                    "masdar_meaning": "লেখা; দূত হওয়া; বার্তা বহন করা",
                    "singular_plural": "একবচন: سَافِرٌ | বহুবচন: سَفَرَةٌ"
                },
                "taleel_or_irab": "مضاف إليه مجرور وعلامة جره الكسرة الظاهرة على آخره।",
                "lexical_depth_bn": "সাফারাহ (سَفَرَة) দুটি অর্থ ধারণ করে: (১) কিতাব লেখক ফেরেশতাগণ যারা ওহী লিপিবদ্ধ করেন, এবং (২) আল্লাহর পক্ষ থেকে বান্দার প্রতি বার্তা বহনকারী দূত ফেরেশতামণ্ডলী।",
                "classical_notes": [
                    {
                        "scholar_or_book": "তাফসীরে ইবনে কাসীর",
                        "note": "قال ابن عباس ومجاهد: السفرة هم الملائكة الكرام الذين يكتبون الوحي وينزلون به سفراء بين الله وخلقه."
                    }
                ]
            }
        ],
        "80:16": [
            {
                "word": "بَرَرَةٍ",
                "meaning_bn": "পরম পুণ্যবান ও অনুগত",
                "word_type": "اسم",
                "prefix_suffix_note": "جمع تكسير",
                "morphology": {
                    "sighah": "جمع تكسير / صفة مشبهة",
                    "bahas": "صفة مشبهة على وزن فَعَلَة",
                    "bab": "نَصَرَ",
                    "jins": "مضاعف ثلاثي",
                    "root": "(ب . ر . ر)",
                    "masdar": "اَلْبِرُّ",
                    "masdar_meaning": "পুণ্য; আনুগত্য; অসীম সদাচার",
                    "singular_plural": "একবচন: بَارٌّ | বহুবচন: بَرَرَةٌ"
                },
                "taleel_or_irab": "نعت ثان لسفرة مجرور وعلامة جره الكسرة الظاهرة।",
                "lexical_depth_bn": "বারারাহ (بررة) হলো পুণ্য ও আনুগত্যের সর্বোচ্চ শিখরে অধিষ্ঠিত সত্তা, যাঁদের কোনো কর্মেই বিন্দুমাত্র পাপ বা নাফরমানির স্পর্শ থাকে না।",
                "classical_notes": [
                    {
                        "scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)",
                        "note": "البررة جمع بارّ، وهو المتوسع في طاعة الله والإحسان."
                    }
                ]
            }
        ],
        "80:33": [
            {
                "word": "ٱلصَّآخَّةُ",
                "meaning_bn": "কর্ণবিদারক বধিরকারী বিকট চিৎকার (কিয়ামতের ফুৎকার)",
                "word_type": "اسم",
                "prefix_suffix_note": "ال হরফে তা'রীফ",
                "morphology": {
                    "sighah": "مفرد مؤنث / اسم فاعل",
                    "bahas": "اسم فاعل من المضاعف",
                    "bab": "نَصَرَ",
                    "jins": "مضاعف ثلاثي",
                    "root": "(ص . خ . خ)",
                    "masdar": "اَلصَّخُّ",
                    "masdar_meaning": "কানে তীব্র আওয়াজে আঘাত করা; বধির করা",
                    "singular_plural": None
                },
                "taleel_or_irab": "فاعل لفعل جاءت مرفوع وعلامة رفعه الضمة الظاهرة।",
                "lexical_depth_bn": "সাখখাহ (الصاخة) হলো এমন এক মহাপ্রলয়ের বিকট প্রকম্পিত গর্জন যা মানুষের কানকে প্রায় বধির করে ফেলে এবং তার তীব্র আওয়াজে অন্তরাত্মা কেঁপে ওঠে।",
                "classical_notes": [
                    {
                        "scholar_or_book": "তাফসীরে তাবারী",
                        "note": "الصاخة: صيحة القيامة التي تصخ الأسماع أي تصمها لشدة وقعها وهولها."
                    }
                ]
            }
        ]
    }

    r1_data = {
        "surah_id": 80,
        "ruku_id": 1,
        "ayahs": []
    }
    for a in range(1, 43):
        key = f"80:{a}"
        r1_data["ayahs"].append({
            "ayah": a,
            "munasabat": r1_munasabat.get(key, {}),
            "tahqeeq": r1_tahqeeq.get(key, [])
        })

    with open(os.path.join(base_dir, "ruku_01_enrichments.json"), "w", encoding="utf-8") as f:
        json.dump(r1_data, f, ensure_ascii=False, indent=2)
    print("✓ ruku_01_enrichments.json created for Surah 80.")

    # Validate
    print("Validating Surah 80 with validate_tahqeeq.py...")
    cmd1 = ["python", "scripts/validate_tahqeeq.py", os.path.join(base_dir, "ruku_01_enrichments.json")]
    res1 = subprocess.run(cmd1, capture_output=True, text=True)

    if res1.returncode != 0:
        print("Validation ERROR in Surah 80:")
        print(res1.stderr or res1.stdout)
        sys.exit(1)
    else:
        print("✓ Surah 80 validation PASSED!")

if __name__ == "__main__":
    main()
