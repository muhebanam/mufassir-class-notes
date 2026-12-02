import json
from pathlib import Path

BASE_DIR = Path("00_প্রজেক্ট_তথ্য")
DATA_DIR = Path("web/public/data")

with open(BASE_DIR / "ruku_map.json", encoding="utf-8") as f:
    ruku_map = json.load(f)

generic_stubs = []
for sid_str, s_info in ruku_map["surahs"].items():
    sid = int(sid_str)
    if sid < 24 or sid > 114:
        continue
    s_dir = DATA_DIR / str(sid)
    meta_f = s_dir / "meta.json"
    if not meta_f.exists():
        continue
    meta = json.loads(meta_f.read_text(encoding="utf-8"))

    for r_entry in meta["rukus"]:
        rid = r_entry["ruku_id"]
        ruku_f = s_dir / f"ruku-{rid}.json"
        if not ruku_f.exists():
            continue
        r_data = json.loads(ruku_f.read_text(encoding="utf-8"))

        for a in r_data["ayahs"]:
            a_num = a["ayah"]
            sn = a.get("shane_nuzul", "").strip()
            if "এই রুকুর আয়াতসমূহ সংশ্লিষ্ট ঐতিহাসিক" in sn:
                generic_stubs.append((sid, rid, a_num))

print(f"Total generic Shan-e-Nuzul stubs: {len(generic_stubs)}")
print()

# Group by surah
from collections import defaultdict
by_surah = defaultdict(list)
for sid, rid, a_num in generic_stubs:
    by_surah[sid].append((rid, a_num))

for sid in sorted(by_surah.keys()):
    print(f"Surah {sid}: {len(by_surah[sid])} stubs")
    for rid, a_num in by_surah[sid][:10]:
        print(f"  Ruku {rid}, Ayah {a_num}")
    if len(by_surah[sid]) > 10:
        print(f"  ... and {len(by_surah[sid]) - 10} more")