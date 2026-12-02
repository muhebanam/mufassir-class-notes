const RAW_BASE = (import.meta.env.VITE_DATA_BASE_URL || '').replace(/\/+$/, '');

/**
 * Resolve data JSON URLs.
 * - Local dev & GitHub Pages: serves from `${BASE_URL}data/...`
 * - Lightweight Vercel builds (`VITE_DATA_BASE_URL` set): loads from external CDN/GitHub Raw,
 *   keeping each Vercel deployment under ~3 MB instead of 160+ MB.
 */
export function dataUrl(relPath) {
  const clean = String(relPath).replace(/^\/+/, '');
  return RAW_BASE ? `${RAW_BASE}/${clean}` : `${import.meta.env.BASE_URL}data/${clean}`;
}
