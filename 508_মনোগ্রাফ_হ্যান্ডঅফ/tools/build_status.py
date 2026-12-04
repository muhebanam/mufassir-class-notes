#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""৫০৮ থিমেটিক মনোগ্রাফ হ্যান্ডঅফ স্ট্যাটাস জেনারেটর।

এই স্ক্রিপ্ট হ্যান্ডঅফ ফোল্ডারের completed/essays/*.md, arabic_source/*.json
এবং মূল প্রকল্পের web/public/data/topics/*.json পড়ে সম্পূর্ণ স্ট্যাটাস,
তালিকা, যাচাই-রিপোর্ট ও রিভিউ কিউ তৈরি করে।
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

HANDOFF = Path(__file__).resolve().parents[1]
PROJECT = HANDOFF.parent
ESSAYS = HANDOFF / "completed" / "essays"
SOURCE = HANDOFF / "arabic_source"
REPORTS = HANDOFF / "reports"
REMAINING = HANDOFF / "remaining"
WEB_TOPICS = PROJECT / "web" / "public" / "data" / "topics"

BN_DIGITS = "০১২৩৪৫৬৭৮৯"
CHAPTERS = [f"## {d}." for d in BN_DIGITS[1:7]]
TAFSIR_NAMES = ["তাবারী", "ইবনে কাসীর", "কুরতুবী", "জালালাইন"]
PLACEHOLDERS = [r"\[src:", r"TODO", r"FIXME", r"\[\.\.\.\]", r"placehold", r"লিখা বাকি"]
QURAN_RE = re.compile(r"[\uFD3F](.*?)[\uFD3E]", re.S)


def read_json(path: Path) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def words(text: str) -> int:
    return len([w for w in text.split() if w.strip()])


def normalize_para(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def para_hashes(text: str) -> list[str]:
    parts = re.split(r"\n\s*\n", text)
    out = []
    for p in parts:
        p = normalize_para(p)
        if len(p) >= 120:
            out.append(hashlib.sha1(p.encode("utf-8")).hexdigest())
    return out


def main() -> int:
    REPORTS.mkdir(parents=True, exist_ok=True)
    REMAINING.mkdir(parents=True, exist_ok=True)

    meta = read_json(SOURCE / "bahouth_topics_meta.json")
    meta_topics = meta.get("data", {})
    sources = read_json(SOURCE / "bahouth_topics_arabic_sources.json")
    source_topics = sources.get("topics", {})

    essay_ids = {p.stem[1:] for p in ESSAYS.glob("t*.md")}
    all_ids = sorted({str(k) for k in meta_topics} | essay_ids, key=lambda x: int(x))

    texts: dict[str, str] = {}
    hashes: dict[str, list[str]] = {}
    for tid in all_ids:
        path = ESSAYS / f"t{tid}.md"
        text = path.read_text(encoding="utf-8").strip() if path.exists() else ""
        texts[tid] = text
        hashes[tid] = para_hashes(text)

    hash_counts: Counter[str] = Counter()
    for hs in hashes.values():
        hash_counts.update(set(hs))

    rows = []
    for tid in all_ids:
        text = texts[tid]
        m = meta_topics.get(tid, {})
        src = source_topics.get(tid, {})
        path = ESSAYS / f"t{tid}.md"
        wc = words(text)
        quran = len(QURAN_RE.findall(text))
        tafsirs = [n for n in TAFSIR_NAMES if n in text]
        chapter_ok = all(ch in text for ch in CHAPTERS)
        placeholder = any(re.search(p, text, re.I) for p in PLACEHOLDERS)
        validation = (
            "PASS"
            if path.exists()
            and wc >= 1500
            and chapter_ok
            and quran >= 3
            and bool(tafsirs)
            and not placeholder
            else "FAIL"
        )

        web_path = WEB_TOPICS / f"t{tid}.json"
        web_published = False
        web_sync = False
        if web_path.exists():
            try:
                web = read_json(web_path)
                essay_bn = (web.get("essay_bn") or "").strip()
                web_published = bool(essay_bn)
                web_sync = bool(essay_bn) and essay_bn == text
            except Exception:
                pass

        uniq = set(hashes[tid])
        reused = sum(1 for h in uniq if hash_counts[h] > 1)
        reuse_ratio = (reused / len(uniq)) if uniq else 0.0

        if wc < 1800 or quran < 10 or reuse_ratio >= 0.60:
            priority = "P1"
        elif wc < 2100 or reuse_ratio >= 0.40:
            priority = "P2"
        else:
            priority = "P3"

        rows.append(
            {
                "topic_id": tid,
                "title_bn": (m.get("title_bn") or m.get("title_raw") or f"বিষয় {tid}").strip(),
                "category_bn": (m.get("macro_category_bn") or "কুরআনিক বিষয়").strip(),
                "summary_bn": (m.get("summary_bn") or "").strip(),
                "words": wc,
                "quran_citations": quran,
                "tafsir_count": len(tafsirs),
                "tafsir_names": ", ".join(tafsirs),
                "chapters_ok": chapter_ok,
                "placeholders": placeholder,
                "validation": validation,
                "web_published": web_published,
                "web_sync": web_sync,
                "source_verses": len(src.get("verses", [])),
                "source_tafsirs": len(src.get("key_ayah_tafsirs", [])),
                "template_reuse_ratio": round(reuse_ratio, 4),
                "priority": priority,
                "essay_path": str(path),
            }
        )

    total_words = sum(r["words"] for r in rows)
    pass_count = sum(1 for r in rows if r["validation"] == "PASS")
    web_count = sum(1 for r in rows if r["web_published"])
    sync_count = sum(1 for r in rows if r["web_sync"])
    priorities = Counter(r["priority"] for r in rows)

    summary = {
        "generated_from": str(HANDOFF),
        "project_root": str(PROJECT),
        "total_topics": len(rows),
        "essays_present": sum(1 for r in rows if Path(r["essay_path"]).exists()),
        "validation_pass": pass_count,
        "validation_fail": len(rows) - pass_count,
        "structural_remaining": len(rows) - pass_count,
        "quality_review_pending": len(rows),
        "web_published": web_count,
        "web_in_sync": sync_count,
        "total_words": total_words,
        "min_words": min((r["words"] for r in rows), default=0),
        "max_words": max((r["words"] for r in rows), default=0),
        "avg_words": round(total_words / len(rows), 1) if rows else 0,
        "total_source_verses": sum(r["source_verses"] for r in rows),
        "total_source_tafsirs": sum(r["source_tafsirs"] for r in rows),
        "priority_counts": dict(priorities),
    }

    status = {"summary": summary, "topics": rows}
    (HANDOFF / "STATUS.json").write_text(
        json.dumps(status, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    csv_path = REPORTS / "সম্পূর্ণ_তালিকা.csv"
    with open(csv_path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "আইডি",
                "শিরোনাম",
                "শ্রেণি",
                "শব্দ",
                "কুরআন_উদ্ধৃতি",
                "তাফসীর_সংখ্যা",
                "তাফসীর",
                "অধ্যায়_ঠিক",
                "প্লেসহোল্ডার",
                "ভ্যালিডেশন",
                "ওয়েব_প্রকাশিত",
                "ওয়েব_সিঙ্ক",
                "আরবী_আয়াত",
                "আরবী_তাফসীর",
                "টেমপ্লেট_পুনরাবৃত্তি",
                "অগ্রাধিকার",
                "ফাইল",
            ]
        )
        for r in rows:
            writer.writerow(
                [
                    r["topic_id"],
                    r["title_bn"],
                    r["category_bn"],
                    r["words"],
                    r["quran_citations"],
                    r["tafsir_count"],
                    r["tafsir_names"],
                    "হ্যাঁ" if r["chapters_ok"] else "না",
                    "হ্যাঁ" if r["placeholders"] else "না",
                    r["validation"],
                    "হ্যাঁ" if r["web_published"] else "না",
                    "হ্যাঁ" if r["web_sync"] else "না",
                    r["source_verses"],
                    r["source_tafsirs"],
                    f"{r['template_reuse_ratio']:.2%}",
                    r["priority"],
                    f"completed/essays/t{r['topic_id']}.md",
                ]
            )

    md_path = REPORTS / "সম্পূর্ণ_তালিকা.md"
    lines = [
        "# ৫০৮টি থিমেটিক মনোগ্রাফ — সম্পূর্ণ তালিকা",
        "",
        f"- মোট: **{len(rows)}**",
        f"- ভ্যালিডেশন PASS: **{pass_count}**",
        f"- ওয়েব প্রকাশিত: **{web_count}**",
        f"- মোট শব্দ: **{total_words:,}**",
        f"- গড় শব্দ: **{summary['avg_words']}**",
        "",
        "| আইডি | শিরোনাম | শব্দ | কুরআন | ভ্যালিডেশন | ওয়েব | অগ্রাধিকার |",
        "|---|---|---:|---:|---|---|---|",
    ]
    for r in rows:
        title = r["title_bn"].replace("|", "\\|")
        lines.append(
            f"| {r['topic_id']} | {title} | {r['words']} | {r['quran_citations']} | "
            f"{r['validation']} | {'হ্যাঁ' if r['web_sync'] else 'না'} | {r['priority']} |"
        )
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    report_path = REPORTS / "যাচাই_রিপোর্ট.txt"
    report_lines = []
    for r in rows:
        report_lines.append(
            f"[{r['validation']}] t{r['topic_id']}.md | শব্দ={r['words']} | "
            f"কুরআন-উদ্ধৃতি={r['quran_citations']} | তাফসীর={r['tafsir_names'] or 'না'} | "
            f"ওয়েব={'হ্যাঁ' if r['web_sync'] else 'না'}"
        )
    report_lines.append("-" * 60)
    report_lines.append(f"মোট যাচাই: {len(rows)} | PASS: {pass_count} | FAIL: {len(rows) - pass_count}")
    report_path.write_text("\n".join(report_lines) + "\n", encoding="utf-8")

    queue = sorted(
        rows,
        key=lambda r: (
            {"P1": 0, "P2": 1, "P3": 2}[r["priority"]],
            r["words"],
            -r["template_reuse_ratio"],
        ),
    )
    queue_path = REMAINING / "review_queue.csv"
    with open(queue_path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "অগ্রাধিকার",
                "আইডি",
                "শিরোনাম",
                "শব্দ",
                "কুরআন_উদ্ধৃতি",
                "টেমপ্লেট_পুনরাবৃত্তি",
                "সমস্যা",
            ]
        )
        for r in queue:
            issues = []
            if r["words"] < 1800:
                issues.append("সংক্ষিপ্ত")
            if r["quran_citations"] < 10:
                issues.append("কুরআন-উদ্ধৃতি কম")
            if r["template_reuse_ratio"] >= 0.60:
                issues.append("টেমপ্লেট পুনরাবৃত্তি বেশি")
            writer.writerow(
                [
                    r["priority"],
                    r["topic_id"],
                    r["title_bn"],
                    r["words"],
                    r["quran_citations"],
                    f"{r['template_reuse_ratio']:.2%}",
                    ", ".join(issues) or "সাধারণ রিভিউ",
                ]
            )

    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
