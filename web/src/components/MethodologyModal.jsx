import React, { useState, useEffect } from 'react';
import { X, BookMarked, Library, HelpCircle, ShieldCheck } from 'lucide-react';

const TABS = [
  { id: 'manhaj', label: 'মানহাজ (পদ্ধতি)', icon: ShieldCheck },
  { id: 'bibliography', label: 'গ্রন্থপঞ্জি', icon: Library },
  { id: 'glossary', label: 'পরিভাষা কোষ', icon: HelpCircle }
];

export default function MethodologyModal({ isOpen, onClose }) {
  const [activeTab, setActiveTab] = useState('manhaj');

  useEffect(() => {
    if (!isOpen) return;
    const onKeyDown = (e) => {
      if (e.key === 'Escape') onClose();
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [isOpen, onClose]);

  if (!isOpen) return null;

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-xs p-3 sm:p-4"
      role="dialog"
      aria-modal="true"
      aria-label="গবেষণা মানহাজ, গ্রন্থপঞ্জি ও পরিভাষা কোষ"
      onClick={onClose}
    >
      <div
        className="w-full max-w-3xl max-h-[85vh] flex flex-col bg-white dark:bg-gray-800 rounded-2xl border border-gray-200 dark:border-gray-700 shadow-2xl overflow-hidden font-bengali"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Header */}
        <div className="flex items-center justify-between px-4 sm:px-6 py-4 border-b border-gray-200 dark:border-gray-700 bg-emerald-50/70 dark:bg-emerald-950/30">
          <div className="flex items-center gap-2 text-emerald-900 dark:text-emerald-300 font-bold text-base sm:text-lg">
            <BookMarked className="w-5 h-5 text-emerald-600 dark:text-emerald-400" />
            <span>গবেষণা মানহাজ, গ্রন্থপঞ্জি ও পরিভাষা কোষ</span>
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

        {/* Tabs */}
        <div className="flex gap-1.5 px-4 sm:px-6 pt-3 pb-2 border-b border-gray-200 dark:border-gray-700 bg-gray-50/70 dark:bg-gray-900/40 overflow-x-auto">
          {TABS.map((tab) => {
            const Icon = tab.icon;
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-xl text-xs sm:text-sm font-bold whitespace-nowrap transition ${
                  activeTab === tab.id
                    ? 'bg-emerald-600 text-white shadow-2xs'
                    : 'text-gray-600 dark:text-gray-300 hover:bg-gray-200/70 dark:hover:bg-gray-700'
                }`}
              >
                <Icon className="w-4 h-4" />
                <span>{tab.label}</span>
              </button>
            );
          })}
        </div>

        {/* Body */}
        <div className="p-4 sm:p-6 overflow-y-auto space-y-4 text-sm text-gray-700 dark:text-gray-300 leading-relaxed">
          {activeTab === 'manhaj' && (
            <div className="space-y-4">
              <div className="p-3.5 rounded-xl bg-emerald-50/70 dark:bg-emerald-950/30 border border-emerald-200/80 dark:border-emerald-800/60">
                <h3 className="font-bold text-emerald-900 dark:text-emerald-300 mb-1">কভারেজ ও সংস্করণ</h3>
                <p className="text-xs sm:text-sm">
                  বর্তমান সংস্করণে <strong>সূরা আন-নূর (২৪) থেকে সূরা আন-নাস (১১৪)</strong> পর্যন্ত মোট ৯১টি সূরা, ২৫৯টি রুকু এবং ৩,৪৪৫টি আয়াতের পূর্ণাঙ্গ তাহকীক অন্তর্ভুক্ত রয়েছে। সূরা আল-ফাতিহা (১) থেকে সূরা আল-মু’মিনূন (২৩) পরবর্তী ধাপে যুক্ত করা হবে।
                </p>
              </div>

              <section className="space-y-2">
                <h3 className="font-bold text-gray-900 dark:text-gray-100 text-base">১. ত্রি-স্তর একাডেমিক কাঠামো</h3>
                <ul className="list-disc pl-5 space-y-1">
                  <li><strong>সূরা আলোচনা:</strong> ৮-অধ্যায়ের পূর্ণাঙ্গ সূরা পরিচিতি, মুনাসাবাত, মাকাসিদ ও রুকু মানচিত্র।</li>
                  <li><strong>রুকু আলোচনা:</strong> রুকু-কেন্দ্রিক বিষয়বস্তু, আহকাম, ইখতিলাফুল ফুকাহা (৪ মাযহাব) ও সমসাময়িক প্রয়োগ।</li>
                  <li><strong>আয়াত স্টাডি:</strong> শব্দানুগ তাহকীক (সরফ/নাহু), ১০ মুতাওয়াতির কিরাআত, তাফসীরুল জালালাইন, তুলনামূলক তাফসীর এবং দুই-স্তরের হাইব্রিড শানে নুযূল।</li>
                </ul>
              </section>

              <section className="space-y-2">
                <h3 className="font-bold text-gray-900 dark:text-gray-100 text-base">২. দুই-স্তরের হাইব্রিড শানে নুযূল ও Zero-Hallucination নীতি</h3>
                <p>
                  প্রতিটি শানে নুযূল দুটি স্তরে বিন্যস্ত: <strong>প্রথম স্তরে</strong> প্রাঞ্জল বাংলা গদ্যে প্রেক্ষাপট ও প্রামাণ্য আরবি হাদীস/আছার, এবং <strong>দ্বিতীয় স্তরে</strong> গবেষকদের জন্য পূর্ণাঙ্গ তাখরীজ, সনদ-ইল্লত বিশ্লেষণ ও যঈফ/মুরসাল পর্যালোচনা। কোনো আরবি ইবারত, হাদীস বা পৃষ্ঠা নম্বর অনুমান করে লেখা হয়নি; প্রতিটি তথ্য প্রামাণ্য ডিজিটাল কিতাব-ভাণ্ডার ও তানযীল উসমানী মুসহাফের সঙ্গে যাচাইকৃত।
                </p>
              </section>
            </div>
          )}

          {activeTab === 'bibliography' && (
            <div className="space-y-3">
              <p className="text-xs sm:text-sm text-gray-600 dark:text-gray-400">
                এই গবেষণা পোর্টালে ব্যবহৃত প্রধান প্রামাণ্য আরবি ও একাডেমিক উৎসসমূহ:
              </p>
              <ul className="space-y-2 text-xs sm:text-sm">
                <li className="p-2.5 rounded-xl bg-gray-50 dark:bg-gray-900/50 border border-gray-200/70 dark:border-gray-700">
                  <strong>তাফসীরুল জালালাইন:</strong> ইমাম জালালুদ্দীন মাহাল্লী ও জালালুদ্দীন সুয়ূতী (রহ.)।
                </li>
                <li className="p-2.5 rounded-xl bg-gray-50 dark:bg-gray-900/50 border border-gray-200/70 dark:border-gray-700">
                  <strong>তুলনামূলক তাফসীর:</strong> জামি‘উল বায়ান (তাবারী), তাফসীরুল কুরআনিল আযীম (ইবনে কাসীর), আল-জামি‘ লি-আহকামিল কুরআন (কুরতুবী), মাফাতিহুল গাইব (রাযী), আল-কাশশাফ (যমখশারী), আদ-দুররুল মানসূর (সুয়ূতী), তাফসীরুস সা‘দী।
                </li>
                <li className="p-2.5 rounded-xl bg-gray-50 dark:bg-gray-900/50 border border-gray-200/70 dark:border-gray-700">
                  <strong>আসবাবুন নুযূল ও হাদীস তাখরীজ:</strong> আসবাবুন নুযূল (আল-ওয়াহিদী), লুবাবুন নুকূল (সুয়ূতী), আস-সহীহুল মুসনাদ মিন আসবাবিন নুযূল (মুকবিল আল-ওয়াদি‘ঈ), আল-ইস্তি‘আব ফী বায়ানিল আসবাব (হিলালী ও আলে নাসর), আল-মুহাররার ফী আসবাবিন নুযূল (আল-মুযাইনী), সহীহ বুখারী ও সহীহ মুসলিম।
                </li>
                <li className="p-2.5 rounded-xl bg-gray-50 dark:bg-gray-900/50 border border-gray-200/70 dark:border-gray-700">
                  <strong>লুগাত, সরফ ও কিরাআত:</strong> আল-মুফরাদাত ফী গারীবিল কুরআন (ইমাম রাগেব), লিসানুল আরব (ইবনে মানযূর), কুরআনিক অ্যারাবিক কর্পাস (QAC), মুকাম্মাল লুগাতুল কুরআন, এবং ১০ মুতাওয়াতির কিরাআত (আশ-শাতিবিয়্যাহ ও আদ-দুররাহ)।
                </li>
              </ul>
            </div>
          )}

          {activeTab === 'glossary' && (
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5 text-xs sm:text-sm">
              {[
                ['সহীহ (صحيح)', 'অবিচ্ছিন্ন সনদে বিশ্বস্ত ও স্মৃতিশক্তিসম্পন্ন রাবীদের মাধ্যমে বর্ণিত, শায ও ইল্লতমুক্ত হাদীস।'],
                ['হাসান (حسن)', 'সহীহ-এর সব শর্ত পূরণ করে, তবে কোনো রাবীর স্মৃতিশক্তি তুলনামূলক কিছুটা কম।'],
                ['যঈফ (ضعيف)', 'সহীহ বা হাসানের কোনো শর্ত অনুপস্থিত থাকায় দুর্বল বিবেচিত বর্ণনা।'],
                ['মুরসাল (مرسل)', 'তাবেঈ কর্তৃক সাহাবীর নাম বাদ দিয়ে সরাসরি রাসূলুল্লাহ ﷺ থেকে বর্ণিত হাদীস।'],
                ['তাদলীস (تدليس)', 'কোনো রাবী নিজের প্রকৃত শাইখের নাম গোপন করে তাঁর ঊর্ধ্বতন শাইখ থেকে বর্ণনার ভান করা।'],
                ['তারজীহ (ترجيح)', 'একাধিক বর্ণনা বা তাফসীরের মতের মধ্যে দলীলের ভিত্তিতে সর্বাধিক শক্তিশালী মত নির্ধারণ করা।'],
                ['শানে নুযূল (أسباب النزول)', 'যে ঐতিহাসিক ঘটনা বা প্রশ্নের প্রেক্ষাপটে কুরআনের কোনো আয়াত নাযিল হয়েছিল।'],
                ['মুতাওয়াতির কিরাআত', 'বিশুদ্ধ ও অবিচ্ছিন্ন বহুসংখ্যক সনদে প্রমাণিত কুরআনের প্রামাণ্য পাঠপদ্ধতি (১০ কিরাআত)।']
              ].map(([term, def]) => (
                <div key={term} className="p-3 rounded-xl bg-gray-50 dark:bg-gray-900/50 border border-gray-200/70 dark:border-gray-700">
                  <div className="font-bold text-emerald-800 dark:text-emerald-300 mb-1">{term}</div>
                  <p className="text-gray-600 dark:text-gray-300">{def}</p>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
