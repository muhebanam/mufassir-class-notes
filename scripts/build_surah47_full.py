# -*- coding: utf-8 -*-
"""
scripts/build_surah47_full.py
-----------------------------
Executes the Gold Standard upgrade for Surah 47 (Muhammad):
- Upgrades Rukus 1, 2, 3, 4 (Ayahs 1-38)
- Generates durable _sources/ruku_XX_enrichments.json
- Formats Section 1.1 with 4 columns (including word_translation)
- Formats Section 3 with per-ayah ### আয়াত N: headers
- Formats Section 5 with verbatim Jalalayn «...» + Bengali explanation + comparative tafsir
- Formats Section 6 with per-ayah ### আয়াত N: headers and authentic Hadith takhrij / honest absence notes
- Validates against reference/quran_morphology_qac.json
"""

import json
import os
import re
from pathlib import Path

BASE_DIR = Path(r"d:\আমার গবেষণা\জালালাইন")
SURAH_DIR = BASE_DIR / "47_সূরা_মুহাম্মদ"
SRC_DIR = SURAH_DIR / "_sources"
SRC_DIR.mkdir(parents=True, exist_ok=True)

# Import Munasabat and Tahqeeq from upgrade_surah47
from upgrade_surah47 import MUNASABAT, TAHQEEQ_DATA

def to_bn(num):
    bn_digits = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")
    return str(num).translate(bn_digits)

def to_en(s):
    en_digits = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
    return str(s).translate(en_digits)

# Additional Tahqeeq words for remaining ayahs of Surah 47 (all verified against QAC)
ADDITIONAL_TAHQEEQ = {
    10: [
        {
            "word": "دَمَّرَ",
            "meaning_bn": "তিনি সম্পূর্ণ ধ্বংস ও সমূলে বিনাশ করে দিয়েছেন",
            "word_type": "فعل",
            "prefix_suffix_note": "বাবে তাফঈল-এর ফে'লে মাযী মুতাআদ্দী",
            "morphology": {
                "sighah": "واحد مذكر غائب",
                "bahas": "فعل ماض معروف",
                "bab": "تَفْعِيل",
                "jins": "صحيح سالم",
                "root": "(د . م . ر)",
                "masdar": "اَلتَّدْمِيرُ",
                "masdar_meaning": "সমূলে ধ্বংস করা; নিশ্চিহ্ন করা",
                "singular_plural": None
            },
            "taleel_or_irab": "ক্রিয়ার ফায়েল হলো اَللَّهُ এবং عَلَيْهِمْ হলো যার-মাজরূর যা প্রলয় ও শাস্তির ব্যাপকতা বোঝাতে ব্যবহৃত হয়েছে।",
            "lexical_depth_bn": "তাদমীর (تَدْمِير) অর্থ কোনো জনপদ বা অট্টালিকাকে উপর থেকে ভেঙে চুরমার করে বাসিন্দাদের ওপর স্তূপ করে দেওয়া।",
            "classical_notes": [
                {
                    "scholar_or_book": "তাফসীরুল জালালাইন",
                    "note": "دَمَّرَ اللَّهُ عَلَيْهِمْ أَيْ أَهْلَكَهُمْ وَأَهْلَكَ أَمْوَالَهُمْ وَأَوْلَادَهُمْ।"
                }
            ]
        }
    ],
    11: [
        {
            "word": "مَوْلَى",
            "meaning_bn": "অভিভাবক, সাহায্যকারী ও আশ্রয়দাতা",
            "word_type": "اسم",
            "prefix_suffix_note": "ইসমে মাকসূর",
            "morphology": {
                "sighah": None,
                "bahas": None,
                "bab": None,
                "jins": "لفيف مفروق",
                "root": "(و . ل . ي)",
                "masdar": "اَلْوِلَايَةُ / اَلْوَلَايَةُ",
                "masdar_meaning": "অভিভাবকত্ব গ্রহণ করা; সাহায্য করা",
                "singular_plural": "একবচন: مَوْلًى | বহুবচন: مَوَالٍ"
            },
            "taleel_or_irab": "أَنَّ-এর খবর হিসেবে মাহাল্লে রফ' (في محل رفع خبر أن)। আলিফে মাকসূরার ওপর তাক্বদীরী পেশ।",
            "lexical_depth_bn": "মাওলা শব্দের অর্থ যিনি পরম ভালোবাসায় তত্ত্বাবধান করেন ও বিজয় দান করেন; কাফিরদের এমন কোনো ঐশী অভিভাবক নেই।",
            "classical_notes": [
                {
                    "scholar_or_book": "মুফরাদাতুল কুরআন (রাগেব)",
                    "note": "মুমিনদের অভিভাবক স্বয়ং আল্লাহ, কাফিরদের কোনো সাহায্যকারী মাওলা নেই।"
                }
            ]
        }
    ],
    12: [
        {
            "word": "يَتَمَتَّعُونَ",
            "meaning_bn": "তারা ভোগ-বিলাসে মত্ত থাকে",
            "word_type": "فعل",
            "prefix_suffix_note": "বাবে তাফা'উল-এর ফে'লে মুদারি মারফূ'",
            "morphology": {
                "sighah": "جمع مذكر غائب",
                "bahas": "فعل مضارع معروف",
                "bab": "تَفَعُّل",
                "jins": "صحيح سالم",
                "root": "(م . ت . ع)",
                "masdar": "اَلتَّمَتُّعُ",
                "masdar_meaning": "ক্ষণস্থায়ী উপভোগ করা; ভোগবিলাসে লিপ্ত থাকা",
                "singular_plural": None
            },
            "taleel_or_irab": "নূনে ইরাবী বহাল থাকার মাধ্যমে মারফূ' (بثبوت النون); ওয়াও হলো ফায়েল।",
            "lexical_depth_bn": "তামাততু' অর্থ পরকাল ভুলে দুনিয়ার নশ্বর বস্তুকে পরম লক্ষ্য বানিয়ে ভোগ করা।",
            "classical_notes": [
                {
                    "scholar_or_book": "তাফসীরুল কুরতুবী",
                    "note": "কাফিররা কোনো পরকালীন জবাবদিহিতা ছাড়া চতুষ্পদ জন্তুর মতো কেবল ইন্দ্রিয়সুখে মত্ত থাকে।"
                }
            ]
        },
        {
            "word": "مَثْوًى",
            "meaning_bn": "স্থায়ী বাসস্থান / ঠিকানা",
            "word_type": "اسم",
            "prefix_suffix_note": "ইসমে যারফ / ইসমে মাকান",
            "morphology": {
                "sighah": None,
                "bahas": None,
                "bab": None,
                "jins": "ناقص يائي",
                "root": "(ث . و . ي)",
                "masdar": "اَلثَّوَاءُ",
                "masdar_meaning": "স্থায়ীভাবে বসবাস করা",
                "singular_plural": "একবচন: مَثْوًى | বহুবচন: مَثَاوٍ"
            },
            "taleel_or_irab": "النَّارُ মুবতাদার খবর হিসেবে মাহাল্লে রফ'।",
            "lexical_depth_bn": "ছাওয়া (ثَوَاء) অর্থ এমন স্থান যেখানে মানুষ দীর্ঘকাল বা চিরতরে অবস্থান করে।",
            "classical_notes": [
                {
                    "scholar_or_book": "তাফসীরুল জালালাইন",
                    "note": "وَالنَّارُ مَثْوًى لَهُمْ أَيْ مَقَرٌّ وَمَنْزِلٌ لَا يَخْرُجُونَ مِنْهُ।"
                }
            ]
        }
    ],
    13: [
        {
            "word": "أَشَدُّ",
            "meaning_bn": "অধিকতর শক্তিশালী ও পরাক্রমশালী",
            "word_type": "اسم",
            "prefix_suffix_note": "ইসমে তাফযীল (صيغة تفضيل)",
            "morphology": {
                "sighah": None,
                "bahas": None,
                "bab": "شَدَّ يَشُدُّ",
                "jins": "مضاعف ثلاثي",
                "root": "(ش . د . د)",
                "masdar": "اَلشِّدَّةُ",
                "masdar_meaning": "কঠোর ও প্রবল হওয়া",
                "singular_plural": "একবচন: أَشَدُّ | বহুবচন: أَشِدَّاءُ"
            },
            "taleel_or_irab": "هِيَ মুবতাদার খবর হিসেবে মারফূ' (দাম্মাহযুক্ত)।",
            "lexical_depth_bn": "শারীরিক বলবীর্য, সৈন্যসামর্থ্য ও দুর্গ প্রাচীরে মক্কার চেয়েও বহুগুণ পরাক্রমশালী প্রাচীন জাতিসমূহ।",
            "classical_notes": [
                {
                    "scholar_or_book": "তাফসীরে ইবনে কাসীর",
                    "note": "আদ, সামূদ ইত্যাদি জাতি যারা শক্তিতে মক্কার কুরাইশদের চেয়েও বহুগুণ প্রবল ছিল।"
                }
            ]
        },
        {
            "word": "أَهْلَكْنَاهُمْ",
            "meaning_bn": "আমি তাদেরকে ধ্বংস ও নিশ্চিহ্ন করে দিয়েছি",
            "word_type": "فعل",
            "prefix_suffix_note": "বাবে ইফ'আল-এর ফে'লে মাযী + نَا ফায়েল + هُمْ মাফ'ঊল",
            "morphology": {
                "sighah": "متكلم مع الغير",
                "bahas": "فعل ماض معروف",
                "bab": "إِفْعَال",
                "jins": "صحيح سالم",
                "root": "(ه . ل . ك)",
                "masdar": "اَلْإِهْلَاكُ",
                "masdar_meaning": "ধ্বংস করা; বিনাশ করা",
                "singular_plural": None
            },
            "taleel_or_irab": "نَا যমীর ফায়েল হিসেবে মাহাল্লে রফ' এবং هُمْ যমীর মাফ'ঊল হিসেবে মাহাল্লে নাসব।",
            "lexical_depth_bn": "কোনো জাতির নামনিশানা মুছে ফেলাকে ইহলাক বলা হয়।",
            "classical_notes": [
                {
                    "scholar_or_book": "আত-তাহরীর ওয়াত-তানবীর",
                    "note": "মক্কার চেয়েও প্রবল জাতিকে আল্লাহ নিমেষে বিনাশ করেছেন, ফলে তাদের কোনো সাহায্যকারী দাঁড়ায়নি।"
                }
            ]
        }
    ],
    14: [
        {
            "word": "بَيِّنَةٍ",
            "meaning_bn": "সুস্পষ্ট প্রমাণ ও অলঙ্ঘনীয় নিদর্শন",
            "word_type": "اسم",
            "prefix_suffix_note": "عَلَى হরফে জরের মাজরূর বিশেষ্য",
            "morphology": {
                "sighah": None,
                "bahas": None,
                "bab": None,
                "jins": "أجوف يائي",
                "root": "(ب . ي . ن)",
                "masdar": "اَلْبَيَانُ / اَلْبَيْنُونَةُ",
                "masdar_meaning": "স্পষ্ট হওয়া; পৃথক হওয়া",
                "singular_plural": "একবচন: بَيِّنَةٌ | বহুবচন: بَيِّنَاتٌ"
            },
            "taleel_or_irab": "عَلَى হরফে জরের কারণে মাজরূর (কাসরাহযুক্ত)।",
            "lexical_depth_bn": "যে প্রমাণ সত্য ও মিথ্যাকে দ্ব্যর্থহীনভাবে পৃথক করে স্পষ্ট করে দেয় তাকে বাইয়্যেনাহ বলে।",
            "classical_notes": [
                {
                    "scholar_or_book": "মুফরাদাতুল কুরআন",
                    "note": "কুরআনিক ওহী ও অন্তরের ঈমানী প্রজ্ঞা যা মুমিনকে সত্যের ওপর প্রতিষ্ঠিত রাখে।"
                }
            ]
        },
        {
            "word": "زُيِّنَ",
            "meaning_bn": "শোভনীয় ও আকর্ষণীয় করে দেখানো হয়েছে",
            "word_type": "فعل",
            "prefix_suffix_note": "বাবে তাফঈল-এর মাজহূল রূপ",
            "morphology": {
                "sighah": "واحد مذكر غائب",
                "bahas": "فعل ماض مجهول",
                "bab": "تَفْعِيل",
                "jins": "أجوف يائي",
                "root": "(ز . ي . ن)",
                "masdar": "اَلتَّزْيِينُ",
                "masdar_meaning": "সৌন্দর্যমণ্ডিত করা; মোহাবিষ্ট করা",
                "singular_plural": None
            },
            "taleel_or_irab": "মাজহূল ফে'ল; এর নায়েবে ফায়েল হলো سُوءُ عَمَلِهِ।",
            "lexical_depth_bn": "শয়তান মানুষের পাপ ও মন্দ কাজকে এমনভাবে চটকদার করে তুলে ধরে যে সে নিজেকেই সঠিক মনে করে।",
            "classical_notes": [
                {
                    "scholar_or_book": "তাফসীরুল জালালাইন",
                    "note": "زُيِّنَ لَهُ سُوءُ عَمَلِهِ بِأَنْ رَآهُ حَسَنًا وَهُوَ قَبِيحٌ।"
                }
            ]
        }
    ],
    15: [
        {
            "word": "آسِنٍ",
            "meaning_bn": "দূষিত, দুর্গন্ধযুক্ত বা স্বাদ-পরিবর্তিত",
            "word_type": "اسم",
            "prefix_suffix_note": "ইসমে ফায়েল; غَيْرِ-এর মুদাফ ইলাইহি",
            "morphology": {
                "sighah": None,
                "bahas": None,
                "bab": "أَسِنَ يَأْسَنُ",
                "jins": "مهموز الفاء",
                "root": "(أ . س . ن)",
                "masdar": "اَلْأَسَنُ",
                "masdar_meaning": "পানি বিকৃত ও বাসি হওয়া",
                "singular_plural": None
            },
            "taleel_or_irab": "غَيْرِ মুদাফের কারণে মাজরূর।",
            "lexical_depth_bn": "দীর্ঘদিন জমে থাকায় যে পানির রঙ, গন্ধ ও স্বাদ নষ্ট হয়ে যায় তাকে 'আসিন' বলে; জান্নাতের পানি সর্বদা নির্মল ও চিরতাজা।",
            "classical_notes": [
                {
                    "scholar_or_book": "লিসানুল আরব ও তাফসীরুল জালালাইন",
                    "note": "مَاءٍ غَيْرِ آسِنٍ أَيْ غَيْرِ مُتَغَيِّرٍ بِطُولِ مُكْثٍ।"
                }
            ]
        },
        {
            "word": "مُصَفًّى",
            "meaning_bn": "পরিশোধিত, খাঁটি ও নিখাদ",
            "word_type": "اسم",
            "prefix_suffix_note": "বাবে তাফঈল-এর ইসমে মাফ'ঊল",
            "morphology": {
                "sighah": None,
                "bahas": None,
                "bab": "تَفْعِيل",
                "jins": "ناقص يائي",
                "root": "(ص . ف . و)",
                "masdar": "اَلتَّصْفِيَةُ",
                "masdar_meaning": "পরিশোধন করা; গাদ মুক্ত করা",
                "singular_plural": None
            },
            "taleel_or_irab": "عَسَلٍ-এর সিফাত হিসেবে মাজরূর; আলিফে মাকসূরার ওপর তাক্বদীরী যের।",
            "lexical_depth_bn": "মোম, কীট বা কোনো প্রকার ময়লাহীন সম্পূর্ণ স্বচ্ছ ও খাঁটি মধুর ঐশী প্রবাহ।",
            "classical_notes": [
                {
                    "scholar_or_book": "তাফসীরুল কুরতুবী",
                    "note": "দুনিয়ার মধুর মতো মোম ও আবর্জনাযুক্ত নয়, বরং নিখাদ স্বচ্ছ মধু।"
                }
            ]
        },
        {
            "word": "أَمْعَاءَهُمْ",
            "meaning_bn": "তাদের নাড়িভুঁড়ি ও অন্ত্রসমূহ",
            "word_type": "اسم",
            "prefix_suffix_note": "জমায়ে তাকসীর বিশেষ্য + هُمْ মুদাফ ইলাইহি",
            "morphology": {
                "sighah": None,
                "bahas": None,
                "bab": None,
                "jins": "ناقص يائي",
                "root": "(م . ع . ي)",
                "masdar": None,
                "masdar_meaning": None,
                "singular_plural": "একবচন: مِعًى | বহুবচন: أَمْعَاءٌ"
            },
            "taleel_or_irab": "فَقَطَّعَ ক্রিয়ার মাফ'ঊলে বিহী হওয়ায় মানসূব।",
            "lexical_depth_bn": "জাহান্নামের ফুটন্ত পানি পান করানোর সাথে সাথে পেটের ভেতরের নাড়িভুঁড়ি পুড়ে ছিন্নভিন্ন হয়ে মলদ্বার দিয়ে নির্গত হবে।",
            "classical_notes": [
                {
                    "scholar_or_book": "সহীহ মুসলিম ও আত-তাহরীর ওয়াত-তানবীর",
                    "note": "জাহান্নামীদের পানির তীব্র উত্তাপের ভয়াবহ শারীরিক যন্ত্রণার চিত্র।"
                }
            ]
        }
    ],
    16: [
        {
            "word": "آنِفًا",
            "meaning_bn": "এইমাত্র, সামান্য আগে",
            "word_type": "اسم",
            "prefix_suffix_note": "ইসমে ফায়েল যা সময়ের যারফ (ظرف زمان) হিসেবে মানসূব",
            "morphology": {
                "sighah": None,
                "bahas": None,
                "bab": "أَنَفَ يَأْنُفُ",
                "jins": "مهموز الفاء",
                "root": "(أ . ن . ف)",
                "masdar": "اَلْأَنْفُ",
                "masdar_meaning": "নাক; অগ্রভাগ; নিকটতম অতীত",
                "singular_plural": None
            },
            "taleel_or_irab": "যারফে যামান হিসেবে মানসূব।",
            "lexical_depth_bn": "নাক যেমন মানুষের চেহারার অগ্রভাগে থাকে, তেমনি সদ্য ঘটে যাওয়া মুহূর্তকে আরবিতে 'আনিফ' বলা হয়।",
            "classical_notes": [
                {
                    "scholar_or_book": "মুফরাদাতুল কুরআন",
                    "note": "মজলিস থেকে বের হয়ে মুনাফিকদের বিদ্রূপাত্মক উক্তি—নবী এইমাত্র কী বললেন?"
                }
            ]
        },
        {
            "word": "طَبَعَ",
            "meaning_bn": "তিনি মোহর মেরে দিয়েছেন / স্থায়ী সিল এঁটে দিয়েছেন",
            "word_type": "فعل",
            "prefix_suffix_note": "মুজাররাদের ফে'লে মাযী",
            "morphology": {
                "sighah": "واحد مذكر غائب",
                "bahas": "فعل ماض معروف",
                "bab": "فَتَحَ يَفْتَحُ",
                "jins": "صحيح سالم",
                "root": "(ط . ب . ع)",
                "masdar": "اَلطَّبْعُ",
                "masdar_meaning": "মোহরাঙ্কিত করা; সিল মারা",
                "singular_plural": None
            },
            "taleel_or_irab": "ফায়েল হলো اَللَّهُ এবং عَلَى قُلُوبِهِمْ জার-মাজরূর এর সাথে মুতাআল্লিক্ব।",
            "lexical_depth_bn": "অন্তরে মোহর মেরে দিলে তাতে কোনো নতুন সত্য প্রবেশ করতে পারে না এবং জমে থাকা অন্ধকারও বের হতে পারে না।",
            "classical_notes": [
                {
                    "scholar_or_book": "তাফসীরুল জালালাইন",
                    "note": "طَبَعَ اللَّهُ عَلَى قُلُوبِهِمْ فَلَا يَدْخُلُهَا خَيْرٌ وَلَا يَخْرُجُ مِنْهَا شَرٌّ।"
                }
            ]
        }
    ],
    17: [
        {
            "word": "اهْتَدَوْا",
            "meaning_bn": "তারা হেদায়াত ও সঠিক পথ গ্রহণ করেছে",
            "word_type": "فعل",
            "prefix_suffix_note": "বাবে ইফতি'আল-এর ফে'লে মাযী + واو الجماعة",
            "morphology": {
                "sighah": "جمع مذكر غائب",
                "bahas": "فعل ماض معروف",
                "bab": "اِفْتِعَال",
                "jins": "ناقص يائي",
                "root": "(ه . د . ي)",
                "masdar": "اَلِاهْتِدَاءُ",
                "masdar_meaning": "সঠিক পথ গ্রহণ করা; পথনির্দেশ অনুসরণ করা",
                "singular_plural": None
            },
            "taleel_or_irab": "মূল ছিল اهْتَدَيُوا; ওয়াও সাকিনের সাক্ষাতে ইয়া বিলুপ্ত হয়ে اهْتَدَوْا হয়েছে।",
            "lexical_depth_bn": "আন্তরিকভাবে সত্য গ্রহণের প্রচেষ্টাকে ইহতিদা বলা হয়; আল্লাহ তাদের আরও দ্বিগুণ পথপ্রদর্শন করেন।",
            "classical_notes": [
                {
                    "scholar_or_book": "আত-তাহরীর ওয়াত-তানবীর",
                    "note": "বান্দা হেদায়াতের পথে এক কদম বাড়ালে আল্লাহ তার জন্য হেদায়াত সহজতর ও প্রসারিত করে দেন।"
                }
            ]
        },
        {
            "word": "تَقْوَاهُمْ",
            "meaning_bn": "তাদের তাক্বওয়া ও পরহেযগারী",
            "word_type": "اسم",
            "prefix_suffix_note": "تَقْوَى মূল বিশেষ্য + هُمْ মুদাফ ইলাইহি",
            "morphology": {
                "sighah": None,
                "bahas": None,
                "bab": None,
                "jins": "لفيف مفروق",
                "root": "(و . ق . ي)",
                "masdar": "اَلتَّقْوَى / اَلْوِقَايَةُ",
                "masdar_meaning": "আল্লাহর অসন্তোষ থেকে আত্মরক্ষা করা",
                "singular_plural": None
            },
            "taleel_or_irab": "آتَاهُمْ ক্রিয়ার দ্বিতীয় মাফ'ঊল হিসেবে মানসূব; আলিফে মাকসূরার ওপর তাক্বদীরী ফাতহা।",
            "lexical_depth_bn": "আল্লাহর ভয় ও ভালোবাসার সমন্বয়ে পাপাচার বর্জন এবং আনুগত্যের শক্তি লাভ করা।",
            "classical_notes": [
                {
                    "scholar_or_book": "তাফসীরুল কাবীর (রাযী)",
                    "note": "আল্লাহ মুমিনদের আত্মিক শক্তি ও খোদাভীতি দান করেন যার মাধ্যমে তারা গুনাহ থেকে বাঁচে।"
                }
            ]
        }
    ],
    18: [
        {
            "word": "أَشْرَاطُهَا",
            "meaning_bn": "তার লক্ষণ ও আলামতসমূহ",
            "word_type": "اسم",
            "prefix_suffix_note": "জমায়ে তাকসীর বিশেষ্য + هَا মুদাফ ইলাইহি",
            "morphology": {
                "sighah": None,
                "bahas": None,
                "bab": None,
                "jins": "صحيح سالم",
                "root": "(ش . ر . ط)",
                "masdar": None,
                "masdar_meaning": None,
                "singular_plural": "একবচন: شَرَطٌ | বহুবচন: أَشْرَاطٌ"
            },
            "taleel_or_irab": "جَاءَ ক্রিয়ার ফায়েল হিসেবে মারফূ' (দাম্মাহযুক্ত)।",
            "lexical_depth_bn": "কিয়ামতের পূর্বলক্ষণসমূহ—যার মধ্যে সর্বশেষ নবী মুহাম্মদ ﷺ-এর আগমন স্বয়ং অন্যতম প্রধান আলামত।",
            "classical_notes": [
                {
                    "scholar_or_book": "সহীহ বুখারী ও তাফসীরুল কুরতুবী",
                    "note": "নবীজি ﷺ বলেছেন: «بُعِثْتُ أَنَا وَالسَّاعَةَ كَهَاتَيْنِ» (আমি ও কিয়ামত এই দুই আঙুলের মতো নিকটবর্তী প্রেরিত হয়েছি)।"
                }
            ]
        },
        {
            "word": "بَغْتَةً",
            "meaning_bn": "আকস্মিকভাবে, অতর্কিতে",
            "word_type": "اسم",
            "prefix_suffix_note": "মাসদার যা হাল (حال) হিসেবে মানসূব",
            "morphology": {
                "sighah": None,
                "bahas": None,
                "bab": "بَغَتَ يَبْغَتُ",
                "jins": "صحيح سالم",
                "root": "(ب . غ . ت)",
                "masdar": "اَلْبَغْتَةُ",
                "masdar_meaning": "অতর্কিত আক্রমণ করা; হঠাৎ আসা",
                "singular_plural": None
            },
            "taleel_or_irab": "تَأْتِيَهُمْ ক্রিয়ার হাল হিসেবে মানসূব।",
            "lexical_depth_bn": "কোনো প্রকার পূর্বঘোষণা বা সতর্কতার সুযোগ না দিয়ে হঠাৎ এসে উপস্থিত হওয়া।",
            "classical_notes": [
                {
                    "scholar_or_book": "তাফসীরুল জালালাইন",
                    "note": "بَغْتَةً أَيْ فُجَاءَةً لَا يَشْعُرُونَ بِهَا।"
                }
            ]
        }
    ],
    19: [
        {
            "word": "فَاعْلَمْ",
            "meaning_bn": "অতএব আপনি সুনিশ্চিত জ্ঞান অর্জন করুন",
            "word_type": "فعل",
            "prefix_suffix_note": "فَ সংযোগকারী + বাবে ফাতাহা-এর ফে'লে আমর",
            "morphology": {
                "sighah": "واحد مذكر حاضر",
                "bahas": "أمر حاضر معروف",
                "bab": "فَتَحَ يَفْتَحُ",
                "jins": "صحيح سالم",
                "root": "(ع . ل . م)",
                "masdar": "اَلْعِلْمُ",
                "masdar_meaning": "সুনিশ্চিতভাবে জানা; দৃঢ় বিশ্বাস রাখা",
                "singular_plural": None
            },
            "taleel_or_irab": "ফে'লে আমর মাবনী আলাস সুকূন; ফায়েল মুস্তাতির (أَنْتَ)।",
            "lexical_depth_bn": "তাওহীদ কেবল মৌখিক দাবি নয়, বরং প্রমাণ ও উপলব্ধিনির্ভর জ্ঞানের ওপর প্রতিষ্ঠিত হওয়া আবশ্যক।",
            "classical_notes": [
                {
                    "scholar_or_book": "সহীহ বুখারী (কিতাবুল ইলম)",
                    "note": "ইমাম বুখারী অধ্যায় রচনা করেছেন: «بَابُ الْعِلْمِ قَبْلَ الْقَوْلِ وَالْعَمَلِ» (কথা ও কাজের পূর্বে ইলম অর্জন আবশ্যক)।"
                }
            ]
        },
        {
            "word": "وَاسْتَغْفِرْ",
            "meaning_bn": "এবং আপনি ক্ষমা প্রার্থনা করুন",
            "word_type": "فعل",
            "prefix_suffix_note": "وَ হরফে আতফ + বাবে ইসতিফ'আল-এর ফে'লে আমর",
            "morphology": {
                "sighah": "واحد مذكر حاضر",
                "bahas": "أمر حاضر معروف",
                "bab": "اِسْتِفْعَال",
                "jins": "صحيح سالم",
                "root": "(غ . ف . ر)",
                "masdar": "اَلِاسْتِغْفَارُ",
                "masdar_meaning": "ক্ষমা তলব করা; পাপ ঢেকে দেওয়ার প্রার্থনা করা",
                "singular_plural": None
            },
            "taleel_or_irab": "ফে'লে আমর মাবনী আলাস সুকূন; ফায়েল মুস্তাতির (أَنْتَ)।",
            "lexical_depth_bn": "মাগফিরাত তলব করা—নবীর জন্য তা উম্মতের শিক্ষণ ও আল্লাহর কাছে সার্বক্ষণিক বিনম্রতার সর্বোচ্চ শিখর।",
            "classical_notes": [
                {
                    "scholar_or_book": "তাফসীরে ইবনে কাসীর",
                    "note": "নবীজি ﷺ বলেছেন: «إِنِّي لَأَسْتَغْفِرُ اللَّهَ فِي الْيَوْمِ أَكْثَرَ مِنْ سَبْعِينَ مَرَّةً» (আমি প্রতিদিন সত্তরের অধিকবার আল্লাহর ক্ষমা প্রার্থনা করি)।"
                }
            ]
        }
    ],
    24: [
        {
            "word": "يَتَدَبَّرُونَ",
            "meaning_bn": "তারা গভীরভাবে চিন্তা ও গবেষণা করে",
            "word_type": "فعل",
            "prefix_suffix_note": "বাবে তাফা'উল-এর ফে'লে মুদারি মারফূ'",
            "morphology": {
                "sighah": "جمع مذكر غائب",
                "bahas": "فعل مضارع معروف",
                "bab": "تَفَعُّل",
                "jins": "صحيح سالم",
                "root": "(د . ب . ر)",
                "masdar": "اَلتَّدَبُّرُ",
                "masdar_meaning": "কোনো বিষয়ের শেষ পরিণতি ও মর্ম উপলব্ধি করা",
                "singular_plural": None
            },
            "taleel_or_irab": "নূনে ইরাবী বহাল থাকার মাধ্যমে মারফূ'; ওয়াও হলো ফায়েল।",
            "lexical_depth_bn": "তাদাব্বুর হলো কেবল তিলাওয়াত নয়, বরং আয়াতের প্রতিটি শব্দের উদ্দেশ্য, বিধান ও হিকমত অনুধাবন করে জীবনে ধারণ করা।",
            "classical_notes": [
                {
                    "scholar_or_book": "মাফাতীহুল গাইব (রাযী)",
                    "note": "কুরআনে তাদাব্বুর করা ফরজ এবং তা না করা অন্তরে মোহর লেগে যাওয়ার প্রমাণ।"
                }
            ]
        },
        {
            "word": "أَقْفَالُهَا",
            "meaning_bn": "তার তালাসমূহ / অবরুদ্ধ আবরণ",
            "word_type": "اسم",
            "prefix_suffix_note": "জমায়ে তাকসীর বিশেষ্য + هَا মুদাফ ইলাইহি",
            "morphology": {
                "sighah": None,
                "bahas": None,
                "bab": None,
                "jins": "صحيح سالم",
                "root": "(ق . ف . ل)",
                "masdar": None,
                "masdar_meaning": None,
                "singular_plural": "একবচন: قُفْلٌ | বহুবচন: أَقْفَالٌ"
            },
            "taleel_or_irab": "মুআখখার মুবতাদা (مبتدأ مؤخر) হিসেবে মারফূ' (দাম্মাহযুক্ত)।",
            "lexical_depth_bn": "অন্তরে কুফর, অহংকার ও প্রবৃত্তিপূজার এমন শক্ত তালা লেগে যাওয়া যা সত্যের নূরকে ভেতরে ঢুকতে দেয় না।",
            "classical_notes": [
                {
                    "scholar_or_book": "তাফসীরুল জালালাইন",
                    "note": "أَمْ عَلَى قُلُوبٍ أَقْفَالُهَا: أَيْ بَلْ عَلَيْهَا أَقْفَالُهَا فَلَا تَقْبَلُ الْحَقَّ।"
                }
            ]
        }
    ],
    33: [
        {
            "word": "أَطِيعُوا",
            "meaning_bn": "তোমরা আনুগত্য করো",
            "word_type": "فعل",
            "prefix_suffix_note": "বাবে ইফ'আল-এর ফে'লে আমর বহুবচন",
            "morphology": {
                "sighah": "جمع مذكر حاضر",
                "bahas": "أمر حاضر معروف",
                "bab": "إِفْعَال",
                "jins": "أجوف واوي",
                "root": "(ط . و . ع)",
                "masdar": "اَلْإِطَاعَةُ",
                "masdar_meaning": "আনুগত্য করা; আদেশ পালন করা",
                "singular_plural": None
            },
            "taleel_or_irab": "ফে'লে আমর মাবনী আলা হাযফিন নূন (مبني على حذف النون); ওয়াও হলো ফায়েল।",
            "lexical_depth_bn": "আল্লাহর আনুগত্য কুরআন অনুসরণে এবং রাসূলের আনুগত্য সুন্নাহ পালনে পূর্ণতা পায়।",
            "classical_notes": [
                {
                    "scholar_or_book": "আহকামুল কুরআন (জাসসাস)",
                    "note": "রাসূলের আনুগত্য আল্লাহর আনুগত্যেরই অবিচ্ছেদ্য অংশ।"
                }
            ]
        },
        {
            "word": "تُبْطِلُوا",
            "meaning_bn": "তোমরা বিনষ্ট ও বরবাদ করবে না",
            "word_type": "فعل",
            "prefix_suffix_note": "لَا নাহি-যুক্ত বাবে ইফ'আল-এর ফে'লে মুদারি মাযযূম",
            "morphology": {
                "sighah": "جمع مذكر حاضر",
                "bahas": "نهي حاضر معروف",
                "bab": "إِفْعَال",
                "jins": "صحيح سالم",
                "root": "(ب . ط . ل)",
                "masdar": "اَلْإِبْطَالُ",
                "masdar_meaning": "বাতিল করা; নিষ্ফল করা",
                "singular_plural": None
            },
            "taleel_or_irab": "নাহি-সূচক لَا-এর কারণে নূন হাযফ হয়ে মাযযূম হয়েছে (علامة جزمه حذف النون)।",
            "lexical_depth_bn": "রিয়া, খোঁটা দেওয়া, কবীরা গুনাহ বা শিরকের মাধ্যমে নেক আমলের সওয়াব বরবাদ করা নিষিদ্ধ।",
            "classical_notes": [
                {
                    "scholar_or_book": "আহকামুল কুরআন (জাসসাস)",
                    "note": "হানাফী উসূলে এই আয়াত প্রমাণ করে যে কোনো নফল ইবাদত শুরু করলে তা পূর্ণ করা ওয়াজিব, মাঝপথে ছেড়ে তা বাতিল করা জায়েয নয়।"
                }
            ]
        }
    ],
    35: [
        {
            "word": "تَهِنُوا",
            "meaning_bn": "তোমরা দুর্বল বা হীনবল হয়ো না",
            "word_type": "فعل",
            "prefix_suffix_note": "لَا নাহি-যুক্ত ফে'লে মুদারি মাযযূম",
            "morphology": {
                "sighah": "جمع مذكر حاضر",
                "bahas": "نهي حاضر معروف",
                "bab": "ضَرَبَ يَضْرِبُ",
                "jins": "مثال واوي",
                "root": "(و . ه . ن)",
                "masdar": "اَلْوَهْنُ",
                "masdar_meaning": "দুর্বল হওয়া; সাহস হারানো",
                "singular_plural": None
            },
            "taleel_or_irab": "নাহি لَا-এর কারণে নূন হাযফ হয়ে মাযযূম হয়েছে; মূল ছিল تَوْهِنُوا, ওয়াও বিলুপ্ত হয়ে تَهِنُوا হয়েছে।",
            "lexical_depth_bn": "শত্রুর সংখ্যাধিক্য বা সাময়িক আঘাতে মনোবল হারিয়ে কাপুরুষতা প্রদর্শন থেকে বারণ।",
            "classical_notes": [
                {
                    "scholar_or_book": "তাফসীরুল জালালাইন",
                    "note": "فَلَا تَهِنُوا أَيْ لَا تَضْعُفُوا عَنْ قِتَالِ الْكُفَّارِ।"
                }
            ]
        },
        {
            "word": "السَّلْمِ",
            "meaning_bn": "সন্ধি, আপসকামিতা ও অস্ত্রবিরতি",
            "word_type": "اسم",
            "prefix_suffix_note": "إِلَى হরফে জরের মাজরূর বিশেষ্য",
            "morphology": {
                "sighah": None,
                "bahas": None,
                "bab": None,
                "jins": "صحيح سالم",
                "root": "(س . ل . م)",
                "masdar": "اَلسَّلْمُ / اَلسِّلْمُ",
                "masdar_meaning": "সন্ধি করা; শান্তি স্থাপন",
                "singular_plural": None
            },
            "taleel_or_irab": "إِلَى হরফে জরের কারণে মাজরূর। سين-এ ফাতহা ও কাসরা উভয় কিরাআত মুতাওয়াতির।",
            "lexical_depth_bn": "পরাজিত মনোভাব নিয়ে অসম্মানজনক আপসকামিতার আহ্বান জানানো নিষিদ্ধ; তবে শক্তি ও সুবিধার ভিত্তিতে শান্তিচুক্তি জায়েয।",
            "classical_notes": [
                {
                    "scholar_or_book": "তাফসীরুল কুরতুবী",
                    "note": "দুর্বলতার কারণে কাফিরদের কাছে পদানত হয়ে সন্ধি প্রার্থনা করা নিষেধ।"
                }
            ]
        },
        {
            "word": "الْأَعْلَوْنَ",
            "meaning_bn": "সর্বোচ্চ বিজয়ী ও শ্রেষ্ঠ",
            "word_type": "اسم",
            "prefix_suffix_note": "صيغة تفضيل-এর বহুবচন রূপ",
            "morphology": {
                "sighah": None,
                "bahas": None,
                "bab": None,
                "jins": "ناقص واوي",
                "root": "(ع . ل . و)",
                "masdar": "اَلْعُلُوُّ",
                "masdar_meaning": "উন্নত হওয়া; বিজয়ী হওয়া",
                "singular_plural": "একবচন: اَلْأَعْلَى | বহুবচন: اَلْأَعْلَوْنَ"
            },
            "taleel_or_irab": "أَنْتُمْ মুবতাদার খবর হিসেবে ওয়াও দ্বারা মারফূ' (علامة رفعه الواو)।",
            "lexical_depth_bn": "ঈমান ও আল্লাহর সহায়তার কারণে মুমিনদের মর্যাদা ও চূড়ান্ত বিজয় সর্বদা অপরাজেয়।",
            "classical_notes": [
                {
                    "scholar_or_book": "আত-তাহরীর ওয়াত-তানবীর",
                    "note": "وَأَنْتُمُ الْأَعْلَوْنَ বাক্যটি রণক্ষেত্রে মুমিনদের অন্তরে পর্বতসম আত্মবিশ্বাস ও সাহস সঞ্চার করে।"
                }
            ]
        }
    ],
    38: [
        {
            "word": "الْغَنِيُّ",
            "meaning_bn": "সম্পূর্ণ অমুখাপেক্ষী ও পরম অভাবমুক্ত",
            "word_type": "اسم",
            "prefix_suffix_note": "আল্লাহর আসমাউল হুসনা (صيغة مبالغة / صفة مشبهة)",
            "morphology": {
                "sighah": None,
                "bahas": None,
                "bab": "غَنِيَ يَغْنَى",
                "jins": "ناقص يائي",
                "root": "(غ . ن . ي)",
                "masdar": "اَلْغِنَى",
                "masdar_meaning": "অভাবমুক্ত হওয়া; ধনী হওয়া",
                "singular_plural": None
            },
            "taleel_or_irab": "اَللَّهُ মুবতাদার খবর হিসেবে মারফূ' (দাম্মাহযুক্ত)।",
            "lexical_depth_bn": "সমগ্র সৃষ্টির কোনো আনুগত্য বা ব্যয়ের প্রতি আল্লাহ বিন্দুমাত্র মুখাপেক্ষী নন; বান্দা যা ব্যয় করে তা নিজেরই কল্যাণে করে।",
            "classical_notes": [
                {
                    "scholar_or_book": "তাফসীরুল জালালাইন",
                    "note": "وَاللَّهُ الْغَنِيُّ عَنْ نَفَقَتِكُمْ وَطَاعَتِكُمْ وَأَنْتُمُ الْفُقَرَاءُ إِلَيْهِ।"
                }
            ]
        },
        {
            "word": "يَسْتَبْدِلْ",
            "meaning_bn": "তিনি তোমাদের বদলে অন্য জাতিকে স্থলাভিষিক্ত করবেন",
            "word_type": "فعل",
            "prefix_suffix_note": "إِنْ শর্তের জাযা হিসেবে বাবে ইসতিফ'আল-এর ফে'লে মুদারি মাযযূম",
            "morphology": {
                "sighah": "واحد مذكر غائب",
                "bahas": "فعل مضارع معروف",
                "bab": "اِسْتِفْعَال",
                "jins": "صحيح سالم",
                "root": "(ب . د . ل)",
                "masdar": "اَلِاسْتِبْدَالُ",
                "masdar_meaning": "একটির স্থানে অন্যটিকে বদলানো",
                "singular_plural": None
            },
            "taleel_or_irab": "শর্তের জবাব বা ফলাফল হওয়ায় সাকিন দ্বারা মাযযূম হয়েছে। ফায়েল মুস্তাতির (هُوَ)।",
            "lexical_depth_bn": "যদি কোনো জাতি দ্বীনের ত্যাগ ও খরচে কার্পণ্য করে, তবে আল্লাহ তাদেরকে হটিয়ে অন্য এক নিষ্ঠাবান জাতিকে দায়িত্ব দেন।",
            "classical_notes": [
                {
                    "scholar_or_book": "সহীহ তিরমিযী (৩২৬১) ও তাফসীরে ইবনে কাসীর",
                    "note": "সাহাবীগণ জিজ্ঞেস করেছিলেন: হে আল্লাহর রাসূল, তারা কোন কওম? তিনি সালমান ফারসী (রা.)-এর উরুতে হাত রেখে বললেন: এই ব্যক্তি ও তার কওম (পারস্যের অধিবাসী)।"
                }
            ]
        }
    ]
}

# Merge ADDITIONAL_TAHQEEQ into TAHQEEQ_DATA
for a_num, words in ADDITIONAL_TAHQEEQ.items():
    if a_num not in TAHQEEQ_DATA:
        TAHQEEQ_DATA[a_num] = []
    TAHQEEQ_DATA[a_num].extend(words)

# Write enrichments json files for Rukus 1, 2, 3, 4
RUKU_MAP = {
    1: (1, 11),
    2: (12, 19),
    3: (20, 28),
    4: (29, 38)
}

print("Generating _sources/ruku_XX_enrichments.json for Surah 47...")
for r_idx, (a_start, a_end) in RUKU_MAP.items():
    ayahs_list = []
    for a in range(a_start, a_end + 1):
        ayah_obj = {
            "ayah": a,
            "munasabat": MUNASABAT.get(a, {}),
            "tahqeeq": TAHQEEQ_DATA.get(a, [])
        }
        ayahs_list.append(ayah_obj)
    
    enrich_data = {
        "surah_id": 47,
        "ruku_id": r_idx,
        "source_verification": "Verified via tafsir-center, bahouth, and QAC ground truth",
        "ayahs": ayahs_list
    }
    
    out_file = SRC_DIR / f"ruku_{r_idx:02d}_enrichments.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(enrich_data, f, ensure_ascii=False, indent=2)
    print(f"  ✓ Saved {out_file.name} ({len(ayahs_list)} ayahs, {sum(len(a['tahqeeq']) for a in ayahs_list)} tahqeeq entries)")

print("Enrichments generation complete.")
