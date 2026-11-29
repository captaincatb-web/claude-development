import { GUIDES, badgeText } from './guides.js';

function norm(s) {
  return String(s || '').toLowerCase().replace(/\s+/g, '');
}

export function haystack(r) {
  return norm([
    r.name, r.branch, ...(r.menu || []), r.sido, r.sigungu, r.gu, r.dong, r.roadAddress, r.jibunAddress,
    ...(r.badges || []).map((b) => GUIDES[b.guide]?.label),
    ...(r.badges || []).map((b) => badgeText(b)),
  ].filter(Boolean).join(' '));
}

// filters: { sido, sigungu, q, guides: Set|[], favoritesOnly, favorites: Set }
// 가이드는 여러 개 고르면 "하나라도 해당"(OR)으로 거른다.
export function filterRestaurants(list, f = {}) {
  const guides = new Set(f.guides || []);
  const terms = String(f.q || '').trim().split(/\s+/).filter(Boolean).map(norm);
  return list.filter((r) => {
    if (f.sido && r.sido !== f.sido) return false;
    if (f.sigungu && r.sigungu !== f.sigungu) return false;
    if (guides.size && !(r.badges || []).some((b) => guides.has(b.guide))) return false;
    if (f.favoritesOnly && !f.favorites?.has(r.id)) return false;
    if (terms.length) {
      const h = r._hay || haystack(r);
      if (!terms.every((t) => h.includes(t))) return false;
    }
    return true;
  });
}

const DIST_RANK = { '3star': 50, '2star': 40, '1star': 30, bib: 20, selected: 10 };

// mode: 'rank'(배지 수·등급) | 'name' | 'distance'(origin 필요)
export function sortRestaurants(list, mode = 'rank', origin = null) {
  const byName = (a, b) => a.name.localeCompare(b.name, 'ko');
  if (mode === 'name') return [...list].sort(byName);
  if (mode === 'distance' && origin) {
    const d = (r) => (r.lat == null ? Infinity : (r.lat - origin.lat) ** 2 + ((r.lng - origin.lng) * Math.cos((origin.lat * Math.PI) / 180)) ** 2);
    return [...list].sort((a, b) => d(a) - d(b) || byName(a, b));
  }
  const rank = (r) => -(new Set((r.badges || []).map((b) => b.guide)).size * 100 + Math.max(0, ...(r.badges || []).map((b) => DIST_RANK[b.distinction] || 0)) + (r.lat != null ? 1 : 0));
  return [...list].sort((a, b) => rank(a) - rank(b) || byName(a, b));
}

export function inBounds(r, b) {
  return r.lat != null && r.lat >= b[0] && r.lat <= b[2] && r.lng >= b[1] && r.lng <= b[3];
}
