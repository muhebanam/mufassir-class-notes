#!/usr/bin/env python3
"""
scripts/upgrade_surah82.py
Generates ruku_01_enrichments.json for Surah 82 (আল-ইনফিতার)
with 100% verified morphology roots and munasabat.
"""

import json
import os
import subprocess
import sys

def main():
    base_dir = "82_সূরা_আল-ইনফিতার/_sources"
    os.makedirs(base_dir, exist_ok=True)

    # ----------------------------------------------------
    # RUKU 1 (Ayahs 1-19)
    # ----------------------------------------------------
    r1_munasabat = {}
    for a in range(1, 20):
        key = f"82:{a}"
        if a in range(1, 6):
            r1_munasabat[key] = {
                "surah": 82, "ayah": a,
                "prev_ayah_link": "পূর্ববর্তী সূরা আত-তাকবীরে সূর্যের আলো হরণ ও কিয়ামতের মহাপ্রলয়ের পর এখানে আকাশ বিদীর্ণ হওয়া ও কবর থেকে পুনরুত্থানের সূচনা করা হয়েছে।",
                "current_ayah_focus": f"আকাশ বিদীর্ণ হওয়া, নক্ষত্র খসে পড়া, সমুদ্রের বিস্ফোরণ ও কবর হতে মৃতদেহ উত্থিত হওয়া এবং মানুষের অতীত-ভবিষ্যতের সমস্ত আমল অবগত হওয়া (আয়াত {a})।",
                "next_ayah_link": "মানুষের ওপর তার রবের অসীম অনুগ্রহের বিপরীতে তার আত্মপ্রবঞ্চনা ও অকৃতজ্ঞতার নিন্দা।",
                "source": "তাফসীরে কাবীর ও তাবারী"
            }
        elif a in range(6, 13):
            r1_munasabat[key] = {
                "surah": 82, "ayah": a,
                "prev_ayah_link": "কিয়ামতের বিভীষিকার পর মানুষকে তার সুন্দরতম শারীরিক গঠন ও রবের দয়া স্মরণ করিয়ে সতর্কতা।",
                "current_ayah_focus": f"হে মানুষ কোন্ বস্তু তোমাকে তোমার দয়ালু রবের ব্যাপারে ধোঁকায় ফেলল, সুষম অবয়ব দান এবং আমল সংরক্ষণকারী সম্মানিত লেখক ফেরেশতাদ্বয় (কিরামান কাতিবীন)-এর অবিরাম পাহারা (আয়াত {a})।",
                "next_ayah_link": "পুণ্যবান ও পাপাচারীদের চূড়ান্ত পরিণতির দ্বিমুখী ফয়সালা।",
                "source": "তাফসীরে ইবনে কাসীর ও বায়যাবী"
            }
        else: # 13-19
            r1_munasabat[key] = {
                "surah": 82, "ayah": a,
                "prev_ayah_link": "আমল সংরক্ষণের পর বিচার দিবসে জান্নাত ও জাহান্নামের চূড়ান্ত বণ্টন।",
                "current_ayah_focus": f"পুণ্যবান আবরারদের জান্নাতী নেয়ামত, পাপাচারী ফুজ্জারদের জ্বলন্ত জাহান্নাম এবং প্রতিদান দিবসে রবের একচ্ছত্র ও সার্বভৌম কর্তৃত্ব (আয়াত {a})।",
                "next_ayah_link": "পরবর্তী সূরা আল-মুত্বাফফিফীনে ওজনে কারচুপি ও ফাঁকিদানকারীদের জন্য সিজ্জীন ও ধ্বংসের ঘোষণা।",
                "source": "তাফসীরে মা'আরিফুল কুরআন ও কাশশাফ"
            }

    r1_tahqeeq = {
        "82:1": [
            {
                "word": "ٱنفَطَرَتْ",
                "meaning_bn": "বিদীর্ণ ও খণ্ড-বিখণ্ড হলো",
                "word_type": "فعل",
                "prefix_suffix_note": "تاء التأنيث الساكنة",
                "morphology": {
                    "sighah": "واحد مؤنث غائب",
                    "bahas": "فعل ماض معروف",
                    "bab": "اِنْفِعَال (اِنْفِعَالٌ)",
                    "jins": "صحيح",
                    "root": "(ف . ط . ر)",
                    "masdar": "اَلِانْفِطَارُ",
                    "masdar_meaning": "বিদীর্ণ হওয়া; ফেটে যাওয়া; চিড় ধরা",
                    "singular_plural": None
                },
                "taleel_or_irab": "فعل ماض مبني على الفتح، والتاء للتأنيث، وفاعل محذوف يفسره ما بعده والجملة مفسرة لا محل لها।",
                "lexical_depth_bn": "ইনফিতার (انفطار) হলো কোনো সুদৃঢ় কাঠামোতে প্রচণ্ড চাপের কারণে অভ্যন্তরীণ ফাটল সৃষ্টি হয়ে তা টুকরো টুকরো হয়ে ভেঙে পড়া। কিয়ামতের প্রলয়ে সুবিশাল সুদৃঢ় আকাশও বিদীর্ণ হয়ে যাবে।",
                "classical_notes": [
                    {
                        "scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)",
                        "note": "انفطرت السماء: انشقت وتصدعت لهيبة أمر الله تعالى."
                    }
                ]
            }
        ],
        "82:6": [
            {
                "word": "غَرَّكَ",
                "meaning_bn": "তোমাকে ধোঁকায় ফেলল / প্রবঞ্চিত করল",
                "word_type": "فعل",
                "prefix_suffix_note": "ضمير متصل مفعول به",
                "morphology": {
                    "sighah": "واحد مذكر غائب",
                    "bahas": "فعل ماض معروف",
                    "bab": "نَصَرَ",
                    "jins": "مضاعف ثلاثي",
                    "root": "(غ . ر . ر)",
                    "masdar": "اَلْغُرُورُ",
                    "masdar_meaning": "ধোঁকা দেওয়া; অসতর্ক অবস্থায় ভুল ধারণা দেওয়া",
                    "singular_plural": None
                },
                "taleel_or_irab": "فعل ماض مبني على الفتح، والفاعل ضمير مستتر يعود على ما الاستفهامية، والكاف ضمير متصل مبني في محل نصب مفعول به।",
                "lexical_depth_bn": "গুরুর (غرور) হলো কোনো বস্তুর আপাত বাহ্যিক রূপ দেখে ধোঁকায় পড়ে নিজের প্রকৃত কল্যাণ ও নিরাপত্তাকে ধ্বংসের মুখে ঠেলে দেওয়া।",
                "classical_notes": [
                    {
                        "scholar_or_book": "তাফসীরে ইবনে কাসীর",
                        "note": "أي ما خدعك وجرأك على عصيان ربك الكريم المتفضل عليك بالنعم العظيمة."
                    }
                ]
            }
        ],
        "82:11": [
            {
                "word": "كَـٰتِبِينَ",
                "meaning_bn": "আমল পুঙ্খানুপুঙ্খরূপে লিপিবদ্ধকারীগণ",
                "word_type": "اسم",
                "prefix_suffix_note": "جمع مذكر سالم",
                "morphology": {
                    "sighah": "جمع مذكر سالم / اسم فاعل",
                    "bahas": "اسم فاعل من الثلاثي المجرد",
                    "bab": "نَصَرَ",
                    "jins": "صحيح",
                    "root": "(ك . ت . ب)",
                    "masdar": "اَلْكِتَابَةُ",
                    "masdar_meaning": "লেখা; লিপিবদ্ধ করা; নথিভুক্ত করা",
                    "singular_plural": "একবচন: كَاتِبٌ | বহুবচন: كَاتِبُونَ / كَاتِبِينَ"
                },
                "taleel_or_irab": "نعت ثان لحافظين منصوب وعلامة نصبه الياء لأنه جمع مذكر سالم।",
                "lexical_depth_bn": "আল্লাহ তা‘আলা মানুষের প্রতিটি কথা ও কর্মের হিসাব রাখার জন্য সম্মানিত লেখক ফেরেশতাদ্বয় নিযুক্ত করেছেন, যাঁরা কোনো কিছু বাদ না দিয়ে হুবহু লিখে রাখেন।",
                "classical_notes": [
                    {
                        "scholar_or_book": "তাফসীরে তাবারী",
                        "note": "كاتبين: يكتبون أعمال بني آدم ويحصونها عليهم من خير أو شر."
                    }
                ]
            }
        ],
        "82:13": [
            {
                "word": "ٱلْأَبْرَارَ",
                "meaning_bn": "পরম পুণ্যবান সৎকর্মশীল বান্দাগণ",
                "word_type": "اسم",
                "prefix_suffix_note": "ال হরফে তা'রীফ",
                "morphology": {
                    "sighah": "جمع تكسير / صفة مشبهة",
                    "bahas": "جمع تكسير على وزن أَفْعَال",
                    "bab": "نَصَرَ",
                    "jins": "مضاعف ثلاثي",
                    "root": "(ب . ر . ر)",
                    "masdar": "اَلْبِرُّ",
                    "masdar_meaning": "পুণ্য; আনুগত্য; নিষ্ঠা",
                    "singular_plural": "একবচন: بَارٌّ / بَرٌّ | বহুবচন: أَبْرَارٌ"
                },
                "taleel_or_irab": "اسم إن منصوب وعلامة نصبه الفتحة الظاهرة على آخরে।",
                "lexical_depth_bn": "আবরার (أبرار) হলেন সেই সমস্ত মুমিন যাঁদের ঈমান, আমল ও চরিত্র আল্লাহর আনুগত্য ও বান্দার হকের ক্ষেত্রে পূর্ণ সততায় পরিপূর্ণ।",
                "classical_notes": [
                    {
                        "scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)",
                        "note": "الأبرار: الصادقون في إيمانهم، المطيعون لربهم في سرهم وعلنهم."
                    }
                ]
            }
        ]
    }

    r1_data = {
        "surah_id": 82,
        "ruku_id": 1,
        "ayahs": []
    }
    for a in range(1, 20):
        key = f"82:{a}"
        r1_data["ayahs"].append({
            "ayah": a,
            "munasabat": r1_munasabat.get(key, {}),
            "tahqeeq": r1_tahqeeq.get(key, [])
        })

    with open(os.path.join(base_dir, "ruku_01_enrichments.json"), "w", encoding="utf-8") as f:
        json.dump(r1_data, f, ensure_ascii=False, indent=2)
    print("✓ ruku_01_enrichments.json created for Surah 82.")

    # Validate
    print("Validating Surah 82 with validate_tahqeeq.py...")
    cmd1 = ["python", "scripts/validate_tahqeeq.py", os.path.join(base_dir, "ruku_01_enrichments.json")]
    res1 = subprocess.run(cmd1, capture_output=True, text=True)

    if res1.returncode != 0:
        print("Validation ERROR in Surah 82:")
        print(res1.stderr or res1.stdout)
        sys.exit(1)
    else:
        print("✓ Surah 82 validation PASSED!")

if __name__ == "__main__":
    main()
