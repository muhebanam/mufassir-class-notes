import React, { useState, useEffect, useMemo } from 'react';
import { X, Tag, Search, ArrowLeft, ExternalLink, Loader2, BookOpen } from 'lucide-react';
import { toBn } from '../utils/helpers';

const topicFileCache = {};

export default function TopicExplorerModal({ isOpen, onClose }) {
  const [topicsList, setTopicsList] = useState([]);
  const [loadingIndex, setLoadingIndex] = useState(false);
  const [indexError, setIndexError] = useState(null);

  const [query, setQuery] = useState('');
  const [sortBy, setSortBy] = useState('count'); // 'count' | 'id'

  const [selectedTopic, setSelectedTopic] = useState(null);
  const [topicDetail, setTopicDetail] = useState(null);
  const [loadingDetail, setLoadingDetail] = useState(false);
  const [detailError, setDetailError] = useState(null);

  const [verseSearch, setVerseSearch] = useState('');
  const [page, setPage] = useState(0);
  const PAGE_SIZE = 20;

  useEffect(() => {
    if (!isOpen || topicsList.length > 0) return;
    setLoadingIndex(true);
    setIndexError(null);
    fetch(`${import.meta.env.BASE_URL}data/topics/index.json`)
      .then((res) => {
        if (!res.ok) throw new Error('বিষয়সূচী লোড করা যায়নি');
        return res.json();
      })
      .then((data) => {
        const raw = data?.topics || {};
        const arr = Object.entries(raw).map(([tid, info]) => ({
          topic_id: Number(tid),
          file_id: info.id || `t${tid}`,
          count: info.count || 0,
          topic_arabic: info.topic_arabic || '',
          topic_text: info.topic_text || '',
        }));
        setTopicsList(arr);
      })
      .catch((err) => setIndexError(err.message))
      .finally(() => setLoadingIndex(false));
  }, [isOpen, topicsList.length]);

  const handleOpenTopic = async (topic) => {
    setSelectedTopic(topic);
    setVerseSearch('');
    setPage(0);
    setDetailError(null);

    const cacheKey = topic.file_id;
    if (topicFileCache[cacheKey]) {
      setTopicDetail(topicFileCache[cacheKey]);
      return;
    }

    setLoadingDetail(true);
    setTopicDetail(null);
    try {
      const res = await fetch(`${import.meta.env.BASE_URL}data/topics/${cacheKey}.json`);
      if (!res.ok) throw new Error('বিষয়ের আয়াতসমূহ লোড করা যায়নি');
      const data = await res.json();
      topicFileCache[cacheKey] = data;
      setTopicDetail(data);
    } catch (err) {
      setDetailError(err.message);
    } finally {
      setLoadingDetail(false);
    }
  };

  const filteredTopics = useMemo(() => {
    const q = query.trim().toLowerCase();
    let list = topicsList;
    if (q) {
      list = list.filter(
        (t) =>
          t.topic_text.toLowerCase().includes(q) ||
          t.topic_arabic.toLowerCase().includes(q) ||
          String(t.topic_id).includes(q)
      );
    }
    return [...list].sort((a, b) =>
      sortBy === 'count' ? b.count - a.count : a.topic_id - b.topic_id
    );
  }, [topicsList, query, sortBy]);

  const filteredVerses = useMemo(() => {
    const verses = topicDetail?.verses || [];
    const q = verseSearch.trim();
    const list = q
      ? verses.filter(
          (v) =>
            v.verse_key?.includes(q) ||
            v.text_raw?.includes(q) ||
            `${v.surah}:${v.ayah}`.includes(q)
        )
      : verses;
    return [...list].sort((a, b) =>
      a.surah !== b.surah ? a.surah - b.surah : a.ayah - b.ayah
    );
  }, [topicDetail, verseSearch]);

  const totalPages = Math.ceil(filteredVerses.length / PAGE_SIZE);
  const paginatedVerses = filteredVerses.slice(page * PAGE_SIZE, (page + 1) * PAGE_SIZE);

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-end sm:items-center justify-center p-0 sm:p-4 bg-black/50 backdrop-blur-xs">
      <div className="absolute inset-0" onClick={onClose} />
      <div className="relative z-10 w-full sm:max-w-4xl bg-white dark:bg-gray-850 rounded-t-3xl sm:rounded-3xl border border-gray-200 dark:border-gray-700 shadow-2xl overflow-hidden max-h-[90vh] flex flex-col">
        {/* Header */}
        <div className="flex items-center justify-between p-4 sm:p-5 border-b border-gray-100 dark:border-gray-700 bg-amber-50/60 dark:bg-amber-950/20">
          <div className="flex items-center gap-3 min-w-0">
            {selectedTopic ? (
              <button
                onClick={() => {
                  setSelectedTopic(null);
                  setTopicDetail(null);
                }}
                className="p-2 rounded-xl bg-white dark:bg-gray-800 border border-amber-200 dark:border-amber-800 text-amber-800 dark:text-amber-300 hover:bg-amber-100 dark:hover:bg-amber-900/40 transition shrink-0"
                title="সব বিষয়ের তালিকায় ফিরুন"
              >
                <ArrowLeft className="w-4 h-4" />
              </button>
            ) : (
              <div className="w-10 h-10 rounded-xl bg-amber-100 dark:bg-amber-900/60 flex items-center justify-center text-amber-700 dark:text-amber-300 shrink-0">
                <Tag className="w-5 h-5" />
              </div>
            )}
            <div className="min-w-0">
              <h3 className="font-bold text-base sm:text-lg text-gray-900 dark:text-gray-100 font-bengali truncate">
                {selectedTopic
                  ? selectedTopic.topic_text || selectedTopic.topic_arabic || `বিষয় #${toBn(selectedTopic.topic_id)}`
                  : 'বাহাউথ বিষয়ভিত্তিক কুরআন সূচী'}
              </h3>
              <p className="text-xs text-gray-500 dark:text-gray-400 font-bengali truncate">
                {selectedTopic ? (
                  <>
                    <span className="font-arabic text-amber-800 dark:text-amber-300 mr-2" dir="rtl">
                      {selectedTopic.topic_arabic}
                    </span>
                    — মোট <span className="font-mono font-bold">{toBn(selectedTopic.count)}</span>টি আয়াত (আইডি #{toBn(selectedTopic.topic_id)})
                  </>
                ) : (
                  `মাদীনা মুনাওয়ারা ডেটাবেসের ${toBn(topicsList.length || 508)}টি থিমেটিক বিষয় ও কুরআনব্যাপী আয়াতসমূহ`
                )}
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 rounded-xl text-gray-400 hover:text-gray-700 dark:hover:text-gray-200 hover:bg-gray-100 dark:hover:bg-gray-800 transition shrink-0"
            title="বন্ধ করুন (Esc)"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* View 1: Topics Catalog */}
        {!selectedTopic && (
          <>
            <div className="p-3 sm:p-4 bg-gray-50 dark:bg-gray-800/60 border-b border-gray-100 dark:border-gray-700 flex flex-wrap items-center gap-3">
              <div className="relative flex-1 min-w-[200px]">
                <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
                <input
                  type="text"
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  placeholder="বিষয়ের বাংলা বা আরবি নাম অথবা আইডি দিয়ে খুঁজুন..."
                  className="w-full pl-9 pr-3 py-2 rounded-xl border border-gray-200 dark:border-gray-600 bg-white dark:bg-gray-800 text-xs sm:text-sm text-gray-900 dark:text-gray-100 placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-amber-500 font-bengali"
                />
              </div>
              <select
                value={sortBy}
                onChange={(e) => setSortBy(e.target.value)}
                className="px-3 py-2 rounded-xl border border-gray-200 dark:border-gray-600 bg-white dark:bg-gray-800 text-xs font-bengali text-gray-700 dark:text-gray-200 focus:outline-none focus:ring-2 focus:ring-amber-500"
              >
                <option value="count">আয়াত সংখ্যা (বেশি → কম)</option>
                <option value="id">টপিক আইডি অনুযায়ী</option>
              </select>
            </div>

            <div className="flex-1 overflow-y-auto p-3 sm:p-4">
              {loadingIndex ? (
                <div className="flex flex-col items-center justify-center py-14 text-amber-600">
                  <Loader2 className="w-8 h-8 animate-spin mb-2" />
                  <p className="text-sm font-bengali text-gray-500">৫০৮টি বিষয় লোড হচ্ছে...</p>
                </div>
              ) : indexError ? (
                <div className="text-center py-12 text-red-500 font-bengali text-sm">{indexError}</div>
              ) : filteredTopics.length === 0 ? (
                <div className="text-center py-12 text-gray-500 font-bengali text-sm">
                  কোনো বিষয় খুঁজে পাওয়া যায়নি।
                </div>
              ) : (
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                  {filteredTopics.map((t) => (
                    <button
                      key={t.topic_id}
                      onClick={() => handleOpenTopic(t)}
                      className="text-left p-3 rounded-2xl border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 hover:border-amber-300 dark:hover:border-amber-700 hover:bg-amber-50/40 dark:hover:bg-amber-950/20 transition flex items-center justify-between gap-3 group"
                    >
                      <div className="min-w-0 flex-1">
                        <div className="flex items-center gap-2 mb-0.5">
                          <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-gray-100 dark:bg-gray-700 text-gray-500 dark:text-gray-400">
                            #{toBn(t.topic_id)}
                          </span>
                          <p className="font-semibold text-sm text-gray-900 dark:text-gray-100 font-bengali truncate group-hover:text-amber-800 dark:group-hover:text-amber-300">
                            {t.topic_text || t.topic_arabic || `বিষয় #${t.topic_id}`}
                          </p>
                        </div>
                        {t.topic_arabic && (
                          <p className="text-xs text-gray-500 dark:text-gray-400 font-arabic truncate" dir="rtl">
                            {t.topic_arabic}
                          </p>
                        )}
                      </div>
                      <span className="shrink-0 text-xs font-mono font-bold px-2.5 py-1 rounded-xl bg-amber-50 dark:bg-amber-950/60 text-amber-800 dark:text-amber-300 border border-amber-200/80 dark:border-amber-800/80">
                        {toBn(t.count)} আয়াত
                      </span>
                    </button>
                  ))}
                </div>
              )}
            </div>
          </>
        )}

        {/* View 2: Selected Topic Verses */}
        {selectedTopic && (
          <>
            <div className="p-3 sm:p-4 bg-gray-50 dark:bg-gray-800/60 border-b border-gray-100 dark:border-gray-700 flex flex-wrap items-center justify-between gap-3">
              <div className="relative flex-1 min-w-[200px] max-w-md">
                <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
                <input
                  type="text"
                  value={verseSearch}
                  onChange={(e) => {
                    setVerseSearch(e.target.value);
                    setPage(0);
                  }}
                  placeholder="আয়াত নম্বর বা আরবি শব্দ দিয়ে ফিল্টার করুন..."
                  className="w-full pl-9 pr-3 py-1.5 rounded-xl border border-gray-200 dark:border-gray-600 bg-white dark:bg-gray-800 text-xs sm:text-sm text-gray-900 dark:text-gray-100 placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-amber-500 font-bengali"
                />
              </div>
              <span className="text-xs text-gray-500 dark:text-gray-400 font-bengali">
                প্রদর্শিত: <strong className="font-mono">{toBn(filteredVerses.length)}</strong>টি আয়াত
              </span>
            </div>

            <div className="flex-1 overflow-y-auto p-3 sm:p-4 space-y-2.5">
              {loadingDetail ? (
                <div className="flex flex-col items-center justify-center py-14 text-amber-600">
                  <Loader2 className="w-8 h-8 animate-spin mb-2" />
                  <p className="text-sm font-bengali text-gray-500">আয়াতসমূহ লোড হচ্ছে...</p>
                </div>
              ) : detailError ? (
                <div className="text-center py-12 text-red-500 font-bengali text-sm">{detailError}</div>
              ) : paginatedVerses.length === 0 ? (
                <div className="text-center py-12 text-gray-500 font-bengali text-sm">
                  কোনো আয়াত পাওয়া যায়নি।
                </div>
              ) : (
                paginatedVerses.map((v, i) => {
                  const canJump = v.surah >= 24 && v.surah <= 114;
                  return (
                    <div
                      key={`${v.verse_key}-${i}`}
                      className="p-3.5 rounded-2xl border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800/80 space-y-2"
                    >
                      <div className="flex items-center justify-between gap-2">
                        <div className="flex items-center gap-2 text-xs">
                          <span className="font-mono font-bold px-2.5 py-0.5 rounded-full bg-emerald-100 dark:bg-emerald-950/70 text-emerald-800 dark:text-emerald-300 border border-emerald-200 dark:border-emerald-800">
                            সূরা {toBn(v.surah)} : আয়াত {toBn(v.ayah)}
                          </span>
                          {v.page_number && (
                            <span className="text-[11px] font-bengali text-gray-500 dark:text-gray-400">
                              পৃষ্ঠা {toBn(v.page_number)}
                            </span>
                          )}
                        </div>
                        {canJump ? (
                          <button
                            onClick={() => {
                              window.location.hash = `#${v.surah}/${v.ayah}`;
                              onClose();
                            }}
                            className="inline-flex items-center gap-1 text-xs font-bengali font-semibold px-2.5 py-1 rounded-lg bg-amber-50 dark:bg-amber-950/60 text-amber-800 dark:text-amber-300 hover:bg-amber-100 dark:hover:bg-amber-900/60 border border-amber-200 dark:border-amber-800 transition"
                          >
                            <BookOpen className="w-3.5 h-3.5" />
                            <span>তাফসীর দেখুন</span>
                            <ExternalLink className="w-3 h-3" />
                          </button>
                        ) : (
                          <span className="text-[11px] font-bengali text-gray-400 dark:text-gray-500">
                            (সূরা ১–২৩ — পরবর্তী ধাপে যুক্ত হবে)
                          </span>
                        )}
                      </div>
                      <p className="font-arabic text-lg sm:text-xl leading-loose text-gray-900 dark:text-gray-100 text-right" dir="rtl">
                        {v.text_raw}
                      </p>
                    </div>
                  );
                })
              )}
            </div>

            {totalPages > 1 && (
              <div className="p-3 border-t border-gray-100 dark:border-gray-700 bg-gray-50 dark:bg-gray-800/60 flex items-center justify-between text-xs font-bengali">
                <button
                  disabled={page === 0}
                  onClick={() => setPage((p) => Math.max(0, p - 1))}
                  className="px-3 py-1.5 rounded-lg border border-gray-200 dark:border-gray-600 bg-white dark:bg-gray-800 disabled:opacity-40"
                >
                  পূর্ববর্তী
                </button>
                <span className="text-gray-600 dark:text-gray-300">
                  পৃষ্ঠা {toBn(page + 1)} / {toBn(totalPages)}
                </span>
                <button
                  disabled={page >= totalPages - 1}
                  onClick={() => setPage((p) => Math.min(totalPages - 1, p + 1))}
                  className="px-3 py-1.5 rounded-lg border border-gray-200 dark:border-gray-600 bg-white dark:bg-gray-800 disabled:opacity-40"
                >
                  পরবর্তী
                </button>
              </div>
            )}
          </>
        )}
      </div>
    </div>
  );
}
