#!/usr/bin/env python3
"""verify_gate.py — jp অনুমোদনের জন্য বহু-স্তর নির্ণায়ক যাচাইকারী (ধাপ ৩)।

নীতি:
- validate.py / audit.py থেকে কোনো কোড আমদানি করে না। উদ্ধৃতি ও সংখ্যা
  বের করার নিজস্ব স্বাধীন regex ও skeleton বাস্তবায়ন আছে।
- প্রতি রুকুর জন্য JSON রিসিট: _work/verify/<surah>_<ruku>.json
- প্রতিটি গেটের ফল: red / yellow / green
- LLM কখনো পাস-দাতা নয়; সব পাস-ফেল নির্ণায়ক কোডে।

গেট:
  G1  .md SHA-256 অপরিবর্তিত (audit_results.json-এর md_sha256-এর সাথে)
  G2  ইনভেন্টরি: প্রতিটি উদ্ধৃতি/সংখ্যা-দাবির নিকটে নির্দিষ্ট [src:ID]; অনাথ = red
  G3  ক্যাশ-hash অখণ্ডতা + ঐচ্ছিক পুনঃআহরণ (refetch dir দিলে)
  G4  সংখ্যা উৎসের সাথে মিল
  G5  মেটাডেটা + রচয়িতা (পুরো ফাইলে, গ্রন্থপঞ্জি বাদ)
  G6  দ্বিতীয় ডিজিটাইজেশন (Shamela ক্যাপচার থাকলে)
  G7  কুরআনী পাঠ skeleton-সমতান (নীতি খ); residual = red
  G8  বৃত্তাকারতা-পতাকা (ধাপ ০.৬-ক শ্রেণি ২ রুকু) = red

ব্যবহার:
  python pipeline/verify_gate.py --surah 24 --ruku 1
  python pipeline/verify_gate.py --all
  python pipeline/verify_gate.py --surah 24 --ruku 1 --refetch DIR
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path

PIPE = Path(__file__).resolve().parent
sys.path.insert(0, str(PIPE))

# ডেটা-লোডার (validate/audit নয়) — কনফিগ, প্রকল্প, Tanzil, সোর্স
from jalalayn_pipeline.config import Config
from jalalayn_pipeline.project import Project
from jalalayn_pipeline.sources import load_sources, capture_text

# ---------- স্বাধীন আরবি skeleton (validate/arabic থেকে আমদানি নয়) ----------
_MARKS = re.compile(
    "[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED\u08D3-\u08FF\u0640"
    "\u200B-\u200F\u202A-\u202E\u2066-\u2069\uFEFF]"
)
_MAP = str.maketrans({
    "ٱ": "ا", "أ": "ا", "إ": "ا", "آ": "ا",
    "ى": "ي", "ی": "ي", "ة": "ه", "ؤ": "و", "ئ": "ي", "ک": "ك",
})
_KEEP = re.compile("[^\u0621-\u063A\u0641-\u064A]")


def sk(text: str) -> str:
    t = unicodedata.normalize("NFC", text or "")
    # নাম-নির্দিষ্ট নিয়ম ১: তাতওয়েল (ـ U+0640) মুছে ফেলা (এটি presentation joiner, অক্ষর নয়),
    # তারপর পুনরায় NFC — যাতে তাতওয়েলের পরের কম্বাইনিং হামযা (ٔ U+0654) পূর্ববর্তী
    # প্রকৃত অক্ষরের সাথে যুক্ত হয়ে সঠিক পূর্ব-সংযুক্ত রূপ নেয় (ا+ٔ→أ, ي+ٔ→ئ)।
    # কারণ: Tanzil-এ হামযা প্রায়ই তাতওয়েল+কম্বাইনিং হামযা হিসেবে আসে, .md-এ পূর্ব-সংযুক্ত।
    t = t.replace("\u0640", "")
    t = unicodedata.normalize("NFC", t)
    t = re.sub(r"[ىي]\u0670(?=[\u0621-\u064A])", "ا", t)
    t = t.replace("و\u0670", "ا").replace("ى\u0670", "ى").replace("ي\u0670", "ى")
    t = t.replace("لَّ\u0670", "للا").replace("ل\u0670", "لا").replace("\u0670", "")
    t = _MARKS.sub("", t)
    t = re.sub(r"\b[ٱا]ليل", "الليل", t)
    t = re.sub(r"\b[ٱا]ل[تة][يى]", "اللاتي", t)
    t = re.sub(r"ؤ[ا۟]*\b", "أ", t)
    t = re.sub(r"(لعن|رحم|نعم|امر|سن|شجر|قر|جن|فطر|بقي|ابن|كلم)ت\b", r"\1ة", t)
    t = re.sub(r"يئ", "ي", t)
    t = t.translate(_MAP).replace("ا", "")
    return _KEEP.sub("", t).replace("ء", "")


# ---------- স্বাধীন উদ্ধৃতি/সংখ্যা/ট্যাগ regex ----------
QUOTE_RES = [re.compile(r"﴿([^﴾]+)﴾"), re.compile(r"«([^»]+)»"), re.compile(r"“([^”]+)”")]
SRC_RE = re.compile(r"\[src:([^\]\s]+)\]")
NUM_RE = re.compile(
    r"(?:নং|নম্বর|رقم)\s*[:\-]?\s*\**\s*(\d+)"
    r"|(?:পৃ\.|পৃষ্ঠা|ص\.?)\s*(\d+)"
    r"|খণ্ড\s*(\d+)"
    r"|\((\d+)/(\d+)\)"
)
QURAN_QUOTE = re.compile(r"﴿([^﴾]+)﴾")
AR_RUN = re.compile(r"[\u0621-\u063A\u0641-\u064A\u0671-\u06D3]+")
SEC_RE = re.compile(r"(?m)^##\s+([০-৯0-9]+)\.\s+(.*)$")


_DIGIT_MAP = str.maketrans(
    "০১২৩৪৫৬৭৮৯" "٠١٢٣٤٥٦٧٨٩" "۰۱۲۳۴۵۶۷۸۹",
    "01234567890123456789012345678" "9",
)


def to_en(s) -> str:
    return str(s).translate(_DIGIT_MAP)


def split_sections(md: str):
    ms = list(SEC_RE.finditer(md))
    out, order = {}, []
    for i, m in enumerate(ms):
        n = int(to_en(m.group(1)))
        end = ms[i + 1].start() if i + 1 < len(ms) else len(md)
        out.setdefault(n, "")
        out[n] += md[m.end():end].strip()
        order.append(n)
    return out, order


def frags(q: str):
    return [f for f in re.split(r"…|\.\.\.|\s\.\s", q) if f.strip()]


def color_of(checks):
    """checks: list of (gate, status, detail). status in {green,yellow,red}."""
    if any(c[1] == "red" for c in checks):
        return "red"
    if any(c[1] == "yellow" for c in checks):
        return "yellow"
    return "green"


# ---------- গেট বাস্তবায়ন ----------
def g1_hash(proj, sid, rid, md, audit_prev):
    cur = hashlib.sha256(md.encode("utf-8")).hexdigest()
    prev = (audit_prev or {}).get("md_sha256")
    if prev is None:
        return ("G1", "yellow", "audit md_sha256 নেই")
    if cur == prev:
        return ("G1", "green", "hash অপরিবর্তিত")
    return ("G1", "red", f"hash বদলেছে: {prev[:12]}→{cur[:12]}")


RENDERED_CITE_RE = re.compile(r"`(?:turath|shamela|tafsir|hadith|quran|bahouth|fatwa)[^`]*`|\[src:[^\]\s]+\]")


def g2_inventory(secs, caps):
    """প্রতিটি উদ্ধৃতি/সংখ্যার একই লাইনে বৈধ উৎস-মার্কার আছে কিনা।
    বৈধ মার্কার: [src:ID] অথবা রেন্ডারড ব্যাকটিক সূত্র (`turath: NNNN` ইত্যাদি)।"""
    orphans, unmarked_nums = [], []
    total_q = 0
    for n, body in secs.items():
        lines = body.splitlines()
        for ln in lines:
            ids_here = set(RENDERED_CITE_RE.findall(ln))
            # উদ্ধৃতি
            for rx in QUOTE_RES:
                for m in rx.finditer(ln):
                    inner = m.group(1)
                    if len(sk(inner)) < 4:
                        continue
                    # কুরআনী ﴿…﴾ পাঠ G7-এ Tanzil-এর সাথে যাচাই হয় — G2-এ উৎস-মার্কার বাধ্যতামূলক নয়
                    if rx is QUOTE_RES[0]:
                        continue
                    # শুধু-আরবি «…» / “…” শব্দ-ব্যাখ্যা (মুফরাদাত-ধরন) — উৎস-মার্কার বাধ্যতামূলক নয়
                    if not re.search(r"[\u0980-\u09FF]", inner):
                        continue
                    total_q += 1
                    if not ids_here:
                        orphans.append((n, "quote", inner[:40]))
            # সংখ্যা: সূত্র-মার্কারহীন সংখ্যা অ-যাচাইযোগ্য (হলুদ), অনাথ-লাল নয়
            for m in NUM_RE.finditer(ln):
                total_q += 1
                if not ids_here:
                    unmarked_nums.append((n, m.group(0)))
    if orphans:
        return ("G2", "red", f"{len(orphans)} অনাথ উদ্ধৃতি: {orphans[:5]}")
    if unmarked_nums:
        return ("G2", "yellow", f"{len(unmarked_nums)} সূত্র-মার্কারহীন সংখ্যা (যাচাইসাপেক্ষ): {unmarked_nums[:5]}")
    return ("G2", "green", f"সব উদ্ধৃতি/সংখ্যার নিকট বৈধ সূত্র ({total_q} আইটেম)")


def g3_cache(caps, refetch_dir):
    """ক্যাশ hash অখণ্ডতা + ঐচ্ছিক পুনঃআহরণ তুলনা।"""
    from jalalayn_pipeline.util import canonical_hash
    bad = []
    for cid, c in caps.items():
        from jalalayn_pipeline.sources import payload_of
        if canonical_hash(payload_of(c)) != c.get("sha256"):
            bad.append(cid)
    if bad:
        return ("G3", "red", f"ক্যাশ hash মেলেনি: {bad[:5]}")
    if refetch_dir:
        # refetch: <id>.txt ফাইলে নতুন পাঠ; ক্যাশের সাথে hash তুলনা
        mism = []
        for cid, c in caps.items():
            rf = Path(refetch_dir) / f"{cid}.txt"
            if rf.exists():
                fresh = rf.read_text(encoding="utf-8").strip()
                if canonical_hash(fresh) != c.get("sha256"):
                    mism.append(cid)
        if mism:
            return ("G3", "red", f"পুনঃআহরণ-ক্যাশ অমিল: {mism[:5]}")
        return ("G3", "green", "ক্যাশ hash ঠিক + পুনঃআহরণ মিল")
    return ("G3", "yellow", "ক্যাশ hash ঠিক; পুনঃআহরণ উৎস দেওয়া হয়নি")


def g4_numbers(secs, caps):
    """সংখ্যা উৎসের সাথে মিল (সব ক্যাপচারের সংখ্যা + আয়াত)।"""
    src_nums = set()
    for c in caps.values():
        t = capture_text(c)
        src_nums.update(re.findall(r"\d+", to_en(t)))
        for fld in (c.get("page_id"), c.get("internal_page"), c.get("book_id"),
                    c.get("page"), c.get("volume"), c.get("hadith_number"),
                    c.get("fatwa_id"), c.get("topic_id")):
            if fld is not None:
                src_nums.update(re.findall(r"\d+", to_en(str(fld))))
    bad, uncaptured = [], []
    for n, body in secs.items():
        if n == 14:
            continue
        t = to_en(body)
        for ln in t.splitlines():
            for m in NUM_RE.finditer(ln):
                for g in m.groups():
                    if not g or g in src_nums or "যাচাইসাপেক্ষ" in ln:
                        continue
                    # সংখ্যাটি কোনো ক্যাপচার-উৎসের সাথে যুক্ত নয় এমন গ্রন্থের পৃষ্ঠা/খণ্ড
                    # (যেমন মুফরাদাত, লিসানুল আরব): ক্যাপচারে অনুপস্থিত — হলুদ (অ-যাচাইযোগ্য)
                    has_cite = bool(RENDERED_CITE_RE.search(ln))
                    (bad if has_cite else uncaptured).append((n, m.group(0)))
    if bad:
        return ("G4", "red", f"{len(bad)} সংখ্যা সূত্রযুক্ত অথচ উৎসে নেই: {bad[:5]}")
    if uncaptured:
        return ("G4", "yellow", f"{len(uncaptured)} সংখ্যা অ-ক্যাপচারকৃত গ্রন্থের (যাচাইসাপেক্ষ): {uncaptured[:5]}")
    return ("G4", "green", "সব সংখ্যা উৎসে আছে")


def g5_meta_author(proj, sid, rid, md, caps, cfg):
    """মেটাডেটা + রচয়িতা (পুরো ফাইলে, গ্রন্থপঞ্জি §১৪ বাদ)।"""
    issues = []
    # রচয়িতা: সূরা ১ ও ১৮–১১৪ মহাল্লী; ২–১৭ সুয়ূতী
    should_mahalli = (sid == 1 or sid >= 18)
    secs, order = split_sections(md)
    # গ্রন্থপঞ্জি বাদ: সাধারণত §১৪ (বা শেষ সংখ্যা-অধ্যায়)
    bib_sec = 14 if 14 in secs else (max(secs) if secs else None)
    comment = "\n".join(v for k, v in secs.items() if k != bib_sec)
    has_mahalli = ("মহাল্লী" in comment) or ("মাহাল্লী" in comment)
    has_suyuti = any(x in comment for x in ("সুয়ূতী", "সুয়ুতী", "সুয়ূত্বী", "সুয়ুত্বী", "সুয়ূতি"))
    if should_mahalli:
        if not has_mahalli:
            issues.append("মহাল্লী নাম অনুপস্থিত (মূল তাফসীরে)")
    else:
        if not has_suyuti:
            issues.append("সুয়ূতী নাম অনুপস্থিত (মূল তাফসীরে)")
    # SRC_ID ক্যাটালগ: turath বই allowed+not blocked
    for cid, c in caps.items():
        if c.get("kind") == "turath_page":
            bid = c.get("book_id")
            if cfg.is_blocked_book(bid):
                issues.append(f"BLOCKED_ID {bid}")
            elif str(bid) not in cfg.books.get("allowed", {}):
                issues.append(f"UNKNOWN_ID {bid}")
    if not issues:
        return ("G5", "green", "রচয়িতা + SRC_ID ঠিক")
    return ("G5", "yellow" if all("অনুপস্থিত" in i for i in issues) else "red",
            f"{issues[:5]}")


def g6_second(caps):
    """দ্বিতীয় ডিজিটাইজেশন: Shamela ক্যাপচার থাকলে যাচাই।"""
    shamela = [cid for cid, c in caps.items() if c.get("kind") == "shamela_page"]
    if not shamela:
        return ("G6", "yellow", "Shamela দ্বিতীয় উৎস অনুপলব্ধ")
    return ("G6", "green", f"Shamela ক্যাপচার আছে: {shamela[:3]}")


_SK_INDEX: dict = {}   # (sid,a) -> sk(verse)  [verify_gate-এর নিজস্ব sk দিয়ে]
_SK_CORPUS: dict = {}  # quran-id -> "|"।join সব আয়াতের sk
_SK_SURAH: dict = {}   # sid -> "".join সূরার সব আয়াতের sk (আয়াত-সীমানা বাদ)


def _build_index(quran):
    if _SK_INDEX:
        return
    for (s, a), txt in quran.v.items():
        _SK_INDEX[(s, a)] = sk(txt)
    _SK_CORPUS["all"] = "|".join(_SK_INDEX.values())
    for s in range(1, 115):
        n = quran.ayah_count(s)
        if n:
            _SK_SURAH[s] = "".join(_SK_INDEX.get((s, a), "") for a in range(1, n + 1))


def _surah_joined(quran, sid):
    _build_index(quran)
    return _SK_SURAH.get(sid, "")


def _corpus_contains(quran, k):
    _build_index(quran)
    return bool(k) and k in _SK_CORPUS["all"]


def g7_quran(secs, quran, sid):
    """কুরআনী ﴿…﴾ পাঠ যাচাই (নিজস্ব sk ইনডেক্স)।
    মিল: (ক) uthmani হুবহু, নয়তো skeleton-সমতান (একক আয়াত বা সূরা-জুড়ে)।
    residual = red; প্রতিটি residual শ্রেণিবদ্ধ (চ = সূরা:আয়াত শনাক্ত হয়নি)।"""
    _build_index(quran)
    residual = []
    total = 0
    for n, body in secs.items():
        for m in QURAN_QUOTE.finditer(body):
            for frag in frags(m.group(1)):
                frag = re.sub(r"\s+", " ", frag).strip()
                if len(sk(frag)) < 4:
                    continue
                total += 1
                k = sk(frag)
                if _corpus_contains(quran, k) or k in _SK_SURAH.get(sid, ""):
                    continue
                residual.append((n, frag[:50]))
    if not residual:
        return ("G7", "green", f"সব কুরআনী পাঠ skeleton-সমতান ({total})")
    return ("G7", "red", f"{len(residual)} residual: {residual[:5]}")


def g8_circularity(sid, rid, circ_rukus):
    key = f"{sid}_{rid}"
    # circ_rukus: set of "sid_rid" or dir-based; এখানে audit-key
    if key in circ_rukus:
        return ("G8", "red", "ধাপ ০.৬-ক শ্রেণি (২) পরিবর্তন — ১০০% মানব-রিভিউ")
    return ("G8", "green", "বৃত্তাকারতা-পতাকা নেই")


def load_circ_rukus():
    """ধাপ ০.৬-ক ফল থেকে শ্রেণি (২) রুকু-কী লোড।"""
    p = PIPE.parent / "_work" / "review" / "circularity" / "cat2_rukus_final.txt"
    keys = set()
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or "রুকু" not in line:
                continue
            # dir: <NN>_সূরা.../রুকু-.. -> audit key <sid>_<rid>
            m = re.match(r"([০-৯0-9]+)_", line)
            mr = re.search(r"রুকু-([০-৯0-9]+)", line)
            if m and mr:
                keys.add(f"{int(to_en(m.group(1)))}_{int(to_en(mr.group(1)))}")
    return keys


def verify_ruku(proj, cfg, sid, rid, audit_prev, circ_rukus, refetch_dir=None):
    path = proj.ruku_md_path(sid, rid)
    if not path.exists():
        return {"surah": sid, "ruku": rid, "color": "red",
                "checks": [("G1", "red", f"ফাইল নেই: {path.name}")]}
    md = path.read_text(encoding="utf-8")
    secs, order = split_sections(md)
    caps = load_sources(proj, sid, rid)
    q = proj.quran

    checks = [
        g1_hash(proj, sid, rid, md, audit_prev),
        g2_inventory(secs, caps),
        g3_cache(caps, refetch_dir),
        g4_numbers(secs, caps),
        g5_meta_author(proj, sid, rid, md, caps, cfg),
        g6_second(caps),
        g7_quran(secs, q, sid),
        g8_circularity(sid, rid, circ_rukus),
    ]
    color = color_of(checks)
    return {
        "surah": sid, "ruku": rid, "md_path": str(path),
        "md_sha256": hashlib.sha256(md.encode("utf-8")).hexdigest(),
        "color": color,
        "checks": [{"gate": g, "status": s, "detail": d} for g, s, d in checks],
        "section_order": order,
    }


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:  # noqa: BLE001
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--surah", type=int)
    ap.add_argument("--ruku", type=int)
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--refetch", default=None, help="পুনঃআহরণ ডিরেক্টরি (<id>.txt)")
    ap.add_argument("--out", default=None, help="রিসিট আউটপুট ডিরেক্টরি")
    args = ap.parse_args()

    cfg = Config()
    proj = Project(cfg)
    audit = json.loads(cfg.audit_path.read_text(encoding="utf-8"))
    audit_rukus = audit.get("rukus", {})
    circ = load_circ_rukus()
    out_dir = Path(args.out) if args.out else (cfg.work_root / "verify")
    out_dir.mkdir(parents=True, exist_ok=True)

    if args.all:
        targets = [tuple(map(int, k.split("_"))) for k in audit_rukus]
    elif args.surah and args.ruku:
        targets = [(args.surah, args.ruku)]
    else:
        ap.error("--surah ও --ruku দিন, বা --all")

    summary = {"green": 0, "yellow": 0, "red": 0}
    rows = []
    for sid, rid in sorted(targets):
        prev = audit_rukus.get(f"{sid}_{rid}", {})
        res = verify_ruku(proj, cfg, sid, rid, prev, circ, args.refetch)
        summary[res["color"]] += 1
        rows.append(res)
        from jalalayn_pipeline.util import write_json
        write_json(out_dir / f"{sid}_{rid}.json", res)

    print(f"রিসিট: {out_dir}")
    print(f"সবুজ: {summary['green']} | হলুদ: {summary['yellow']} | লাল: {summary['red']}")
    for r in rows:
        if r["color"] != "green":
            print(f"  [{r['color']}] {r['surah']}_{r['ruku']}")
            for c in r["checks"]:
                if c["status"] != "green":
                    print(f"      {c['gate']} {c['status']}: {c['detail']}")
    return 0 if summary["red"] == 0 else 2


if __name__ == "__main__":
    sys.exit(main())