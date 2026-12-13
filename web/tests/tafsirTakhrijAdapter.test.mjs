import test from 'node:test';
import assert from 'node:assert/strict';
import { parseHadithTakhrij } from '../src/utils/tafsirTakhrijAdapter.js';

test('empty / whitespace / prefix-only input returns empty structure cleanly', () => {
  for (const input of ['', '   \n\t  ', null, undefined]) {
    const res = parseHadithTakhrij(input);
    assert.equal(res.isEmpty, true);
    assert.equal(res.isTwoTier, false);
    assert.equal(res.isContextNote, false);
    assert.equal(res.hadiths.length, 0);
    assert.equal(res.hasHadith, false);
    assert.equal(res.narrative, '');
    assert.equal(res.narrativeIntro, '');
  }

  const prefixOnly = parseHadithTakhrij('*[উৎস: আয়াত ১–২-এর যৌথ আলোচনা]*');
  assert.equal(prefixOnly.isEmpty, true);
  assert.equal(prefixOnly.coversLabelOverride, 'আয়াত ১–২-এর যৌথ আলোচনা');
});

test('Two-Tier single-####: Tier 1 prose + RTL Arabic + translation + Tier 2 merge onto Table-mode fields', () => {
  const md = `#### আয়াত (24:4) — ﴿وَالَّذِينَ يَرْمُونَ الْمُحْصَنَاتِ﴾
**অর্থ:** আর যারা সতী-সাধ্বী নারীদের প্রতি অপবাদ আরোপ করে এবং চারজন সাক্ষী আনতে পারে না।

##### প্রথম স্তর: মূল পাঠ (শানে নুযূল, আরবি মতন ও অনুবাদ)
- **প্রাঞ্জল প্রেক্ষাপট ও শানে নুযূল:** হযরত আয়েশা (রা.)-এর বিরুদ্ধে ইফকের অপবাদের প্রেক্ষাপটে এবং সতী নারীদের সম্মান রক্ষার্থে এই বিধান নাযিল হয়।
1. **ইবনে আব্বাস (রা.)-এর বর্ণনা — [সহীহ]:**
   > «لَمَّا نَزَلَتْ عُذْرُ عَائِشَةَ رَضِيَ اللَّهُ عَنْهَا جُلِدَ الْمُفْتَرُونَ»
   **অনুবাদ:** যখন আয়েশা (রা.)-এর পবিত্রতা সংক্রান্ত আয়াত নাযিল হলো, তখন অপবাদকারীদের ওপর হদ্দ কায়েম করা হলো।
2. **সাঈদ ইবনে জুবাইর (র.)-এর মুরসাল বর্ণনা — [মুরসাল]:**
   > «نَزَلَتْ فِي أَهْلِ الْإِفْكِ»
   **অনুবাদ:** এটি ইফকের অপবাদকারীদের সম্পর্কে নাযিল হয়েছে।

##### দ্বিতীয় স্তর: তাহকীক ও সনদ-ইল্লত বক্স (গবেষকদের জন্য)
- **সারসংক্ষেপ ও তাহকীকী ফায়সালা (তারজীহ):** প্রথম বর্ণনাটি সহীহ মুসনাদ সূত্রে প্রমাণিত; দ্বিতীয়টি মুরসাল হলেও প্রথমটির দ্বারা সমর্থিত।
1. **ইবনে আব্বাস (রা.)-এর বর্ণনা — [সহীহ]:**
   - **তাখরীজ ও উৎস:** সহীহ বুখারী, হাদীস নং ৪৭৫০; সুনানে আবূ দাউদ ৪৪৭৪।
   - **সনদ বিশ্লেষণ ও ইল্লত নির্ণয়:** যুহরী ও উরওয়াহ সিকাহ; সনদে কোনো শায বা ইল্লত নেই।
   - **যঈফ/মুরসাল পর্যালোচনা:** প্রযোজ্য নয় — বর্ণনাটি সহীহ।
2. **সাঈদ ইবনে জুবাইর (র.)-এর মুরসাল বর্ণনা — [মুরসাল]:**
   - **তাখরীজ ও উৎস:** তাফসীরে তাবারী ১৯/১২৫, বর্ণনা নং ২৫৪০১।
   - **সনদ বিশ্লেষণ ও ইল্লত নির্ণয়:** তাবেয়ী সাঈদ ইবনে জুবাইর সরাসরি নবী (সা.) বা সাহাবীর মধ্যস্থতা ছাড়াই বর্ণনা করেছেন।
   - **যঈফ/মুরসাল পর্যালোচনা:** মুরসাল হওয়ার কারণে এককভাবে হুজ্জত নয়; তবে বুখারীর সহীহ বর্ণনার দ্বারা ম‘নবী সমর্থন পায়।`;

  const res = parseHadithTakhrij(md);

  assert.equal(res.isEmpty, false);
  assert.equal(res.isTwoTier, true);
  assert.equal(res.isContextNote, false);
  assert.equal(res.groups.length, 1);

  const g = res.groups[0];
  assert.match(g.tier1Prose, /\*\*অর্থ:\*\*/);
  assert.match(g.tier1Prose, /প্রাঞ্জল প্রেক্ষাপট ও শানে নুযূল/);
  assert.equal(res.tier1Prose, g.tier1Prose);

  assert.ok(g.tier2Data);
  assert.equal(g.tier2Data.countsMismatch, false);
  assert.match(g.tier2Data.tarjihSummary, /সহীহ মুসনাদ সূত্রে প্রমাণিত/);
  assert.equal(g.tier2Data.items.length, 2);

  // Check Table-mode metadata merge onto hadiths[i]
  assert.equal(res.hadiths.length, 2);
  assert.equal(res.realHadiths.length, 2);
  assert.equal(res.hasHadith, true);

  const h1 = res.hadiths[0];
  assert.equal(h1.index, 1);
  assert.equal(h1.arabicMatn, '«لَمَّا نَزَلَتْ عُذْرُ عَائِشَةَ رَضِيَ اللَّهُ عَنْهَا جُلِدَ الْمُفْتَرُونَ»');
  assert.match(h1.explanation, /অপবাদকারীদের ওপর হদ্দ কায়েম করা হলো/);
  assert.equal(h1.hukm, 'সহীহ');
  assert.equal(h1.grade, 'sahih');
  assert.equal(h1.hukmGrade, 'sahih');
  assert.ok(h1.sources.includes('সহীহ বুখারী'));
  assert.ok(h1.sources.includes('সুনানে আবী দাউদ'));
  assert.match(h1.sourceBook, /সহীহ বুখারী/);
  assert.equal(h1.numbers, '৪৭৫০');
  assert.match(h1.rawTakhrij, /৪৭৫০/);
  assert.equal(h1.takhrijNote, h1.rawTakhrij);
  assert.match(h1.sanadIllat, /যুহরী ও উরওয়াহ সিকাহ/);
  assert.match(h1.daifReview, /প্রযোজ্য নয়/);

  const h2 = res.hadiths[1];
  assert.equal(h2.index, 2);
  assert.equal(h2.grade, 'mursal');
  assert.ok(h2.sources.includes('তাফসীরে তাবারী (ইবনে জারীর)'));
  assert.match(h2.daifReview, /মুরসাল হওয়ার কারণে/);
});

test('Two-Tier multi-#### groups (RukuScopeView & overlapping ayahs) + pre-#### narrativeIntro', () => {
  const md = `### প্রথমত: সূরার নুযূল পরিচিতি ও সামগ্রিক শানে নুযূল

সূরা আন-নূর মাদানী যুগের সামাজিক ও পারিবারিক পবিত্রতা রক্ষাকারী গুরুত্বপূর্ণ সূরা।

#### আয়াতসমূহ (24:11–20) — ﴿إِنَّ الَّذِينَ جَاءُوا بِالْإِفْكِ﴾
**অর্থ:** নিশ্চয়ই যারা মিথ্যা অপবাদ রচনা করেছে, তারা তোমাদেরই একটি দল।

##### প্রথম স্তর: মূল পাঠ
- **প্রাঞ্জল প্রেক্ষাপট ও শানে নুযূল:** বনু মুসতালিকের যুদ্ধের পর ইফকের ঘটনা।
1. **আয়েশা (রা.)-এর দীর্ঘ বর্ণনা — [সহীহ]:**
   > «أَنْزَلَ اللَّهُ بَرَاءَتِي فِي عَشْرِ آيَاتٍ»
   **অনুবাদ:** আল্লাহ দশটি আয়াতে আমার নির্দোষিতা অবতীর্ণ করেন।

##### দ্বিতীয় স্তর: তাহকীক ও সনদ-ইল্লত বক্স
- **সারসংক্ষেপ ও তাহকীকী ফায়সালা (তারজীহ):** মুত্তাফাকুন আলাইহি।
1. **আয়েশা (রা.)-এর দীর্ঘ বর্ণনা — [সহীহ]:**
   - **তাখরীজ ও উৎস:** সহীহ বুখারী, হাদীস নং ৪৭৫০।
   - **সনদ বিশ্লেষণ ও ইল্লত নির্ণয়:** অবিচ্ছিন্ন সহীহ সনদ।
   - **যঈফ/মুরসাল পর্যালোচনা:** কোনো ইল্লত নেই।

#### আয়াত (24:14) — ﴿وَلَوْلَا فَضْلُ اللَّهِ عَلَيْكُمْ﴾
**অর্থ:** আল্লাহর অনুগ্রহ না থাকলে তোমাদের ওপর মহাশাস্তি আপতিত হতো।

##### প্রথম স্তর: মূল পাঠ
- **প্রাঞ্জল প্রেক্ষাপট ও শানে নুযূল:** গুজব প্রচারকারীদের প্রতি সতর্কবার্তা।
1. **ইবনে আব্বাস (রা.)-এর বর্ণনা — [হাসান]:**
   > «نَزَلَتْ فِي الَّذِينَ خَاضُوا فِي الْإِفْكِ»
   **অনুবাদ:** যারা ইফকের গুজবে জড়িয়ে পড়েছিল তাদের ব্যাপারে নাযিল।

##### দ্বিতীয় স্তর: তাহকীক ও সনদ-ইল্লত বক্স
- **সারসংক্ষেপ ও তাহকীকী ফায়সালা (তারজীহ):** গ্রহণযোগ্য তাফসীরী আছার।
1. **ইবনে আব্বাস (রা.)-এর বর্ণনা — [হাসান]:**
   - **তাখরীজ ও উৎস:** তাফসীরে তাবারী ১৯/১৪৫।
   - **সনদ বিশ্লেষণ ও ইল্লত নির্ণয়:** সনদ হাসান পর্যায়ের।
   - **যঈফ/মুরসাল পর্যালোচনা:** কোনো দুর্বলতা নেই।`;

  const res = parseHadithTakhrij(md);
  assert.equal(res.isTwoTier, true);
  assert.equal(res.groups.length, 2);
  assert.match(res.narrativeIntro, /সূরা আন-নূর মাদানী যুগের/);
  assert.equal(res.narrative, res.narrativeIntro);
  assert.equal(res.hadiths.length, 2);
  assert.equal(res.realHadiths.length, 2);
  assert.equal(res.groups[0].ayahLabel, 'আয়াতসমূহ (24:11–20)');
  assert.equal(res.groups[1].ayahLabel, 'আয়াত (24:14)');
  assert.ok(res.hadiths[0].sources.includes('সহীহ বুখারী'));
  assert.ok(res.hadiths[1].sources.includes('তাফসীরে তাবারী (ইবনে জারীর)'));
});

test('Leading *[উৎস: ...]* prefix stripping & non-contiguous coversLabelOverride', () => {
  const md = `*[উৎস: আয়াত ১২ ও ১৬-এর যৌথ আলোচনা]*

#### আয়াতসমূহ (24:12) ও (24:16) — ﴿لَوْلَا إِذْ سَمِعْتُمُوهُ﴾
**অর্থ:** তোমরা যখন এ কথা শুনলে তখন কেন সুধারণা করলে না?

##### প্রথম স্তর: মূল পাঠ
- **প্রাঞ্জল প্রেক্ষাপট ও শানে নুযূল:** আবু আইয়ুব আনসারী (রা.) ও তাঁর স্ত্রীর কথোপকথন।
1. **আবু আইয়ুব (রা.)-এর ঘটনা — [হাসান]:**
   > «أَلَا تَسْمَعُ مَا يَقُولُ النَّاسُ فِي عَائِشَةَ»
   **অনুবাদ:** আপনি কি শুনছেন না লোকেরা আয়েশা (রা.) সম্পর্কে কী বলছে?

##### দ্বিতীয় স্তর: তাহকীক ও সনদ-ইল্লত বক্স
- **সারসংক্ষেপ ও তাহকীকী ফায়সালা (তারজীহ):** তাফসীর ও আসবাবুন নুযূলের প্রসিদ্ধ বর্ণনা।
1. **আবু আইয়ুব (রা.)-এর ঘটনা — [হাসান]:**
   - **তাখরীজ ও উৎস:** আসবাবুন নুযূল (আল-ওয়াহিদী), পৃ. ৩৩২।
   - **সনদ বিশ্লেষণ ও ইল্লত নির্ণয়:** শাওয়াহেদ দ্বারা শক্তিশালী।
   - **যঈফ/মুরসাল পর্যালোচনা:** হাসান লিগাইরিহী।`;

  const res = parseHadithTakhrij(md);
  assert.equal(res.coversLabelOverride, 'আয়াত ১২ ও ১৬-এর যৌথ আলোচনা');
  assert.equal(res.narrativeIntro, '');
  assert.ok(!res.tier1Prose.includes('[উৎস:'));
  assert.equal(res.groups.length, 1);
  assert.equal(res.groups[0].hadiths[0].grade, 'hasan');
});

test('Mixed-script & multi-line > blockquotes separate arabicMatn RTL from narrativeMatn LTR', () => {
  const md = `#### আয়াত (25:20) — ﴿وَمَا أَرْسَلْنَا قَبْلَكَ﴾
**অর্থ:** তোমার পূর্বে আমি যেসব রাসূল প্রেরণ করেছি, তারা সবাই খাদ্য গ্রহণ করত।

##### প্রথম স্তর: মূল পাঠ
- **প্রাঞ্জল প্রেক্ষাপট ও শানে নুযূল:** মুশরিকদের আপত্তির জবাবে নাযিল।
1. **ইবনে আব্বাস (রা.)-এর মিশ্র বর্ণনা — [সহীহ]:**
   > হযরত ইবনে আব্বাস (রা.) বলেন: «مَا لِهَذَا الرَّسُولِ يَأْكُلُ الطَّعَامَ
   > وَيَمْشِي فِي الْأَسْوَاقِ» বর্ণিত হয়েছে মক্কার মুশরিকদের প্রসঙ্গে।
   **অনুবাদ:** এ কেমন রাসূল যে খাদ্য খায় এবং বাজারে চলাফেরা করে!

##### দ্বিতীয় স্তর: তাহকীক ও সনদ-ইল্লত বক্স
- **সারসংক্ষেপ ও তাহকীকী ফায়সালা (তারজীহ):** সনদ সহীহ।
1. **ইবনে আব্বাস (রা.)-এর মিশ্র বর্ণনা — [সহীহ]:**
   - **তাখরীজ ও উৎস:** সহীহ মুসলিম, হাদীস নং ২৯০০।
   - **সনদ বিশ্লেষণ ও ইল্লত নির্ণয়:** সিকাহ রাবীগণ দ্বারা বর্ণিত।
   - **যঈফ/মুরসাল পর্যালোচনা:** প্রযোজ্য নয়।`;

  const res = parseHadithTakhrij(md);
  assert.equal(res.isTwoTier, true);
  const h = res.hadiths[0];
  assert.equal(
    h.arabicMatn,
    '«مَا لِهَذَا الرَّسُولِ يَأْكُلُ الطَّعَامَ وَيَمْشِي فِي الْأَسْوَاقِ»'
  );
  assert.match(h.narrativeMatn, /হযরত ইবনে আব্বাস \(রা\.\) বলেন/);
  assert.match(h.narrativeMatn, /মক্কার মুশরিকদের প্রসঙ্গে/);
  // Ensure Arabic guillemets were cleanly split out of narrativeMatn
  assert.ok(!h.narrativeMatn.includes('«'));
});

test('Tier 1 / Tier 2 count mismatch preserves rawMarkdown without dropping Tier 2 text', () => {
  const md = `#### আয়াত (24:26) — ﴿الْخَبِيثَاتُ لِلْخَبِيثِينَ﴾
**অর্থ:** দুশ্চরিত্রা নারীগণ দুশ্চরিত্র পুরুষদের জন্য।

##### প্রথম স্তর: মূল পাঠ
- **প্রাঞ্জল প্রেক্ষাপট ও শানে নুযূল:** পবিত্র চরিত্রের ঘোষণা।
1. **বর্ণনা ১ — [সহীহ]:**
   > «قَالَ ابْنُ زَيْدٍ نَزَلَتْ فِي عَائِشَةَ»
   **অনুবাদ:** ইবনে যায়দ বলেন এটি আয়েশা (রা.)-এর বিষয়ে নাযিল।
2. **বর্ণনা ২ — [হাসান]:**
   > «قَالَ مُجَاهِدٌ الْخَبِيثَاتُ مِنَ الْقَوْلِ»
   **অনুবাদ:** মুজাহিদ বলেন এখানে মন্দ কথার দিকে ইঙ্গিত করা হয়েছে।

##### দ্বিতীয় স্তর: তাহকীক ও সনদ-ইল্লত বক্স
- **সারসংক্ষেপ ও তাহকীকী ফায়সালা (তারজীহ):** দুটি ব্যাখ্যাই গ্রহণযোগ্য ও পরস্পর পরিপূরক।
1. **বর্ণনা ১ — [সহীহ]:**
   - **তাখরীজ ও উৎস:** তাফসীরে ইবনে কাসীর ৬/৪৩।
   - **সনদ বিশ্লেষণ ও ইল্লত নির্ণয়:** নির্ভরযোগ্য সনদ।
   - **যঈফ/মুরসাল পর্যালোচনা:** প্রযোজ্য নয়।`;

  const res = parseHadithTakhrij(md);
  assert.equal(res.isTwoTier, true);
  const t2 = res.tier2Data;
  assert.ok(t2);
  assert.equal(t2.countsMismatch, true);
  assert.match(t2.rawMarkdown, /সারসংক্ষেপ ও তাহকীকী ফায়সালা/);
  assert.match(t2.rawMarkdown, /তাফসীরে ইবনে কাসীর ৬\/৪৩/);
});

test('Context-Note mode: pure note and note with appended legacy #### hadiths', () => {
  const pureNote = `### আয়াত ৭১:১: প্রাসঙ্গিক নুযূল-টীকা

- **নুযূলের অবস্থা:** বিশেষ কোনো শানে নুযূল বর্ণিত হয়নি; আয়াতটি পূর্বাপর সিয়াক অনুযায়ী প্রাথমিকভাবে নাযিল হয়েছে।
- **প্রসঙ্গ ও হুকুম:** নূহ (আ.)-এর দাওয়াতের সূচনা।`;

  const resPure = parseHadithTakhrij(pureNote);
  assert.equal(resPure.isEmpty, false);
  assert.equal(resPure.isTwoTier, false);
  assert.equal(resPure.isContextNote, true);
  assert.equal(resPure.hadiths.length, 0);
  assert.equal(resPure.hasHadith, false);
  assert.equal(resPure.hasNuzul, true);
  assert.match(resPure.narrativeIntro, /নুযূলের অবস্থা/);
  assert.equal(resPure.narrative, resPure.narrativeIntro);

  const noteWithLegacy = `### আয়াত ১: প্রাসঙ্গিক নুযূল-টীকা

- **নুযূলের অবস্থা:** বিশেষ কোনো শানে নুযূল বর্ণিত হয়নি।
- **প্রসঙ্গ ও হুকুম:** সূরার উদ্বোধনী নির্দেশনা।

#### প্রাসঙ্গিক হাদীস ও আসার (রুকু সংকলন থেকে)

- **হাদীস (সূরা নূর পাঠের ফযীলত):**
  > «تَعَلَّمُوا سُورَةَ النُّورِ وَعَلِّمُوهَا نِسَاءَكُمْ»
  - **তাখরীজ:** মুসান্নাফে ইবনে আবী শাইবাহ ৩০১২৩।
  - **মুহাদ্দিসদের হুকুম:** হাসান।
  - **অনুবাদ:** তোমরা সূরা নূর শিক্ষা করো এবং তোমাদের নারীদের শিক্ষা দাও।`;

  const resAppended = parseHadithTakhrij(noteWithLegacy);
  assert.equal(resAppended.isContextNote, true);
  assert.equal(resAppended.isTwoTier, false);
  assert.equal(resAppended.groups.length, 1);
  assert.equal(resAppended.groups[0].isLegacy, true);
  assert.equal(resAppended.hadiths.length, 1);
  assert.equal(resAppended.realHadiths.length, 1);
  assert.equal(resAppended.hasHadith, true);
  assert.equal(resAppended.hadiths[0].grade, 'hasan');
  assert.ok(resAppended.hadiths[0].sources.includes('মুসান্নাফে ইবনে আবি শাইবাহ'));
});

test('Legacy single-tier mode (Surahs 1-23 / রুকু-XX §6) + narrative == narrativeIntro fix + Turath citations', () => {
  // 1. Plain narrative prose without bullets (tests narrative === narrativeIntro bugfix)
  const plainLegacy = 'এই আয়াতটি বদর যুদ্ধের পর গনীমতের বিধান সম্পর্কে নাযিল হয়েছে। দেখুন `turath:8473`, page: 69।';
  const resPlain = parseHadithTakhrij(plainLegacy);
  assert.equal(resPlain.isEmpty, false);
  assert.equal(resPlain.isTwoTier, false);
  assert.equal(resPlain.isContextNote, false);
  assert.equal(resPlain.narrativeIntro, plainLegacy);
  assert.equal(resPlain.narrative, plainLegacy);
  assert.equal(resPlain.hasNuzul, true);
  assert.deepEqual(resPlain.citations, [{ id: '8473', page: '69' }]);

  // 2. Structured legacy bullets
  const structuredLegacy = `- **শানে নুযূল (আনাস ইবনে মালিক রা.):**
  > «نَزَلَتْ هَذِهِ الْآيَةُ فِي الْأَنْصَارِ»
  - **তাখরীজ:** সহীহ বুখারী, হাদীস নং ৪৮০০।
  - **মুহাদ্দিসদের হুকুম:** সহীহ।
  - **অনুবাদ ও শানে নুযূল:** আনসার সাহাবীদের ত্যাগের প্রশংসায় আয়াতটি অবতীর্ণ হয়।`;

  const resStruct = parseHadithTakhrij(structuredLegacy);
  assert.equal(resStruct.isTwoTier, false);
  assert.equal(resStruct.isContextNote, false);
  assert.equal(resStruct.hadiths.length, 1);
  assert.equal(resStruct.realHadiths.length, 1);
  assert.equal(resStruct.hasHadith, true);
  assert.equal(resStruct.hadiths[0].grade, 'sahih');
  assert.ok(resStruct.hadiths[0].sources.includes('সহীহ বুখারী'));
  assert.equal(resStruct.hadiths[0].numbers, '৪৮০০');
});
