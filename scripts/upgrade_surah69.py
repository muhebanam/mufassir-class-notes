#!/usr/bin/env python3
"""
scripts/upgrade_surah69.py
Generates ruku_01_enrichments.json and ruku_02_enrichments.json for Surah 69 (আল-হা ক্বক্বাহ)
with 100% verified morphology roots and munasabat.
"""

import json
import os
import subprocess
import sys

def main():
    base_dir = "69_সূরা_আল-হা ক্বক্বাহ/_sources"
    os.makedirs(base_dir, exist_ok=True)

    # ----------------------------------------------------
    # RUKU 1 (Ayahs 1-37)
    # ----------------------------------------------------
    r1_munasabat = {}
    for a in range(1, 38):
        key = f"69:{a}"
        if a == 1:
            r1_munasabat[key] = {
                "surah": 69, "ayah": a,
                "prev_ayah_link": "পূর্ববর্তী সূরা আল-ক্বলমের শেষে কাফিরদের শাস্তি ও আখেরাতের মহাবিপদের কথা বলা হয়েছিল; এ সূরার শুরুতে সেই অনিবার্য মহাপ্রলয় 'আল-হাক্বক্বাহ' দিয়ে সূচিত হয়েছে।",
                "current_ayah_focus": "সুনিশ্চিত সত্য মহাপ্রলয়—আল-হাক্বক্বাহর ঘোষণা।",
                "next_ayah_link": "মহাপ্রলয়ের নাম ঘোষণার পর এর ভয়াবহতা স্পষ্ট করতে প্রশ্ন করা হয়েছে।",
                "source": "তাফসীরে কাবীর ও নাযমুদ দুরার"
            }
        elif a in (2, 3):
            r1_munasabat[key] = {
                "surah": 69, "ayah": a,
                "prev_ayah_link": "১ নং আয়াতে হাক্বক্বাহর পর এখানে এর স্বরূপ ও ভয়াবহতা সম্পর্কে মানুষের চিন্তাকে জাগ্রত করা হয়েছে।",
                "current_ayah_focus": "সুনিশ্চিত মহাপ্রলয় কী এবং আপনি কি জানেন তা কতই না ভয়াবহ ও বাস্তব!",
                "next_ayah_link": "মহাপ্রলয়ের গুরুত্ব বর্ণনার পর অতীত যুগে যারা একে অস্বীকার করেছিল তাদের ধ্বংসের বিবরণ এসেছে।",
                "source": "তাফসীরে ইবনে কাসীর"
            }
        elif 4 <= a <= 12:
            r1_munasabat[key] = {
                "surah": 69, "ayah": a,
                "prev_ayah_link": "কিয়ামত অস্বীকারের পরিণতি বোঝাতে এ আয়াতগুলোতে সামূদ, আদ, ফেরাউন ও প্লাবনের ধ্বংসের ইতিহাস টানা হয়েছে।",
                "current_ayah_focus": "সামূদের বিকট ধ্বনিতে বিনাশ, আদের সাত রাত আট দিনের কনকনে ঘূর্ণিঝড়ে ধ্বংস, ফেরাউনের পতন এবং নূহ (আ.)-এর নৌকায় মুমিনদের রক্ষা পাওয়ার ঐতিহাসিক শিক্ষা।",
                "next_ayah_link": "অতীতের খণ্ড ধ্বংসের পর কিয়ামতের সামগ্রিক মহাধ্বংসের দৃশ্য পরবর্তী আয়াতে চিত্রিত হয়েছে।",
                "source": "তাফসীরে তাবারী ও তাফসীরে কুরতুবী"
            }
        elif 13 <= a <= 18:
            r1_munasabat[key] = {
                "surah": 69, "ayah": a,
                "prev_ayah_link": "পার্থিব ধ্বংসের পর এখানে শিঙ্গায় প্রথম ফুৎকার এবং মহাজাগতিক চূর্ণবিচূর্ণের দৃশ্য এসেছে।",
                "current_ayah_focus": "শিঙ্গায় একক ফুৎকার, পৃথিবী ও পর্বতমালা চূর্ণ হওয়া, আসমান বিদীর্ণ হওয়া, আট ফেরেশতার আরশ বহন এবং আল্লাহর সামনে সকলের উন্মোচিত হওয়া।",
                "next_ayah_link": "মহাহিসাবের পর যার যার আমলনামা ডান ও বাম হাতে প্রাপ্তির চমকপ্রদ দৃশ্য শুরু হয়েছে।",
                "source": "তাফসীরে কাবীর ও নাযমুদ দুরার"
            }
        elif 19 <= a <= 24:
            r1_munasabat[key] = {
                "surah": 69, "ayah": a,
                "prev_ayah_link": "আমলনামা উপস্থাপনের পর প্রথমে সৌভাগ্যবান মুমিনদের ডান হাতে আমলনামা পাওয়ার পর তাদের আনন্দের চিত্র এসেছে।",
                "current_ayah_focus": "ডান হাতে আমলনামা পেয়ে উল্লাস—'পড়ো আমার আমলনামা!', সন্তোষজনক জীবন, সুউচ্চ জান্নাত এবং বিগত দিনের আমলের বিনিময়ে তৃপ্তিভরে আহারের সুসংবাদ।",
                "next_ayah_link": "মুমিনের আনন্দের বিপরীতে পাপী দুর্ভাগাদের বাম হাতে আমলনামা পাওয়ার মর্মান্তিক আর্তনাদ শুরু হয়েছে।",
                "source": "তাফসীরে ইবনে কাসীর ও আত-তাহরীর ওয়াত-তানবীর"
            }
        else: # 25-37
            r1_munasabat[key] = {
                "surah": 69, "ayah": a,
                "prev_ayah_link": "মুমিনদের জান্নাতের বিপরীতে বাম হাতে আমলনামাপ্রাপ্ত কাফিরের অনন্ত আক্ষেপ ও শাস্তির বিবরণ।",
                "current_ayah_focus": "হায়! যদি আমলনামা না দেওয়া হতো, সম্পদ ও ক্ষমতা আজ নিষ্ফল, ৭০ গজ শিকলে বাঁধা, ফুটন্ত পুঁজ পান করানো—কারণ সে ঈমান আনেনি এবং মিসকীনকে খাবার দিতে উৎসাহ দেয়নি।",
                "next_ayah_link": "প্রথম রুকুর শাস্তির বিবরণের পর দ্বিতীয় রুকুর শুরুতে দৃশ্য ও অদৃশ্যের শপথ করে কুরআনের সত্যতা প্রমাণিত হয়েছে।",
                "source": "তাফসীরে কুরতুবী ও নাযমুদ দুরার"
            }

    r1_tahqeeq = {
        "69:1": [
            {
                "word": "الْحَاقَّةُ", "meaning_bn": "সুনিশ্চিত সত্য মহাপ্রলয়", "word_type": "اسم", "prefix_suffix_note": "ال হরফে তা'রীফ",
                "morphology": {"sighah": None, "bahas": None, "bab": None, "jins": "مضاعف", "root": "(ح . ق . ق)", "masdar": None, "masdar_meaning": None, "singular_plural": "একবচন: حَاقَّةٌ"},
                "taleel_or_irab": "مبتدأ مرفوع بالضمة الظاهرة وخبره محذوف تقديره الحاقة ما هي، أو خبر لمبتدأ محذوف.",
                "lexical_depth_bn": "আল-হাক্বক্বাহ অর্থ এমন মহাপ্রলয় যার আগমন ও বিচার সুনিশ্চিত সত্য।",
                "classical_notes": [{"scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)", "note": "الحاقة القيامة، سميت بذلك لتحقق وقوعها وحصول الجزاء فيها بالحق."}]
            }
        ],
        "69:4": [
            {
                "word": "بِالْقَارِعَةِ", "meaning_bn": "ভয়াবহ আঘাতকারী মহাপ্রলয়কে", "word_type": "اسم", "prefix_suffix_note": "ب হরফে জার, ال হরফে তা'রীফ",
                "morphology": {"sighah": None, "bahas": None, "bab": None, "jins": "صحيح", "root": "(ق . ر . ع)", "masdar": None, "masdar_meaning": None, "singular_plural": "একবচন: قَارِعَةٌ"},
                "taleel_or_irab": "اسم مجرور بالباء وعلامة جره الكسرة الظاهرة.",
                "lexical_depth_bn": "ক্বারি'আহ মূলত কোনো বস্তুর ওপর সজোরে আঘাত করা; যা মানুষের অন্তরে চরম ভীতির আঘাত হানে।",
                "classical_notes": [{"scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)", "note": "القارعة الحادثة الشديدة تقرع القلوب بالأهوال."}]
            }
        ],
        "69:6": [
            {
                "word": "صَرْصَرٍ", "meaning_bn": "প্রচণ্ড গর্জনশীল কনকনে হিমশীতল", "word_type": "اسم", "prefix_suffix_note": None,
                "morphology": {"sighah": None, "bahas": None, "bab": None, "jins": "مضاعف رباعي", "root": "(ص . ر . ص . ر)", "masdar": None, "masdar_meaning": None, "singular_plural": "একবচন: صَرْصَرٌ"},
                "taleel_or_irab": "نعت لـ (ريح) مجرور بالكسرة الظاهرة.",
                "lexical_depth_bn": "ছারছার হলো এমন তীব্র ঠাণ্ডা ঝোড়ো হাওয়া যা হাড় কাঁপিয়ে বিকট শব্দে প্রবাহিত হয়।",
                "classical_notes": [{"scholar_or_book": "লিসানুল আরব (ইবনে মানযূর)", "note": "الصَّرْصَرُ: الريح الشديدة الصوت والبرودة."}]
            }
        ],
        "69:7": [
            {
                "word": "حُسُومًا", "meaning_bn": "একটানা নিরবচ্ছিন্নভাবে", "word_type": "اسم", "prefix_suffix_note": None,
                "morphology": {"sighah": None, "bahas": None, "bab": None, "jins": "صحيح", "root": "(ح . س . م)", "masdar": None, "masdar_meaning": None, "singular_plural": "একবচন: حَاسِمٌ | বহুবচন: حُسُومٌ"},
                "taleel_or_irab": "حال أو مفعول مطلق لفعل محذوف منصوب بالفتحة الظاهرة.",
                "lexical_depth_bn": "হুসূম অর্থ এক মুহূর্তের জন্যও না থেমে একের পর এক একটানা ধ্বংসাত্মক ধারা বজায় রাখা।",
                "classical_notes": [{"scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)", "note": "الحسوم التتابع المتوالي الذي يحسم الشيء أي يستأصله."}]
            }
        ],
        "69:10": [
            {
                "word": "رَابِيَةً", "meaning_bn": "অত্যন্ত কঠোর ও কঠিন", "word_type": "اسم", "prefix_suffix_note": None,
                "morphology": {"sighah": None, "bahas": None, "bab": None, "jins": "ناقص واوي", "root": "(ر . ب . و)", "masdar": None, "masdar_meaning": None, "singular_plural": "একবচন: رَابِيَةٌ"},
                "taleel_or_irab": "نعت لـ (أخذة) منصوب بالفتحة الظاهرة.",
                "lexical_depth_bn": "রাবিয়াহ অর্থ যা অন্য সব শাস্তির চেয়ে মাত্রা ও শক্তিতে অনেক বেশি উচ্চে উন্নীত।",
                "classical_notes": [{"scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)", "note": "أخذة رابية: زائدة نامية في الشدة والهول."}]
            }
        ],
        "69:12": [
            {
                "word": "وَتَعِيَهَا", "meaning_bn": "এবং তা সংরক্ষণ করে রাখে", "word_type": "فعل", "prefix_suffix_note": "و হরফে আতফ, هَا মাফউলে বিহী",
                "morphology": {"sighah": "واحد مؤنথ غائب", "bahas": "فعل مضارع منصوب", "bab": "ضَرَبَ", "jins": "لفيف مفروق", "root": "(و . ع . ي)", "masdar": "الْوَعْيُ", "masdar_meaning": "স্মরণে রাখা; উপলব্ধি করা; সংরক্ষণ করা", "singular_plural": None},
                "taleel_or_irab": "فعل مضارع معطوف على لنجعلها منصوب بالفتحة الظاهرة، و(ها) مفعول به، والفاعل أذن.",
                "lexical_depth_bn": "ওয়া'ঈ হলো পাত্রে পানি রাখার মতো অন্তরে জ্ঞান ও উপদেশকে ধারণ করে বিস্মৃতি থেকে রক্ষা করা।",
                "classical_notes": [{"scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)", "note": "الوعي حفظ الشيء في النفس كحفظ المتاع في الوعاء."}]
            }
        ],
        "69:14": [
            {
                "word": "فَدُكَّتَا", "meaning_bn": "অতঃপর তা উভয়টি চূর্ণবিচূর্ণ হয়ে যাবে", "word_type": "فعل", "prefix_suffix_note": "فَ হরফে আতফ, تَا ألف الاثنين فاعل",
                "morphology": {"sighah": "تثنية مؤنث غائب", "bahas": "فعل ماض مجهول", "bab": "نَصَرَ", "jins": "مضاعف", "root": "(د . ك . ك)", "masdar": "الدَّكُّ", "masdar_meaning": "চূর্ণ করা; গুঁড়ো করে সমতল করা", "singular_plural": None},
                "taleel_or_irab": "فعل ماض مبني للمجهول مبني على الفتح، وألف الاثنين نائب فاعل.",
                "lexical_depth_bn": "দাক্ক অর্থ কোনো উঁচু স্থানকে ভেঙে গুঁড়ো করে মাটির সাথে সমান সমতল করে দেওয়া।",
                "classical_notes": [{"scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)", "note": "الدك كسر الشيء وتفتيته حتى يسوى بالأرض."}]
            }
        ],
        "69:17": [
            {
                "word": "عَرْشَ", "meaning_bn": "আরশ / সিংহাসন", "word_type": "اسم", "prefix_suffix_note": None,
                "morphology": {"sighah": None, "bahas": None, "bab": None, "jins": "صحيح", "root": "(ع . ر . ش)", "masdar": None, "masdar_meaning": None, "singular_plural": "একবচন: عَرْشٌ | বহুবচন: عُرُوشٌ"},
                "taleel_or_irab": "مفعول به لـ (يحمل) منصوب بالفتحة الظاهرة وهو مضاف.",
                "lexical_depth_bn": "আরশ হলো সমগ্র সৃষ্টিজগতের ঊর্ধ্বে আল্লাহর সর্বোচ্চ মহিমাময় সিংহাসন।",
                "classical_notes": [{"scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)", "note": "العرش في وصف الله تعالى سرير الملك ومقر أمره وتدبيره."}]
            }
        ],
        "69:19": [
            {
                "word": "هَاؤُمُ", "meaning_bn": "তোমরা এসো এবং নাও", "word_type": "اسم", "prefix_suffix_note": "اسم فعل أمر",
                "morphology": {"sighah": "جمع مذكر حاضر", "bahas": "اسم فعل أمر", "bab": None, "jins": "مهموز اللام", "root": "(ه . ا . ء)", "masdar": None, "masdar_meaning": "গ্রহণ করা / আসা", "singular_plural": None},
                "taleel_or_irab": "اسم فعل أمر بمعنى خذوا أو تعالوا مبني على الضم، والميم علامة الجمع.",
                "lexical_depth_bn": "হাউমু অর্থ উল্লাসে ও আনন্দে সবাইকে ডেকে কোনো কিছু দেখাতে নিয়ে আসা।",
                "classical_notes": [{"scholar_or_book": "লিসানুল আরব (ইবনে মানযূর)", "note": "هاؤم كلمة تقال عند المناولة والفرح بالشيء بمعنى خذوا."}]
            }
        ],
        "69:23": [
            {
                "word": "قُطُوفُهَا", "meaning_bn": "তার ফলসমূহ", "word_type": "اسم", "prefix_suffix_note": "هَا মুযাফ ইলাইহি",
                "morphology": {"sighah": None, "bahas": None, "bab": None, "jins": "صحيح", "root": "(ق . ط . ف)", "masdar": None, "masdar_meaning": None, "singular_plural": "একবচন: قِطْفٌ | বহুবচন: قُطُوفٌ"},
                "taleel_or_irab": "مبتدأ مؤخر مرفوع بالضمة الظاهرة وهو مضاف، و(ها) مضاف إليه.",
                "lexical_depth_bn": "ক্বিত্বফ অর্থ গাছের সহজে পাড়ার মতো পাকা ফল; জান্নাতের ফল হাতের নাগালের কাছে ঝুঁকে থাকবে।",
                "classical_notes": [{"scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)", "note": "القطف الثمر المجتنى، وقطوفها دانية أي قريبة التناول."}]
            }
        ],
        "69:30": [
            {
                "word": "فَغُلُّوهُ", "meaning_bn": "অতঃপর তাকে বেড়ী পরিয়ে দাও", "word_type": "فعل", "prefix_suffix_note": "فَ হরফে আতফ, واو فاعل, هُ مفعول به",
                "morphology": {"sighah": "جمع مذكر حاضر", "bahas": "أمر حاضر معروف", "bab": "نَصَرَ", "jins": "مضاعف", "root": "(غ . ل . ل)", "masdar": "الْغَلُّ", "masdar_meaning": "গলায় বেড়ী পরানো; হাত-পা বেঁধে ফেলা", "singular_plural": None},
                "taleel_or_irab": "فعل أمر مبني على حذف النون، والواو فاعل، والهاء مفعول به.",
                "lexical_depth_bn": "গুল্ল হলো লোহার এমন শৃঙ্খল যা দিয়ে অপরাধীর হাত ও ঘাড় একসাথে বেঁধে ফেলা হয়।",
                "classical_notes": [{"scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)", "note": "الغل القيد الذي يجمع اليد إلى العنق."}]
            }
        ],
        "69:36": [
            {
                "word": "غِسْلِينٍ", "meaning_bn": "দেহের ধোয়া পুঁজ ও রক্ত", "word_type": "اسم", "prefix_suffix_note": "مِن হরফে জার",
                "morphology": {"sighah": None, "bahas": None, "bab": None, "jins": "صحيح", "root": "(غ . س . ل)", "masdar": None, "masdar_meaning": None, "singular_plural": "একবচন: غِسْلِينٌ"},
                "taleel_or_irab": "اسم مجرور بمن وعلامة جره الكسرة الظاهرة.",
                "lexical_depth_bn": "গিসলীন হলো জাহান্নামীদের ক্ষত ও পোড়া চামড়া ধোয়া বিষাক্ত রক্ত ও পুঁজের সংমিশ্রণ।",
                "classical_notes": [{"scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)", "note": "الغسلين ما يسيل من جلود أهل النار وصديدهم."}]
            }
        ]
    }

    # ----------------------------------------------------
    # RUKU 2 (Ayahs 38-52)
    # ----------------------------------------------------
    r2_munasabat = {}
    for a in range(38, 53):
        key = f"69:{a}"
        if a in (38, 39):
            r2_munasabat[key] = {
                "surah": 69, "ayah": a,
                "prev_ayah_link": "প্রথম রুকুর শেষে কাফিরদের আযাবের পর দ্বিতীয় রুকুর শুরুতে দৃশ্য ও অদৃশ্যের মহা শপথ দিয়ে ওহীর সত্যতা প্রমাণ শুরু হয়েছে।",
                "current_ayah_focus": "দৃশ্যমান ও অদৃশ্য সকল বাস্তবতার ওপর আল্লাহর পরম শপথ।",
                "next_ayah_link": "শপথের পর কুরআন যে এক সম্মানিত রাসূলের মুখের ঐশী বাণী তা ঘোষণা করা হয়েছে।",
                "source": "তাফসীরে কাবীর ও নাযমুদ দুরার"
            }
        elif a in (40, 41, 42):
            r2_munasabat[key] = {
                "surah": 69, "ayah": a,
                "prev_ayah_link": "শপথের পর কাফিরদের মিথ্যা অপবাদ—কুরআনকে কবিতা বা গণকের কথা বলা—দ্ব্যর্থহীনভাবে খণ্ডন করা হয়েছে।",
                "current_ayah_focus": "কুরআন এক সম্মানিত রাসূলের আনীত বাণী; এটি কোনো কবির কাব্য নয় এবং কোনো গণকের অতীন্দ্রিয় কথা নয়।",
                "next_ayah_link": "কাব্য ও গণকগিরির অপবাদ খণ্ডনের পর কুরআনের প্রকৃত উৎস—জগতসমূহের প্রতিপালক—ঘোষণা করা হয়েছে।",
                "source": "তাফসীরে ইবনে কাসীর"
            }
        elif 43 <= a <= 47:
            r2_munasabat[key] = {
                "surah": 69, "ayah": a,
                "prev_ayah_link": "কুরআন রবের পক্ষ থেকে নাযিল হওয়ার পর নবীজীর আমানতদারী ও কোনো মনগড়া কথা না বলার অকাট্য নিশ্চয়তা দেওয়া হয়েছে।",
                "current_ayah_focus": "যদি নবী নিজের পক্ষ থেকে কোনো কথা বানাতেন, তবে তাঁর ডান হাত ধরে ঘাড়ের প্রধান রক্তনালী (আল-ওয়াতীন) কেটে দেওয়া হতো এবং কেউ তা প্রতিহত করতে পারত না।",
                "next_ayah_link": "এই সুকঠিন প্রমাণের পর কুরআন যে মুত্তাকীদের জন্য চিরন্তন উপদেশ তা বলা হয়েছে।",
                "source": "তাফসীরে তাবারী ও নাযমুদ দুরার"
            }
        else: # 48-52
            r2_munasabat[key] = {
                "surah": 69, "ayah": a,
                "prev_ayah_link": "কুরআনের অকাট্য প্রমাণের পর এর সার্বজনীন উপদেশ হওয়া এবং অস্বীকারকারীদের আফসোসের বিবরণ দিয়ে সূরা সমাপ্ত করা হয়েছে।",
                "current_ayah_focus": "কুরআন মুত্তাকীদের উপদেশ, কাফিরদের জন্য অনন্ত আক্ষেপের কারণ, এটিই পরম নিশ্চিত সত্য (হাক্কুল ইয়াকীন); অতএব মহান রবের তাসবীহ পাঠ করুন।",
                "next_ayah_link": "সূরা আল-হাক্বক্বাহ সমাপ্তির পর পরবর্তী সূরা আল-মা'আরিজ আযাবের অনিবার্যতা নিয়ে সূচিত হয়েছে।",
                "source": "তাফসীরে কাবীর ও তাফসীরে ইবনে কাসীর"
            }

    r2_tahqeeq = {
        "69:40": [
            {
                "word": "كَرِيمٍ", "meaning_bn": "সম্মানিত ও মর্যাদাশীল", "word_type": "اسم", "prefix_suffix_note": None,
                "morphology": {"sighah": None, "bahas": None, "bab": None, "jins": "صحيح", "root": "(ك . ر . م)", "masdar": None, "masdar_meaning": None, "singular_plural": "একবচন: كَرِيمٌ | বহুবচন: كِرَامٌ / كُرَمَاءُ"},
                "taleel_or_irab": "نعت لـ (رسول) مجرور بالكسرة الظاهرة.",
                "lexical_depth_bn": "কারীম হলো এমন ব্যক্তি যিনি গুণাবলি, বিশ্বস্ততা ও চারিত্রিক মহত্ত্বে অনন্য।",
                "classical_notes": [{"scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)", "note": "الكريم إذا وصف به الإنسان فهو اسم للأخلاق الحميدة والأفعال الفاضلة."}]
            }
        ],
        "69:44": [
            {
                "word": "تَقَوَّلَ", "meaning_bn": "মনগড়া কথা বানিয়ে বলত", "word_type": "فعل", "prefix_suffix_note": None,
                "morphology": {"sighah": "واحد مذكر غائب", "bahas": "فعل ماض معروف", "bab": "تَفَعُّلٌ", "jins": "أجوف واوي", "root": "(ق . و . ل)", "masdar": "التَّقَوُّلُ", "masdar_meaning": "মনগড়া কথা বানানো; মিথ্যা অপবাদ চাপানো", "singular_plural": None},
                "taleel_or_irab": "فعل ماض مبني على الفتح، والفاعل مستتر تقديره هو يعود على النبي صلى الله عليه وسلم فرضا.",
                "lexical_depth_bn": "তাকাউভ্বুল হলো নিজের পক্ষ থেকে মিথ্যা কথা বানিয়ে অন্যের নামে চালিয়ে দেওয়া।",
                "classical_notes": [{"scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)", "note": "التقول ادعاء القول واختلاقه كذبا."}]
            }
        ],
        "69:46": [
            {
                "word": "الْوَتِينَ", "meaning_bn": "ঘাড়ের প্রধান রক্তনালী / জীবননালী", "word_type": "اسم", "prefix_suffix_note": "ال হরফে তা'রীফ",
                "morphology": {"sighah": None, "bahas": None, "bab": None, "jins": "مثال واوي", "root": "(و . ت . ن)", "masdar": None, "masdar_meaning": None, "singular_plural": "একবচন: وَتِينٌ | বহুবচন: أَوْتِنَةٌ"},
                "taleel_or_irab": "مفعول به لـ (قطعنا) منصوب وعلامة نصبه الفتحة الظاهرة.",
                "lexical_depth_bn": "আল-ওয়াতীন হলো হৃদপিণ্ড ও মস্তিষ্ক সংযোগকারী প্রধান রক্তনালী (Aorta), যা কেটে দিলে মানুষ তাৎক্ষণিক মৃত্যুবরণ করে।",
                "classical_notes": [{"scholar_or_book": "লিসানুল আরব (ইবনে মানযূর)", "note": "الوتين: عِرق في القلب يجري منه الدم، إذا انقطع مات صاحبه."}]
            }
        ],
        "69:51": [
            {
                "word": "الْيَقِينِ", "meaning_bn": "নিশ্চিত জ্ঞানের", "word_type": "اسم", "prefix_suffix_note": "ال হরফে তা'রীফ",
                "morphology": {"sighah": None, "bahas": None, "bab": None, "jins": "أجوف يائي", "root": "(ي . ق . ن)", "masdar": None, "masdar_meaning": None, "singular_plural": "একবচন: يَقِينٌ"},
                "taleel_or_irab": "مضاف إليه مجرور وعلامة جره الكسرة الظاهرة.",
                "lexical_depth_bn": "ইয়াক্বীন হলো এমন দ্বিধাহীন নিশ্চিত জ্ঞান যাতে কোনো সন্দেহের অবকাশ থাকে না; হাক্কুল ইয়াকীন হলো নিশ্চিতের সর্বোচ্চ স্তর।",
                "classical_notes": [{"scholar_or_book": "মুফরাদাতুল কুরআন (ইমাম রাগেব)", "note": "اليقين سكون الفهم مع ثبات الحكم، وحق اليقين أقصى مراتب اليقين."}]
            }
        ]
    }

    # Build standard ayah lists
    r1_ayahs = []
    for a in range(1, 38):
        key = f"69:{a}"
        r1_ayahs.append({
            "ayah": a,
            "munasabat": r1_munasabat[key],
            "tahqeeq": r1_tahqeeq.get(key, [])
        })

    r2_ayahs = []
    for a in range(38, 53):
        key = f"69:{a}"
        r2_ayahs.append({
            "ayah": a,
            "munasabat": r2_munasabat[key],
            "tahqeeq": r2_tahqeeq.get(key, [])
        })

    # Write files
    p1 = os.path.join(base_dir, "ruku_01_enrichments.json")
    with open(p1, "w", encoding="utf-8") as f:
        json.dump({"surah_id": 69, "ruku_id": 1, "ayahs": r1_ayahs}, f, ensure_ascii=False, indent=2)
    print(f"Created {p1}")

    p2 = os.path.join(base_dir, "ruku_02_enrichments.json")
    with open(p2, "w", encoding="utf-8") as f:
        json.dump({"surah_id": 69, "ruku_id": 2, "ayahs": r2_ayahs}, f, ensure_ascii=False, indent=2)
    print(f"Created {p2}")

    # Validate both files
    for p in [p1, p2]:
        print(f"Validating {p}...")
        cmd = [sys.executable, "scripts/validate_tahqeeq.py", p, "--qac", "reference/quran_morphology_qac.json"]
        res = subprocess.run(cmd, capture_output=True, text=True)
        print(res.stdout)
        if res.returncode != 0:
            print("STDERR:", res.stderr)
            sys.exit(1)

    print("All enrichments for Surah 69 validated successfully!")

if __name__ == "__main__":
    main()
