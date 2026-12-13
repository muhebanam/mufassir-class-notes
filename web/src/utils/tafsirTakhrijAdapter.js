// -*- coding: utf-8 -*-
/**
 * Tafsir al-Jalalayn & Hadith Takhrij Central Normalizer & Adapter
 * Provides deterministic parsing, typography layering, and zero-fabrication safety
 * across Surah 24 to 114 without breaking or altering any underlying data.
 */

const KNOWN_HADITH_BOOKS = [
  { key: 'bukhari', name_bn: 'সহীহ বুখারী', regex: /সহীহ\s+বুখারী|বুখারী/i, badgeColor: 'emerald' },
  { key: 'muslim', name_bn: 'সহীহ মুসলিম', regex: /সহীহ\s+মুসলিম|মুসলিমে/i, badgeColor: 'teal' },
  { key: 'tirmidhi', name_bn: 'সুনান আত-তিরমিযী', regex: /তিরমিযী/i, badgeColor: 'blue' },
  { key: 'abu_dawood', name_bn: 'সুনানে আবী দাউদ', regex: /আব[ূী]\s+দাউদ/i, badgeColor: 'indigo' },
  { key: 'nasai', name_bn: 'সুনানে নাসাঈ', regex: /নাসাঈ/i, badgeColor: 'sky' },
  { key: 'ibn_majah', name_bn: 'সুনানে ইবনে মাজাহ', regex: /ইবনে\s+মাজাহ/i, badgeColor: 'cyan' },
  { key: 'ahmad', name_bn: 'মুসনাদে আহমাদ', regex: /মুসনাদ[েএ]?\s+আহমাদ|আহমাদ/i, badgeColor: 'amber' },
  { key: 'malik', name_bn: 'মুয়াত্তা ইমাম মালিক', regex: /মুয়াত্তা\s+মালিক|মুয়াত্তা/i, badgeColor: 'purple' },
  { key: 'hakim', name_bn: 'মুস্তাদরাক হাকিম', regex: /মুস্তাদরাক[েএ]?\s+হাকিম|হাকিম/i, badgeColor: 'rose' },
  { key: 'bayhaqi', name_bn: 'সুনানে কুবরা লিল-বাইহাকী', regex: /বায়হাকী|বাইহাকী/i, badgeColor: 'slate' },
  { key: 'shafii', name_bn: 'কিতাবুল উম্ম (ইমাম শাফিঈ)', regex: /আল-উম্ম|ইমাম\s+শাফিঈ/i, badgeColor: 'emerald' },
  { key: 'ibn_abi_shaybah', name_bn: 'মুসান্নাফে ইবনে আবি শাইবাহ', regex: /ইবনে\s+আব[ূী]\s+শাইবাহ|আবী\s+শায়বাহ/i, badgeColor: 'slate' },
  { key: 'tabarani', name_bn: 'আল-মু‘জাম (তাবারানী)', regex: /তাবারানী/i, badgeColor: 'indigo' },
  { key: 'bazzar', name_bn: 'মুসনাদে বাযযার', regex: /বাযযার/i, badgeColor: 'amber' },
  { key: 'darimi', name_bn: 'সুনানে দারিমী', regex: /দারিমী/i, badgeColor: 'cyan' },
  { key: 'abdur_razzaq', name_bn: 'মুসান্নাফে আব্দুর রাযযাক', regex: /আব্দুর\s+রাযযাক/i, badgeColor: 'slate' },
  { key: 'tabari', name_bn: 'তাফসীরে তাবারী (ইবনে জারীর)', regex: /তাবারী|ইবনে\s+জারীর/i, badgeColor: 'blue' },
  { key: 'wahidi', name_bn: 'আসবাবুন নুযূল (আল-ওয়াহিদী)', regex: /ওয়াহিদী|ওয়াহিদী|আসবাবুন\s+নুযূল/i, badgeColor: 'rose' },
  { key: 'lubab', name_bn: 'লুবাবুন নুকূল (সুয়ূতী)', regex: /লুবাবুন\s+নুকূল|লুবাব/i, badgeColor: 'teal' },
  { key: 'wadiei', name_bn: 'আস-সহীহুল মুসনাদ (আল-ওয়াদিঈ)', regex: /ওয়াদিঈ|ওয়াদিঈ|আস-সহীহুল\s+মুসনাদ/i, badgeColor: 'emerald' },
  { key: 'adab_mufrad', name_bn: 'আল-আদাবুল মুফরাদ (বুখারী)', regex: /আদাবুল\s+মুফরাদ/i, badgeColor: 'emerald' },
  { key: 'ibn_hibban', name_bn: 'সহীহ ইবনে হিব্বান', regex: /ইবনে\s+হিব্বান/i, badgeColor: 'emerald' },
  { key: 'ibn_khuzaymah', name_bn: 'সহীহ ইবনে খুযাইমাহ', regex: /ইবনে\s+খুযাইমাহ/i, badgeColor: 'emerald' },
  { key: 'abu_yala', name_bn: 'মুসনাদে আবী ইয়া‘লা', regex: /আব[ূী]\s+ইয়া[‘']?লা/i, badgeColor: 'amber' },
  { key: 'tahawi', name_bn: 'শরহু মা‘আনিল আছার (তাহাবী)', regex: /তাহাবী|মা[‘']?আনিল\s+আছার/i, badgeColor: 'blue' },
  { key: 'ibn_kathir', name_bn: 'তাফসীরে ইবনে কাসীর', regex: /ইবনে\s+কাসীর/i, badgeColor: 'teal' },
  { key: 'qurtubi', name_bn: 'তাফসীরে কুরতুবী', regex: /কুরতুবী/i, badgeColor: 'indigo' },
];

const BN_DIGITS = '০১২৩৪৫৬৭৮৯';

function bnToInt(str) {
  if (str === null || str === undefined) return null;
  const en = String(str).replace(/[০-৯]/g, d => BN_DIGITS.indexOf(d));
  const n = parseInt(en, 10);
  return Number.isNaN(n) ? null : n;
}

function normalizeTitleForMatch(str) {
  if (!str) return '';
  return String(str)
    .replace(/\[[^\]]+\]/g, '')
    .replace(/[*_`—–\-:().,।]/g, ' ')
    .replace(/\s+/g, ' ')
    .trim()
    .toLowerCase();
}

function classifyHukmGrade(hukm) {
  if (!hukm) return 'unknown';
  const s = String(hukm).trim();
  const checkClause = (text) => {
    if (/মাওযূ|মাওযু|জাল|বানোয়াট|বানোয়াট|موضوع/i.test(text)) return 'mawdu';
    if (/যঈফ|দুর্বল|মুনকার|মুনকাতি|মু[‘']?আল্লাক|মুয়াল্লাক|মুত্বতারিব|ضعيف|منكر|معلول/i.test(text)) return 'daif';
    if (/মুরসাল|مرسل/i.test(text)) return 'mursal';
    if (/হাসান|حسن/i.test(text)) return 'hasan';
    if (/সহীহ|মুত্তাফাকুন|صحيح|متفق عليه/i.test(text)) return 'sahih';
    return 'unknown';
  };
  const head = s.split(/[;(।]/)[0] || s;
  const headGrade = checkClause(head);
  return headGrade !== 'unknown' ? headGrade : checkClause(s);
}

function detectSourcesFromTakhrij(rawTakhrij) {
  const detectedSources = [];
  if (!rawTakhrij) return detectedSources;
  KNOWN_HADITH_BOOKS.forEach(b => {
    if (b.regex.test(rawTakhrij)) {
      detectedSources.push(b.name_bn);
    }
  });
  return detectedSources;
}

function extractNumbersFromTakhrij(rawTakhrij) {
  if (!rawTakhrij) return '';
  const numMatch = rawTakhrij.match(/(?:হাদীস\s*(?:নং)?\s*[:\s]*|নং\s*)(\*{0,2}[0-9٠-٩০-৯/–-]+\*{0,2})/i);
  if (numMatch && numMatch[1]) {
    return numMatch[1].replace(/\*/g, '').trim();
  }
  return '';
}

/**
 * Extracts single/multi-line `>` blockquotes and handles mixed-script lines
 * containing `«...»` Arabic quotes with incidental Bengali framing.
 */
function extractBlockquotes(chunk) {
  const lines = chunk.split(/\r?\n/);
  const bqBlocks = [];
  const nonBqLines = [];
  let currentBq = [];

  for (const line of lines) {
    if (/^\s*>/.test(line)) {
      currentBq.push(line.replace(/^\s*>\s?/, ''));
    } else {
      if (currentBq.length > 0) {
        bqBlocks.push(currentBq.join('\n').trim());
        currentBq = [];
      }
      nonBqLines.push(line);
    }
  }
  if (currentBq.length > 0) {
    bqBlocks.push(currentBq.join('\n').trim());
  }

  const arabicMatns = [];
  const narrativeMatns = [];

  for (const block of bqBlocks) {
    if (!block) continue;
    const guillemetMatches = [...block.matchAll(/«([\s\S]*?)»/g)];
    let extractedAnyArabicGuillemet = false;
    let residual = block;

    for (const gm of guillemetMatches) {
      const inner = gm[1] || '';
      const bnChars = (inner.match(/[\u0980-\u09FF]/g) || []).length;
      const arChars = (inner.match(/[\u0621-\u064A]/g) || []).length;
      if (arChars >= 4 && arChars > bnChars) {
        extractedAnyArabicGuillemet = true;
        arabicMatns.push(gm[0].replace(/\s*\n\s*/g, ' ').trim());
        residual = residual.replace(gm[0], '');
      }
    }

    if (extractedAnyArabicGuillemet) {
      const cleanResidual = residual
        .replace(/\s*\n\s*/g, ' ')
        .replace(/^[:\s—–-]+|[:\s—–-]+$/g, '')
        .trim();
      if (cleanResidual) {
        narrativeMatns.push(cleanResidual);
      }
    } else {
      const bqText = block.replace(/\s*\n\s*/g, ' ').trim();
      const bnChars = (bqText.match(/[\u0980-\u09FF]/g) || []).length;
      const arChars = (bqText.match(/[\u0621-\u064A]/g) || []).length;
      if (arChars >= 6 && bnChars < 3 && arChars > bnChars) {
        arabicMatns.push(bqText);
      } else if (bqText) {
        narrativeMatns.push(bqText);
      }
    }
  }

  return {
    arabicMatn: arabicMatns.join('\n\n'),
    narrativeMatn: narrativeMatns.join('\n\n'),
    nonBqText: nonBqLines.join('\n')
  };
}

/**
 * Extracts and cleans Tafsir al-Jalalayn text for layered visual presentation.
 */
export function parseJalalayn(rawText, ayahText = '') {
  if (!rawText || !rawText.trim()) {
    return {
      hasContent: false,
      scholar: 'ইমাম জালালুদ্দীন আল-মাহাল্লী ও আস-সুয়ূতী',
      arabicMatn: '',
      bengaliSharh: '',
      arabicTerms: [],
      cleanSharh: '',
      rawContent: ''
    };
  }

  const str = rawText.trim();

  // 1. Detect Scholar Attribution
  let scholar = 'ইমাম জালালুদ্দীন আল-মাহাল্লী ও আস-সুয়ূতী';
  if (/আল-মাহাল্লী|মাহাল্লী/i.test(str)) {
    scholar = 'ইমাম জালালুদ্দীন আল-মাহাল্লী (র.)';
  } else if (/আস-সুয়ূতী|সুয়ূতী/i.test(str)) {
    scholar = 'ইমাম জালালুদ্দীন আস-সুয়ূতী (র.)';
  }

  // 2. Extract Authentic Arabic Matn of Tafsir al-Jalalayn
  let arabicMatn = '';
  const matnMatch = str.match(/«([\s\S]*?)»/);
  if (matnMatch) {
    arabicMatn = matnMatch[1].replace(/\[src:[^\]]+\]/g, '').trim();
  }

  // 3. Extract Bengali Translation & Commentary (Sharh)
  let bengaliSharh = '';
  const bnMatch = str.match(/(?:-\s+\*\*(?:(?:পূর্ণাঙ্গ|সহজ|সার্বিক)\s+)?(?:বঙ্গানুবাদ|টীকা|ব্যাখ্যা|অনুবাদ)[^*]*\*\*[:\s]*)([\s\S]+)/);
  if (bnMatch) {
    bengaliSharh = bnMatch[1].replace(/\[src:[^\]]+\]/g, '').trim();
  } else {
    bengaliSharh = str.replace(/>\s*«[\s\S]*?»(?:\s*\[src:[^\]]+\])?/, '').trim();
  }

  // 4. Extract individual terms if any
  const arabicTerms = [];
  if (arabicMatn) {
    const terms = arabicMatn.match(/﴿([^﴾]+)﴾/g);
    if (terms) {
      terms.forEach(t => {
        const cleanT = t.replace(/[﴿﴾]/g, '').trim();
        if (cleanT && !arabicTerms.includes(cleanT)) {
          arabicTerms.push(cleanT);
        }
      });
    }
  }

  return {
    hasContent: true,
    scholar,
    arabicMatn,
    bengaliSharh,
    arabicTerms,
    cleanSharh: bengaliSharh || str,
    rawContent: str
  };
}

/**
 * Legacy single-tier parser (Surahs 1–23, existing ruku-XX_*.md §6, and appended legacy #### blocks).
 */
function parseLegacyHadithTakhrij(fullText, citations = [], coversLabelOverride = null) {
  // Check if content has structured bullet blocks: `- **Title**`, numbered `১. **Title**`, or `### (n) Title`
  const hasBullets = /(?:^|\n)-\s+\*\*([^*]+)\*\*/.test(fullText);
  const hasNumbered = /(?:^|\n)[০-৯0-9]+\.\s+\*\*([^*]+)\*\*/.test(fullText);
  const hasSections = /(?:^|\n)###\s+([^\n]+)/.test(fullText);

  if (!hasBullets && !hasNumbered && !hasSections) {
    // Return as single narrative block
    return {
      isEmpty: false,
      isTwoTier: false,
      isContextNote: false,
      narrativeIntro: fullText,
      narrative: fullText,
      tier1Prose: '',
      tier2Data: null,
      groups: [],
      hadiths: [],
      realHadiths: [],
      nuzulItems: [],
      hasHadith: false,
      hasNuzul: !!fullText,
      coversLabelOverride,
      citations
    };
  }

  const hadiths = [];
  let narrativeIntro = '';

  // Smart splitting:
  // Split on section headers `### ` OR top-level item bullets `- **` that are NOT metadata tags
  const itemSplitRegex = /\n(?=###\s+|-\s+\*\*(?!(?:তাখরীজ|মুহাদ্দিস|হুকুম|মান|উৎস|গ্রন্থসূত্র|অনুবাদ|তাৎপর্য|ব্যাখ্যা|সনদ|গ্রন্থ|নোট)))/i;

  const rawChunks = fullText.split(itemSplitRegex);
  let chunks = [];

  for (const rc of rawChunks) {
    const t = rc.trim();
    if (!t) continue;
    // If it is just a section heading or source tag with no items or quotes
    if (!t.includes('- **') && !t.includes('>') && (/^#{3,4}\s+/.test(t) || /^[*_]+\s*\[উৎস:/.test(t))) {
      if (!narrativeIntro) {
        narrativeIntro = t.replace(/^[*_]+\s*\[উৎস:[^\]]+\]\s*[*_]*/, '').replace(/^#{3,4}\s+/, '').trim();
      }
      continue;
    }
    chunks.push(t);
  }

  // If no chunks were extracted, fallback to full text
  if (chunks.length === 0 && fullText) {
    chunks = [fullText];
  }

  chunks.forEach((chunk, idx) => {
    const cleanChunk = chunk.trim();
    if (!cleanChunk) return;

    // 1. Title / Narrator
    let title = `হাদীস ও শানে নুযূল #${idx + 1}`;
    let inlineContent = '';
    const titleMatch = cleanChunk.match(/^(?:-\s+\*\*|[০-৯0-9]+\.\s+\*\*|#{3,4}\s+)([^*#\n]+)(?:\*\*|:)\s*(.*)/);
    if (titleMatch && titleMatch[1]) {
      title = titleMatch[1].replace(/^[:\s]+|[:\s]+$/g, '').trim();
      inlineContent = (titleMatch[2] || '').trim();
    }

    // 2. Arabic Matn & Narrative Matn (handles multi-line & mixed-script `>` blockquotes)
    const bqExtracted = extractBlockquotes(cleanChunk);
    let arabicMatn = bqExtracted.arabicMatn;
    const narrativeMatn = bqExtracted.narrativeMatn;

    if (!arabicMatn && !narrativeMatn) {
      // Check inline Arabic quote
      const inlineArabic = cleanChunk.match(/[“"']([\u0600-\u06FF\s،؛ـ؟().0-9٠-٩«»ﷺ:﴿﴾\-]{12,})[”"']/);
      if (inlineArabic && inlineArabic[1]) {
        arabicMatn = inlineArabic[1].trim();
      }
    }

    // 3. Takhrij Sources & Raw string
    let rawTakhrij = '';
    const takhrijMatch = cleanChunk.match(/-\s+\*\*(?:তাখরীজ|উৎস ও প্রামাণ্য গ্রন্থসূত্র|উৎস):\*\*\s*([^\n]+)/);
    if (takhrijMatch && takhrijMatch[1]) {
      rawTakhrij = takhrijMatch[1].trim();
    }

    const detectedSources = detectSourcesFromTakhrij(rawTakhrij);
    const numbers = extractNumbersFromTakhrij(rawTakhrij);

    // 4. Muhaddith Ruling / Hukm
    let hukm = null;
    let hukmGrade = 'unknown';
    const hukmMatch = cleanChunk.match(/-\s+\*\*(?:মুহাদ্দিসদের হুকুম|মান):\*\*\s*([^\n]+)/);
    if (hukmMatch && hukmMatch[1]) {
      hukm = hukmMatch[1].trim();
      hukmGrade = classifyHukmGrade(hukm);
    }

    // 5. Explanation / Context
    let explanation = '';
    const expMatch = cleanChunk.match(/-\s+\*\*(?:অনুবাদ ও শানে নুযূল|অনুবাদ ও তাৎপর্য|অনুবাদ ও ঐতিহাসিক প্রেক্ষাপট|অনুবাদ ও লি‘আনের পদ্ধতি|অনুবাদ ও বিশ্লেষণ|অনুবাদ ও পটভূমি|অনুবাদ|ব্যাখ্যা|প্রেক্ষাপট|ঐতিহাসিক প্রেক্ষাপট):\*\*\s*([^\n]+(?:\n(?!\s*-\s*\*\*)[^\n]+)*)/);
    if (expMatch && expMatch[1]) {
      explanation = expMatch[1].trim();
    } else if (inlineContent && !inlineContent.startsWith('- **') && !inlineContent.startsWith('>')) {
      explanation = inlineContent;
    } else {
      const bodyLines = cleanChunk
        .replace(/^(?:-\s+\*\*|[০-৯0-9]+\.\s+\*\*|#{3,4}\s+)[^\n]+/, '')
        .split('\n')
        .map(l => l.replace(/^\s*[-*]+\s*/, '').trim())
        .filter(l => l && !l.startsWith('>') && !l.startsWith('---') && !l.startsWith('**তাখরীজ') && !l.startsWith('**মুহাদ্দিস') && !l.startsWith('**উৎস'));
      if (bodyLines.length > 0) {
        explanation = bodyLines.join('\n\n');
      }
    }

    if (inlineContent && !inlineContent.startsWith('- **') && !inlineContent.startsWith('>') && !explanation.includes(inlineContent)) {
      explanation = inlineContent + (explanation ? '\n\n' + explanation : '');
    }

    const isRealHadith = !!(arabicMatn || rawTakhrij || detectedSources.length > 0 || numbers || hukm);
    const isNuzul = cleanChunk.includes('শানে নুযূল') || cleanChunk.includes('নাযিল') || cleanChunk.includes('প্রেক্ষাপট') || cleanChunk.includes('আসবাব');

    // Filter out empty ghost items with no substance
    if (!arabicMatn && !explanation && !rawTakhrij && !hukm && cleanChunk.length < 30) {
      return;
    }

    const cleanTitle = title.replace(/^[\s\-–—:]+|[\s\-–—:]+$/g, '').trim();
    const grade = hukmGrade;
    const takhrijNote = rawTakhrij;
    const sourceBook = detectedSources.length > 0
      ? detectedSources.join(', ')
      : (rawTakhrij ? rawTakhrij.split(/[,;(]/)[0].trim() : '');
    const body = explanation || cleanChunk.replace(/^(?:-\s+\*\*|[০-৯0-9]+\.\s+\*\*|#{3,4}\s+)[^\n]+/, '').trim();

    hadiths.push({
      id: `hadith-${idx}`,
      title,
      cleanTitle,
      arabicMatn,
      narrativeMatn,
      rawTakhrij,
      takhrijNote,
      sources: detectedSources,
      sourceBook,
      numbers,
      hukm,
      grade,
      hukmGrade,
      explanation,
      body,
      isRealHadith,
      isNuzul,
      rawItem: cleanChunk
    });
  });

  const realHadiths = hadiths.filter(h => h.isRealHadith);
  const nuzulItems = hadiths.filter(h => h.isNuzul || !h.isRealHadith);

  return {
    isEmpty: false,
    isTwoTier: false,
    isContextNote: false,
    narrativeIntro,
    narrative: narrativeIntro,
    tier1Prose: '',
    tier2Data: null,
    groups: [],
    hadiths,
    realHadiths,
    nuzulItems,
    hasHadith: realHadiths.length > 0,
    hasNuzul: nuzulItems.length > 0 || !!narrativeIntro,
    coversLabelOverride,
    citations
  };
}

/**
 * Parses heading line of a numbered Tier 1 or Tier 2 item:
 * e.g. `1. **হযরত আয়েশা (রা.) — [সহীহ]:**` or `১. **শিরোনাম** — [হাসান]:`
 */
function parseNumberedItemHeader(firstLine, fallbackIdx) {
  const numMatch = firstLine.match(/^\s*([০-৯0-9]+)\.\s+(.*)$/);
  const index = numMatch ? (bnToInt(numMatch[1]) || (fallbackIdx + 1)) : (fallbackIdx + 1);
  let rest = numMatch ? numMatch[2].trim() : firstLine.trim();

  // Extract [হুকুম লেবেল] if present (excluding [src:...])
  let hukm = null;
  const bracketMatch = rest.match(/\[([^\]\n]+)\](?=\s*[:*]*\s*$|\s*[—–-]*\s*\*?\*?$)/);
  if (bracketMatch && !/^src:/i.test(bracketMatch[1].trim())) {
    hukm = bracketMatch[1].trim();
  }

  // Strip surrounding markdown ** and trailing punctuation
  const strippedAll = rest.replace(/\*\*/g, '').replace(/[:\s]+$/g, '').trim();
  const cleanTitle = strippedAll
    .replace(/\s*[—–-]\s*\[[^\]]+\]\s*$/g, '')
    .replace(/\s*\[[^\]]+\]\s*$/g, '')
    .replace(/^[\s\-–—:]+|[\s\-–—:]+$/g, '')
    .trim() || `বর্ণনা #${index}`;

  return {
    index,
    title: strippedAll,
    cleanTitle,
    hukm,
    grade: classifyHukmGrade(hukm)
  };
}

/**
 * Parses Tier 2 block (`##### দ্বিতীয় স্তর:...`) into tarjihSummary, items, and rawMarkdown.
 */
function parseTier2Block(tier2Text) {
  if (!tier2Text || !tier2Text.trim()) return null;

  // Strip the `##### দ্বিতীয় স্তর:...` header line
  const rawMarkdown = tier2Text
    .replace(/^\s*#{4,5}\s*দ্বিত[ীি]য়\s+স্তর[^\n]*\r?\n?/, '')
    .trim();

  if (!rawMarkdown) return null;

  // Split before first numbered item (`1. **...` or `১. **...`)
  const firstItemMatch = rawMarkdown.match(/(?:^|\n)(?=\s*[০-৯0-9]+\.\s+\*\*)/);
  let preItemsText = rawMarkdown;
  let itemsRegion = '';

  if (firstItemMatch) {
    const splitPos = firstItemMatch.index + (rawMarkdown[firstItemMatch.index] === '\n' ? 1 : 0);
    preItemsText = rawMarkdown.slice(0, splitPos).trim();
    itemsRegion = rawMarkdown.slice(splitPos).trim();
  }

  // Extract tarjihSummary from preItemsText
  let tarjihSummary = preItemsText
    .replace(/^\s*(?:-\s+)?\*\*(?:সারসংক্ষেপ\s+ও\s+তাহকীকী\s+ফায়সালা\s*\(তারজীহ\)|সারসংক্ষেপ[^*]*|তারজীহ[^*]*):\*\*\s*/i, '')
    .trim();

  const items = [];
  if (itemsRegion) {
    const itemChunks = itemsRegion.split(/\n(?=\s*[০-৯0-9]+\.\s+\*\*)/);
    itemChunks.forEach((chunk, idx) => {
      const trimmed = chunk.trim();
      if (!trimmed) return;
      const lines = trimmed.split(/\r?\n/);
      const hdr = parseNumberedItemHeader(lines[0], idx);
      const bodyStr = lines.slice(1).join('\n');

      // Extract explicit fields inside Tier 2 item
      const takhrijMatch = bodyStr.match(/(?:^|\n)\s*-\s+\*\*(?:তাখরীজ(?:\s+ও\s+উৎস)?|উৎস(?:\s+ও\s+প্রামাণ্য\s+গ্রন্থসূত্র)?):\*\*\s*([\s\S]*?)(?=\n\s*-\s+\*\*|\n\s*[০-৯0-9]+\.\s+\*\*|$)/);
      const sanadMatch = bodyStr.match(/(?:^|\n)\s*-\s+\*\*(?:সনদ\s+বিশ্লেষণ\s+ও\s+ইল্লত\s+নির্ণ[য়য়]|সনদ\s+বিশ্লেষণ[^*]*):\*\*\s*([\s\S]*?)(?=\n\s*-\s+\*\*|\n\s*[০-৯0-9]+\.\s+\*\*|$)/);
      const daifMatch = bodyStr.match(/(?:^|\n)\s*-\s+\*\*(?:যঈফ\/মুরসাল(?:\s*\/\s*মাওযূ[‘']?)?\s*পর্যালোচনা|যঈফ\s+বা\s+মুরসাল\s+পর্যালোচনা|সনদ\s+মান\s+ও\s+পর্যালোচনা|পর্যালোচনা):\*\*\s*([\s\S]*?)(?=\n\s*-\s+\*\*|\n\s*[০-৯0-9]+\.\s+\*\*|$)/);
      const hukmLineMatch = bodyStr.match(/(?:^|\n)\s*-\s+\*\*(?:মুহাদ্দিসদের\s+হুকুম|হুকুম|মান):\*\*\s*([^\n]+)/);

      const takhrij = takhrijMatch ? takhrijMatch[1].trim() : '';
      const sanadIllat = sanadMatch ? sanadMatch[1].trim() : '';
      const daifReview = daifMatch ? daifMatch[1].trim() : '';
      const hukm = (hukmLineMatch ? hukmLineMatch[1].trim() : null) || hdr.hukm;
      const grade = classifyHukmGrade(hukm);

      items.push({
        index: hdr.index,
        title: hdr.title,
        cleanTitle: hdr.cleanTitle,
        hukm,
        grade: grade !== 'unknown' ? grade : hdr.grade,
        takhrij,
        sanadIllat,
        daifReview
      });
    });
  }

  return {
    tarjihSummary,
    items,
    rawMarkdown,
    countsMismatch: false
  };
}

/**
 * Parses a single `####` Two-Tier Hybrid group.
 */
function parseTwoTierGroup(groupText, groupIdx) {
  const lines = groupText.split(/\r?\n/);
  const headingLine = lines[0] || '';
  const heading = headingLine.replace(/^#{3,4}\s+/, '').trim();
  const bodyAfterHeading = lines.slice(1).join('\n').trim();

  // Extract concise ayahLabel from heading (e.g. `আয়াত (২৪:১১–২০)` or `আয়াতসমূহ (২৪:১২) ও (২৪:১৬)`)
  const beforeDash = heading.split(/\s*—\s*|\s+[–-]\s+/)[0].trim();
  const ayahLabel = beforeDash || heading;

  // Split into pre-Tier1 (e.g. **অর্থ:**), Tier 1, and Tier 2
  const tier1HeaderRe = /(?:^|\n)(?=#{4,5}\s*প্রথম\s+স্তর\s*:)/i;
  const tier2HeaderRe = /(?:^|\n)(?=#{4,5}\s*দ্বিত[ীি]য়\s+স্তর\s*:)/i;

  let preTier1 = '';
  let tier1Section = bodyAfterHeading;
  let tier2Section = '';

  const t2Split = bodyAfterHeading.split(tier2HeaderRe);
  if (t2Split.length > 1) {
    tier1Section = t2Split[0].trim();
    tier2Section = t2Split.slice(1).join('\n').trim();
  }

  const t1Split = tier1Section.split(tier1HeaderRe);
  if (t1Split.length > 1) {
    preTier1 = t1Split[0].trim();
    tier1Section = t1Split.slice(1).join('\n').trim();
  }

  // Strip `##### প্রথম স্তর:...` heading line
  const tier1Content = tier1Section
    .replace(/^\s*#{4,5}\s*প্রথম\s+স্তর[^\n]*\r?\n?/, '')
    .trim();

  // Separate Tier 1 narrative prose from numbered narrations (`1. **...` or `১. **...`)
  const firstNarrationMatch = tier1Content.match(/(?:^|\n)(?=\s*[০-৯0-9]+\.\s+\*\*)/);
  let tier1Intro = tier1Content;
  let narrationsRegion = '';

  if (firstNarrationMatch) {
    const splitPos = firstNarrationMatch.index + (tier1Content[firstNarrationMatch.index] === '\n' ? 1 : 0);
    tier1Intro = tier1Content.slice(0, splitPos).trim();
    narrationsRegion = tier1Content.slice(splitPos).trim();
  }

  // Build clean tier1Prose combining **অর্থ:** (preTier1) + - **প্রাঞ্জল প্রেক্ষাপট ও শানে নুযূল:**
  const cleanTier1Intro = tier1Intro
    .replace(/^\s*-\s+\*\*(প্রাঞ্জল\s+প্রেক্ষাপট\s+ও\s+শানে\s+নুযূল\s*:)\*\*\s*/i, '**$1** ')
    .trim();

  const proseParts = [];
  if (preTier1) proseParts.push(preTier1);
  if (cleanTier1Intro) proseParts.push(cleanTier1Intro);
  const tier1Prose = proseParts.join('\n\n').trim();

  // Parse Tier 1 numbered narrations
  const hadiths = [];
  if (narrationsRegion) {
    const itemChunks = narrationsRegion.split(/\n(?=\s*[০-৯0-9]+\.\s+\*\*)/);
    itemChunks.forEach((chunk, idx) => {
      const cleanChunk = chunk.trim();
      if (!cleanChunk) return;

      const chunkLines = cleanChunk.split(/\r?\n/);
      const hdr = parseNumberedItemHeader(chunkLines[0], idx);
      const restChunk = chunkLines.slice(1).join('\n');

      const bqExtracted = extractBlockquotes(restChunk);
      let arabicMatn = bqExtracted.arabicMatn;
      const narrativeMatn = bqExtracted.narrativeMatn;

      // Clean translation text from non-blockquote lines
      let explanation = bqExtracted.nonBqText
        .replace(/(?:^|\n)\s*(?:-\s+)?\*\*অনুবাদ(?:\s+ও\s+[^*:]+)?:\*\*\s*/i, '\n')
        .trim();

      // If no blockquote Arabic, check inline quote
      if (!arabicMatn && !narrativeMatn) {
        const inlineArabic = restChunk.match(/[“"']([\u0600-\u06FF\s،؛ـ؟().0-9٠-٩«»ﷺ:﴿﴾\-]{12,})[”"']/);
        if (inlineArabic && inlineArabic[1]) {
          arabicMatn = inlineArabic[1].trim();
        }
      }

      const body = explanation || '';
      const isRealHadith = !!(arabicMatn || hdr.hukm);

      hadiths.push({
        id: `hadith-${groupIdx}-${idx}`,
        index: hdr.index,
        title: hdr.title,
        cleanTitle: hdr.cleanTitle,
        arabicMatn,
        narrativeMatn,
        rawTakhrij: '',
        takhrijNote: '',
        sources: [],
        sourceBook: '',
        numbers: '',
        hukm: hdr.hukm,
        grade: hdr.grade,
        hukmGrade: hdr.grade,
        sanadIllat: '',
        daifReview: '',
        explanation,
        body,
        isRealHadith,
        isNuzul: true,
        rawItem: cleanChunk
      });
    });
  }

  // Parse Tier 2 and pair with Tier 1 narrations
  const tier2Data = parseTier2Block(tier2Section);
  if (tier2Data) {
    const t2Items = tier2Data.items || [];
    const usedT2 = new Set();

    hadiths.forEach((h, i) => {
      // 1. Match by explicit 1-based index
      let t2Idx = t2Items.findIndex((item, j) => !usedT2.has(j) && item.index === h.index);

      // 2. Fallback: normalized title match
      if (t2Idx === -1) {
        const hNorm = normalizeTitleForMatch(h.cleanTitle);
        if (hNorm) {
          t2Idx = t2Items.findIndex((item, j) => {
            if (usedT2.has(j)) return false;
            const t2Norm = normalizeTitleForMatch(item.cleanTitle);
            return t2Norm && (t2Norm === hNorm || t2Norm.includes(hNorm) || hNorm.includes(t2Norm));
          });
        }
      }

      // 3. Fallback: positional order
      if (t2Idx === -1 && i < t2Items.length && !usedT2.has(i)) {
        t2Idx = i;
      }

      if (t2Idx !== -1) {
        usedT2.add(t2Idx);
        const t2 = t2Items[t2Idx];
        const rawTakhrij = t2.takhrij || h.rawTakhrij || '';
        const detectedSources = detectSourcesFromTakhrij(rawTakhrij);
        const numbers = extractNumbersFromTakhrij(rawTakhrij);
        const hukm = t2.hukm || h.hukm || null;
        const grade = (t2.grade && t2.grade !== 'unknown') ? t2.grade : h.grade;

        h.rawTakhrij = rawTakhrij;
        h.takhrijNote = rawTakhrij;
        h.sources = detectedSources;
        h.sourceBook = detectedSources.length > 0
          ? detectedSources.join(', ')
          : (rawTakhrij ? rawTakhrij.split(/[,;(।]/)[0].trim() : '');
        h.numbers = numbers;
        h.hukm = hukm;
        h.grade = grade;
        h.hukmGrade = grade;
        h.sanadIllat = t2.sanadIllat || '';
        h.daifReview = t2.daifReview || '';
        h.isRealHadith = !!(h.arabicMatn || rawTakhrij || detectedSources.length > 0 || numbers || hukm);
      }
    });

    tier2Data.countsMismatch = hadiths.length !== t2Items.length;
  }

  return {
    heading,
    ayahLabel,
    isLegacy: false,
    tier1Prose,
    hadiths,
    tier2Data
  };
}

/**
 * Parses Hadith Takhrij and Shan-e-Nuzul markdown into structured cards,
 * Two-Tier Hybrid groups, Context-Note cards, and table rows.
 */
export function parseHadithTakhrij(rawText) {
  if (!rawText || !rawText.trim()) {
    return {
      isEmpty: true,
      isTwoTier: false,
      isContextNote: false,
      narrativeIntro: '',
      narrative: '',
      tier1Prose: '',
      tier2Data: null,
      groups: [],
      hadiths: [],
      realHadiths: [],
      nuzulItems: [],
      hasHadith: false,
      hasNuzul: false,
      coversLabelOverride: null,
      citations: []
    };
  }

  // Extract Turath tags e.g. `turath:8473`, page: 69
  const citations = [];
  const turathMatches = rawText.matchAll(/`turath:(\d+)`(?:\s*,\s*page:\s*(\d+))?/gi);
  for (const tm of turathMatches) {
    citations.push({
      id: tm[1],
      page: tm[2] || null
    });
  }

  // Strip leading `*[উৎস: ...]*` joint-discussion prefix and extract optional coversLabelOverride
  let coversLabelOverride = null;
  let fullText = rawText.trim();
  const leadingSourceMatch = fullText.match(/^[*_]+\s*\[উৎস:\s*([^\]]+)\]\s*[*_]*(?:\r?\n|$)+/);
  if (leadingSourceMatch) {
    const inner = (leadingSourceMatch[1] || '').trim();
    if (inner) {
      coversLabelOverride = inner;
    }
    fullText = fullText.slice(leadingSourceMatch[0].length).trim();
  }

  if (!fullText) {
    return {
      isEmpty: true,
      isTwoTier: false,
      isContextNote: false,
      narrativeIntro: '',
      narrative: '',
      tier1Prose: '',
      tier2Data: null,
      groups: [],
      hadiths: [],
      realHadiths: [],
      nuzulItems: [],
      hasHadith: false,
      hasNuzul: false,
      coversLabelOverride,
      citations
    };
  }

  // Detect Two-Tier Hybrid format
  const hasTier1 = /(?:^|\n)#{4,5}\s*প্রথম\s+স্তর\s*:/i.test(fullText);
  const hasTier2 = /(?:^|\n)#{4,5}\s*দ্বিত[ীি]য়\s+স্তর\s*:/i.test(fullText);

  if (hasTier1 || hasTier2) {
    // Split into optional pre-#### intro and 1..K `####` groups
    const sections = fullText.split(/(?:^|\n)(?=####\s+)/);
    let narrativeIntro = '';
    const groups = [];

    sections.forEach((sec, sIdx) => {
      const trimmed = sec.trim();
      if (!trimmed) return;

      if (!/^####\s+/.test(trimmed)) {
        // Pre-#### prose (e.g. Ruku ### প্রথমত: intro or প্রাসঙ্গিক নুযূল-টীকা)
        narrativeIntro = narrativeIntro ? `${narrativeIntro}\n\n${trimmed}` : trimmed;
        return;
      }

      const secHasTwoTier = /(?:^|\n)#{4,5}\s*(?:প্রথম|দ্বিত[ীি]য়)\s+স্তর\s*:/i.test(trimmed);
      if (secHasTwoTier) {
        groups.push(parseTwoTierGroup(trimmed, sIdx));
      } else {
        // Appended legacy `#### প্রাসঙ্গিক হাদীস ও আসার` block
        const lines = trimmed.split(/\r?\n/);
        const heading = lines[0].replace(/^####\s+/, '').trim();
        const legacyBody = lines.slice(1).join('\n').trim();
        const legacyParsed = parseLegacyHadithTakhrij(legacyBody, citations, coversLabelOverride);
        groups.push({
          heading,
          ayahLabel: heading,
          isLegacy: true,
          tier1Prose: legacyParsed.narrativeIntro || '',
          hadiths: legacyParsed.hadiths || [],
          tier2Data: null
        });
      }
    });

    // Edge case: Two-Tier markers exist without a `####` heading above them
    if (groups.length === 0) {
      groups.push(parseTwoTierGroup(`#### শানে নুযূল\n${fullText}`, 0));
      narrativeIntro = '';
    }

    const hadiths = groups.flatMap(g => g.hadiths || []);
    const realHadiths = hadiths.filter(h => h.isRealHadith);
    const nuzulItems = hadiths.filter(h => h.isNuzul || !h.isRealHadith);
    const firstTwoTier = groups.find(g => !g.isLegacy) || groups[0] || null;

    return {
      isEmpty: false,
      isTwoTier: true,
      isContextNote: false,
      narrativeIntro,
      narrative: narrativeIntro,
      tier1Prose: firstTwoTier ? firstTwoTier.tier1Prose : '',
      tier2Data: firstTwoTier ? firstTwoTier.tier2Data : null,
      groups,
      hadiths,
      realHadiths,
      nuzulItems,
      hasHadith: realHadiths.length > 0,
      hasNuzul: nuzulItems.length > 0 || !!narrativeIntro || !!(firstTwoTier && firstTwoTier.tier1Prose),
      coversLabelOverride,
      citations
    };
  }

  // Detect Context-Note Mode (প্রাসঙ্গিক নুযূল-টীকা / প্রসঙ্গ-টীকা without Two-Tier headers)
  const hasContextNote = /(?:^|\n)#{1,4}\s*[^\n]*(?:প্রাসঙ্গিক\s+নুযূল-টীকা|প্রসঙ্গ-টীকা)|(?:^|\n)\s*(?:-\s+)?\*\*প্রসঙ্গ-টীকা/i.test(fullText);
  if (hasContextNote) {
    const sections = fullText.split(/(?:^|\n)(?=####\s+)/);
    const contextPartRaw = sections[0] ? sections[0].trim() : fullText;
    const narrativeIntro = contextPartRaw
      .replace(/^###\s+আয়াত\s+[০-৯0-9]+:\s*প্রাসঙ্গিক\s+নুযূল-টীকা\s*(?:\r?\n)+/i, '')
      .trim() || contextPartRaw;

    let appendedHadiths = [];
    const groups = [];
    if (sections.length > 1) {
      const appendedRaw = sections.slice(1).join('\n\n').trim();
      const legacyParsed = parseLegacyHadithTakhrij(appendedRaw, citations, coversLabelOverride);
      appendedHadiths = legacyParsed.hadiths || [];
      if (appendedHadiths.length > 0) {
        groups.push({
          heading: 'প্রাসঙ্গিক হাদীস ও আসার',
          ayahLabel: 'প্রাসঙ্গিক হাদীস ও আসার',
          isLegacy: true,
          tier1Prose: legacyParsed.narrativeIntro || '',
          hadiths: appendedHadiths,
          tier2Data: null
        });
      }
    }

    const realHadiths = appendedHadiths.filter(h => h.isRealHadith);
    const nuzulItems = appendedHadiths.filter(h => h.isNuzul || !h.isRealHadith);

    return {
      isEmpty: false,
      isTwoTier: false,
      isContextNote: true,
      narrativeIntro,
      narrative: narrativeIntro,
      tier1Prose: '',
      tier2Data: null,
      groups,
      hadiths: appendedHadiths,
      realHadiths,
      nuzulItems,
      hasHadith: realHadiths.length > 0,
      hasNuzul: true,
      coversLabelOverride,
      citations
    };
  }

  // Legacy single-tier parser (Surahs 1–23 & existing ruku-XX_*.md §6)
  return parseLegacyHadithTakhrij(fullText, citations, coversLabelOverride);
}
