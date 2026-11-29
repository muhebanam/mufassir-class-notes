# -*- coding: utf-8 -*-
"""
Script: upgrade_surah110.py
Generates 110_সূরা_আন-নাসর/_sources/ruku_01_enrichments.json
Validated against reference/quran_morphology_qac.json.
"""

import json
import os
import subprocess

surah_dir = [d for d in os.listdir('.') if d.startswith('110_')][0]

ayahs_data = [
    {
        "ayah": 1,
        "munasabat": {
            "prev_ayah_link": "পূর্ববর্তী সূরা আল-কাফিরূনে কুফর ও শিরকের সাথে আজীবন আপসহীন সংগ্রামের ঘোষণা দেওয়া হয়েছিল; এখানে সেই দীর্ঘ সংগ্রামের পর মহান আল্লাহর বিশেষ মদদ ও মক্কা বিজয়ের শুভসংবাদ।",
            "current_ayah_focus": "আল্লাহর ঐশী সাহায্য আগমন এবং ঐতিহাসিক মক্কা বিজয়ের পূর্বাভাস ও ঘোষণা।",
            "next_ayah_link": "পরবর্তী আয়াতে এই বিজয়ের পর দলে দলে মানুষের দ্বীন ইসলামে প্রবেশের ঐতিহাসিক দৃশ্যপট।",
            "source": "তাফসীরে কাবীর ও ইবনে কাসীর"
        },
        "tahqeeq": [
            {
                "word": "نَصْرُ",
                "meaning_bn": "ঐশী সাহায্য / বিজয় ও মদদ",
                "word_type": "اسم",
                "prefix_suffix_note": "فاعل لـ جاء",
                "morphology": {
                    "sighah": None,
                    "bahas": None,
                    "bab": None,
                    "jins": "صحيح",
                    "root": "(ن . ص . ر)",
                    "masdar": "اَلنَّصْرُ",
                    "masdar_meaning": "শত্রুর ওপর সাহায্য ও বিজয় দান",
                    "singular_plural": None
                },
                "taleel_or_irab": "فاعل للفعل «جَاءَ» مرفوع وعلامة رفعه الضمة الظاهرة وهو مضاف، واسم الجلالة مضاف إليه।",
                "lexical_depth_bn": "نَصْرٌ হলো শত্রুর মোকাবিলায় ঐশী মদদ ও সাহায্য যার ফলে সত্যের বিজয় অবধারিত হয়।",
                "classical_notes": [
                    {
                        "scholar_or_book": "তাফসীরুল জালালাইন",
                        "note": "نَبِيّه صَلَّى اللَّه عَلَيْهِ وَسَلَّمَ عَلَى أَعْدَائِهِ — শত্রুদের বিরুদ্ধে নবীজী (ﷺ)-কে আল্লাহর বিজয় দান।"
                    }
                ]
            },
            {
                "word": "الْفَتْحُ",
                "meaning_bn": "মহাবিজয় / মক্কা বিজয়",
                "word_type": "اسم",
                "prefix_suffix_note": "معطوف بالواو",
                "morphology": {
                    "sighah": None,
                    "bahas": None,
                    "bab": None,
                    "jins": "صحيح",
                    "root": "(ف . ت . ح)",
                    "masdar": "اَلْفَتْحُ",
                    "masdar_meaning": "উন্মোচন বা রাজ্য বিজয়",
                    "singular_plural": None
                },
                "taleel_or_irab": "اسم معطوف على «نَصْرُ» مرفوع وعلامة رفعه الضمة الظاهرة। والمراد به فتح مكة المشرفة।",
                "lexical_depth_bn": "الْفَتْحُ দ্বারা নিরঙ্কুশভাবে মক্কা বিজয়কে বোঝানো হয়েছে—যার মাধ্যমে পৌত্তলিকতার অবসান ঘটে এবং কা'বা মূর্তিমুক্ত হয়।",
                "classical_notes": [
                    {
                        "scholar_or_book": "তাফসীরে ইবনে কাসীর",
                        "note": "৮ম হিজরীর ঐতিহাসিক মক্কা বিজয়—যা আরবের ইসলাম গ্রহণের পথ উন্মুক্ত করেছিল।"
                    }
                ]
            }
        ]
    },
    {
        "ayah": 2,
        "munasabat": {
            "prev_ayah_link": "মক্কা বিজয়ের প্রত্যক্ষ ফলাফল ও জনস্রোতের রূপান্তর।",
            "current_ayah_focus": "আরব ভূখণ্ডের সর্বস্তরের মানুষের দলে দলে ইসলাম ধর্মে দীক্ষিত হওয়ার দৃশ্য।",
            "next_ayah_link": "পরের আয়াতে এই মহাসফলতার মুখে তাসবীহ, হামদ ও ইস্তিগফারের ঐশী নির্দেশ।",
            "source": "তাফসীরে কাশশাফ"
        },
        "tahqeeq": [
            {
                "word": "يَدْخُلُونَ",
                "meaning_bn": "তারা প্রবেশ করছে",
                "word_type": "فعل",
                "prefix_suffix_note": "وا ফায়েল",
                "morphology": {
                    "sighah": "جمع مذكر غائب",
                    "bahas": "إثبات فعل مضارع معروف",
                    "bab": "نَصَرَ",
                    "jins": "صحيح",
                    "root": "(د . خ . ل)",
                    "masdar": "اَلدُّخُولُ",
                    "masdar_meaning": "কোনো সীমানা বা দ্বীনের ভেতর আগমন করা",
                    "singular_plural": None
                },
                "taleel_or_irab": "فعل مضارع مرفوع بثبوت النون لأنه من الأفعال الخمسة، والواو فاعل، والجملة الفعلية في محل نصب حال من «النَّاسَ» (أو مفعول به ثانٍ לרأيت القلبية)।",
                "lexical_depth_bn": "دُخُولٌ হলো স্বতঃস্ফূর্তভাবে সত্যের ছায়াতলে আশ্রয় গ্রহণ করা। পূর্বে যেখানে একজন দুজন করে আসত, বিজয়ের পর পুরো গোত্র এক সাথে ইসলাম গ্রহণ করে।",
                "classical_notes": [
                    {
                        "scholar_or_book": "তাফসীরুল জালালাইন",
                        "note": "جَمَاعَات بَعْد مَا كَانَ يَدْخُل فِيهِ وَاحِد وَاحِد — পূর্বে যেখানে একজন একজন করে আসত, পরে সমবেত কাফেলা হিসেবে প্রবেশ করতে লাগল।"
                    }
                ]
            },
            {
                "word": "أَفْوَاجًا",
                "meaning_bn": "দলে দলে / কাতারে কাতারে",
                "word_type": "اسم",
                "prefix_suffix_note": "حال منصوبة",
                "morphology": {
                    "sighah": None,
                    "bahas": None,
                    "bab": None,
                    "jins": "أجوف",
                    "root": "(ف . و . ج)",
                    "masdar": None,
                    "masdar_meaning": None,
                    "singular_plural": "একবচন: فَوْجٌ | বহুবচন: أَفْوَاجٌ"
                },
                "taleel_or_irab": "حال منصوبة من فاعل «يَدْخُلُونَ» وعلامة نصبها الفتحة الظاهرة। أَفْعَالٌ ওজনে বহুবচন।",
                "lexical_depth_bn": "فَوْجٌ হলো বিশাল জনসমষ্টি বা দল। দূরদূরান্তের আরবরা দলে দলে এসে রাসূলুল্লাহ (ﷺ)-এর হাতে বায়'আত গ্রহণ করেছিল।",
                "classical_notes": [
                    {
                        "scholar_or_book": "তাফসীরে তাবারী",
                        "note": "আরবের প্রতিটি গোত্র তাদের প্রতিনিধি দল পাঠিয়ে ইসলাম গ্রহণ করে।"
                    }
                ]
            }
        ]
    },
    {
        "ayah": 3,
        "munasabat": {
            "prev_ayah_link": "রিসালাতের দায়িত্ব পূর্ণতা ও দ্বীনের বিজয়ের পর নববী কর্তব্যের পরাকাষ্ঠা।",
            "current_ayah_focus": "আল্লাহর প্রশংসাসহ পবিত্রতা ঘোষণা, ক্ষমাপ্রার্থনা এবং রবের পরম তওবা কবুলকারী হওয়ার ঘোষণা।",
            "next_ayah_link": "পরবর্তী সূরা আল-লাহাবে ইসলামের প্রধান শত্রু আবু লাহাবের ধ্বংসের বিবরণ।",
            "source": "তাফসীরে কাবীর ও ইবনে কাসীর"
        },
        "tahqeeq": [
            {
                "word": "فَسَبِّحْ",
                "meaning_bn": "অতএব আপনি পবিত্রতা ঘোষণা করুন",
                "word_type": "فعل",
                "prefix_suffix_note": "فَ জওয়াবে শর্তের ফা",
                "morphology": {
                    "sighah": "واحد مذكر حاضر",
                    "bahas": "أمر حاضر معروف",
                    "bab": "تَفْعِيل",
                    "jins": "صحيح",
                    "root": "(س . ب . ح)",
                    "masdar": "اَلتَّسْبِيحُ",
                    "masdar_meaning": "ত্রুটি-বিচ্যুতি থেকে আল্লাহর পবিত্রতা ঘোষণা করা",
                    "singular_plural": None
                },
                "taleel_or_irab": "بَابُ التَّفْعِيل থেকে ফে'লে আমর مبني على السكون، والفاعل ضمير مستتر وجوباً تقديره (أَنْتَ)।",
                "lexical_depth_bn": "تَسْبِيحٌ হলো আল্লাহকে যাবতীয় অপূর্ণতা ও সৃষ্টির সীমাবদ্ধতা থেকে সম্পূর্ণ পবিত্র ও মুক্ত ঘোষণা করা।",
                "classical_notes": [
                    {
                        "scholar_or_book": "তাফসীরুল জালালাইন",
                        "note": "مُتَلَبِّسًا بِحَمْدِهِ — অর্থাৎ তাঁর প্রশংসার সাথে তাসবীহ পাঠ করুন।"
                    }
                ]
            },
            {
                "word": "وَاسْتَغْفِرْهُ",
                "meaning_bn": "এবং তাঁর নিকট ক্ষমা প্রার্থনা করুন",
                "word_type": "فعل",
                "prefix_suffix_note": "وَ হরফে আতফ, هُ مفعول به",
                "morphology": {
                    "sighah": "واحد مذكر حاضر",
                    "bahas": "أمر حاضر معروف",
                    "bab": "اِسْتِفْعَال",
                    "jins": "صحيح",
                    "root": "(غ . ف . ر)",
                    "masdar": "اَلِاسْتِغْفَارُ",
                    "masdar_meaning": "ক্ষমা ও মার্জনা প্রার্থনা করা",
                    "singular_plural": None
                },
                "taleel_or_irab": "بَابُ الاسْتِفْعَال থেকে ফে'লে আমর معطوف مبني على السكون، والفاعل مستتر (أَنْتَ)، والهاء مفعول به।",
                "lexical_depth_bn": "اِسْتِغْفَارٌ হলো বিনয় ও আনুগত্যের চরম পরাকাষ্ঠা। জীবনের প্রতিটি সাফল্যের মুহূর্তে অহংকার না করে রবের নিকট নত হওয়া।",
                "classical_notes": [
                    {
                        "scholar_or_book": "ইবনে আব্বাস (রা.)",
                        "note": "এই সূরায় রাসূলুল্লাহ (ﷺ)-এর ওফাত নিকটবর্তী হওয়ার ইঙ্গিত ছিল, তাই তাঁকে ইস্তিগফারের নির্দেশ দেওয়া হয়।"
                    }
                ]
            },
            {
                "word": "تَوَّابًا",
                "meaning_bn": "পরম তওবা কবুলকারী",
                "word_type": "اسم",
                "prefix_suffix_note": "خبر كَانَ",
                "morphology": {
                    "sighah": None,
                    "bahas": None,
                    "bab": None,
                    "jins": "أجوف",
                    "root": "(ت . و . ب)",
                    "masdar": "اَلتَّوْبَةُ",
                    "masdar_meaning": "বান্দার প্রতি বারবার করুণা নিয়ে ফিরে আসা",
                    "singular_plural": None
                },
                "taleel_or_irab": "خبر «كَانَ» منصوب بالفتحة الظاهرة। فَعَّالٌ ওজনে মুবালাগাহ—আল্লাহর গুণবাচক নাম।",
                "lexical_depth_bn": "تَوَّابٌ যিনি বারবার বান্দার তওবা ও ক্ষমা প্রার্থনা পরম স্নেহে কবুল করেন।",
                "classical_notes": [
                    {
                        "scholar_or_book": "তাফসীরুল জালালাইন",
                        "note": "إِنَّهُ كَانَ تَوَّابًا — অর্থাৎ তিনি সদা অনুতাপকারী বান্দার তাওবা গ্রহণকারী।"
                    }
                ]
            }
        ]
    }
]

payload = {
    "surah_id": 110,
    "ruku_id": 1,
    "ayahs": ayahs_data
}

output_path = f"{surah_dir}/_sources/ruku_01_enrichments.json"
os.makedirs(os.path.dirname(output_path), exist_ok=True)
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(payload, f, ensure_ascii=False, indent=2)

print(f"Saved {output_path} with {len(ayahs_data)} ayahs.")

cmd = ["python", "scripts/validate_tahqeeq.py", output_path, "--qac", "reference/quran_morphology_qac.json"]
res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
print(res.stdout)
if res.stderr:
    print(res.stderr)
