# -*- coding: utf-8 -*-
"""dedup_audit.py — তাকরার (ডুপ্লিকেশন) মাপার স্ক্রিপ্ট। কোনো ফাইল বদলায় না, শুধু পড়ে।

চালাও (প্রজেক্ট রুট থেকে):  python -X utf8 scripts/dedup_audit.py
অন্য জায়গা থেকে:            python -X utf8 dedup_audit.py "D:/আমার গবেষণা/জালালাইন"

(ক) বিল্ট ডেটায় (web/public/data) প্রতি-আয়াত ফিল্ডে কতটুকু টেক্সট একই আয়াতে কপি হয়ে বসেছে
(খ) সূত্র .md ফাইলে প্লেসহোল্ডার বাক্য কতবার এসেছে
"""
import os, re, sys, io, json, collections

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "web", "public", "data")
FIELDS = ["jalalayn", "comparative_tafsir", "shane_nuzul", "irab"]
PREFIX = re.compile(r"^\*\[উৎস:([^\]]*)\]\*")
PATS = {
    "nuzul-none": r"স্বতন্ত্র (?:কোনো )?শানে নুযূল[^।\n]{0,40}?(?:বর্ণিত হযনি|নেই|নহুঁ|হযনি)",
    "irab-placeholder": r"تفصيل إعراب الآية الكريمة",
}


def N(s):
    """একই বানানের ভিন্ন এনকোডিং (য় / য+ZWJ) সমান করে।"""
    return s.replace("\u200d", "").replace("\u200c", "").replace("\u09df", "\u09af")


chars, cat, onetext = collections.Counter(), collections.Counter(), collections.Counter()
for d in sorted((x for x in os.listdir(DATA) if x.isdigit()), key=int):
    for fn in sorted(os.listdir(os.path.join(DATA, d))):
        if not re.match(r"^ruku-\d+\.json$", fn):
            continue
        r = json.load(io.open(os.path.join(DATA, d, fn), encoding="utf-8"))
        for f in FIELDS:
            raw = [a.get(f) or "" for a in r.get("ayahs", [])]
            ne = [t for t in (PREFIX.sub("", t).strip() for t in raw) if t]
            chars[f, "total"] += sum(map(len, ne))
            chars[f, "unique"] += sum(map(len, set(ne)))
            onetext[f, "rukus"] += 1
            if ne and collections.Counter(ne).most_common(1)[0][1] / len(ne) >= 0.8:
                onetext[f, "one_text"] += 1
            for t in raw:
                m = PREFIX.match(t.strip())
                if not t.strip():
                    cat[f, "empty"] += 1
                elif not m:
                    cat[f, "per-ayah"] += 1
                elif "যৌথ" in N(m.group(1)):
                    cat[f, "joint-range"] += 1
                else:
                    cat[f, "WHOLE-RUKU-FALLBACK"] += 1

print("== (a) built data: copies in per-ayah fields ==")
gT = gU = 0
for f in FIELDS:
    T, U = chars[f, "total"], chars[f, "unique"]
    gT += T
    gU += U
    print(f"  {f:19s} repeated={100 * (T - U) // max(1, T):3d}%  "
          f"one-text-for->=80%-ayahs={onetext[f, 'one_text']}/{onetext[f, 'rukus']} rukus  "
          f"ayahs: per-ayah={cat[f, 'per-ayah']} joint-range={cat[f, 'joint-range']} "
          f"whole-ruku-fallback={cat[f, 'WHOLE-RUKU-FALLBACK']} empty={cat[f, 'empty']}")
print(f"  {'ALL':19s} total={gT:,} unique={gU:,} repeated={100 * (gT - gU) // max(1, gT)}%")

print("== (b) source .md placeholders (ruku files) ==")
occ, files, surahs = collections.Counter(), collections.defaultdict(set), collections.defaultdict(set)
for d in os.listdir(ROOT):
    if not re.match(r"^[0-9\u09e6-\u09ef]+_সূরা_", d) or not os.path.isdir(os.path.join(ROOT, d)):
        continue
    for f in os.listdir(os.path.join(ROOT, d)):
        if not (f.startswith("রুকু") and f.endswith(".md")):
            continue
        t = N(io.open(os.path.join(ROOT, d, f), encoding="utf-8").read())
        for name, p in PATS.items():
            n = len(re.findall(N(p), t))
            if n:
                occ[name] += n
                files[name].add(os.path.join(d, f))
                surahs[name].add(int(d.split("_")[0]))
for name in PATS:
    print(f"  {name:18s} occurrences={occ[name]} files={len(files[name])} surahs={sorted(surahs[name])}")
