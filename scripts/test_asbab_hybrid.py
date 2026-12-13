# -*- coding: utf-8 -*-
"""
Black-box acceptance & regression tests for M1 Shan-e-Nuzul Hybrid tooling:
  1. split_bn_asbab / assemble_bn_asbab NFC + lossless roundtrip invariants
  2. asbab_compendium_parser.py against synthetic Two-Tier fixtures & edge cases
  3. build_web_data.py --surah 24 --out-dir <temp_dir> isolated smoke test

Run:
  python -X utf8 -m unittest scripts/test_asbab_hybrid.py
"""

import json
import re
import subprocess
import sys
import tempfile
import unicodedata
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
BASE_DIR = SCRIPTS_DIR.parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from assemble_bn_asbab import assemble_text  # noqa: E402
from asbab_compendium_parser import (  # noqa: E402
    build_ruku_asbab_overlay,
    parse_surah_compendium,
)
from split_bn_asbab import split_compendium, verify_roundtrip  # noqa: E402


def _make_surah_md(
    sid: int,
    name: str,
    rev_type: str,
    ayah_count: int,
    coverage_rows: list[tuple[str, str, str]],
    sec1_body: str = "- **সূরার সামগ্রিক উদ্দেশ্য:** ইসলামী সমাজের নৈতিক ও বিধানগত ভিত্তি সুদৃঢ় করা।",
    sec3_body: str = "",
) -> str:
    rows_md = "\n".join(f"| {c0} | {c1} | {c2} |" for c0, c1, c2 in coverage_rows)
    return (
        f"## সূরা {name} ({sid}) — [{rev_type}, আয়াত সংখ্যা: {ayah_count}]\n\n"
        f"### প্রথমত: সূরার নুযূল পরিচিতি ও সামগ্রিক শানে নুযূল\n\n"
        f"{sec1_body}\n\n"
        f"### দ্বিতীয়ত: সূরার সকল আয়াতের পূর্ণাঙ্গ কাভারেজ সারণি ({ayah_count} আয়াত)\n\n"
        f"| আয়াত | নুযূলের অবস্থা | হাদীসগত হুকুম ও প্রসঙ্গ |\n"
        f"| :--- | :--- | :--- |\n"
        f"{rows_md}\n\n"
        f"### তৃতীয়ত: আয়াত অনুযায়ী বিস্তারিত শানে নুযূল\n\n"
        f"{sec3_body.strip()}\n"
    )


def _make_two_tier_h4(
    heading: str,
    translation: str,
    prose: str,
    arabic_matn: str,
    bn_trans: str,
    takhrij: str,
    sanad: str,
    daif_review: str = "সনদ বিশুদ্ধ ও গ্রহণযোগ্য; কোনো মারাত্মক ইল্লত নেই।",
    hukm_label: str = "সহীহ",
    narrator_title: str = "হযরত আয়েশা (রা.)-এর বর্ণনা",
) -> str:
    return (
        f"{heading}\n"
        f"**অর্থ:** {translation}\n\n"
        f"##### প্রথম স্তর: মূল পাঠ (শানে নুযূল, আরবি মতন ও অনুবাদ)\n"
        f"- **প্রাঞ্জল প্রেক্ষাপট ও শানে নুযূল:** {prose}\n"
        f"1. **{narrator_title} — [{hukm_label}]:**\n"
        f"   > «{arabic_matn}»\n"
        f"   **অনুবাদ:** {bn_trans}\n\n"
        f"##### দ্বিতীয় স্তর: তাহকীক ও সনদ-ইল্লত বক্স (গবেষকদের জন্য)\n"
        f"- **সারসংক্ষেপ ও তাহকীকী ফায়সালা (তারজীহ):** বর্ণনাটি প্রামাণ্য এবং সনদ সূত্রে অবিচ্ছিন্ন।\n"
        f"1. **{narrator_title} — [{hukm_label}]:**\n"
        f"   - **তাখরীজ ও উৎস:** {takhrij}\n"
        f"   - **সনদ বিশ্লেষণ ও ইল্লত নির্ণয়:** {sanad}\n"
        f"   - **যঈফ/মুরসাল পর্যালোচনা:** {daif_review}\n"
    )


class TestSplitAssembleInvariants(unittest.TestCase):
    def test_split_and_assemble_normalizes_nfc_lf_and_roundtrips(self):
        # Construct NFD text (decomposed vowel/accent marks) + CRLF line endings across 91 surahs
        nfd_sample = unicodedata.normalize("NFD", "শানে নুযূল — أسباب النزول (কুরআন ﴿إِنَّا أَنزَلْنَاهُ﴾)")
        self.assertNotEqual(nfd_sample, unicodedata.normalize("NFC", nfd_sample))

        front = (
            "# আল-জামে ফী আসবাবিন নুযূল\r\n\r\n"
            f"{nfd_sample}\r\n\r\n"
            "---\r\n\r\n"
        )
        surah_chunks = []
        for sid in range(24, 115):
            chunk = (
                f"## সূরা টেস্ট-{sid} ({sid}) — [মাদানী, আয়াত সংখ্যা: ৩]\r\n\r\n"
                f"### প্রথমত: সূরার নুযূল পরিচিতি ও সামগ্রিক শানে নুযূল\r\n"
                f"{nfd_sample}\r\n\r\n"
                f"### দ্বিতীয়ত: সূরার সকল আয়াতের পূর্ণাঙ্গ কাভারেজ সারণি (৩ আয়াত)\r\n"
                f"| আয়াত | নুযূলের অবস্থা | হাদীসগত হুকুম ও প্রসঙ্গ |\r\n"
                f"| :--- | :--- | :--- |\r\n"
                f"| ১–৩ | প্রাথমিকভাবে নাযিল | প্রাসঙ্গিক |\r\n\r\n"
                f"### তৃতীয়ত: আয়াত অনুযায়ী বিস্তারিত শানে নুযূল\r\n"
                f"- **প্রসঙ্গ-টীকা:** সামগ্রিক প্রসঙ্গ।\r\n"
            )
            if sid < 114:
                chunk += "\r\n---\r\n\r\n"
            surah_chunks.append(chunk)

        raw_master = front + "".join(surah_chunks)

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            src_md = tmp_path / "master_test.md"
            out_dir = tmp_path / "bn_compiled"
            src_md.write_bytes(raw_master.encode("utf-8"))

            nfc_text, written = split_compendium(src_md, out_dir)
            self.assertEqual(len(written), 91)
            self.assertEqual(nfc_text, unicodedata.normalize("NFC", nfc_text))
            self.assertTrue((out_dir / "front_matter.md").exists())
            self.assertTrue((out_dir / "surah_024.md").exists())
            self.assertTrue((out_dir / "surah_114.md").exists())

            # Every split file must be NFC and LF-only (no CR)
            for p in [out_dir / "front_matter.md", *(p for _, p in written)]:
                raw_bytes = p.read_bytes()
                self.assertNotIn(b"\r", raw_bytes, f"CR found in {p.name}")
                txt = raw_bytes.decode("utf-8")
                self.assertEqual(txt, unicodedata.normalize("NFC", txt), f"Non-NFC in {p.name}")

            # Lossless roundtrip check
            self.assertTrue(verify_roundtrip(src_md, out_dir))
            reassembled = assemble_text(out_dir)
            self.assertEqual(reassembled, unicodedata.normalize("NFC", reassembled))
            self.assertEqual(
                reassembled.encode("utf-8"),
                unicodedata.normalize("NFC", raw_master.replace("\r\n", "\n")).encode("utf-8"),
            )

    def test_split_rejects_incomplete_surahs_and_assemble_rejects_missing_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            bad_src = tmp_path / "bad.md"
            bad_src.write_text("# Header\n\n## সূরা আন-নূর (24)\nOnly one surah\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                split_compendium(bad_src, tmp_path / "out")

            empty_dir = tmp_path / "empty"
            empty_dir.mkdir()
            with self.assertRaises(FileNotFoundError):
                assemble_text(empty_dir)


class TestAsbabCompendiumParser(unittest.TestCase):
    def _write_surah_fixture(self, bn_dir: Path, sid: int, content: str) -> None:
        bn_dir.mkdir(parents=True, exist_ok=True)
        (bn_dir / f"surah_{sid:03d}.md").write_text(content, encoding="utf-8")

    def test_single_ayah_and_contiguous_capped_to_ruku_bounds(self):
        with tempfile.TemporaryDirectory() as tmp:
            bn_dir = Path(tmp)
            h4_single = _make_two_tier_h4(
                heading="#### আয়াত (24:4) — ﴿وَالَّذِينَ يَرْمُونَ الْمُحْصَنَاتِ﴾",
                translation="আর যারা সতী-সাধ্বী নারীদের প্রতি অপবাদ আরোপ করে...",
                prose="সতী নারীদের ওপর অপবাদের শাস্তি সম্পর্কিত বিধান এই আয়াতে অবতীর্ণ হয়।",
                arabic_matn="قَالَ ابْنُ عَبَّاسٍ نَزَلَتْ فِي شَأْنِ عَائِشَةَ رَضِيَ اللَّهُ عَنْهَا",
                bn_trans="ইবনে আব্বাস (রা.) বলেন, এটি আয়েশা (রা.)-এর ব্যাপারে নাযিল হয়।",
                takhrij="সহীহ বুখারী, হাদীস নং ৪৭৫০; তাফসীরে তাবারী ১৯/১২১।",
                sanad="হিশাম ইবনে উরওয়াহ ও যুহরী উভয়েই সিকাহ ও হুজ্জত; সনদ মুত্তাসিল।",
            )
            # Spans 24:6-12, while ruku bounds passed to overlay are [1, 10] -> capped to [6, 10]
            h4_range = _make_two_tier_h4(
                heading="#### আয়াতসমূহ (24:6–12) — ﴿وَالَّذِينَ يَرْمُونَ أَزْوَاجَهُمْ﴾",
                translation="আর যারা নিজ স্ত্রীদের প্রতি অপবাদ আরোপ করে...",
                prose="লি‘আনের বিধান সম্পর্কে হিলাল ইবনে উমাইয়া (রা.)-এর ঘটনায় নাযিল হয়।",
                arabic_matn="أَنَّ هِلَالَ بْنَ أُمَيَّةَ قَذَفَ امْرَأَتَهُ عِنْدَ النَّبِيِّ صَلَّى اللَّهُ عَلَيْهِ وَسَلَّمَ",
                bn_trans="হিলাল ইবনে উমাইয়া (রা.) নবী সাল্লাল্লাহু আলাইহি ওয়াসাল্লামের নিকট তাঁর স্ত্রীর বিরুদ্ধে অভিযোগ করেন।",
                takhrij="সহীহ বুখারী, হাদীস নং ৪৭৪৭; সুনানে আবূ দাউদ ২২৫৪।",
                sanad="ইকরিমাহ হতে বর্ণিত সনদ সহীহ শর্তে উত্তীর্ণ।",
                narrator_title="হিলাল ইবনে উমাইয়া (রা.)-এর ঘটনা",
            )
            md = _make_surah_md(
                sid=24,
                name="আন-নূর",
                rev_type="মাদানী",
                ayah_count=12,
                coverage_rows=[
                    ("১–৩", "বিশেষ কোনো শানে নুযূল নেই", "আহকাম প্রসঙ্গ"),
                    ("৪", "বর্ণিত হয়েছে", "সহীহ বুখারী ৪৭৫০"),
                    ("৫", "প্রাথমিকভাবে নাযিল", "তওবার বিধান"),
                    ("৬–১২", "বর্ণিত হয়েছে", "সহীহ বুখারী ৪৭৪৭"),
                ],
                sec3_body=f"{h4_single}\n\n---\n\n{h4_range}",
            )
            self._write_surah_fixture(bn_dir, 24, md)

            res = build_ruku_asbab_overlay(
                surah_id=24,
                ayah_start=1,
                ayah_end=10,
                ruku_ayah_texts={i: "" for i in range(1, 11)},
                sec6_text="",
                bn_compiled_dir=bn_dir,
            )
            self.assertIsNotNone(res)
            nuzul_map, covers_map, _ = res

            # Single ayah 24:4 has no joint prefix and covers=None
            self.assertIsNone(covers_map[4])
            self.assertTrue(nuzul_map[4].startswith("#### আয়াত (24:4)"))

            # Contiguous 24:6-12 capped to ruku [1, 10] -> covers=[6, 10] and exact prefix
            for a in range(6, 11):
                self.assertEqual(covers_map[a], [6, 10])
                self.assertTrue(
                    nuzul_map[a].startswith("*[উৎস: আয়াত ৬–১০-এর যৌথ আলোচনা]*\n\n"),
                    f"Ayah {a} missing capped joint prefix: {nuzul_map[a][:80]}",
                )

    def test_non_contiguous_and_overlapping_range_plus_single_ayah(self):
        with tempfile.TemporaryDirectory() as tmp:
            bn_dir = Path(tmp)
            h4_noncontig = _make_two_tier_h4(
                heading="#### আয়াতসমূহ (24:12) ও (24:16) — ﴿لَوْلَا إِذْ سَمِعْتُمُوهُ﴾",
                translation="তোমরা যখন এ কথা শুনলে তখন কেন মুমিনরা সুধারণা করল না?",
                prose="আবু আইয়ুব আনসারী (রা.) ও তাঁর স্ত্রীর কথোপকথন প্রসঙ্গে নাযিল।",
                arabic_matn="قَالَتْ أُمُّ أَيُّوبَ لِأَبِي أَيُّوبَ أَلَا تَسْمَعُ مَا يَقُولُ النَّاسُ",
                bn_trans="উম্মে আইয়ুব (রা.) আবু আইয়ুব (রা.)-কে বললেন: লোকেরা যা বলছে তা কি শুনছেন না?",
                takhrij="আসবাবুন নুযূল লিল-ওয়াহিদী, পৃ. ৩৩২।",
                sanad="মুহাম্মাদ ইবনে ইসহাক হতে বর্ণিত; ইবনু ইসহাক মুদাল্লিস তবে তাফসীর ও মাগাযীতে নির্ভরযোগ্য শাওয়াহেদ রয়েছে।",
                hukm_label="হাসান লিগাইরিহী",
                narrator_title="আবু আইয়ুব আনসারী (রা.)-এর ঘটনা",
            )
            h4_wide = _make_two_tier_h4(
                heading="#### আয়াতসমূহ (24:11–20) — ﴿إِنَّ الَّذِينَ جَاءُوا بِالْإِفْكِ﴾",
                translation="নিশ্চয়ই যারা মিথ্যা অপবাদ রচনা করেছে...",
                prose="ইফকের ঘটনা উপলক্ষে দশটি আয়াত একত্রে অবতীর্ণ হয়।",
                arabic_matn="عَنْ عَائِشَةَ رَضِيَ اللَّهُ عَنْهَا قَالَتْ أَنْزَلَ اللَّهُ بَرَاءَتِي فِي عَشْرِ آيَاتٍ",
                bn_trans="আয়েশা (রা.) বলেন: আল্লাহ দশটি আয়াতে আমার পবিত্রতা নাযিল করেন।",
                takhrij="সহীহ বুখারী, হাদীস নং ৪৭৫০; সহীহ মুসলিম, হাদীস নং ২৭৭০।",
                sanad="মুত্তাফাকুন আলাইহি; যুহরী হতে সর্বসম্মত সহীহ সনদ।",
            )
            h4_overlap_single = _make_two_tier_h4(
                heading="#### আয়াত (24:14) — ﴿وَلَوْلَا فَضْلُ اللَّهِ عَلَيْكُمْ﴾",
                translation="দুনিয়া ও আখিরাতে তোমাদের প্রতি আল্লাহর অনুগ্রহ না থাকলে...",
                prose="১৪ নম্বর আয়াতে বিশেষভাবে গুজবে জড়িয়ে পড়াদের প্রতি কঠোর সতর্কবাণী উচ্চারিত হয়েছে।",
                arabic_matn="عَنِ ابْنِ عَبَّاسٍ فِي قَوْلِهِ وَلَوْلَا فَضْلُ اللَّهِ عَلَيْكُمْ",
                bn_trans="ইবনে আব্বাস (রা.) এ আয়াতের প্রেক্ষাপটে মুমিনদের সতর্ক হওয়ার কথা বলেছেন।",
                takhrij="তাফসীরে তাবারী ১৯/১৪৫।",
                sanad="আলী ইবনে আবী তালহার সূত্রে প্রামাণ্য তফসীর বর্ণনা।",
                narrator_title="ইবনে আব্বাস (রা.)-এর ব্যাখ্যা",
            )

            md = _make_surah_md(
                sid=24,
                name="আন-নূর",
                rev_type="মাদানী",
                ayah_count=20,
                coverage_rows=[("১১–২০", "বর্ণিত হয়েছে", "সহীহ বুখারী ৪৭৫০")],
                sec3_body=f"{h4_wide}\n\n---\n\n{h4_noncontig}\n\n---\n\n{h4_overlap_single}",
            )
            self._write_surah_fixture(bn_dir, 24, md)

            # Test A: isolated non-contiguous ruku [12, 16] on a surah with ONLY h4_noncontig
            bn_dir_nc = Path(tmp) / "nc"
            md_nc = _make_surah_md(
                sid=24,
                name="আন-নূর",
                rev_type="মাদানী",
                ayah_count=20,
                coverage_rows=[("১২, ১৬", "বর্ণিত হয়েছে", "ওয়াহিদী")],
                sec3_body=h4_noncontig,
            )
            self._write_surah_fixture(bn_dir_nc, 24, md_nc)
            nuzul_nc, covers_nc, _ = build_ruku_asbab_overlay(
                surah_id=24,
                ayah_start=11,
                ayah_end=20,
                ruku_ayah_texts={i: "" for i in range(11, 21)},
                sec6_text="",
                bn_compiled_dir=bn_dir_nc,
            )
            self.assertIsNone(covers_nc[12])
            self.assertIsNone(covers_nc[16])
            self.assertEqual(nuzul_nc[12], nuzul_nc[16])
            self.assertTrue(nuzul_nc[12].startswith("*[উৎস: আয়াত ১২ ও ১৬-এর যৌথ আলোচনা]*\n\n"))
            # Uncovered middle ayah 13 gets unique context note, not false shared claim
            self.assertTrue(nuzul_nc[13].startswith("### আয়াত ১৩: প্রাসঙ্গিক নুযূল-টীকা"))

            # Test B: overlapping 24:11-20 + 24:12,16 + 24:14
            nuzul_ov, covers_ov, _ = build_ruku_asbab_overlay(
                surah_id=24,
                ayah_start=11,
                ayah_end=20,
                ruku_ayah_texts={i: "" for i in range(11, 21)},
                sec6_text="",
                bn_compiled_dir=bn_dir,
            )
            # Ayah 14 combines enclosing 24:11-20 AND specific 24:14 -> unique -> covers=None
            self.assertIsNone(covers_ov[14])
            self.assertIn("#### আয়াতসমূহ (24:11–20)", nuzul_ov[14])
            self.assertIn("#### আয়াত (24:14)", nuzul_ov[14])
            self.assertFalse(nuzul_ov[14].startswith("*[উৎস:"))

            # Ayahs 12 & 16 combine 24:11-20 AND 24:12,16 -> shared non-contiguous [12, 16]
            self.assertIsNone(covers_ov[12])
            self.assertIsNone(covers_ov[16])
            self.assertTrue(nuzul_ov[12].startswith("*[উৎস: আয়াত ১২ ও ১৬-এর যৌথ আলোচনা]*\n\n"))

            # Remaining ayahs [11, 13, 15, 17, 18, 19, 20] share 24:11-20 -> non-contiguous covers=None
            self.assertIsNone(covers_ov[11])
            self.assertTrue(nuzul_ov[11].startswith("*[উৎস: আয়াত ১১, ১৩, ১৫ ও ১৭–২০-এর যৌথ আলোচনা]*\n\n"))

    def test_editorial_parenthetical_77_47_inside_77_48(self):
        with tempfile.TemporaryDirectory() as tmp:
            bn_dir = Path(tmp)
            h4_77_48 = _make_two_tier_h4(
                heading="#### আয়াত (77:48) [আর *মাওসূ‘আ*-এর ইস্তিদরাক (77:47)-এর অধীনে সংখ্যায়িত হয়েছে] — ﴿وَإِذَا قِيلَ لَهُمُ ارْكَعُوا﴾ (77:47)",
                translation="আর যখন তাদের বলা হয় রুকু করো, তখন তারা রুকু করে না।",
                prose="সাকীফ গোত্র বা মুশরিকদের অহংকার সম্পর্কে নাযিল হয়েছে; মাওসূআতে (77:47)-এর সাথে প্রাসঙ্গিক উল্লেখ আছে।",
                arabic_matn="قَالَ مُجَاهِدٌ نَزَلَتْ فِي ثَقِيفٍ حِينَ قِيلَ لَهُمُ ارْكَعُوا",
                bn_trans="মুজাহিদ (র.) বলেন, এটি সাকীফ গোত্রের ব্যাপারে নাযিল হয়েছে।",
                takhrij="তাফসীরে কুরতুবী ১৯/১৬৮; আল-মাওসূ‘আ (77:47)।",
                sanad="মুজাহিদ হতে বর্ণিত মুরসাল-তাফসীরী আছার; শাওয়াহেদ দ্বারা সমর্থিত।",
                hukm_label="হাসান",
                narrator_title="মুজাহিদ (র.)-এর তাফসীরী বর্ণনা",
            )
            md = _make_surah_md(
                sid=77,
                name="আল-মুরসালাত",
                rev_type="মাক্কী",
                ayah_count=50,
                coverage_rows=[
                    ("৪৭", "বিশেষ কোনো শানে নুযূল নেই", "পূর্বাপর সিয়াক"),
                    ("৪৮", "বর্ণিত হয়েছে", "কুরতুবী ১৯/১৬৮"),
                ],
                sec3_body=h4_77_48,
            )
            self._write_surah_fixture(bn_dir, 77, md)

            comp = parse_surah_compendium(77, bn_compiled_dir=bn_dir)
            self.assertEqual(len(comp["h4_blocks"]), 1)
            self.assertEqual(comp["h4_blocks"][0]["target_ayahs"], [48])

            nuzul_map, covers_map, _ = build_ruku_asbab_overlay(
                surah_id=77,
                ayah_start=41,
                ayah_end=50,
                ruku_ayah_texts={i: "" for i in range(41, 51)},
                sec6_text="",
                bn_compiled_dir=bn_dir,
            )
            self.assertTrue(nuzul_map[48].startswith("#### আয়াত (77:48)"))
            self.assertIsNone(covers_map[48])
            # Ayah 47 MUST NOT be polluted with 77:48's block
            self.assertTrue(nuzul_map[47].startswith("### আয়াত ৪৭: প্রাসঙ্গিক নুযূল-টীকা"))

    def test_surah_60_backticked_coverage_table(self):
        with tempfile.TemporaryDirectory() as tmp:
            bn_dir = Path(tmp)
            md = _make_surah_md(
                sid=60,
                name="আল-মুমতাহিনাহ",
                rev_type="মাদানী",
                ayah_count=6,
                coverage_rows=[
                    ("`1–3`", "বিশেষ কোনো শানে নুযূল নেই (সূরা পরিচিতিতে সামগ্রিক প্রেক্ষাপট)", "হাতিব ইবনে আবী বালতাআ-সংক্রান্ত ঐতিহাসিক পটভূমি"),
                    ("`4–6`", "ইবরাহীম (আ.)-এর আদর্শ", "ইবতিদাঈ নুযূল"),
                ],
                sec3_body="",
            )
            self._write_surah_fixture(bn_dir, 60, md)

            comp = parse_surah_compendium(60, bn_compiled_dir=bn_dir)
            self.assertEqual(sorted(comp["coverage_map"].keys()), [1, 2, 3, 4, 5, 6])

            nuzul_map, _, _ = build_ruku_asbab_overlay(
                surah_id=60,
                ayah_start=1,
                ayah_end=6,
                ruku_ayah_texts={i: "" for i in range(1, 7)},
                sec6_text="",
                bn_compiled_dir=bn_dir,
            )
            self.assertIn("হাতিব ইবনে আবী বালতাআ", nuzul_map[2])
            self.assertIn("ইবতিদাঈ নুযূল", nuzul_map[5])

    def test_zero_h4_context_only_surah_produces_unique_notes_and_no_banned_phrases(self):
        with tempfile.TemporaryDirectory() as tmp:
            bn_dir = Path(tmp)
            md = _make_surah_md(
                sid=71,
                name="নূহ",
                rev_type="মাক্কী",
                ayah_count=4,
                coverage_rows=[
                    ("১–৪", "স্বতন্ত্র কোনো শানে নুযূল বর্ণিত হয়নি", "নূহ (আ.)-এর দাওয়াতের ধারাবাহিক বর্ণনা"),
                ],
                sec3_body="- **প্রসঙ্গ-টীকা (সামগ্রিক নুযূল ও প্রেক্ষাপট):** সূরা নূহ মক্কী যুগে পূর্ববর্তী নবীগণের দাওয়াতের ধারা স্মরণ করিয়ে দিতে নাযিল হয়েছে।",
            )
            self._write_surah_fixture(bn_dir, 71, md)

            comp = parse_surah_compendium(71, bn_compiled_dir=bn_dir)
            self.assertEqual(comp["h4_blocks"], [])

            nuzul_map, covers_map, ruku_content = build_ruku_asbab_overlay(
                surah_id=71,
                ayah_start=1,
                ayah_end=4,
                ruku_ayah_texts={i: "" for i in range(1, 5)},
                sec6_text="",
                bn_compiled_dir=bn_dir,
            )
            seen_texts = set()
            for a in range(1, 5):
                txt = nuzul_map[a]
                self.assertIsNone(covers_map[a])
                self.assertNotIn(txt, seen_texts, "Context notes must be unique per ayah")
                seen_texts.add(txt)
                # Banned placeholder phrasing scrubbed
                self.assertNotRegex(txt, r"স্বতন্ত্র\s+(?:কোনো\s+)?শানে\s+নুযূল\s+(?:বর্ণিত\s+হয়নি|নেই)")
                self.assertNotIn("এই রুকুর আয়াতসমূহ সংশ্লিষ্ট ঐতিহাসিক", txt)

            self.assertIn("### প্রথমত: সূরার নুযূল পরিচিতি ও সামগ্রিক শানে নুযূল", ruku_content)
            self.assertIn("প্রসঙ্গ-টীকা (সামগ্রিক নুযূল ও প্রেক্ষাপট)", ruku_content)

    def test_substantive_legacy_sec6_preserved_while_stubs_excluded(self):
        with tempfile.TemporaryDirectory() as tmp:
            bn_dir = Path(tmp)
            md = _make_surah_md(
                sid=24,
                name="আন-নূর",
                rev_type="মাদানী",
                ayah_count=3,
                coverage_rows=[
                    ("১", "বিশেষ কোনো শানে নুযূল নেই", "সূরার উদ্বোধনী নির্দেশনা"),
                    ("২", "বিশেষ কোনো শানে নুযূল নেই", "ব্যভিচারের হদ্দ"),
                    ("৩", "বিশেষ কোনো শানে নুযূল নেই", "বিবাহ বিধান"),
                ],
                sec3_body="",
            )
            self._write_surah_fixture(bn_dir, 24, md)

            substantive_a1 = (
                "### আয়াত ১:\n"
                "- **হাদীস (সূরা নূর পাঠের নির্দেশ):** হযরত উমর (রা.) থেকে বর্ণিত:\n"
                "> «تَعَلَّمُوا سُورَةَ النُّورِ»\n"
                "- **তাখরীজ:** মুসান্নাফে ইবনে আবি শাইবাহ, হাদীস নং ৩০১২৩।\n"
                "- **মুহাদ্দিসদের হুকুম:** হাসান।"
            )
            legacy_stub_a2 = "এই রুকুর আয়াতসমূহ সংশ্লিষ্ট ঐতিহাসিক প্রেক্ষাপটে অবতীর্ণ।"
            pure_quran_a3 = (
                "### আয়াত ৩:\n"
                "> ﴿الزَّانِي لَا يَنكِحُ إِلَّا زَانِيَةً أَوْ مُشْرِكَةً﴾\n"
                "- **তাখরীজ:** কুরআনের মূল পাঠ।"
            )

            nuzul_map, _, ruku_content = build_ruku_asbab_overlay(
                surah_id=24,
                ayah_start=1,
                ayah_end=3,
                ruku_ayah_texts={
                    1: "سُورَةٌ أَنزَلْنَاهَا وَفَرَضْنَاهَا",
                    2: "الزَّانِيَةُ وَالزَّانِي فَاجْلِدُوا",
                    3: "الزَّانِي لَا يَنكِحُ إِلَّا زَانِيَةً أَوْ مُشْرِكَةً",
                },
                sec6_text="",
                legacy_nuzul_map={1: substantive_a1, 2: legacy_stub_a2, 3: pure_quran_a3},
                bn_compiled_dir=bn_dir,
            )

            # Ayah 1 preserves and appends substantive legacy hadith takhrij
            self.assertIn("### আয়াত ১: প্রাসঙ্গিক নুযূল-টীকা", nuzul_map[1])
            self.assertIn("#### প্রাসঙ্গিক হাদীস ও আসার (রুকু সংকলন থেকে)", nuzul_map[1])
            self.assertIn("تَعَلَّمُوا سُورَةَ النُّورِ", nuzul_map[1])

            # Ayah 2 (stub) & Ayah 3 (pure Quranic quote matching ayah) are NOT appended
            self.assertNotIn("প্রাসঙ্গিক হাদীস ও আসার", nuzul_map[2])
            self.assertNotIn("এই রুকুর আয়াতসমূহ সংশ্লিষ্ট ঐতিহাসিক", nuzul_map[2])
            self.assertNotIn("প্রাসঙ্গিক হাদীস ও আসার", nuzul_map[3])

            # Ruku content includes Ayah 1 substantive legacy block
            self.assertIn("আয়াত ১: প্রাসঙ্গিক হাদীস ও আসার", ruku_content)

    def test_surah_lt_24_guard_returns_none(self):
        for sid in (1, 2, 12, 23):
            res = build_ruku_asbab_overlay(
                surah_id=sid,
                ayah_start=1,
                ayah_end=5,
                ruku_ayah_texts={1: ""},
                sec6_text="- **শানে নুযূল:** পুরনো কাঠামো",
            )
            self.assertIsNone(res, f"Surah {sid} (<24) must remain untouched (return None)")


class TestBuildWebDataSmokeSurah24(unittest.TestCase):
    def test_build_web_data_surah_24_isolated_out_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "web_out"
            cmd = [
                sys.executable,
                "-X",
                "utf8",
                str(SCRIPTS_DIR / "build_web_data.py"),
                "--surah",
                "24",
                "--out-dir",
                str(out_dir),
            ]
            proc = subprocess.run(
                cmd,
                cwd=str(BASE_DIR),
                capture_output=True,
                text=True,
                encoding="utf-8",
                timeout=120,
            )
            self.assertEqual(
                proc.returncode,
                0,
                f"build_web_data.py failed:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}",
            )

            s24_dir = out_dir / "24"
            self.assertTrue((s24_dir / "meta.json").exists())
            self.assertTrue((out_dir / "surahs.json").exists())
            self.assertTrue((out_dir / "search_index.json").exists())
            self.assertTrue((out_dir / "site_meta.json").exists())

            meta = json.loads((s24_dir / "meta.json").read_text(encoding="utf-8"))
            self.assertEqual(meta["id"], 24)
            ruku_files = sorted(s24_dir.glob("ruku-*.json"))
            self.assertEqual(len(ruku_files), len(meta["rukus"]))
            self.assertGreater(len(ruku_files), 0)

            duplicate_nuzul = []
            generic_hits = []
            src_leak_hits = []
            unbalanced_bracket_hits = []

            for rf in ruku_files:
                rdata = json.loads(rf.read_text(encoding="utf-8"))
                rid = rdata["ruku_id"]
                nuzul_seen: dict[str, int] = {}

                for a in rdata["ayahs"]:
                    a_num = a["ayah"]
                    sn = (a.get("shane_nuzul") or "").strip()
                    self.assertTrue(sn, f"Surah 24:{a_num} has empty shane_nuzul")

                    if not sn.startswith("*[উৎস:"):
                        if sn in nuzul_seen:
                            duplicate_nuzul.append((rid, a_num, nuzul_seen[sn]))
                        else:
                            nuzul_seen[sn] = a_num

                    if "এই রুকুর আয়াতসমূহ সংশ্লিষ্ট ঐতিহাসিক" in sn:
                        generic_hits.append((rid, a_num))
                    # Check compendium-generated context note portion (before any preserved legacy sec6 appendix)
                    comp_part = sn.split("#### প্রাসঙ্গিক হাদীস ও আসার", 1)[0]
                    if re.search(r"স্বতন্ত্র\s+(?:কোনো\s+)?শানে\s+নুযূল\s+(?:বর্ণিত\s+হয়নি|নেই)", comp_part):
                        generic_hits.append((rid, a_num))
                    if "[src:" in sn:
                        src_leak_hits.append((rid, a_num))
                    if sn.count("﴿") != sn.count("﴾"):
                        unbalanced_bracket_hits.append((rid, a_num))

            self.assertEqual(duplicate_nuzul, [], f"Duplicate shane_nuzul detected: {duplicate_nuzul}")
            self.assertEqual(generic_hits, [], f"Generic/banned placeholder text detected: {generic_hits}")
            self.assertEqual(src_leak_hits, [], f"[src:...] leak detected: {src_leak_hits}")
            self.assertEqual(unbalanced_bracket_hits, [], f"Unbalanced Quran brackets: {unbalanced_bracket_hits}")


if __name__ == "__main__":
    unittest.main()
