import React, { useState, useEffect, useCallback, useRef } from 'react';
import Header from './components/Header';
import BottomNav from './components/BottomNav';
import AyahJumper from './components/AyahJumper';
import MushafView from './components/MushafView';
import SurahScopeView from './components/SurahScopeView';
import RukuScopeView from './components/RukuScopeView';
import AyahScopeView from './components/AyahScopeView';
import SurahDashboard from './components/SurahDashboard';
import SearchModal from './components/SearchModal';
import SettingsModal, { QURAN_COLOR_OPTIONS } from './components/SettingsModal';
import NotesDrawer from './components/NotesDrawer';
import AuthorModal from './components/AuthorModal';
import MethodologyModal from './components/MethodologyModal';
import { dataUrl } from './utils/dataUrl';
import { parseHash, buildHash } from './utils/hashRoute';
import SurahSidebar from './components/SurahSidebar';
import ThematicQuranView from './components/ThematicQuranView';

export default function App() {
  // Global Data
  const [surahs, setSurahs] = useState([]);
  const [siteMeta, setSiteMeta] = useState(null);

  // Initial route parsed once from the URL hash (single source of truth)
  const initialHashRoute = typeof window !== 'undefined' ? parseHash(window.location.hash) : null;

  // Navigation State (lazy-initialized from the hash so effects start with correct values)
  const [currentSurahId, setCurrentSurahId] = useState(() => (initialHashRoute?.view === 'study' ? initialHashRoute.surahId : 24));
  const [currentRukuId, setCurrentRukuId] = useState(() => (initialHashRoute?.mode === 'ruku' && initialHashRoute.rukuId ? initialHashRoute.rukuId : 1));
  const [selectedAyahNum, setSelectedAyahNum] = useState(() => (initialHashRoute?.mode === 'ayah' && initialHashRoute.ayahNum ? initialHashRoute.ayahNum : 1));

  // Loaded Surah & Ruku Data
  const [surahMeta, setSurahMeta] = useState(null);
  const [rukuData, setRukuData] = useState(null);
  const [loading, setLoading] = useState(true);

  // Views & Modes: 'dashboard', 'study', or 'topics'
  const [activeView, setActiveView] = useState(() => (initialHashRoute?.view === 'topics' ? 'topics' : initialHashRoute?.view === 'dashboard' ? 'dashboard' : 'study'));
  const [selectedTopicId, setSelectedTopicId] = useState(null);
  // 3 Distinct Academic Modes: 'mushaf', 'ayah', 'thematic'
  const [studyMode, setStudyMode] = useState(() => (initialHashRoute?.mode === 'ruku' ? 'ruku' : 'ayah'));

  // True when the ruku was explicitly chosen (hash ruku-N or ruku selector):
  // meta-load must sync the ayah to that ruku instead of re-deriving the ruku.
  // A ref mirror lets async callbacks read the current value without re-running
  // the effect when it flips on its own (same-target mode switches).
  const [explicitRuku, setExplicitRuku] = useState(() => initialHashRoute?.mode === 'ruku');
  const explicitRukuRef = useRef(explicitRuku);
  explicitRukuRef.current = explicitRuku;
  const [initialThematicTab, setInitialThematicTab] = useState(() => {
    if (typeof window !== 'undefined') {
      const p = new URLSearchParams(window.location.search);
      return p.get('tab') || 'makasid';
    }
    return 'makasid';
  }); 

  // Modals & Sidebar
  const [isSidebarOpen, setIsSidebarOpen] = useState(false);
  const [isSearchOpen, setIsSearchOpen] = useState(false);
  const [isSettingsOpen, setIsSettingsOpen] = useState(false);
  const [isNotesOpen, setIsNotesOpen] = useState(false);
  const [isAuthorOpen, setIsAuthorOpen] = useState(false);
  const [isMethodologyOpen, setIsMethodologyOpen] = useState(false);

  // Typography & Theme Settings (Paper Light, Warm Sepia, Academic Dark)
  const [theme, setTheme] = useState(() => {
    const saved = localStorage.getItem('theme');
    if (saved) return saved;
    if (typeof window !== 'undefined' && window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) {
      return 'dark';
    }
    return 'light'; // Paper Light default
  });

  const [quranColor, setQuranColor] = useState(() => localStorage.getItem('quranColor') || 'emerald');

  const [arabicFontSize, setArabicFontSize] = useState(() => Number(localStorage.getItem('arFontSize')) || 28);
  const [bengaliFontSize, setBengaliFontSize] = useState(() => Number(localStorage.getItem('bnFontSize')) || 16);
  const [arabicLineHeight, setArabicLineHeight] = useState(() => Number(localStorage.getItem('arLineHeight')) || 2.2);

  // Split View state for Ayah Study (defaults to true on wide screens)
  const [splitView, setSplitView] = useState(() => {
    const saved = localStorage.getItem('splitView');
    return saved !== null ? saved === 'true' : true;
  });

  // Auto-hide Header state (smooth fade/hide on scroll down, reappear on scroll up)
  const [isHeaderHidden, setIsHeaderHidden] = useState(false);
  const lastScrollY = useRef(0);

  useEffect(() => {
    const handleScroll = () => {
      const currentScrollY = window.scrollY;
      if (currentScrollY > 70 && currentScrollY > lastScrollY.current + 8) {
        setIsHeaderHidden(true);
      } else if (currentScrollY < lastScrollY.current - 8 || currentScrollY <= 70) {
        setIsHeaderHidden(false);
      }
      lastScrollY.current = currentScrollY;
    };

    window.addEventListener('scroll', handleScroll, { passive: true });
    return () => window.removeEventListener('scroll', handleScroll);
  }, []);

  // Apply Theme to <body> and <html>
  useEffect(() => {
    localStorage.setItem('theme', theme);
    document.documentElement.classList.remove('dark');
    document.body.classList.remove('sepia-theme', 'light-theme', 'dark');

    if (theme === 'dark') {
      document.documentElement.classList.add('dark');
      document.body.classList.add('dark');
    } else if (theme === 'sepia') {
      document.body.classList.add('sepia-theme');
    } else {
      document.body.classList.add('light-theme');
    }
  }, [theme]);

  // Apply Quran text color dynamically to CSS variable --quran-color
  useEffect(() => {
    localStorage.setItem('quranColor', quranColor);
    const colObj = QURAN_COLOR_OPTIONS.find(c => c.id === quranColor) || QURAN_COLOR_OPTIONS[0];
    const val = theme === 'dark' ? colObj.dark : colObj.swatch;
    document.documentElement.style.setProperty('--quran-color', val);
  }, [quranColor, theme]);

  // Persist settings
  useEffect(() => {
    localStorage.setItem('arFontSize', arabicFontSize);
    localStorage.setItem('bnFontSize', bengaliFontSize);
    localStorage.setItem('arLineHeight', arabicLineHeight);
    localStorage.setItem('splitView', splitView);
  }, [arabicFontSize, bengaliFontSize, arabicLineHeight, splitView]);

  // 1. Initial Load: Surahs & Site Meta
  useEffect(() => {
    Promise.all([
      fetch(dataUrl('surahs.json')).then((r) => r.json()),
      fetch(dataUrl('site_meta.json')).then((r) => r.json()).catch(() => null),
    ])
      .then(([surahsList, meta]) => {
        setSurahs(surahsList);
        setSiteMeta(meta);

        // Parse URL search params (e.g. ?tab=ulumul_quran)
        // NOTE: ?tab= is intentionally not encoded in the hash format (scoped out).
        // The hash writer only rewrites location.hash, so the query param survives
        // rewrites and the tab still restores on refresh of the original shared link.
        // Edge case: ?tab= combined with an ayah hash may rewrite the hash into
        // ruku format after meta loads (extra history entry, same content).
        const urlParams = new URLSearchParams(window.location.search);
        const tabParam = urlParams.get('tab');
        if (tabParam) {
          setInitialThematicTab(tabParam);
          setStudyMode('ruku');
          setActiveView('study');
        }
        // Initial hash parsing happens in the lazy useState initializers above.
      })
      .catch((err) => console.error('Failed to load initial data', err));
  }, []);

  // 2. Load Surah Meta when currentSurahId changes (With AbortController)
  useEffect(() => {
    if (!currentSurahId) return;
    const controller = new AbortController();
    setLoading(true);
    // Drop the previous surah's meta immediately: stale meta must never pass
    // the ruku-fetch gate below while the new meta is still in flight
    setSurahMeta(null);
    fetch(dataUrl(`${currentSurahId}/meta.json`), { signal: controller.signal })
      .then((r) => r.json())
      .then((meta) => {
        // Ignore a resolved-but-stale response (surah changed mid-flight)
        if (meta.id !== currentSurahId) return;
        setSurahMeta(meta);
        if (explicitRukuRef.current) {
          // An explicitly chosen ruku (hash ruku-N or selector) is synced by the
          // dedicated explicit-ruku sync effect below — nothing to derive here
          return;
        }
        // Find which ruku contains selectedAyahNum or default to ruku 1
        let targetRuku = 1;
        if (meta.rukus && meta.rukus.length > 0) {
          const matchedR = meta.rukus.find(
            (r) => selectedAyahNum >= r.ayah_start && selectedAyahNum <= r.ayah_end
          );
          if (matchedR) {
            targetRuku = matchedR.ruku_id;
          } else {
            targetRuku = meta.rukus[0].ruku_id;
            setSelectedAyahNum(meta.rukus[0].ayah_start);
          }
        }
        setCurrentRukuId(targetRuku);
      })
      .catch((err) => {
        if (err.name !== 'AbortError') {
          console.error('Failed to load surah meta', err);
        }
      });

    return () => controller.abort();
  }, [currentSurahId]);

  // 2b. Explicit-ruku ayah sync: when a hash/selector ruku's meta arrives, sync
  // the selected ayah to that ruku's first ayah (fresh deps, no stale closure)
  useEffect(() => {
    if (!explicitRuku || !surahMeta || surahMeta.id !== currentSurahId) return;
    const rEntry = surahMeta.rukus?.find((r) => r.ruku_id === currentRukuId);
    if (rEntry) {
      setSelectedAyahNum(rEntry.ayah_start);
    }
  }, [explicitRuku, surahMeta, currentSurahId, currentRukuId]);

  // 3. Load Ruku Data when currentSurahId or currentRukuId changes (With AbortController & Zero Leakage)
  useEffect(() => {
    if (!currentSurahId || !currentRukuId) return;
    // Derived-ruku (ayah) flows wait for surah meta of the CURRENT surah so the
    // correct ruku is fetched first — stale meta (previous surah) must not pass
    // and trigger a premature placeholder fetch on cross-surah jumps.
    // explicitRuku is read via its ref mirror (not a dep): flipping it alone on
    // a same-target mode switch must not refetch/clear already-loaded data.
    if (!explicitRukuRef.current && (!surahMeta || surahMeta.id !== currentSurahId)) return;
    const controller = new AbortController();
    setLoading(true);
    setRukuData(null); // Clear previous ruku data immediately to prevent leakage

    fetch(dataUrl(`${currentSurahId}/ruku-${currentRukuId}.json`), { signal: controller.signal })
      .then((r) => r.json())
      .then((data) => {
        setRukuData(data);
        setLoading(false);
        // Reset scroll position to top
        window.scrollTo({ top: 0, behavior: 'instant' });
        // Safety net: if the selected ayah falls outside this ruku's range
        // (e.g. a hand-edited deep link), clamp it so the study view never
        // dead-ends on the loading spinner with an undefined currentAyah
        if (data.ayahs && data.ayahs.length > 0) {
          setSelectedAyahNum((prev) =>
            data.ayahs.some((a) => a.ayah === prev) ? prev : data.ayahs[0].ayah
          );
        }
      })
      .catch((err) => {
        if (err.name !== 'AbortError') {
          console.error('Failed to load ruku data', err);
          setLoading(false);
        }
      });

    return () => controller.abort();
  }, [currentSurahId, currentRukuId, surahMeta]);

  // 4. Update URL Hash for Permanent Deep Linking (echo-guarded writer)
  const lastWrittenHashRef = useRef(null);
  useEffect(() => {
    const desired = buildHash({
      view: activeView,
      surahId: currentSurahId,
      rukuId: currentRukuId,
      ayahNum: selectedAyahNum,
      mode: studyMode,
    });
    if (window.location.hash === desired) return;
    lastWrittenHashRef.current = desired;
    window.location.hash = desired;
  }, [activeView, studyMode, currentSurahId, currentRukuId, selectedAyahNum]);

  // Listen for hashchange events (browser back/forward, pasted links)
  useEffect(() => {
    const handleHashChange = () => {
      // Echo-guard: ignore hash changes we wrote ourselves
      if (window.location.hash === lastWrittenHashRef.current) return;
      const route = parseHash(window.location.hash);
      if (!route) return;
      // Sync the guard with externally-driven navigation so a later back/forward
      // to a hash we previously wrote is still applied instead of skipped
      lastWrittenHashRef.current = window.location.hash;

      if (route.view !== 'study') {
        setActiveView(route.view);
        return;
      }
      setActiveView('study');

      const surahChanged = route.surahId !== currentSurahId;
      if (surahChanged) {
        setCurrentSurahId(route.surahId);
        setCurrentRukuId(1);
      }

      if (route.mode === 'ruku' && route.rukuId) {
        setStudyMode('ruku');
        if (surahChanged) {
          setCurrentRukuId(route.rukuId);
          setExplicitRuku(true);
          // meta-load (explicitRuku path) syncs selectedAyahNum when meta arrives
        } else {
          handleSelectRuku(route.rukuId); // sets explicitRuku + ayah_start
        }
      } else if (route.mode === 'ayah' && route.ayahNum) {
        setStudyMode('ayah');
        setExplicitRuku(false);
        const metaForSurah = surahMeta?.id === currentSurahId ? surahMeta : null;
        const inRange = metaForSurah?.rukus?.some(
          (r) => route.ayahNum >= r.ayah_start && route.ayahNum <= r.ayah_end
        );
        if (metaForSurah && !inRange) {
          // Out-of-range ayah (e.g. #/24/9999): clamp to the first ruku so the
          // study view never dead-ends on its loading guard; the hash writer
          // heals the URL once the clamped ayah lands
          const firstR = metaForSurah.rukus[0];
          setSelectedAyahNum(firstR.ayah_start);
          if (firstR.ruku_id !== currentRukuId) {
            setCurrentRukuId(firstR.ruku_id);
          }
        } else {
          setSelectedAyahNum(route.ayahNum);
          if (!surahChanged && surahMeta?.rukus) {
            const match = surahMeta.rukus.find(
              (r) => route.ayahNum >= r.ayah_start && route.ayahNum <= r.ayah_end
            );
            if (match && match.ruku_id !== currentRukuId) {
              setCurrentRukuId(match.ruku_id);
            }
          }
        }
      } else if (surahChanged) {
        // Bare #/{surahId}: keep the current mode, drop explicit ruku
        setExplicitRuku(false);
      }
    };
    window.addEventListener('hashchange', handleHashChange);
    return () => window.removeEventListener('hashchange', handleHashChange);
  }, [currentSurahId, currentRukuId, selectedAyahNum, surahMeta]);

  // 5. Navigation Handlers
  const handleSelectSurah = (sId) => {
    if (sId === null) {
      setActiveView('dashboard');
    } else {
      setCurrentSurahId(sId);
      setCurrentRukuId(1);
      setSelectedAyahNum(1);
      setExplicitRuku(false);
      setActiveView('study');
    }
  };

  const handleSelectRuku = (rId) => {
    setExplicitRuku(true);
    setCurrentRukuId(rId);
    if (surahMeta?.rukus) {
      const rEntry = surahMeta.rukus.find((r) => r.ruku_id === rId);
      if (rEntry) {
        setSelectedAyahNum(rEntry.ayah_start);
      }
    }
  };

  const handleSelectAyah = (aNum) => {
    // Note: explicitRuku is intentionally left as-is here — the jumper only
    // lists ayahs of the current ruku, and flipping the flag alone would
    // re-run the ruku fetch and flash cleared data on a mode switch
    setSelectedAyahNum(aNum);
    // Switch to ayah study view if in another view
    if (studyMode !== 'ayah') {
      setStudyMode('ayah');
    }
  };

  const handlePrevAyah = () => {
    if (selectedAyahNum > (rukuData?.ayah_start || 1)) {
      setSelectedAyahNum((prev) => prev - 1);
    }
  };

  const handleNextAyah = () => {
    if (selectedAyahNum < (rukuData?.ayah_end || 64)) {
      setSelectedAyahNum((prev) => prev + 1);
    }
  };

  const handleJumpFromNote = (sId, rId, aId) => {
    setCurrentSurahId(sId);
    setCurrentRukuId(rId);
    setSelectedAyahNum(aId);
    setExplicitRuku(false);
    setActiveView('study');
    setStudyMode('ayah');
  };

  const handleNavigateToAyah = async (sId, aId) => {
    try {
      const res = await fetch(dataUrl(`${sId}/meta.json`));
      if (res.ok) {
        const meta = await res.json();
        const match = meta?.rukus?.find((r) => aId >= r.ayah_start && aId <= r.ayah_end);
        const rId = match ? match.ruku_id : 1;
        handleJumpFromNote(sId, rId, aId);
        return;
      }
    } catch {
      // fallback
    }
    handleJumpFromNote(sId, 1, aId);
  };

  useEffect(() => {
    const onOpenTopic = (e) => {
      const tid = Number(e?.detail);
      if (!isNaN(tid)) {
        setSelectedTopicId(tid);
        setActiveView('topics');
        window.scrollTo({ top: 0, behavior: 'smooth' });
      }
    };
    window.addEventListener('open-thematic-topic', onOpenTopic);
    return () => window.removeEventListener('open-thematic-topic', onOpenTopic);
  }, []);

  // Keyboard Navigation: Ctrl+K, Left/Right Arrows, Escape
  useEffect(() => {
    const handleKeyDown = (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
        e.preventDefault();
        setIsSearchOpen((prev) => !prev);
      } else if (e.key === 'Escape') {
        setIsSearchOpen(false);
        setIsSidebarOpen(false);
        setIsSettingsOpen(false);
        setIsNotesOpen(false);
        setIsAuthorOpen(false);
        setIsMethodologyOpen(false);
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, []);

  const currentSurah = surahs.find((s) => s.id === currentSurahId);
  const currentAyah = rukuData?.ayahs?.find((a) => a.ayah === selectedAyahNum);

  // Dynamic academic document title
  useEffect(() => {
    const base = 'মুফাস্সির ক্লাস নোট — তাফসীরুল জালালাইন';
    if (activeView === 'topics') {
      document.title = `বিষয়ভিত্তিক কুরআন সূচী | ${base}`;
      return;
    }
    if (activeView === 'dashboard' || !currentSurah) {
      document.title = base;
      return;
    }
    const sName = currentSurah.name_bn ? `সূরা ${currentSurah.name_bn}` : `সূরা ${currentSurah.id}`;
    if (studyMode === 'ayah' && selectedAyahNum) {
      document.title = `${sName} (${currentSurah.id}:${selectedAyahNum}) | ${base}`;
    } else if (studyMode === 'ruku' && currentRukuId) {
      document.title = `${sName} — রুকু ${currentRukuId} | ${base}`;
    } else {
      document.title = `${sName} | ${base}`;
    }
  }, [activeView, currentSurah, selectedAyahNum, currentRukuId, studyMode]);

  return (
    <div className="min-h-screen flex flex-col pb-16 md:pb-6 transition-colors">
      {/* Top Header with Auto-Hide on Scroll */}
      <Header
        surahs={surahs}
        currentSurah={currentSurah}
        currentRuku={currentRukuId}
        surahMeta={surahMeta}
        studyMode={studyMode}
        setStudyMode={setStudyMode}
        onSelectSurah={handleSelectSurah}
        onSelectRuku={handleSelectRuku}
        onOpenSidebar={() => setIsSidebarOpen(true)}
        onOpenSearch={() => setIsSearchOpen(true)}
        onOpenTopics={() => {
          setSelectedTopicId(null);
          setActiveView('topics');
          window.scrollTo({ top: 0, behavior: 'smooth' });
        }}
        onOpenSettings={() => setIsSettingsOpen(true)}
        onOpenNotes={() => setIsNotesOpen(true)}
        onOpenAuthor={() => setIsAuthorOpen(true)}
        onOpenMethodology={() => setIsMethodologyOpen(true)}
        theme={theme}
        setTheme={setTheme}
        isHidden={isHeaderHidden}
      />

      {/* Mobile 3-Tier Switcher Tabs (Front and center on phone screens) */}
      {activeView === 'study' && (
        <div className="md:hidden bg-white/95 dark:bg-gray-800/95 backdrop-blur-md border-b border-gray-200 dark:border-gray-700 px-3 py-1.5 flex items-center justify-between gap-1.5 shadow-2xs font-bengali">
          <button
            onClick={() => setStudyMode('surah')}
            className={`flex-1 py-1.5 px-1.5 rounded-xl text-xs font-bold text-center transition flex items-center justify-center gap-1 ${
              studyMode === 'surah'
                ? 'bg-emerald-600 text-white shadow-xs'
                : 'bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300'
            }`}
          >
            <span>🏛️ সূরা</span>
          </button>
          <button
            onClick={() => setStudyMode('ruku')}
            className={`flex-1 py-1.5 px-1.5 rounded-xl text-xs font-bold text-center transition flex items-center justify-center gap-1 ${
              studyMode === 'ruku' || studyMode === 'thematic'
                ? 'bg-emerald-600 text-white shadow-xs'
                : 'bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300'
            }`}
          >
            <span>📑 রুকু</span>
          </button>
          <button
            onClick={() => setStudyMode('ayah')}
            className={`flex-1 py-1.5 px-1.5 rounded-xl text-xs font-bold text-center transition flex items-center justify-center gap-1 ${
              studyMode === 'ayah' || studyMode === 'mushaf'
                ? 'bg-emerald-600 text-white shadow-xs'
                : 'bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300'
            }`}
          >
            <span>📖 আয়াত</span>
          </button>
        </div>
      )}

      {/* Horizontal Ayah Jumper Bar (When in Ayah Study or Mushaf mode) */}
      {activeView === 'study' && (studyMode === 'ayah' || studyMode === 'mushaf') && rukuData && (
        <AyahJumper
          ayahs={rukuData.ayahs}
          selectedAyah={selectedAyahNum}
          onSelectAyah={handleSelectAyah}
        />
      )}

      {/* Main Content Area: Strict 3-Tier Isolation */}
      <main className="flex-1">
        {activeView === 'topics' ? (
          <ThematicQuranView
            initialTopicId={selectedTopicId}
            onBack={() => setActiveView('study')}
            onNavigateToAyah={handleNavigateToAyah}
          />
        ) : activeView === 'dashboard' ? (
          <SurahDashboard
            surahs={surahs}
            siteMeta={siteMeta}
            onSelectSurah={handleSelectSurah}
            onOpenAuthor={() => setIsAuthorOpen(true)}
        onOpenMethodology={() => setIsMethodologyOpen(true)}
          />
        ) : loading ? (
          <div className="max-w-4xl mx-auto py-24 text-center space-y-3 font-bengali">
            <div className="w-10 h-10 border-4 border-emerald-600 border-t-transparent rounded-full animate-spin mx-auto"></div>
            <p className="text-gray-500 text-sm font-semibold">সূরা ও রুকুর প্রামাণ্য তাহকীক ডাটা লোড হচ্ছে...</p>
          </div>
        ) : studyMode === 'surah' ? (
          <SurahScopeView
            key={`surah-scope-${currentSurahId}`}
            surahMeta={surahMeta}
            surahInfo={currentSurah}
            onSelectRuku={(rId) => {
              handleSelectRuku(rId);
              setStudyMode('ruku');
            }}
            onSwitchToRukuScope={() => setStudyMode('ruku')}
            onSwitchToAyahScope={() => setStudyMode('ayah')}
          />
        ) : (studyMode === 'ruku' || studyMode === 'thematic') ? (
          <RukuScopeView
            key={`ruku-scope-${currentSurahId}-${currentRukuId}`}
            rukuData={rukuData}
            surahInfo={currentSurah}
            initialTab={initialThematicTab}
            onSelectAyah={(aNum) => {
              setSelectedAyahNum(aNum);
              setStudyMode('ayah');
            }}
            onSwitchToAyahScope={() => setStudyMode('ayah')}
          />
        ) : studyMode === 'mushaf' ? (
          <MushafView
            key={`mushaf-scope-${currentSurahId}-${currentRukuId}`}
            rukuData={rukuData}
            surahInfo={currentSurah}
            onSelectAyah={(aNum) => {
              setSelectedAyahNum(aNum);
              setStudyMode('ayah');
            }}
            arabicFontSize={arabicFontSize + 2}
            arabicLineHeight={arabicLineHeight}
          />
        ) : (
          <AyahScopeView
            key={`ayah-scope-${currentSurahId}-${currentRukuId}-${selectedAyahNum}`}
            ayah={currentAyah}
            surahInfo={currentSurah}
            rukuInfo={rukuData}
            onPrevAyah={handlePrevAyah}
            onNextAyah={handleNextAyah}
            onSelectAyah={(aNum) => setSelectedAyahNum(aNum)}
            arabicFontSize={arabicFontSize}
            bengaliFontSize={bengaliFontSize}
            arabicLineHeight={arabicLineHeight}
            splitView={splitView}
            onToggleSplitView={() => setSplitView(!splitView)}
            onSwitchToRukuScope={() => setStudyMode('ruku')}
          />
        )}
      </main>

      {/* Bottom Sticky Navigation for Mobile */}
      <BottomNav
        activeView={activeView}
        setActiveView={setActiveView}
        studyMode={studyMode}
        setStudyMode={setStudyMode}
        onOpenNotes={() => setIsNotesOpen(true)}
        onGoHome={() => setActiveView('dashboard')}
      />

      {/* Modals & Drawers */}
      <SurahSidebar
        isOpen={isSidebarOpen}
        onClose={() => setIsSidebarOpen(false)}
        surahs={surahs}
        currentSurahId={currentSurahId}
        onSelectSurah={handleSelectSurah}
      />

      <SearchModal
        isOpen={isSearchOpen}
        onClose={() => setIsSearchOpen(false)}
        onSelectAyah={handleJumpFromNote}
      />

      <SettingsModal
        isOpen={isSettingsOpen}
        onClose={() => setIsSettingsOpen(false)}
        arabicFontSize={arabicFontSize}
        setArabicFontSize={setArabicFontSize}
        bengaliFontSize={bengaliFontSize}
        setBengaliFontSize={setBengaliFontSize}
        arabicLineHeight={arabicLineHeight}
        setArabicLineHeight={setArabicLineHeight}
        theme={theme}
        setTheme={setTheme}
        splitView={splitView}
        setSplitView={setSplitView}
        quranColor={quranColor}
        setQuranColor={setQuranColor}
      />

      <NotesDrawer
        isOpen={isNotesOpen}
        onClose={() => setIsNotesOpen(false)}
        onSelectAyahFromNote={handleJumpFromNote}
      />

      <AuthorModal
        isOpen={isAuthorOpen}
        onClose={() => setIsAuthorOpen(false)}
      />

      <MethodologyModal
        isOpen={isMethodologyOpen}
        onClose={() => setIsMethodologyOpen(false)}
      />
    </div>
  );
}
