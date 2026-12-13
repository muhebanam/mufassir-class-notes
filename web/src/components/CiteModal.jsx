import React, { useState, useEffect } from 'react';
import { X, Copy, Check, Quote, Link2 } from 'lucide-react';
import { toBn } from '../utils/helpers';

export default function CiteModal({ isOpen, onClose, surah, surahNameBn, ruku, ayah }) {
  const [activeFormat, setActiveFormat] = useState('bn');
  const [copiedKey, setCopiedKey] = useState(null);

  useEffect(() => {
    if (!isOpen) return;
    const onKeyDown = (e) => {
      if (e.key === 'Escape') onClose();
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [isOpen, onClose]);

  if (!isOpen) return null;

  const year = new Date().getFullYear();
  const baseUrl = typeof window !== 'undefined'
    ? `${window.location.origin}${window.location.pathname}`
    : 'https://web-eight-jet-74.vercel.app/';
  const permalink = `${baseUrl}#/${surah}/${ayah}`;
  const surahLabel = surahNameBn || `সূরা ${toBn(surah)}`;

  const citations = {
    bn: {
      label: 'বাংলা একাডেমিক',
      text: `মুফতী মুহাম্মাদ মুহিব্বুল্লাহ, মুফাস্সির ক্লাস নোট — তাফসীরুল জালালাইন: সূরা ${surahLabel} (${toBn(surah)}:${toBn(ayah)}, রুকু ${toBn(ruku)}), ডিজিটাল তাহকীক সংস্করণ (${toBn(year)}), উপলব্ধ: ${permalink}`
    },
    apa: {
      label: 'APA 7th',
      text: `Muhibbullah, M. (${year}). Tafsir al-Jalalayn Class Notes: Surah ${surahLabel} (${surah}:${ayah}, Ruku ${ruku}). Mufassir Class Notes Digital Research Portal. ${permalink}`
    },
    chicago: {
      label: 'Chicago',
      text: `Muhibbullah, Mufti Muhammad. "Surah ${surahLabel} (${surah}:${ayah}, Ruku ${ruku})." In Mufassir Class Notes — Tafsir al-Jalalayn. Accessed ${year}. ${permalink}.`
    },
    bibtex: {
      label: 'BibTeX',
      text: `@misc{mufassir_s${surah}_a${ayah},\n  author = {Muhibbullah, Mufti Muhammad},\n  title = {Tafsir al-Jalalayn Class Notes: Surah ${surahLabel} (${surah}:${ayah})},\n  year = {${year}},\n  howpublished = {\\url{${permalink}}},\n  note = {Ruku ${ruku}, Digital Academic Tahqeeq Edition}\n}`
    }
  };

  const handleCopy = (key, text) => {
    navigator.clipboard.writeText(text).then(() => {
      setCopiedKey(key);
      setTimeout(() => setCopiedKey(null), 2000);
    });
  };

  const current = citations[activeFormat];

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-xs p-3 sm:p-4"
      role="dialog"
      aria-modal="true"
      aria-label="উদ্ধৃতি ও রেফারেন্স কপি করুন"
      onClick={onClose}
    >
      <div
        className="w-full max-w-xl bg-white dark:bg-gray-800 rounded-2xl border border-gray-200 dark:border-gray-700 shadow-2xl overflow-hidden font-bengali"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-center justify-between px-4 sm:px-5 py-3.5 border-b border-gray-200 dark:border-gray-700 bg-emerald-50/60 dark:bg-emerald-950/30">
          <div className="flex items-center gap-2 text-emerald-800 dark:text-emerald-300 font-bold text-sm sm:text-base">
            <Quote className="w-4 h-4" />
            <span>একাডেমিক উদ্ধৃতি (Cite) — {surahLabel} ({toBn(surah)}:{toBn(ayah)})</span>
          </div>
          <button
            onClick={onClose}
            autoFocus
            className="p-1.5 rounded-lg text-gray-500 hover:bg-gray-200/70 dark:hover:bg-gray-700 transition"
            aria-label="বন্ধ করুন"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        <div className="p-4 sm:p-5 space-y-4">
          {/* Format Tabs */}
          <div className="flex flex-wrap gap-1.5">
            {Object.entries(citations).map(([key, item]) => (
              <button
                key={key}
                onClick={() => setActiveFormat(key)}
                className={`px-3 py-1.5 rounded-xl text-xs font-bold transition ${
                  activeFormat === key
                    ? 'bg-emerald-600 text-white shadow-2xs'
                    : 'bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-600'
                }`}
              >
                {item.label}
              </button>
            ))}
          </div>

          {/* Citation Text Box */}
          <div className="relative bg-gray-50 dark:bg-gray-900/70 border border-gray-200 dark:border-gray-700 rounded-xl p-3.5">
            <pre className={`text-xs sm:text-sm text-gray-800 dark:text-gray-200 whitespace-pre-wrap break-words leading-relaxed ${activeFormat === 'bibtex' ? 'font-mono text-xs' : 'font-bengali'}`}>
              {current.text}
            </pre>
            <div className="mt-3 flex flex-wrap items-center justify-between gap-2 pt-2.5 border-t border-gray-200/70 dark:border-gray-700/70">
              <button
                onClick={() => handleCopy('link', permalink)}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-600 text-gray-700 dark:text-gray-200 hover:bg-gray-100 dark:hover:bg-gray-700 transition"
              >
                {copiedKey === 'link' ? <Check className="w-3.5 h-3.5 text-emerald-600" /> : <Link2 className="w-3.5 h-3.5 text-emerald-600" />}
                <span>{copiedKey === 'link' ? 'লিংক কপি হয়েছে' : 'পার্মালিংক কপি'}</span>
              </button>

              <button
                onClick={() => handleCopy(activeFormat, current.text)}
                className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-lg text-xs font-bold bg-emerald-600 hover:bg-emerald-700 text-white shadow-2xs transition"
              >
                {copiedKey === activeFormat ? <Check className="w-3.5 h-3.5" /> : <Copy className="w-3.5 h-3.5" />}
                <span>{copiedKey === activeFormat ? 'উদ্ধৃতি কপি হয়েছে!' : 'উদ্ধৃতি কপি করুন'}</span>
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
