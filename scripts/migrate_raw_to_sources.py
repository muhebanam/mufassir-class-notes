# -*- coding: utf-8 -*-
"""raw (2.0-raw-mcp) -> jp-sources/1 মার্জ-কনভার্টার + §১/§৪ নরমালাইজার + ব্যাকটিক ফিক্স।

P0/B পাইলট-টুল। নিরাপদ ডিফল্ট: ড্রাই-রান সমর্থিত, বিদ্যমান _sources.json-এর ক্যাপচার মোছে না।

উদাহরণ:
  python scripts/migrate_raw_to_sources.py --surah 31 --ruku 1 --write-sources --normalize-s1 --normalize-s4 --fix-backticks
  python scripts/migrate_raw_to_sources.py --from-surah 24 --to-surah 114 --write-sources --normalize-s1 --normalize-s4 --fix-backticks --dry-run
"""
from __future__ import annotations
import argparse, io, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))

from jalalayn_pipeline.config import Config
from jalalayn_pipeline.project import Project
from jalalayn_pipeline.arabic import to_en
from jalalayn_pipeline.sources import (rows_from_legacy_raw, qiraat_rows_for,
                                       render_qiraat_table, seal, load_sources, save_sources,
                                       QIRAAT_NA)
from jalalayn_pipeline.util import read_json, sha256_text

SEC_RE = re.compile(r"(?m)^##\s+([০-৯0-9]+)\.\s")
AB_RE = re.compile(r"`([^`\n]*[\u0600-\u06FF][^`\n]*)`")
TEXTUAL_KINDS = {"turath_page", "shamela_page", "tafsir_mcp", "quran_mcp",
                 "hadith_mcp", "maher_hadith", "fiqh_fatwa"}


def spans(md: str) -> dict[int, tuple[int, int]]:
    ms = list(SEC_RE.finditer(md))
    out = {}
    for i, m in enumerate(ms):
        n = int(to_en(m.group(1)))
        end = ms[i + 1].start() if i + 1 < len(ms) else len(md)
        out[n] = (m.end(), end)
    return out


def build_captures(raw: dict) -> dict:
    caps = {}
    verses = [{"ayah": v["ayah_number"], "text_raw": v["text_raw"]}
              for v in raw.get("bahouth_verses", [])]
    if verses:
        caps["bah-v"] = seal({"id": "bah-v", "kind": "bahouth_verses",
                              "verses": verses, "tool": "legacy-raw"})
    rows = rows_from_legacy_raw(raw)
    if rows:
        caps["bah-q"] = seal({"id": "bah-q", "kind": "bahouth_qiraat",
                              "rows": rows, "tool": "legacy-raw"})
    for tp in raw.get("turath_pages", []) or []:
        b, p = tp.get("book_id"), tp.get("page_id")
        if b is None or p is None or not (tp.get("text_raw") or "").strip():
            continue
        cid = f"t{b}-p{p}"
        caps[cid] = seal({"id": cid, "kind": "turath_page", "book_id": b,
                          "page_id": p, "text": tp["text_raw"].strip(),
                          "book_title": tp.get("book_name", ""),
                          "covers_ayat": "surah", "tool": "legacy-raw"})
    return caps


def section_table_blocks(lines: list[str]) -> list[tuple[int, int]]:
    blocks, i = [], 0
    while i < len(lines):
        if lines[i].strip().startswith("|"):
            j = i
            while j + 1 < len(lines) and lines[j + 1].strip().startswith("|"):
                j += 1
            blocks.append((i, j))
            i = j + 1
        else:
            i += 1
    return blocks


def normalize_s1(md: str, proj: Project, sid: int, rid: int) -> tuple[str, int]:
    sp = spans(md)
    if 1 not in sp:
        return md, 0
    a, b = sp[1]
    lines = md[a:b].splitlines(keepends=True)
    changed = 0
    for (i, j) in section_table_blocks(lines):
        hdr = lines[i]
        if "আয়াত" not in hdr:
            continue
        for k in range(i + 2, j + 1):  # skip header+separator
            s = lines[k]
            parts = s.rstrip("\n").split("|")
            if len(parts) < 3:
                continue
            m = re.search(r"\d+", to_en(parts[1]))
            if not m:
                continue
            ayah = int(m.group())
            try:
                verse = proj.quran.verse(sid, ayah)
            except Exception:
                continue
            if parts[2].strip() != verse:
                parts[2] = f" {verse} "
                lines[k] = "|".join(parts) + ("\n" if s.endswith("\n") else "")
                changed += 1
        break  # only the first ayah table in §1
    return md[:a] + "".join(lines) + md[b:], changed


def normalize_s4(md: str, proj: Project, sid: int, rid: int, caps: dict) -> tuple[str, bool]:
    sp = spans(md)
    if 4 not in sp:
        return md, False
    a, b = sp[4]
    lines = md[a:b].splitlines(keepends=True)
    blocks = section_table_blocks(lines)
    qrows = qiraat_rows_for(caps)
    if not blocks:
        if not qrows:  # সারণি নেই ও পাঠভেদ নেই → ক্যানোনিকাল QIRAAT_NA (শিরোনাম-লাইন রেখে)
            nl = md.find("\n", a)
            if nl == -1 or nl >= b:
                return md[:a] + "\n\n" + QIRAAT_NA + "\n\n" + md[b:], True
            return md[:nl + 1] + "\n" + QIRAAT_NA + "\n\n" + md[b:], True
        return md, False
    i, j = blocks[0]
    rendered = render_qiraat_table(qrows)
    lines = lines[:i] + [x + "\n" for x in rendered.splitlines()] + lines[j + 1:]
    return md[:a] + "".join(lines) + md[b:], True


def fix_backticks(md: str) -> tuple[str, int]:
    n = [0]

    def repl(m):
        n[0] += 1
        return m.group(1)

    return AB_RE.sub(repl, md), n[0]


def process(proj, sid, rid, args, report):
    raw_path = proj.surah_dir(sid) / "_sources" / f"ruku_{rid:02d}_raw.json"
    raw = read_json(raw_path, {})
    if not raw:
        report.append((sid, rid, "NO_RAW", 0, False, 0, ""))
        return
    new_caps = build_captures(raw)

    if args.write_sources and not args.dry_run:
        caps = load_sources(proj, sid, rid)  # existing (may be empty)
        caps.update(new_caps)                # merge, never drop
        save_sources(proj, sid, rid, caps)

    md_path = proj.ruku_md_path(sid, rid)
    md0 = md_path.read_text(encoding="utf-8")
    md = md0
    ch1 = 0
    if args.normalize_s1:
        md, ch1 = normalize_s1(md, proj, sid, rid)
    done4 = False
    if args.normalize_s4:
        caps_for_q = dict(load_sources(proj, sid, rid))
        caps_for_q.update(new_caps)
        md, done4 = normalize_s4(md, proj, sid, rid, caps_for_q)
    chb = 0
    if args.fix_backticks:
        md, chb = fix_backticks(md)
    if not args.dry_run and md != md0:
        md_path.write_text(md, encoding="utf-8")
    n_ayah = len([c for c in new_caps.values() if c["kind"] == "turath_page"])
    report.append((sid, rid, "ok", ch1, done4, chb, n_ayah))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--surah", type=int)
    ap.add_argument("--ruku", type=int)
    ap.add_argument("--from-surah", type=int)
    ap.add_argument("--to-surah", type=int)
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--write-sources", action="store_true")
    ap.add_argument("--normalize-s1", action="store_true")
    ap.add_argument("--normalize-s4", action="store_true")
    ap.add_argument("--fix-backticks", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    proj = Project(Config(base_dir=str(ROOT)))
    if args.all:
        sids = list(range(24, 115))
    elif args.from_surah:
        sids = list(range(args.from_surah, (args.to_surah or args.from_surah) + 1))
    elif args.surah:
        sids = [args.surah]
    else:
        raise SystemExit("--surah / --from-surah / --all দিন")

    report = []
    for sid in sids:
        n = len(proj.surah(sid).rukus)
        rids = [args.ruku] if args.ruku else list(range(1, n + 1))
        for rid in rids:
            process(proj, sid, rid, args, report)

    changed = sum(1 for r in report if r[3] or r[4] or r[5])
    print(f"rukus={len(report)} | md_changed={changed} | s1_rows={sum(r[3] for r in report)} "
          f"| s4={sum(1 for r in report if r[4])} | backticks={sum(r[5] for r in report)}")
    bad = [r for r in report if r[2] != "ok"]
    if bad:
        print("NO_RAW:", bad)
    if args.dry_run:
        dst = Path.home() / "AppData/Local/Temp/kilo" / "migrate_report.tsv"
        with io.open(dst, "w", encoding="utf-8") as f:
            for r in report:
                f.write("\t".join(map(str, r)) + "\n")
        print("report:", dst)


if __name__ == "__main__":
    main()
