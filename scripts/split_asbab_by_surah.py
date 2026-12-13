"""Split harvested raw Asbab al-Nuzul books (14582, 95559, 11314, 2247, 11547) into per-Surah source dossiers (Surahs 24-114)."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORK_DIR = ROOT / "reference" / "asbab_nuzul_24_114"
RAW_DIR = WORK_DIR / "raw"
DOSSIER_DIR = WORK_DIR / "per_surah_raw"
QURAN_JSON = WORK_DIR / "quran_24_114.json"

ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


def to_int(s: str) -> int:
    return int(s.translate(ARABIC_DIGITS))


def normalize_ar_heading(s: str) -> str:
    s = re.sub(r"[\u064b-\u065f\u0670\u0640]", "", s)
    s = s.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ٱ", "ا").replace("ة", "ه").replace("ى", "ي")
    return re.sub(r"\s+", " ", s).strip()


SURAH_ALIASES: dict[int, list[str]] = {
    24: ["سورة النور"],
    25: ["سورة الفرقان"],
    26: ["سورة الشعراء"],
    27: ["سورة النمل"],
    28: ["سورة القصص"],
    29: ["سورة العنكبوت"],
    30: ["سورة الروم"],
    31: ["سورة لقمان"],
    32: ["سورة السجدة"],
    33: ["سورة الاحزاب"],
    34: ["سورة سبا"],
    35: ["سورة فاطر", "سورة فاطر او الملائكة"],
    36: ["سورة يس"],
    37: ["سورة الصافات"],
    38: ["سورة ص"],
    39: ["سورة الزمر"],
    40: ["سورة غافر"],
    41: ["سورة فصلت", "سورة حم السجدة"],
    42: ["سورة الشورى"],
    43: ["سورة الزخرف"],
    44: ["سورة الدخان"],
    45: ["سورة الجاثية"],
    46: ["سورة الاحقاف"],
    47: ["سورة محمد"],
    48: ["سورة الفتح"],
    49: ["سورة الحجرات"],
    50: ["سورة ق"],
    51: ["سورة الذاريات"],
    52: ["سورة الطور"],
    53: ["سورة النجم"],
    54: ["سورة القمر"],
    55: ["سورة الرحمن"],
    56: ["سورة الواقعة"],
    57: ["سورة الحديد"],
    58: ["سورة المجادلة"],
    59: ["سورة الحشر"],
    60: ["سورة الممتحنة"],
    61: ["سورة الصف"],
    62: ["سورة الجمعة"],
    63: ["سورة المنافقون"],
    64: ["سورة التغابن"],
    65: ["سورة الطلاق"],
    66: ["سورة التحريم"],
    67: ["سورة الملك", "سورة تبارك"],
    68: ["سورة القلم", "سورة ن"],
    69: ["سورة الحاقة"],
    70: ["سورة المعارج"],
    71: ["سورة نوح"],
    72: ["سورة الجن"],
    73: ["سورة المزمل"],
    74: ["سورة المدثر"],
    75: ["سورة القيامة"],
    76: ["سورة الانسان"],
    77: ["سورة المرسلات"],
    78: ["سورة النبا"],
    79: ["سورة النازعات"],
    80: ["سورة عبس"],
    81: ["سورة التكوير"],
    82: ["سورة الانفطار"],
    83: ["سورة المطففين"],
    84: ["سورة الانشقاق"],
    85: ["سورة البروج"],
    86: ["سورة الطارق"],
    87: ["سورة الاعلى"],
    88: ["سورة الغاشية"],
    89: ["سورة الفجر"],
    90: ["سورة البلد"],
    91: ["سورة الشمس"],
    92: ["سورة الليل"],
    93: ["سورة الضحى"],
    94: ["سورة الشرح", "سورة الم نشرح لك"],
    95: ["سورة التين"],
    96: ["سورة العلق"],
    97: ["سورة القدر"],
    98: ["سورة البينة"],
    99: ["سورة الزلزلة", "سورة اذا زلزلت"],
    100: ["سورة العاديات"],
    101: ["سورة القارعة"],
    102: ["سورة التكاثر"],
    103: ["سورة العصر"],
    104: ["سورة الهمزة"],
    105: ["سورة الفيل"],
    106: ["سورة قريش"],
    107: ["سورة الماعون", "سورة ارايت الماعون", "سورة ارايت"],
    108: ["سورة الكوثر"],
    109: ["سورة الكافرون", "سورة قل يا ايها الكافرون"],
    110: ["سورة النصر"],
    111: ["سورة المسد", "سورة تبت", "سورة اللهب"],
    112: ["سورة الاخلاص"],
    113: ["سورة المعوذتين", "سورة الفلق"],
    114: ["سورة المعوذتين", "سورة الناس"],
}

EXPECTED_SURAHS = {
    "book_14582": list(range(24, 114)),  # 113 & 114 share chapter 113 (المعوذتين)
    "book_95559": [24,25,28,29,30,31,33,36,38,39,41,42,43,44,46,48,49,54,56,57,58,59,60,61,62,63,64,66,72,74,75,79,80,83,93,96,97,108,111,112],
    "book_11314": [24,25,28,29,30,31,32,33,36,38,39,41,42,43,44,45,46,48,49,50,53,54,56,57,58,59,60,61,62,63,64,65,66,67,68,69,70,74,75,76,80,81,83,86,92,93,96,97,99,100,102,105,106,107,108,109,110,111,112],
    "book_2247": [24,25,26,28,29,30,31,32,33,34,35,36,37,38,39,40,41,42,43,44,45,46,47,48,49,50,51,52,53,54,55,56,57,58,59,60,61,62,63,64,65,66,68,69,70,72,73,74,75,76,77,78,79,80,81,82,83,86,87,88,89,93,94,95,96,97,99,100,102,104,106,107,108,109,110,111,112,113],
    "book_11547": [24,25,28,29,31,32,33,36,39,41,42,43,44,45,46,48,49,54,56,58,59,60,61,62,63,64,66,72,73,74,75,79,80,83,93,96,108,111],
}


def parse_shamela_pages(folder: Path, use_turath_id: bool = False) -> dict[int, str]:
    pages: dict[int, str] = {}
    for p in sorted(folder.glob("*.md")):
        if p.name == "tmp_page.json":
            continue
        txt = p.read_text(encoding="utf-8")
        chunks = re.split(r"(?=^### صفحة )", txt, flags=re.M)
        for ch in chunks:
            ch = ch.strip()
            if not ch.startswith("### صفحة "):
                continue
            first_line = ch.splitlines()[0]
            ch = re.sub(r"\n+>\s*\*القسم.*$", "", ch, flags=re.S)
            ch = re.sub(r"\n+\*للمزيد، استخدم.*$", "", ch, flags=re.S)
            ch = re.sub(r"\n+_\[Response truncated.*$", "", ch, flags=re.S)

            id_m = re.search(r"\[id=(\d+)\]", first_line)
            if use_turath_id:
                if id_m:
                    pid = int(id_m.group(1))
                else:
                    m = re.search(r"### صفحة\s+(?:([٠-٩\d]+)\s*/\s*)?([٠-٩\d]+)", first_line)
                    if not m:
                        continue
                    vol = to_int(m.group(1)) if m.group(1) else 1
                    pr = to_int(m.group(2))
                    if vol == 2 and 540 <= pr <= 559:
                        pid = pr + 515
                    elif vol == 3:
                        pid = pr + 1115
                    else:
                        continue
                if pid not in pages or id_m:
                    pages[pid] = ch
            else:
                m = re.search(r"### صفحة\s+(?:([٠-٩\d]+)\s*/\s*)?([٠-٩\d]+)", first_line)
                if not m:
                    continue
                pr = to_int(m.group(2))
                if pr not in pages or len(ch) > len(pages[pr]):
                    pages[pr] = ch
    return pages


def split_book_by_expected(book_key: str, pages: dict[int, str]) -> dict[int, str]:
    expected = EXPECTED_SURAHS[book_key]
    exp_idx = 0
    # Flatten lines with page markers preserved
    all_lines: list[str] = []
    for pid, txt in sorted(pages.items()):
        all_lines.extend(txt.splitlines())
        all_lines.append("")

    # Stop markers (end-matter appendices/indices)
    stop_norms = {"الخاتمه", "اهم المراجع التي نقلت منها", "فهرس الكتاب", "وهذا اخر الكتاب"}

    sections: dict[int, list[str]] = {}
    current_sid: int | None = None

    for line in all_lines:
        stripped = line.strip()
        if not stripped.startswith("###") and not stripped.startswith("_") and not stripped.startswith("("):
            s_clean = re.sub(r'["\':\.\[\]()ـ]', "", stripped)
            norm = normalize_ar_heading(s_clean)
            if any(norm.startswith(st) for st in stop_norms):
                break
            if exp_idx < len(expected) and len(norm) <= 45 and ("سوره " in norm or norm.startswith("سوره")):
                target_sid = expected[exp_idx]
                aliases = [normalize_ar_heading(re.sub(r'["\':\.\[\]()ـ]', "", a)) for a in SURAH_ALIASES[target_sid]]
                # Also look ahead in case a non-TOC heading check or exact match occurs
                matched = False
                if any(norm == a or norm.startswith(a + " ") or (target_sid == 113 and "المعوذتين" in norm) for a in aliases):
                    # If the previous non-empty line in the previous section was a page marker, move it to this new Surah
                    moved_header: list[str] = []
                    if current_sid is not None and sections[current_sid]:
                        while sections[current_sid] and sections[current_sid][-1].strip() == "":
                            sections[current_sid].pop()
                        if sections[current_sid] and sections[current_sid][-1].startswith("### صفحة "):
                            moved_header.append(sections[current_sid].pop())
                    current_sid = target_sid
                    sections[current_sid] = moved_header
                    exp_idx += 1
                    matched = True
                if matched:
                    sections[current_sid].append(line)
                    continue

        if current_sid is not None:
            sections[current_sid].append(line)

    # For 113 & 114 shared section in 14582 & 2247, attach same text to 114 too with note
    out = {sid: "\n".join(lines).strip() for sid, lines in sections.items()}
    if 113 in out and 114 not in out:
        out[114] = out[113]
    print(f"{book_key}: matched {exp_idx}/{len(expected)} expected Surah chapters!")
    if exp_idx < len(expected):
        print(f"  MISSING from {book_key}: {expected[exp_idx:]}")
    return out


def build_dossiers() -> None:
    DOSSIER_DIR.mkdir(parents=True, exist_ok=True)
    quran = json.loads(QURAN_JSON.read_text(encoding="utf-8"))

    books_spec = [
        ("book_14582", "الاستيعاب في بيان الأسباب (سليم الهلالي وآل نصر)", True),
        ("book_95559", "المحرر في أسباب نزول القرآن من خلال الكتب التسعة (خالد المزيني)", False),
        ("book_11314", "أسباب نزول القرآن (الواحدي - ت الحميدان)", False),
        ("book_2247", "لباب النقول في أسباب النزول (السيوطي)", False),
        ("book_11547", "الصحيح المسند من أسباب النزول (مقبل الوادعي)", False),
    ]

    split_data: dict[str, dict[int, str]] = {}
    for bkey, _, ut in books_spec:
        pages = parse_shamela_pages(RAW_DIR / bkey, use_turath_id=ut)
        split_data[bkey] = split_book_by_expected(bkey, pages)

    # Load surah_info if present
    s_info: dict[str, dict] = {}
    for f in sorted((RAW_DIR / "supplements").glob("surah_info_*.json")):
        s_info.update(json.loads(f.read_text(encoding="utf-8")))

    # Load mathur gaps if present
    mathur_by_surah: dict[int, list[tuple[int, str]]] = {}
    for f in sorted((RAW_DIR / "supplements").glob("mathur_gaps_p*.json")):
        gdata = json.loads(f.read_text(encoding="utf-8"))
        for k, v in gdata.items():
            if ":" not in k or not v or not str(v).strip():
                continue
            s_str, a_str = k.split(":", 1)
            cleaned_v = re.sub(r"\$\d+\$", "", str(v)).strip()
            mathur_by_surah.setdefault(int(s_str), []).append((int(a_str), cleaned_v))

    for sid in range(24, 115):
        s_meta = quran[str(sid)]
        parts = [f"# مصادر أسباب النزول — سورة {s_meta['name_ar']} ({sid}) — عدد الآيات: {s_meta['ayah_count']}\n"]
        parts.append("## النص العثماني لآيات السورة (مرجع رسمي)")
        for a_num in range(1, s_meta["ayah_count"] + 1):
            parts.append(f"- {sid}:{a_num} | ﴿{s_meta['ayahs'][str(a_num)]}﴾")
        parts.append("")
        if str(sid) in s_info:
            inf = s_info[str(sid)]
            parts.append(f"## معلومات السورة (مركز تفسير)\n- النوع: {inf.get('revelation_type')}\n- ترتيب النزول: {inf.get('revelation_order')}\n- الأهداف: {inf.get('objectives')}\n\n{inf.get('intro_ar', '')}\n")
        for bkey, btitle, _ in books_spec:
            sec = split_data[bkey].get(sid)
            if sec:
                parts.append(f"\n---\n\n## المصدر: {btitle}\n\n{sec}\n")
            else:
                parts.append(f"\n---\n\n## المصدر: {btitle}\n_لا يوجد باب خاص لهذه السورة في هذا الكتاب._\n")

        if sid in mathur_by_surah:
            parts.append("\n---\n\n## المصدر المكمل: موسوعة التفسير المأثور (معهد الإمام الشاطبي — آيات لم ترقم في الكتب الخمسة)\n")
            for a_num, mtxt in sorted(mathur_by_surah[sid]):
                parts.append(f"\n### الاستدراك للآية {sid}:{a_num}\n{mtxt}\n")

        (DOSSIER_DIR / f"surah_{sid:03d}.md").write_text("\n".join(parts), encoding="utf-8")

    print(f"Built {91} per-Surah dossiers in {DOSSIER_DIR} (with mathur supplements for {len(mathur_by_surah)} surahs)")


if __name__ == "__main__":
    build_dossiers()
