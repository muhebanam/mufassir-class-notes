import React, { useState, useEffect, useMemo } from 'react';
import {
  ArrowLeft, Search, Tag, BookOpen, Layers, Sparkles,
  ExternalLink, Loader2, X, ChevronLeft, ChevronRight, Compass, FileText, Copy, Check
} from 'lucide-react';
import MarkdownContent from './MarkdownContent';
import { toBn } from '../utils/helpers';
import { dataUrl } from '../utils/dataUrl';

const topicDetailCache = {};
let bnQuranCache = null;

export default function ThematicQuranView({
  initialTopicId = null,
  onBack,
  onNavigateToAyah,
}) {
  const [categories, setCategories] = useState({});
  const [topicsList, setTopicsList] = useState([]);
  const [loadingIndex, setLoadingIndex] = useState(true);
  const [indexError, setIndexError] = useState(null);

  const [selectedCategory, setSelectedCategory] = useState('all');
  const [onlyWithEssay, setOnlyWithEssay] = useState(false);
  const [query, setQuery] = useState('');
  const [sortBy, setSortBy] = useState('count'); // 'count' | 'id'

  const [selectedTopic, setSelectedTopic] = useState(null);
  const [detailTab, setDetailTab] = useState('essay'); // 'essay' | 'verses'
  const [copiedEssay, setCopiedEssay] = useState(false);
  const [topicDetail, setTopicDetail] = useState(null);
  const [loadingDetail, setLoadingDetail] = useState(false);
  const [detailError, setDetailError] = useState(null);

  const [bnData, setBnData] = useState(bnQuranCache);
  const [surahFilter, setSurahFilter] = useState('all');
  const [verseSearch, setVerseSearch] = useState('');
  const [page, setPage] = useState(0);
  const PAGE_SIZE = 20;

  const [quickAyah, setQuickAyah] = useState(null);

  // Load topics/index.json + quran_bn_6236.json (cached)
  useEffect(() => {
    let active = true;
    setLoadingIndex(true);
    setIndexError(null);

    Promise.all([
      fetch(dataUrl('topics/index.json')).then((r) => {
        if (!r.ok) throw new Error('বিষয়সূচী লোড করা যায়নি');
        return r.json();
      }),
      bnQuranCache
        ? Promise.resolve(bnQuranCache)
        : fetch(dataUrl('quran_bn_6236.json'))
            .then((r) => (r.ok ? r.json() : null))
            .catch(() => null),
    ])
      .then(([idxData, bnJson]) => {
        if (!active) return;
        if (bnJson) {
          bnQuranCache = bnJson;
          setBnData(bnJson);
        }
        setCategories(idxData?.categories || {});
        const raw = idxData?.topics || {};
        const arr = Object.entries(raw).map(([tid, info]) => ({
          topic_id: Number(tid),
          file_id: info.id || `t${tid}`,
          count: info.count || 0,
          topic_arabic: info.topic_arabic || '',
          topic_text: info.topic_text || '',
          category_id: info.category_id || 'quran_guidance',
          category_bn: info.category_bn || '',
          summary_bn: info.summary_bn || '',
          makki_count: info.makki_count || 0,
          madani_count: info.madani_count || 0,
          has_essay: Boolean(info.has_essay),
          essay_words: info.essay_words || 0,
          surahs: info.surahs || [],
        }));
        setTopicsList(arr);
      })
      .catch((err) => {
        if (active) setIndexError(err.message);
      })
      .finally(() => {
        if (active) setLoadingIndex(false);
      });

    return () => {
      active = false;
    };
  }, []);

  const handleOpenTopic = async (topic) => {
    if (!topic) return;
    setSelectedTopic(topic);
    setSurahFilter('all');
    setVerseSearch('');
    setPage(0);
    setDetailError(null);

    const cacheKey = topic.file_id || `t${topic.topic_id}`;
    if (topicDetailCache[cacheKey]) {
      const cached = topicDetailCache[cacheKey];
      setTopicDetail(cached);
      setDetailTab(cached?.essay_bn ? 'essay' : 'verses');
      return;
    }

    setLoadingDetail(true);
    setTopicDetail(null);
    try {
      const res = await fetch(dataUrl(`topics/${cacheKey}.json`));
      if (!res.ok) throw new Error('বিষয়ের আয়াতসমূহ লোড করা যায়নি');
      const data = await res.json();
      topicDetailCache[cacheKey] = data;
      setTopicDetail(data);
      setDetailTab(data?.essay_bn ? 'essay' : 'verses');
    } catch (err) {
      setDetailError(err.message);
    } finally {
      setLoadingDetail(false);
    }
  };

  // Auto-open initialTopicId if provided (e.g., jumped from Ayah chip)
  useEffect(() => {
    if (initialTopicId && topicsList.length > 0) {
      const match = topicsList.find((t) => t.topic_id === Number(initialTopicId));
      if (match && (!selectedTopic || selectedTopic.topic_id !== match.topic_id)) {
        handleOpenTopic(match);
      }
    }
  }, [initialTopicId, topicsList]);

  const categoryCounts = useMemo(() => {
    const counts = {};
    for (const t of topicsList) {
      counts[t.category_id] = (counts[t.category_id] || 0) + 1;
    }
    return counts;
  }, [topicsList]);

  const filteredTopics = useMemo(() => {
    const q = query.trim().toLowerCase();
    let list = topicsList;
    if (selectedCategory !== 'all') {
      list = list.filter((t) => t.category_id === selectedCategory);
    }
    if (onlyWithEssay) {
      list = list.filter((t) => t.has_essay);
    }
    if (q) {
      list = list.filter(
        (t) =>
          t.topic_text.toLowerCase().includes(q) ||
          t.topic_arabic.toLowerCase().includes(q) ||
          t.summary_bn.toLowerCase().includes(q) ||
          String(t.topic_id).includes(q)
      );
    }
    return [...list].sort((a, b) =>
      sortBy === 'count' ? b.count - a.count : a.topic_id - b.topic_id
    );
  }, [topicsList, selectedCategory, onlyWithEssay, query, sortBy]);

  // Surah distribution inside selected topic
  const topicSurahGroups = useMemo(() => {
    const verses = topicDetail?.verses || [];
    const map = {};
    for (const v of verses) {
      map[v.surah] = (map[v.surah] || 0) + 1;
    }
    return Object.entries(map)
      .map(([s, cnt]) => ({ surah: Number(s), count: cnt }))
      .sort((a, b) => a.surah - b.surah);
  }, [topicDetail]);

  const filteredVerses = useMemo(() => {
    let verses = topicDetail?.verses || [];
    if (surahFilter !== 'all') {
      const sNum = Number(surahFilter);
      verses = verses.filter((v) => v.surah === sNum);
    }
    const q = verseSearch.trim().toLowerCase();
    if (q) {
      verses = verses.filter((v) => {
        const key = `${v.surah}:${v.ayah}`;
        const bn = (bnData?.translations?.[key] || '').toLowerCase();
        return (
          key.includes(q) ||
          (v.text_raw || '').toLowerCase().includes(q) ||
          bn.includes(q)
        );
      });
    }
    return verses;
  }, [topicDetail, surahFilter, verseSearch, bnData]);

  const totalPages = Math.max(1, Math.ceil(filteredVerses.length / PAGE_SIZE));
  const pagedVerses = filteredVerses.slice(page * PAGE_SIZE, (page + 1) * PAGE_SIZE);

  const getSurahName = (surahId) => {
    const s = bnData?.surahs?.[String(surahId)];
    if (!s) return `সূরা ${toBn(surahId)}`;
    return `${s.name} (${toBn(surahId)})`;
  };

  const handleVerseAction = (v) => {
    if (v.surah >= 24 && v.surah <= 114 && onNavigateToAyah) {
      onNavigateToAyah(v.surah, v.ayah);
    } else {
      const key = `${v.surah}:${v.ayah}`;
      setQuickAyah({
        surah: v.surah,
        ayah: v.ayah,
        text_raw: v.text_raw,
        translation_bn: bnData?.translations?.[key] || '',
        surahMeta: bnData?.surahs?.[String(v.surah)] || null,
      });
    }
  };

  return (
    <div className="max-w-6xl mx-auto px-3 sm:px-6 py-5 sm:py-7 space-y-5 font-bengali">
      {/* Top Hero / Navigation Bar */}
      <div className="bg-white dark:bg-gray-800 rounded-2xl border border-gray-200 dark:border-gray-700 p-4 sm:p-5 shadow-xs flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div className="flex items-start sm:items-center gap-3">
          <button
            onClick={() => {
              if (selectedTopic) {
                setSelectedTopic(null);
              } else if (onBack) {
                onBack();
              }
            }}
            className="p-2 rounded-xl bg-gray-100 dark:bg-gray-700 hover:bg-emerald-50 dark:hover:bg-emerald-900/30 text-gray-700 dark:text-gray-200 transition shrink-0"
            title={selectedTopic ? 'সব বিষয়ে ফিরুন' : 'মূল অধ্যায়নে ফিরুন'}
          >
            <ArrowLeft className="w-5 h-5" />
          </button>
          <div>
            <div className="flex items-center gap-2 flex-wrap">
              <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[11px] font-bold bg-emerald-100 dark:bg-emerald-900/40 text-emerald-800 dark:text-emerald-300">
                <Compass className="w-3 h-3" />
                মাদীনা মুনাওয়ারা ডেটাবেস
              </span>
              <span className="text-xs text-gray-500 dark:text-gray-400">
                {toBn(topicsList.length || 508)}টি থিমেটিক বিষয় • কুরআনব্যাপী ৬,২৩৬ আয়াত
              </span>
            </div>
            <h1 className="text-lg sm:text-xl font-bold text-gray-900 dark:text-white mt-1">
              {selectedTopic
                ? selectedTopic.topic_text || `বিষয় #${toBn(selectedTopic.topic_id)}`
                : 'বিষয়ভিত্তিক কুরআন এনসাইক্লোপিডিয়া (৫০৮ বিষয়)'}
            </h1>
          </div>
        </div>

        {onBack && selectedTopic && (
          <button
            onClick={onBack}
            className="text-xs font-semibold px-3 py-1.5 rounded-lg border border-gray-200 dark:border-gray-700 hover:bg-gray-50 dark:hover:bg-gray-700 text-gray-600 dark:text-gray-300 self-start sm:self-center"
          >
            মূল পাঠে ফিরুন
          </button>
        )}
      </div>

      {/* Loading / Error State */}
      {loadingIndex ? (
        <div className="py-20 text-center space-y-3 bg-white dark:bg-gray-800 rounded-2xl border border-gray-200 dark:border-gray-700">
          <Loader2 className="w-8 h-8 animate-spin text-emerald-600 mx-auto" />
          <p className="text-sm text-gray-500 dark:text-gray-400">
            ৫০৮টি থিমেটিক বিষয় ও বাংলা অনুবাদ ডেটাবেস লোড হচ্ছে...
          </p>
        </div>
      ) : indexError ? (
        <div className="p-6 text-center text-red-600 bg-red-50 dark:bg-red-950/30 rounded-2xl border border-red-200 dark:border-red-800">
          {indexError}
        </div>
      ) : !selectedTopic ? (
        /* ================= TOPIC DIRECTORY VIEW ================= */
        <div className="space-y-4">
          {/* Search & Sort Controls */}
          <div className="bg-white dark:bg-gray-800 rounded-2xl border border-gray-200 dark:border-gray-700 p-4 space-y-3">
            <div className="flex flex-col sm:flex-row gap-2.5">
              <div className="relative flex-1">
                <Search className="w-4 h-4 text-gray-400 absolute left-3 top-1/2 -translate-y-1/2" />
                <input
                  type="text"
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  placeholder="বাংলা বা আরবি বিষয় খুঁজুন (যেমন: তাওহীদ, নামাজ, কিয়ামত, التوحيد)..."
                  className="w-full pl-9 pr-3 py-2 text-sm rounded-xl border border-gray-200 dark:border-gray-700 bg-gray-50 dark:bg-gray-900 text-gray-900 dark:text-gray-100 focus:outline-hidden focus:ring-2 focus:ring-emerald-500"
                />
              </div>
              <select
                value={sortBy}
                onChange={(e) => setSortBy(e.target.value)}
                className="px-3 py-2 text-xs sm:text-sm rounded-xl border border-gray-200 dark:border-gray-700 bg-gray-50 dark:bg-gray-900 text-gray-700 dark:text-gray-200 font-semibold"
              >
                <option value="count">আয়াত সংখ্যা (সর্বাধিক)</option>
                <option value="id">বিষয় আইডি ক্রম</option>
              </select>
            </div>

            {/* 12 Category Filter Pills */}
            <div className="flex flex-wrap gap-1.5 pt-1">
              <button
                onClick={() => setOnlyWithEssay((v) => !v)}
                className={`px-2.5 py-1 rounded-full text-xs font-semibold transition ${
                  onlyWithEssay
                    ? 'bg-amber-600 text-white shadow-xs'
                    : 'bg-amber-50 dark:bg-amber-950/40 text-amber-800 dark:text-amber-300 border border-amber-200 dark:border-amber-800'
                }`}
              >
                📝 প্রবন্ধ প্রস্তুত ({toBn(topicsList.filter((t) => t.has_essay).length)})
              </button>
              <button
                onClick={() => setSelectedCategory('all')}
                className={`px-2.5 py-1 rounded-full text-xs font-semibold transition ${
                  selectedCategory === 'all'
                    ? 'bg-emerald-600 text-white shadow-xs'
                    : 'bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-600'
                }`}
              >
                সবগুলো ({toBn(topicsList.length)})
              </button>
              {Object.entries(categories).map(([cid, cname]) => (
                <button
                  key={cid}
                  onClick={() => setSelectedCategory(cid)}
                  className={`px-2.5 py-1 rounded-full text-xs font-semibold transition ${
                    selectedCategory === cid
                      ? 'bg-emerald-600 text-white shadow-xs'
                      : 'bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-600'
                  }`}
                >
                  {cname} ({toBn(categoryCounts[cid] || 0)})
                </button>
              ))}
            </div>
          </div>

          {/* Results Count */}
          <div className="text-xs text-gray-500 dark:text-gray-400 px-1">
            মোট <strong>{toBn(filteredTopics.length)}</strong>টি বিষয় পাওয়া গেছে
          </div>

          {/* Topics Grid */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
            {filteredTopics.map((t) => (
              <button
                key={t.topic_id}
                onClick={() => handleOpenTopic(t)}
                className="text-left p-4 rounded-2xl bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 hover:border-emerald-400 dark:hover:border-emerald-600 hover:shadow-sm transition flex flex-col justify-between gap-2.5 group"
              >
                <div className="space-y-1.5">
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-emerald-50 dark:bg-emerald-950/50 text-emerald-700 dark:text-emerald-300 border border-emerald-200/70 dark:border-emerald-800/60">
                      {t.category_bn || 'কুরআনিক বিষয়'}
                    </span>
                    <div className="flex items-center gap-1.5">
                      {t.has_essay && (
                        <span className="text-[10px] font-bold px-1.5 py-0.5 rounded bg-amber-100 dark:bg-amber-900/40 text-amber-800 dark:text-amber-300">
                          প্রবন্ধ প্রস্তুত
                        </span>
                      )}
                      <span className="text-[11px] font-mono text-gray-400">
                        #{toBn(t.topic_id)}
                      </span>
                    </div>
                  </div>

                  <h3 className="font-bold text-sm sm:text-base text-gray-900 dark:text-gray-100 group-hover:text-emerald-700 dark:group-hover:text-emerald-400 leading-snug">
                    {t.topic_text || `বিষয় #${toBn(t.topic_id)}`}
                  </h3>

                  {t.topic_arabic && (
                    <p
                      className="font-arabic text-sm text-emerald-800 dark:text-emerald-300/90 text-right leading-relaxed"
                      dir="rtl"
                    >
                      {t.topic_arabic}
                    </p>
                  )}

                  {t.summary_bn && (
                    <p className="text-xs text-gray-600 dark:text-gray-400 line-clamp-2 leading-relaxed">
                      {t.summary_bn}
                    </p>
                  )}
                </div>

                <div className="pt-2 border-t border-gray-100 dark:border-gray-700/60 flex items-center justify-between text-[11px] text-gray-500 dark:text-gray-400">
                  <span>
                    <strong className="text-emerald-700 dark:text-emerald-400">
                      {toBn(t.count)}
                    </strong>{' '}
                    টি আয়াত ({toBn(t.surahs?.length || 0)} সূরা)
                  </span>
                  <span>
                    মাক্কী {toBn(t.makki_count)} • মাদানী {toBn(t.madani_count)}
                  </span>
                </div>
              </button>
            ))}
          </div>
        </div>
      ) : (
        /* ================= TOPIC DETAIL VIEW ================= */
        <div className="space-y-4">
          {loadingDetail ? (
            <div className="py-20 text-center space-y-3 bg-white dark:bg-gray-800 rounded-2xl border border-gray-200 dark:border-gray-700">
              <Loader2 className="w-8 h-8 animate-spin text-emerald-600 mx-auto" />
              <p className="text-sm text-gray-500 dark:text-gray-400">
                আয়াতসমূহ লোড হচ্ছে...
              </p>
            </div>
          ) : detailError ? (
            <div className="p-6 text-center text-red-600 bg-red-50 dark:bg-red-950/30 rounded-2xl border border-red-200 dark:border-red-800">
              {detailError}
            </div>
          ) : (
            <>
              {/* Topic Summary & Distribution Card */}
              <div className="bg-white dark:bg-gray-800 rounded-2xl border border-gray-200 dark:border-gray-700 p-4 sm:p-5 space-y-4">
                <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-3">
                  <div className="space-y-1.5">
                    <span className="inline-block text-xs font-bold px-2.5 py-0.5 rounded-full bg-emerald-100 dark:bg-emerald-900/40 text-emerald-800 dark:text-emerald-300">
                      {topicDetail?.category_bn || selectedTopic.category_bn}
                    </span>
                    <p className="text-sm text-gray-700 dark:text-gray-300 leading-relaxed">
                      {topicDetail?.summary_bn || selectedTopic.summary_bn}
                    </p>
                  </div>
                  {(topicDetail?.topic_arabic || selectedTopic.topic_arabic) && (
                    <div
                      className="font-arabic text-lg sm:text-xl font-bold text-emerald-900 dark:text-emerald-200 bg-emerald-50/70 dark:bg-emerald-950/30 px-3.5 py-2 rounded-xl border border-emerald-200/60 dark:border-emerald-800/50 text-right shrink-0"
                      dir="rtl"
                    >
                      {topicDetail?.topic_arabic || selectedTopic.topic_arabic}
                    </div>
                  )}
                </div>

                {/* Makki vs Madani Progress Bar */}
                {(topicDetail?.count || 0) > 0 && (
                  <div className="space-y-1.5">
                    <div className="flex justify-between text-xs font-semibold text-gray-600 dark:text-gray-400">
                      <span>
                        মাক্কী আয়াত: {toBn(topicDetail.makki_count || 0)} (
                        {toBn(
                          Math.round(
                            ((topicDetail.makki_count || 0) / topicDetail.count) * 100
                          )
                        )}
                        %)
                      </span>
                      <span>মোট {toBn(topicDetail.count)}টি আয়াত</span>
                      <span>
                        মাদানী আয়াত: {toBn(topicDetail.madani_count || 0)} (
                        {toBn(
                          Math.round(
                            ((topicDetail.madani_count || 0) / topicDetail.count) * 100
                          )
                        )}
                        %)
                      </span>
                    </div>
                    <div className="w-full h-2.5 rounded-full bg-amber-200 dark:bg-amber-900/50 overflow-hidden flex">
                      <div
                        className="bg-emerald-600 h-full transition-all"
                        style={{
                          width: `${
                            ((topicDetail.makki_count || 0) / topicDetail.count) * 100
                          }%`,
                        }}
                      />
                    </div>
                  </div>
                )}

                {/* Related Topics */}
                {topicDetail?.related_topics?.length > 0 && (
                  <div className="pt-2 border-t border-gray-100 dark:border-gray-700/60 flex flex-wrap items-center gap-1.5">
                    <span className="text-xs font-bold text-gray-500 dark:text-gray-400 mr-1">
                      সম্পর্কিত বিষয়:
                    </span>
                    {topicDetail.related_topics.map((rtid) => {
                      const rt = topicsList.find((x) => x.topic_id === rtid);
                      if (!rt) return null;
                      return (
                        <button
                          key={rtid}
                          onClick={() => handleOpenTopic(rt)}
                          className="text-xs px-2.5 py-1 rounded-full bg-gray-100 dark:bg-gray-700 hover:bg-emerald-100 dark:hover:bg-emerald-900/40 text-gray-700 dark:text-gray-200 transition"
                        >
                          {rt.topic_text} ({toBn(rt.count)})
                        </button>
                      );
                    })}
                  </div>
                )}
              </div>

              {/* Dual-Tab Switcher: Essay (Monograph) vs Quran-wide Verses */}
              <div className="flex flex-wrap items-center gap-2 bg-white dark:bg-gray-800 rounded-2xl border border-gray-200 dark:border-gray-700 p-2">
                <button
                  onClick={() => setDetailTab('essay')}
                  className={`flex-1 min-w-[180px] inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-xl text-xs sm:text-sm font-bold transition ${
                    detailTab === 'essay'
                      ? 'bg-emerald-600 text-white shadow-xs'
                      : 'bg-gray-50 dark:bg-gray-900/60 text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700'
                  }`}
                >
                  <FileText className="w-4 h-4" />
                  <span>📝 পূর্ণাঙ্গ প্রবন্ধ (মনোগ্রাফ)</span>
                  {topicDetail?.essay_words > 0 && (
                    <span className="text-[11px] opacity-85">
                      ({toBn(topicDetail.essay_words)} শব্দ)
                    </span>
                  )}
                </button>
                <button
                  onClick={() => setDetailTab('verses')}
                  className={`flex-1 min-w-[180px] inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-xl text-xs sm:text-sm font-bold transition ${
                    detailTab === 'verses'
                      ? 'bg-emerald-600 text-white shadow-xs'
                      : 'bg-gray-50 dark:bg-gray-900/60 text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700'
                  }`}
                >
                  <BookOpen className="w-4 h-4" />
                  <span>📖 কুরআনব্যাপী আয়াতসমূহ ({toBn(topicDetail?.count || 0)}টি)</span>
                </button>
              </div>

              {detailTab === 'essay' ? (
                <div className="bg-white dark:bg-gray-800 rounded-2xl border border-gray-200 dark:border-gray-700 p-5 sm:p-7 space-y-4">
                  {topicDetail?.essay_bn ? (
                    <>
                      <div className="flex flex-wrap items-center justify-between gap-2 pb-3 border-b border-gray-100 dark:border-gray-700/60">
                        <div className="flex flex-wrap items-center gap-2 text-xs text-gray-500 dark:text-gray-400">
                          <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full bg-emerald-50 dark:bg-emerald-950/50 text-emerald-700 dark:text-emerald-300 font-semibold">
                            শব্দসংখ্যা: {toBn((topicDetail.essay_words || 1500).toLocaleString('en-US'))}টি
                          </span>
                          <span>•</span>
                          <span>
                            আনুমানিক পাঠ সময়: ~{toBn(Math.max(1, Math.round((topicDetail.essay_words || 1500) / 180)))} মিনিট
                          </span>
                        </div>
                        <button
                          onClick={() => {
                            navigator.clipboard?.writeText(topicDetail.essay_bn);
                            setCopiedEssay(true);
                            setTimeout(() => setCopiedEssay(false), 2000);
                          }}
                          className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold bg-gray-100 dark:bg-gray-700 hover:bg-emerald-50 dark:hover:bg-emerald-900/30 text-gray-700 dark:text-gray-200 transition-colors"
                        >
                          {copiedEssay ? <Check className="w-3.5 h-3.5 text-emerald-600" /> : <Copy className="w-3.5 h-3.5" />}
                          <span>{copiedEssay ? 'কপি হয়েছে' : 'প্রবন্ধ কপি করুন'}</span>
                        </button>
                      </div>
                      <div className="prose dark:prose-invert max-w-none font-bengali leading-relaxed text-gray-800 dark:text-gray-200 prose-headings:text-emerald-900 dark:prose-headings:text-emerald-300 prose-blockquote:border-emerald-500 prose-blockquote:bg-emerald-50/40 dark:prose-blockquote:bg-emerald-950/20 prose-blockquote:rounded-r-xl prose-blockquote:py-1 prose-blockquote:px-4">
                        <MarkdownContent content={topicDetail.essay_bn} />
                      </div>
                    </>
                  ) : (
                    <div className="py-12 text-center space-y-3">
                      <FileText className="w-10 h-10 text-gray-300 dark:text-gray-600 mx-auto" />
                      <p className="text-sm font-semibold text-gray-600 dark:text-gray-300">
                        এই বিষয়ের পূর্ণাঙ্গ মনোগ্রাফ প্রবন্ধটি এখনো সংযোজিত হয়নি।
                      </p>
                      <button
                        onClick={() => setDetailTab('verses')}
                        className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-emerald-600 text-white text-xs font-bold hover:bg-emerald-700"
                      >
                        <BookOpen className="w-3.5 h-3.5" />
                        <span>কুরআনব্যাপী {toBn(topicDetail?.count || 0)}টি আয়াত দেখুন</span>
                      </button>
                    </div>
                  )}
                </div>
              ) : (
                <>
                  {/* Surah Filter & Search inside Topic */}
              <div className="bg-white dark:bg-gray-800 rounded-2xl border border-gray-200 dark:border-gray-700 p-4 space-y-3">
                <div className="flex flex-col sm:flex-row gap-2.5">
                  <div className="relative flex-1">
                    <Search className="w-4 h-4 text-gray-400 absolute left-3 top-1/2 -translate-y-1/2" />
                    <input
                      type="text"
                      value={verseSearch}
                      onChange={(e) => {
                        setVerseSearch(e.target.value);
                        setPage(0);
                      }}
                      placeholder="আয়াতের বাংলা অনুবাদ, আরবি শব্দ বা সূরা:আয়াত (যেমন 2:255) খুঁজুন..."
                      className="w-full pl-9 pr-3 py-2 text-sm rounded-xl border border-gray-200 dark:border-gray-700 bg-gray-50 dark:bg-gray-900 text-gray-900 dark:text-gray-100 focus:outline-hidden focus:ring-2 focus:ring-emerald-500"
                    />
                  </div>
                  <select
                    value={surahFilter}
                    onChange={(e) => {
                      setSurahFilter(e.target.value);
                      setPage(0);
                    }}
                    className="px-3 py-2 text-xs sm:text-sm rounded-xl border border-gray-200 dark:border-gray-700 bg-gray-50 dark:bg-gray-900 text-gray-700 dark:text-gray-200 font-semibold"
                  >
                    <option value="all">
                      সকল সূরা ({toBn(topicSurahGroups.length)} সূরা)
                    </option>
                    {topicSurahGroups.map((g) => (
                      <option key={g.surah} value={String(g.surah)}>
                        {getSurahName(g.surah)} — {toBn(g.count)} আয়াত
                      </option>
                    ))}
                  </select>
                </div>
              </div>

              {/* Verses List */}
              <div className="space-y-3">
                {pagedVerses.map((v, idx) => {
                  const key = `${v.surah}:${v.ayah}`;
                  const bnText = bnData?.translations?.[key] || '';
                  const hasFullTahqeeq = v.surah >= 24 && v.surah <= 114;

                  return (
                    <div
                      key={`${v.verse_key}-${idx}`}
                      className="bg-white dark:bg-gray-800 rounded-2xl border border-gray-200 dark:border-gray-700 p-4 sm:p-5 space-y-3 shadow-2xs"
                    >
                      <div className="flex flex-wrap items-center justify-between gap-2 pb-2 border-b border-gray-100 dark:border-gray-700/60">
                        <div className="flex items-center gap-2">
                          <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-emerald-100 dark:bg-emerald-900/40 text-emerald-800 dark:text-emerald-300">
                            {getSurahName(v.surah)} : আয়াত {toBn(v.ayah)}
                          </span>
                          {v.page_number && (
                            <span className="text-[11px] text-gray-400">
                              মুসহাফ পৃ. {toBn(v.page_number)}
                            </span>
                          )}
                        </div>

                        <button
                          onClick={() => handleVerseAction(v)}
                          className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-lg text-xs font-bold transition ${
                            hasFullTahqeeq
                              ? 'bg-emerald-600 hover:bg-emerald-700 text-white shadow-2xs'
                              : 'bg-gray-100 dark:bg-gray-700 hover:bg-emerald-50 dark:hover:bg-emerald-900/30 text-gray-800 dark:text-gray-200'
                          }`}
                        >
                          <BookOpen className="w-3.5 h-3.5" />
                          <span>
                            {hasFullTahqeeq ? 'পূর্ণ তাহকীক পড়ুন' : 'কুইক প্রিভিউ'}
                          </span>
                          <ExternalLink className="w-3 h-3" />
                        </button>
                      </div>

                      <p
                        className="font-quran text-xl sm:text-2xl text-gray-900 dark:text-gray-100 text-right leading-[2.2]"
                        dir="rtl"
                      >
                        {v.text_raw}
                      </p>

                      {bnText && (
                        <p className="text-sm sm:text-base text-gray-700 dark:text-gray-300 leading-relaxed bg-gray-50 dark:bg-gray-900/50 p-3 rounded-xl border border-gray-100 dark:border-gray-700/60">
                          {bnText}
                        </p>
                      )}
                    </div>
                  );
                })}
              </div>

              {/* Pagination */}
              {totalPages > 1 && (
                <div className="flex items-center justify-between bg-white dark:bg-gray-800 rounded-xl border border-gray-200 dark:border-gray-700 px-4 py-3 text-xs sm:text-sm">
                  <button
                    disabled={page === 0}
                    onClick={() => setPage((p) => Math.max(0, p - 1))}
                    className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg bg-gray-100 dark:bg-gray-700 disabled:opacity-40 font-semibold"
                  >
                    <ChevronLeft className="w-4 h-4" /> পূর্ববর্তী
                  </button>
                  <span className="text-gray-600 dark:text-gray-300 font-semibold">
                    পৃষ্ঠা {toBn(page + 1)} / {toBn(totalPages)} (মোট {toBn(filteredVerses.length)} আয়াত)
                  </span>
                  <button
                    disabled={page >= totalPages - 1}
                    onClick={() => setPage((p) => Math.min(totalPages - 1, p + 1))}
                    className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg bg-gray-100 dark:bg-gray-700 disabled:opacity-40 font-semibold"
                  >
                    পরবর্তী <ChevronRight className="w-4 h-4" />
                  </button>
                </div>
              )}
                </>
              )}
            </>
          )}
        </div>
      )}

      {/* Quick Ayah Preview Modal (for Surahs 1–23) */}
      {quickAyah && (
        <div
          className="fixed inset-0 z-50 bg-black/50 backdrop-blur-xs flex items-center justify-center p-4"
          onClick={() => setQuickAyah(null)}
        >
          <div
            className="bg-white dark:bg-gray-800 rounded-2xl max-w-2xl w-full p-5 sm:p-6 space-y-4 border border-gray-200 dark:border-gray-700 shadow-xl"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center justify-between border-b border-gray-200 dark:border-gray-700 pb-3">
              <div>
                <h3 className="font-bold text-base sm:text-lg text-gray-900 dark:text-white">
                  {getSurahName(quickAyah.surah)} — আয়াত {toBn(quickAyah.ayah)}
                </h3>
                {quickAyah.surahMeta && (
                  <p className="text-xs text-gray-500 dark:text-gray-400">
                    {quickAyah.surahMeta.revelationType === 'Meccan' ? 'মাক্কী সূরা' : 'মাদানী সূরা'} • মোট {toBn(quickAyah.surahMeta.ayahCount)} আয়াত
                  </p>
                )}
              </div>
              <button
                onClick={() => setQuickAyah(null)}
                className="p-1.5 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-700 text-gray-500"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <p
              className="font-quran text-2xl text-gray-900 dark:text-gray-100 text-right leading-[2.3] p-4 rounded-xl bg-emerald-50/50 dark:bg-emerald-950/25 border border-emerald-200/60 dark:border-emerald-900/40"
              dir="rtl"
            >
              {quickAyah.text_raw}
            </p>

            <div className="space-y-1.5">
              <div className="text-xs font-bold text-emerald-700 dark:text-emerald-400">
                বাংলা অনুবাদ (মাওলানা মুহিউদ্দীন খান):
              </div>
              <p className="text-sm sm:text-base text-gray-800 dark:text-gray-200 leading-relaxed">
                {quickAyah.translation_bn || 'অনুবাদ পাওয়া যায়নি।'}
              </p>
            </div>

            <div className="text-xs text-gray-500 dark:text-gray-400 bg-gray-50 dark:bg-gray-900/50 p-3 rounded-xl border border-gray-200/70 dark:border-gray-700">
              সূরা ১–২৩-এর পূর্ণাঙ্গ সরফী তাহকীক ও তাফসীরুল জালালাইন পরবর্তীতে যুক্ত করা হবে।
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
