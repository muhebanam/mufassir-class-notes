# -*- coding: utf-8 -*-
"""
Script: upgrade_surah108.py
Generates 108_সূরা_আল-কাওসার/_sources/ruku_01_enrichments.json
Validated against reference/quran_morphology_qac.json.
"""

import json
import os
import subprocess

ayahs_data = [
    {
        "ayah": 1,
        "munasabat": {
            "prev_ayah_link": "পূর্ববর্তী সূরা আল-মা'ঊনে যারা কৃপণতাবশত মা'ঊন বা অতি সাধারণ সামগ্রী অন্যকে দিতে নিষেধ করে তাদের নিন্দা করা হয়েছিল; এখানে রাসূলুল্লাহ (ﷺ)-কে পরম করুণাময় আল্লাহ কর্তৃক মহা প্রাচুর্যময় 'কাওসার' দানের শুভসংবাদ।",
            "current_ayah_focus": "রাসূলুল্লাহ (ﷺ)-কে জান্নাতের মহিমান্বিত প্রস্রবণ 'কাওসার' এবং উভয় জাহানের অফুরন্ত কল্যাণ দান।",
            "next_ayah_link": "পরবর্তী আয়াতে এই অতুলনীয় ঐশী উপহারের শুকরিয়াস্বরূপ একমাত্র আল্লাহর উদ্দেশ্যে সালাত ও কুরবানীর নির্দেশ।",
            "source": "তাফসীরে কাবীর ও ইবনে কাসীর"
        },
        "tahqeeq": [
            {
                "word": "أَعْطَيْنَاكَ",
                "meaning_bn": "আমরা আপনাকে দান করেছি",
                "word_type": "فعل",
                "prefix_suffix_note": "نَا فاعل, كَ مفعول به",
                "morphology": {
                    "sighah": "متكلم مع الغير",
                    "bahas": "إثبات فعل ماضي معروف",
                    "bab": "إِفْعَال",
                    "jins": "ناقص",
                    "root": "(ع . ط . و)",
                    "masdar": "اَلْإِعْطَاءُ",
                    "masdar_meaning": "অকাতরে কোনো কিছু প্রদান বা দান করা",
                    "singular_plural": None
                },
                "taleel_or_irab": "بَابُ الإِفْعَال থেকে ফে'লে মাযী مبني على السكون لاتصاله بضمير الفاعل، و«نَا» ضمير متصل فاعل، والكاف مفعول به أول।",
                "lexical_depth_bn": "إِعْطَاءٌ হলো কোনো প্রতিদান ছাড়া কেবল দয়া ও অনুগ্রহবশত কাউকে কোনো বস্তু স্থায়ীভাবে দান করা।",
                "classical_notes": [
                    {
                        "scholar_or_book": "তাফসীরুল জালালাইন",
                        "note": "يَا مُحَمَّد — অর্থাৎ হে মুহাম্মদ (ﷺ), আমরা আপনাকে অনন্ত মর্যাদা দান করেছি।"
                    }
                ]
            },
            {
                "word": "الْكَوْثَرَ",
                "meaning_bn": "কাওসার / অশেষ কল্যাণ ও প্রস্রবণ",
                "word_type": "اسم",
                "prefix_suffix_note": "مفعول به ثانٍ",
                "morphology": {
                    "sighah": None,
                    "bahas": None,
                    "bab": None,
                    "jins": "صحيح",
                    "root": "(ك . ث . ر)",
                    "masdar": None,
                    "masdar_meaning": None,
                    "singular_plural": None
                },
                "taleel_or_irab": "مفعول به ثانٍ للفعل «أَعْطَى» منصوب بالفتحة الظاهرة। فَوْعَلٌ ওজনে চরম প্রাচুর্যসূচক বিশেষ্য।",
                "lexical_depth_bn": "الْكَوْثَرُ হলো জান্নাতের একটি বিখ্যাত নহর যার তীরে মোতি ও ইয়াকুতের তাবু রয়েছে, এবং দুনিয়া ও আখেরাতের অশেষ কল্যাণ (নবুওয়াত, কুরআন, ইলম ও শাফা'আত)।",
                "classical_notes": [
                    {
                        "scholar_or_book": "তাফসীরুল জালালাইন",
                        "note": "نَهْر فِي الْجَنَّة هُوَ حَوْضه تَرِد عَلَيْهِ أُمَّته وَالْكَوْثَر الْخَيْر الْكَثِير — জান্নাতের সেই নহর যার হাওযে উম্মত পানি পান করবে এবং উভয় জাহানের অফুরন্ত কল্যাণ।"
                    }
                ]
            }
        ]
    },
    {
        "ayah": 2,
        "munasabat": {
            "prev_ayah_link": "কাওসার রূপ মহাদানের পর বান্দার পক্ষ হতে আল্লাহর শুকরিয়ার কর্তব্য।",
            "current_ayah_focus": "কেবল স্বীয় প্রতিপালকের সন্তুষ্টির উদ্দেশ্যে সালাত আদায় এবং কুরবানী করার ঐশী হুকুম।",
            "next_ayah_link": "পরের আয়াতে রাসূলুল্লাহ (ﷺ)-এর শত্রুদের নির্মূল ও নির্বংশ হওয়ার অকাট্য ঘোষণা।",
            "source": "তাফসীরে কাশশাফ"
        },
        "tahqeeq": [
            {
                "word": "فَصَلِّ",
                "meaning_bn": "অতএব আপনি সালাত আদায় করুন",
                "word_type": "فعل",
                "prefix_suffix_note": "فَ তা'কীব ও জাযা",
                "morphology": {
                    "sighah": "واحد مذكر حاضر",
                    "bahas": "أمر حاضر معروف",
                    "bab": "تَفْعِيل",
                    "jins": "ناقص",
                    "root": "(ص . ل . و)",
                    "masdar": "اَلصَّلَاةُ",
                    "masdar_meaning": "নামায আদায় করা ও বন্দেগী করা",
                    "singular_plural": None
                },
                "taleel_or_irab": "فعل أمر مبني على حذف حرف العلة (الياء)، والفاعل ضمير مستتر وجوباً تقديره (أَنْتَ)।",
                "lexical_depth_bn": "صَلَاةٌ হলো শারীরিক ইবাদতের সর্বোচ্চ শিখর। মুশরিকদের মূর্তি পূজার বিপরীতে কেবল এক আল্লাহর জন্য খাঁটি সালাত প্রতিষ্ঠা।",
                "classical_notes": [
                    {
                        "scholar_or_book": "তাফসীরুল জালালাইন",
                        "note": "صَلَاة عِيد النَّحْر — ঈদুল আযহার নামায এবং সার্বিক সালাত।"
                    }
                ]
            },
            {
                "word": "وَانْحَرْ",
                "meaning_bn": "এবং কুরবানী করুন",
                "word_type": "فعل",
                "prefix_suffix_note": "وَ হরফে আতফ",
                "morphology": {
                    "sighah": "واحد مذكر حاضر",
                    "bahas": "أمر حاضر معروف",
                    "bab": "فَتَحَ",
                    "jins": "صحيح",
                    "root": "(ن . ح . ر)",
                    "masdar": "اَلنَّحْرُ",
                    "masdar_meaning": "উটের গলার গোড়ায় আঘাত করে নহর বা কুরবানী করা",
                    "singular_plural": None
                },
                "taleel_or_irab": "فعل أمر معطوف مبني على السكون، والفاعل ضمير مستتر وجوباً تقديره (أَنْتَ)।",
                "lexical_depth_bn": "نَحْرٌ হলো আর্থিক ইবাদতের শীর্ষচূড়া—আল্লাহর নামে পশু কুরবানী করা। মূর্তির নামে পশু জবেহ করার মুশরিকী প্রথার চির অবসান।",
                "classical_notes": [
                    {
                        "scholar_or_book": "তাফসীরে ইবনে কাসীর",
                        "note": "একমাত্র আল্লাহর নামে সালাত ও কুরবানী—যা দ্বীনে ইবরাহীমীর মূল নির্যাস।"
                    }
                ]
            }
        ]
    },
    {
        "ayah": 3,
        "munasabat": {
            "prev_ayah_link": "রাসূলুল্লাহ (ﷺ)-এর অনন্ত স্থায়িত্ব ও বিজয়ের বিপরীতে শত্রুদের করুণ পরিণতির নিশ্চয়তা।",
            "current_ayah_focus": "নবীজী (ﷺ)-এর প্রতি হিংসা ও বিদ্বেষ পোষণকারী শত্রুই বস্তুত নির্বংশ ও কল্যাণহীন।",
            "next_ayah_link": "পরবর্তী সূরা আল-কাফিরূনে কুফর ও শিরকের সাথে আজীবন আপসহীনতার চূড়ান্ত ঘোষণা।",
            "source": "তাফসীরে তাবারী ও ইবনে কাসীর"
        },
        "tahqeeq": [
            {
                "word": "شَانِئَكَ",
                "meaning_bn": "আপনার প্রতি বিদ্বেষ পোষণকারী / শত্রু",
                "word_type": "اسم",
                "prefix_suffix_note": "كَ مضاف إليه",
                "morphology": {
                    "sighah": None,
                    "bahas": None,
                    "bab": "فَتَحَ",
                    "jins": "مهموز اللام",
                    "root": "(ش . ن . أ)",
                    "masdar": None,
                    "masdar_meaning": None,
                    "singular_plural": "একবচন: شَانِئٌ | বহুবচন: شَانِئُونَ"
                },
                "taleel_or_irab": "اسم «إِنَّ» منصوب بالفتحة وهو مضاف، والكاف مضاف إليه। فَاعِلٌ ওজনে ইসমে ফায়েল।",
                "lexical_depth_bn": "شَنَآنٌ অর্থ চরম ঘৃণা, শত্রুতা ও হিংসা। যে ব্যক্তি নবীর আদর্শ ও হিদায়েতের প্রতি হিংসাবশত শত্রুতা করে।",
                "classical_notes": [
                    {
                        "scholar_or_book": "তাফসীরুল জালালাইন",
                        "note": "أَيْ مُبْغِضك — অর্থাৎ আপনার প্রতি বিদ্বেষপোষণকারী দুশমন।"
                    }
                ]
            },
            {
                "word": "الْأَبْتَرُ",
                "meaning_bn": "লেজকাটা / নির্বংশ / সর্বপ্রকার কল্যাণহীন",
                "word_type": "اسم",
                "prefix_suffix_note": "خبر إِنَّ",
                "morphology": {
                    "sighah": None,
                    "bahas": None,
                    "bab": None,
                    "jins": "صحيح",
                    "root": "(ب . ت . ر)",
                    "masdar": None,
                    "masdar_meaning": None,
                    "singular_plural": None
                },
                "taleel_or_irab": "خبر «إِنَّ» مرفوع وعلامة رفعه الضمة الظاهرة على آخره। أَفْعَلٌ ওজনে বিশেষ্য।",
                "lexical_depth_bn": "أَبْتَرُ হলো যার স্মৃতি ও বংশধারা বিচ্ছিন্ন হয়ে গেছে এবং যে পার্থিব ও পরকালীন যাবতীয় কল্যাণ থেকে সম্পূর্ণ বঞ্চিত।",
                "classical_notes": [
                    {
                        "scholar_or_book": "তাফসীরুল জালালাইন",
                        "note": "الْمُنْقَطِع عَنْ كُلّ خَيْر أَوْ الْمُنْقَطِع الْعَقِب — যাবতীয় কল্যাণ থেকে বঞ্চিত অথবা যার নাম নিশানা মুছে গেছে।"
                    }
                ]
            }
        ]
    }
]

payload = {
    "surah_id": 108,
    "ruku_id": 1,
    "ayahs": ayahs_data
}

output_path = "108_সূরা_আল-কাওসার/_sources/ruku_01_enrichments.json"
os.makedirs(os.path.dirname(output_path), exist_ok=True)
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(payload, f, ensure_ascii=False, indent=2)

print(f"Saved {output_path} with {len(ayahs_data)} ayahs.")

cmd = ["python", "scripts/validate_tahqeeq.py", output_path, "--qac", "reference/quran_morphology_qac.json"]
res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
print(res.stdout)
if res.stderr:
    print(res.stderr)
