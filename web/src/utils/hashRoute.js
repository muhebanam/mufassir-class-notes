// Hash-route helpers: the URL hash is the single source of truth for navigation.
//
// Formats (legacy-compatible):
//   #/                   -> dashboard
//   #/topics             -> topics view
//   #/{surahId}/{ayah}   -> study, ayah mode   (e.g. #/24/35)
//   #/{surahId}/ruku-{n} -> study, ruku mode   (e.g. #/24/ruku-6)
//   #/{surahId}          -> study, current mode kept

export function parseHash(rawHash) {
  const hash = (rawHash || '').replace(/^#/, '').split('?')[0];
  // Empty hash (fresh visit without a deep link) → null: the app falls back to
  // its default study view instead of forcing the dashboard
  if (!hash) return null;
  if (hash === '/') return { view: 'dashboard' };
  const parts = hash.split('/').filter(Boolean);
  if (parts.length === 1 && parts[0] === 'topics') return { view: 'topics' };
  if (parts.length < 1 || parts.length > 2) return null;
  const surahId = parseInt(parts[0], 10);
  if (isNaN(surahId) || surahId < 24 || surahId > 114) return null;
  if (parts.length === 1) return { view: 'study', surahId };
  const seg = parts[1];
  if (seg.startsWith('ruku-')) {
    const rukuId = parseInt(seg.slice(5), 10);
    if (isNaN(rukuId) || rukuId < 1) return null;
    return { view: 'study', surahId, mode: 'ruku', rukuId };
  }
  const ayahNum = parseInt(seg, 10);
  if (isNaN(ayahNum) || ayahNum < 1) return null;
  return { view: 'study', surahId, mode: 'ayah', ayahNum };
}

export function buildHash({ view, surahId, rukuId, ayahNum, mode }) {
  if (view === 'dashboard') return '#/';
  if (view === 'topics') return '#/topics';
  if (mode === 'ruku') return `#/${surahId}/ruku-${rukuId}`;
  return `#/${surahId}/${ayahNum}`;
}
