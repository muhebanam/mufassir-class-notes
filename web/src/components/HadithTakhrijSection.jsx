import React, { useState, useEffect } from 'react';
import {
  Bookmark, BookCheck, ShieldCheck, ShieldAlert, LayoutGrid, Table,
  Info, BookOpen, Layers, ChevronDown, ChevronUp, Scale, FileSearch
} from 'lucide-react';
import MarkdownContent from './MarkdownContent';
import { parseHadithTakhrij } from '../utils/tafsirTakhrijAdapter';
import { toBn } from '../utils/helpers';

export default function HadithTakhrijSection({
  content,
  title = null,
  ayahNumber = null,
  covers = null,
  defaultLayout = 'cards'
}) {
  const [layoutMode, setLayoutMode] = useState(defaultLayout); // 'cards' or 'table'
  const [isTier2Open, setIsTier2Open] = useState({});

  // Reset Tier 2 collapsible state whenever content changes (ayah/ruku navigation)
  useEffect(() => {
    setIsTier2Open({});
  }, [content]);

  const parsed = parseHadithTakhrij(content);

  if (parsed.isEmpty) {
    return null;
  }

  // Format covers range badge (contiguous [a, b] or non-contiguous coversLabelOverride)
  const isMultiAyahCover = Array.isArray(covers) && covers.length === 2 && covers[0] !== covers[1];
  const coversLabel = isMultiAyahCover
    ? `আয়াত ${toBn(covers[0])}–${toBn(covers[1])}-এর যৌথ আলোচনা`
    : (parsed.coversLabelOverride || null);

  const dynamicTitle = title || (
    parsed.isContextNote
      ? (ayahNumber ? `০৬. আয়াত ${toBn(ayahNumber)}-এর প্রসঙ্গ-টীকা ও নাযিলের পটভূমি` : '০৬. আয়াত নাযিলের প্রসঙ্গ-টীকা')
      : parsed.hasHadith
        ? (ayahNumber ? `০৬. আয়াত ${toBn(ayahNumber)}-এর শানে নুযূল ও হাদীস তাখরীজ` : '০৬. শানে নুযূল ও সংশ্লিষ্ট হাদীসের তাখরীজ')
        : (ayahNumber ? `০৬. আয়াত ${toBn(ayahNumber)}-এর শানে নুযূল (নাযিলের ঐতিহাসিক প্রেক্ষাপট)` : '০৬. শানে নুযূল (নাযিলের ঐতিহাসিক প্রেক্ষাপট)')
  );

  const toggleTier2 = (gIdx) => {
    setIsTier2Open(prev => ({ ...prev, [gIdx]: !prev[gIdx] }));
  };

  const getHukmBadge = (grade, rawHukm) => {
    if (grade === 'sahih') {
      return (
        <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-bold bg-emerald-100 dark:bg-emerald-950/60 text-emerald-800 dark:text-emerald-300 border border-emerald-300 dark:border-emerald-800">
          <ShieldCheck className="w-3.5 h-3.5 text-emerald-600 dark:text-emerald-400" />
          <span>সহীহ (প্রামাণিক)</span>
        </span>
      );
    }
    if (grade === 'hasan') {
      return (
        <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-bold bg-blue-100 dark:bg-blue-950/60 text-blue-800 dark:text-blue-300 border border-blue-300 dark:border-blue-800">
          <ShieldCheck className="w-3.5 h-3.5 text-blue-600 dark:text-blue-400" />
          <span>হাসান</span>
        </span>
      );
    }
    if (grade === 'daif') {
      return (
        <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-bold bg-amber-100 dark:bg-amber-950/60 text-amber-800 dark:text-amber-300 border border-amber-300 dark:border-amber-800">
          <Info className="w-3.5 h-3.5 text-amber-600 dark:text-amber-400" />
          <span>যঈফ / পর্যালোচিত</span>
        </span>
      );
    }
    if (grade === 'mursal') {
      return (
        <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-bold bg-orange-100 dark:bg-orange-950/60 text-orange-800 dark:text-orange-300 border border-orange-300 dark:border-orange-800">
          <Info className="w-3.5 h-3.5 text-orange-600 dark:text-orange-400" />
          <span>মুরসাল</span>
        </span>
      );
    }
    if (grade === 'mawdu') {
      return (
        <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-bold bg-rose-100 dark:bg-rose-950/60 text-rose-800 dark:text-rose-300 border border-rose-300 dark:border-rose-800">
          <ShieldAlert className="w-3.5 h-3.5 text-rose-600 dark:text-rose-400" />
          <span>মাওযূ‘ / প্রত্যাখ্যাত</span>
        </span>
      );
    }
    if (rawHukm) {
      return (
        <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-gray-100 dark:bg-gray-700 text-gray-800 dark:text-gray-200 border border-gray-300 dark:border-gray-600">
          <span>{rawHukm}</span>
        </span>
      );
    }
    return (
      <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium bg-gray-100 dark:bg-gray-700 text-gray-600 dark:text-gray-300">
        <span>উৎস গ্রন্থ দ্রষ্টব্য</span>
      </span>
    );
  };

  const renderNarrationCard = (h, i, showLegacyMeta = true) => (
    <div
      key={h.id || i}
      className="rounded-xl border border-gray-200 dark:border-gray-700 bg-gray-50/50 dark:bg-gray-800/60 p-4 sm:p-5 space-y-3 transition hover:shadow-xs"
    >
      {/* Hadith Top Info */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 pb-2.5 border-b border-gray-200/70 dark:border-gray-700/60">
        <div className="flex items-center gap-2">
          <span className="w-6 h-6 rounded-full bg-teal-600 text-white text-xs font-bold flex items-center justify-center font-mono shrink-0">
            {toBn(h.index || (i + 1))}
          </span>
          <h4 className="font-bold text-sm text-gray-900 dark:text-gray-100">
            {h.cleanTitle || h.title || `হাদীস ${toBn(i + 1)}`}
          </h4>
        </div>

        <div className="flex items-center gap-2">
          {h.hukm && getHukmBadge(h.grade || h.hukmGrade, h.hukm)}
        </div>
      </div>

      {/* Prominent Authentic Arabic Matn Block */}
      {h.arabicMatn && (
        <div
          className="p-3.5 sm:p-4 rounded-xl bg-emerald-50/60 dark:bg-emerald-950/25 border border-emerald-200/70 dark:border-emerald-900/50 font-arabic text-base sm:text-lg leading-loose text-gray-900 dark:text-gray-100 shadow-2xs text-right"
          dir="rtl"
        >
          {h.arabicMatn}
        </div>
      )}

      {/* Highlighted Bengali Narrative Riwayah Box */}
      {h.narrativeMatn && (
        <div
          className="p-3.5 sm:p-4 rounded-xl bg-teal-50/50 dark:bg-teal-950/20 border border-teal-200/60 dark:border-teal-900/40 font-bengali text-sm sm:text-base leading-relaxed text-gray-800 dark:text-gray-200 shadow-2xs"
          dir="ltr"
        >
          <MarkdownContent content={h.narrativeMatn} className="[&_p]:mb-0 font-bengali" />
        </div>
      )}

      {/* Main text & translation/context notes */}
      {h.body && h.body.trim() !== (h.narrativeMatn || '').trim() && (
        <div className="prose dark:prose-invert text-xs sm:text-sm text-gray-800 dark:text-gray-200 leading-relaxed font-bengali">
          <MarkdownContent content={h.body} />
        </div>
      )}

      {/* Legacy Metadata Grid (hidden in Two-Tier Tier 1 cards since Tier 2 holds full Takhrij/Sanad) */}
      {showLegacyMeta && (h.sourceBook || (h.sources && h.sources.length > 0) || h.takhrijNote || h.rawTakhrij) && (
        <div className="pt-2.5 border-t border-gray-200/60 dark:border-gray-700/50 grid grid-cols-1 sm:grid-cols-2 gap-2 text-xs">
          {(h.sourceBook || (h.sources && h.sources.length > 0)) && (
            <div className="flex items-center gap-1.5 text-gray-600 dark:text-gray-400">
              <BookOpen className="w-3.5 h-3.5 text-teal-600 dark:text-teal-400 shrink-0" />
              <span><strong>উৎস:</strong> {h.sourceBook || h.sources.join(', ')}</span>
            </div>
          )}
          {(h.takhrijNote || h.rawTakhrij) && (
            <div className="flex items-start gap-1.5 text-gray-600 dark:text-gray-400">
              <BookCheck className="w-3.5 h-3.5 text-teal-600 dark:text-teal-400 shrink-0 mt-0.5" />
              <span>
                <strong>তাখরীজ:</strong>{' '}
                <MarkdownContent
                  content={h.takhrijNote || h.rawTakhrij}
                  className="inline [&_p]:inline [&_a]:text-teal-600 dark:[&_a]:text-teal-400 [&_a]:underline"
                />
              </span>
            </div>
          )}
        </div>
      )}
    </div>
  );

  const renderTier2Box = (tier2Data, gIdx) => {
    if (!tier2Data) return null;
    const isOpen = !!isTier2Open[gIdx];
    const items = tier2Data.items || [];

    return (
      <div className="rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50/70 dark:bg-slate-900/40 overflow-hidden transition-colors">
        <button
          type="button"
          aria-expanded={isOpen}
          onClick={() => toggleTier2(gIdx)}
          className="w-full flex items-center justify-between gap-3 px-4 py-3 text-left hover:bg-slate-100/80 dark:hover:bg-slate-800/70 transition-colors"
        >
          <div className="flex items-center gap-2 min-w-0">
            <FileSearch className="w-4 h-4 text-slate-600 dark:text-slate-300 shrink-0" />
            <span className="font-bold text-xs sm:text-sm text-slate-800 dark:text-slate-100">
              দ্বিতীয় স্তর: তাহকীক, তাখরীজ ও সনদ-ইল্লত বিশ্লেষণ (গবেষকদের জন্য)
            </span>
            {items.length > 0 && (
              <span className="hidden sm:inline-flex items-center px-2 py-0.5 rounded-full text-xs font-semibold bg-slate-200/80 dark:bg-slate-700 text-slate-700 dark:text-slate-200 shrink-0">
                {toBn(items.length)}টি বর্ণনা
              </span>
            )}
          </div>
          {isOpen ? (
            <ChevronUp className="w-4 h-4 text-slate-500 dark:text-slate-400 shrink-0" />
          ) : (
            <ChevronDown className="w-4 h-4 text-slate-500 dark:text-slate-400 shrink-0" />
          )}
        </button>

        {isOpen && (
          <div className="px-4 pb-4 pt-3 border-t border-slate-200 dark:border-slate-700 space-y-4">
            {tier2Data.countsMismatch || items.length === 0 ? (
              <div className="prose dark:prose-invert text-xs sm:text-sm text-gray-800 dark:text-gray-200 leading-relaxed">
                <MarkdownContent content={tier2Data.rawMarkdown} />
              </div>
            ) : (
              <>
                {tier2Data.tarjihSummary && (
                  <div className="p-3.5 rounded-xl bg-amber-50/70 dark:bg-amber-950/25 border border-amber-200/80 dark:border-amber-900/50 space-y-1.5">
                    <div className="flex items-center gap-1.5 text-xs font-bold text-amber-900 dark:text-amber-300">
                      <Scale className="w-3.5 h-3.5 text-amber-600 dark:text-amber-400" />
                      <span>সারসংক্ষেপ ও তাহকীকী ফায়সালা (তারজীহ)</span>
                    </div>
                    <div className="prose dark:prose-invert text-xs sm:text-sm text-gray-800 dark:text-gray-200 leading-relaxed">
                      <MarkdownContent content={tier2Data.tarjihSummary} />
                    </div>
                  </div>
                )}

                <div className="space-y-3">
                  {items.map((item, idx) => (
                    <div
                      key={idx}
                      className="rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-gray-800 p-3.5 sm:p-4 space-y-2.5"
                    >
                      <div className="flex flex-wrap items-center justify-between gap-2 pb-2 border-b border-slate-100 dark:border-slate-700/60">
                        <div className="flex items-center gap-2">
                          <span className="w-5 h-5 rounded-full bg-slate-700 dark:bg-slate-600 text-white text-xs font-bold flex items-center justify-center font-mono shrink-0">
                            {toBn(item.index || (idx + 1))}
                          </span>
                          <h5 className="font-bold text-xs sm:text-sm text-gray-900 dark:text-gray-100">
                            {item.cleanTitle || item.title}
                          </h5>
                        </div>
                        {item.hukm && getHukmBadge(item.grade, item.hukm)}
                      </div>

                      <div className="space-y-2 text-xs sm:text-sm text-gray-700 dark:text-gray-300 leading-relaxed">
                        {item.takhrij && (
                          <div>
                            <span className="font-bold text-teal-800 dark:text-teal-300">তাখরীজ ও উৎস: </span>
                            <MarkdownContent content={item.takhrij} className="inline [&_p]:inline" />
                          </div>
                        )}
                        {item.sanadIllat && (
                          <div>
                            <span className="font-bold text-indigo-800 dark:text-indigo-300">সনদ বিশ্লেষণ ও ইল্লত নির্ণয়: </span>
                            <MarkdownContent content={item.sanadIllat} className="inline [&_p]:inline" />
                          </div>
                        )}
                        {item.daifReview && (
                          <div>
                            <span className="font-bold text-amber-800 dark:text-amber-300">যঈফ/মুরসাল পর্যালোচনা: </span>
                            <MarkdownContent content={item.daifReview} className="inline [&_p]:inline" />
                          </div>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              </>
            )}
          </div>
        )}
      </div>
    );
  };

  const renderTableMode = () => (
    <div className="overflow-x-auto rounded-xl border border-gray-200 dark:border-gray-700">
      <table className="w-full text-left text-xs sm:text-sm border-collapse">
        <thead>
          <tr className="bg-gray-100 dark:bg-gray-700 text-gray-800 dark:text-gray-200 font-bold border-b border-gray-200 dark:border-gray-600">
            <th className="py-2.5 px-3 w-12 text-center">নং</th>
            <th className="py-2.5 px-3 w-48">উৎস ও শিরোনাম</th>
            <th className="py-2.5 px-3">হাদীস বিবরণ ও সারসংক্ষেপ</th>
            <th className="py-2.5 px-3 w-32">হুকুম / মান</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-gray-200 dark:divide-gray-700">
          {parsed.hadiths.map((h, idx) => (
            <tr key={h.id || idx} className="hover:bg-gray-50/70 dark:hover:bg-gray-750/50 transition">
              <td className="py-2.5 px-3 text-center font-mono font-bold text-gray-500">
                {toBn(idx + 1)}
              </td>
              <td className="py-2.5 px-3 font-semibold text-gray-800 dark:text-gray-200">
                <div className="font-bold text-teal-700 dark:text-teal-400">
                  {h.sourceBook || (h.sources && h.sources.length > 0 ? h.sources.join(', ') : '—')}
                </div>
                <div className="text-xs text-gray-600 dark:text-gray-400 mt-0.5">
                  {h.cleanTitle || h.title}
                </div>
              </td>
              <td className="py-2.5 px-3 text-gray-700 dark:text-gray-300">
                {h.arabicMatn && (
                  <div className="font-arabic text-sm text-gray-900 dark:text-gray-100 mb-1.5 p-1.5 bg-gray-50 dark:bg-gray-800 rounded-sm" dir="rtl">
                    {h.arabicMatn.length > 120 ? h.arabicMatn.slice(0, 120) + '...' : h.arabicMatn}
                  </div>
                )}
                <div className="prose dark:prose-invert line-clamp-3 text-xs">
                  <MarkdownContent content={h.body || h.explanation || h.rawItem} />
                </div>
              </td>
              <td className="py-2.5 px-3">
                {getHukmBadge(h.grade || h.hukmGrade, h.hukm)}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );

  return (
    <div
      id="sec-06-hadith"
      className="scroll-mt-36 sm:scroll-mt-44 bg-white dark:bg-gray-800 rounded-2xl border border-gray-200 dark:border-gray-700 p-4 sm:p-6 shadow-xs space-y-4 font-bengali transition-colors"
    >
      {/* Header bar */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-3 border-b border-gray-100 dark:border-gray-700">
        <div className="flex items-center gap-2">
          <Bookmark className="w-5 h-5 text-teal-600 dark:text-teal-400 shrink-0" />
          <div>
            <div className="flex flex-wrap items-center gap-2">
              <h3 className="font-bold text-sm sm:text-base text-gray-900 dark:text-gray-100">
                {dynamicTitle}
              </h3>
              {coversLabel && (
                <span className="inline-flex items-center gap-1 text-xs font-semibold px-2 py-0.5 rounded-full bg-indigo-50 dark:bg-indigo-950 text-indigo-700 dark:text-indigo-300 border border-indigo-200 dark:border-indigo-800 shadow-2xs">
                  <Layers className="w-3 h-3 text-indigo-500" />
                  <span>{coversLabel}</span>
                </span>
              )}
            </div>
            {parsed.isContextNote ? (
              <span className="text-xs text-teal-700 dark:text-teal-400 font-semibold">
                আয়াত নাযিলের প্রসঙ্গ-টীকা
                {parsed.realHadiths?.length > 0 && ` • ${toBn(parsed.realHadiths.length)}টি প্রাসঙ্গিক বর্ণনা সংযুক্ত`}
              </span>
            ) : parsed.hasHadith && parsed.realHadiths?.length > 0 ? (
              <span className="text-xs text-teal-700 dark:text-teal-400 font-semibold">
                {toBn(parsed.realHadiths.length)}টি প্রামাণ্য হাদীসের তাখরীজ ও সনদ বিশ্লেষণ
              </span>
            ) : (
              <span className="text-xs text-teal-700 dark:text-teal-400 font-semibold">
                আসবাবুন নুযূল ও আয়াত নাযিলের ঐতিহাসিক পটভূমি
              </span>
            )}
          </div>
        </div>

        {/* Layout toggle (Cards vs Table) when structured hadiths exist */}
        {parsed.hadiths.length > 0 && (
          <div className="flex items-center gap-1 bg-gray-100 dark:bg-gray-700/60 p-1 rounded-xl text-xs font-semibold self-start sm:self-center">
            <button
              type="button"
              onClick={() => setLayoutMode('cards')}
              className={`flex items-center gap-1 px-2.5 py-1 rounded-lg transition-all ${
                layoutMode === 'cards'
                  ? 'bg-white dark:bg-gray-800 text-teal-800 dark:text-teal-300 shadow-2xs font-bold'
                  : 'text-gray-600 dark:text-gray-300 hover:text-gray-900 dark:hover:text-gray-100'
              }`}
            >
              <LayoutGrid className="w-3.5 h-3.5" />
              <span>কার্ড ভিউ</span>
            </button>
            <button
              type="button"
              onClick={() => setLayoutMode('table')}
              className={`flex items-center gap-1 px-2.5 py-1 rounded-lg transition-all ${
                layoutMode === 'table'
                  ? 'bg-white dark:bg-gray-800 text-teal-800 dark:text-teal-300 shadow-2xs font-bold'
                  : 'text-gray-600 dark:text-gray-300 hover:text-gray-900 dark:hover:text-gray-100'
              }`}
            >
              <Table className="w-3.5 h-3.5" />
              <span>তাখরীজ সারণি</span>
            </button>
          </div>
        )}
      </div>

      {/* Narrative Lead Text / Context-Note (pre-#### intro or legacy narrative) */}
      {parsed.narrative && (
        <div className="prose dark:prose-invert text-xs sm:text-sm text-gray-800 dark:text-gray-200 leading-relaxed bg-teal-50/40 dark:bg-teal-950/20 p-4 rounded-xl border border-teal-100/70 dark:border-teal-900/40">
          <MarkdownContent content={parsed.narrative} />
        </div>
      )}

      {/* Two-Tier Hybrid Mode */}
      {parsed.isTwoTier && (
        <>
          {layoutMode === 'cards' ? (
            <div className="space-y-6">
              {parsed.groups.map((group, gIdx) => (
                <div
                  key={gIdx}
                  className={parsed.groups.length > 1 ? 'space-y-4 pt-2 first:pt-0 border-t first:border-t-0 border-dashed border-gray-200 dark:border-gray-700' : 'space-y-4'}
                >
                  {parsed.groups.length > 1 && group.heading && (
                    <div className="flex items-center gap-2">
                      <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-xl bg-teal-50 dark:bg-teal-950/40 border border-teal-200 dark:border-teal-800 text-xs sm:text-sm font-bold text-teal-900 dark:text-teal-200">
                        <MarkdownContent content={group.heading} inline className="[&_p]:inline" />
                      </span>
                    </div>
                  )}

                  {group.tier1Prose && (
                    <div className="prose dark:prose-invert text-xs sm:text-sm text-gray-800 dark:text-gray-200 leading-relaxed bg-teal-50/40 dark:bg-teal-950/20 p-4 rounded-xl border border-teal-100/70 dark:border-teal-900/40">
                      <MarkdownContent content={group.tier1Prose} />
                    </div>
                  )}

                  {group.hadiths && group.hadiths.length > 0 && (
                    <div className="space-y-4">
                      {group.hadiths.map((h, i) => renderNarrationCard(h, i, !!group.isLegacy))}
                    </div>
                  )}

                  {group.tier2Data && renderTier2Box(group.tier2Data, gIdx)}
                </div>
              ))}
            </div>
          ) : (
            parsed.hadiths.length > 0 && renderTableMode()
          )}
        </>
      )}

      {/* Context-Note Mode with optional appended legacy sec6 hadiths */}
      {parsed.isContextNote && parsed.hadiths.length > 0 && (
        <div className="space-y-3 pt-2 border-t border-dashed border-gray-200 dark:border-gray-700">
          <div className="text-xs font-bold text-teal-800 dark:text-teal-300">
            প্রাসঙ্গিক হাদীস ও আসার (রুকু সংকলন থেকে)
          </div>
          {layoutMode === 'cards' ? (
            <div className="space-y-4">
              {parsed.hadiths.map((h, i) => renderNarrationCard(h, i, true))}
            </div>
          ) : (
            renderTableMode()
          )}
        </div>
      )}

      {/* Legacy Single-Tier Mode (!isTwoTier && !isContextNote) */}
      {!parsed.isTwoTier && !parsed.isContextNote && parsed.hadiths.length > 0 && (
        <>
          {layoutMode === 'cards' ? (
            <div className="space-y-4">
              {parsed.hadiths.map((h, i) => renderNarrationCard(h, i, true))}
            </div>
          ) : (
            renderTableMode()
          )}
        </>
      )}
    </div>
  );
}
