// 미쉐린 가이드 공식 사이트(서울 셀렉션)에서 스타·빕 구르망 레스토랑을 읽는다.
// 미쉐린 가이드 한국판은 서울·부산만 다루므로 경기도는 수록 대상이 아니다.
import { decodeEntities, mapLimit } from './util.mjs';
import { parseAddress } from '../../lib/address.js';

const BASE = 'https://guide.michelin.com/kr/ko/seoul-capital-area/kr-seoul/restaurants';
const LISTS = { '3star': '3-stars-michelin', '2star': '2-stars-michelin', '1star': '1-star-michelin', bib: 'bib-gourmand', selected: 'the-plate-michelin' };
const RANK = { '3star': 0, '2star': 1, '1star': 2, bib: 3, selected: 4 };

// 목록 본문만 읽는다. 페이지 아래의 '새롭게 선정된 레스토랑'·'가장 가까운 레스토랑' 칸은 등급과 무관하다.
export function parseListing(html, page = 1) {
  const cut = html.search(/새롭게 선정된 레스토랑|가장 가까운 레스토랑을 찾아보세요|Discover the newly added|Discover the nearest/);
  if (cut > 0) html = html.slice(0, cut);
  const slugs = new Set();
  for (const m of html.matchAll(/\/kr\/ko\/seoul-capital-area\/kr-seoul\/restaurant\/([a-z0-9-]+)/g)) slugs.add(m[1]);
  // 마지막 쪽에도 앞쪽 번호 링크가 있으므로 '바로 다음 쪽' 링크가 있을 때만 넘어간다.
  const hasNext = new RegExp(`/page/${page + 1}(?!\\d)`).test(html);
  return { slugs: [...slugs], hasNext };
}

export function parseDetail(html, slug) {
  let name = null, address = null, lat = null, lng = null, cuisine = null;
  for (const m of html.matchAll(/<script[^>]*application\/ld\+json[^>]*>([\s\S]*?)<\/script>/gi)) {
    try {
      const j = JSON.parse(m[1]);
      const arr = Array.isArray(j) ? j : [j];
      for (const o of arr) {
        if (/Restaurant/i.test(o['@type'] || '')) {
          name = name || o.name;
          const a = o.address || {};
          // 저장된 자료와 같은 표기로 만든다: "중구 퇴계로48길 17, Seoul, 04619, 한국"
          address = address || (a.streetAddress ? [a.streetAddress.replace(/,?\s*Seoul\b.*$/i, ''), 'Seoul', a.postalCode, '한국'].filter(Boolean).join(', ') : null);
          if (o.streetAddress) address = address || o.streetAddress;
          lat = lat ?? (Number(o.latitude ?? o.geo?.latitude) || null);
          lng = lng ?? (Number(o.longitude ?? o.geo?.longitude) || null);
          cuisine = cuisine || (Array.isArray(o.servesCuisine) ? o.servesCuisine.join(', ') : o.servesCuisine) || null;
        }
      }
    } catch { /* JSON-LD가 깨져 있으면 아래 정규식으로 대체 */ }
  }
  const text = decodeEntities(html.replace(/<[^>]+>/g, '\n'));
  if (!name) name = (text.match(/\n\s*([^\n]+?)\s*–\s*Seoul/) || [])[1] || null;
  if (!address) address = (text.match(/\n\s*([^\n]*?,\s*Seoul,\s*\d{5},\s*한국)/) || [])[1] || null;
  if (lat == null || lng == null) {
    const ll = html.match(/restaurants\?lat=([\d.]+)&(?:amp;)?lon=([\d.]+)/);
    if (ll) { lat = Number(ll[1]); lng = Number(ll[2]); }
  }
  return { slug, name: name && decodeEntities(name).trim(), address: address && address.trim(), lat, lng, cuisine };
}

export default {
  id: 'michelin',
  minCount: 60,
  scope: '서울(미쉐린 가이드 서울 & 부산). 경기도는 미쉐린 가이드 발간 지역이 아님',
  async fetch({ fetchText, log, today, prev, env = {} }) {
    // 서울 에디션은 매년 2~3월 발표. 등급이 그대로면 이전 연도를 유지하고, 새로 바뀐 경우만 에디션 연도를 쓴다.
    const prevByKey = new Map((prev?.records || []).map((r) => [r.sourceKey, r]));
    const y = Number(today.slice(0, 4));
    const edition = Number(env.MICHELIN_EDITION) || (Number(today.slice(5, 7)) >= 3 ? y : y - 1);
    const distinctionOf = new Map();
    for (const [dist, path] of Object.entries(LISTS)) {
      for (let page = 1; page <= 6; page++) {
        const url = `${BASE}/${path}${page > 1 ? `/page/${page}` : ''}`;
        const html = await fetchText(url);
        const { slugs, hasNext } = parseListing(html, page);
        if (page === 1 && !slugs.length) throw new Error(`${dist} 목록에서 식당을 찾지 못함`);
        for (const s of slugs) if (!distinctionOf.has(s) || RANK[dist] < RANK[distinctionOf.get(s)]) distinctionOf.set(s, dist);
        log(`michelin ${dist} p${page}: ${slugs.length}`);
        if (!hasNext || !slugs.length) break;
      }
    }
    const slugs = [...distinctionOf.keys()];
    const details = await mapLimit(slugs, 3, async (slug) => {
      try {
        return parseDetail(await fetchText(`${BASE.replace('/restaurants', '')}/restaurant/${slug}`), slug);
      } catch (e) {
        log(`michelin detail 실패 ${slug}: ${e.message}`);
        return null;
      }
    });
    const good = details.filter((d) => d && d.name && d.address);
    if (good.length < slugs.length * 0.9) throw new Error(`상세 페이지 응답 부족 ${good.length}/${slugs.length}`);
    // 주소 표기가 바뀌었으면 미쉐린만 이전 자료로 두고, 다른 출처 갱신은 막지 않는다.
    const keyOf = (addr) => parseAddress(addr)?.key || null;
    const unread = good.filter((d) => !keyOf(d.address));
    if (unread.length > good.length * 0.1) throw new Error(`주소 표기를 읽지 못함 ${unread.length}/${good.length} (예: ${unread[0].address})`);
    const known = good.filter((d) => prevByKey.has(`michelin:${d.slug}`));
    const moved = known.filter((d) => keyOf(d.address) !== keyOf(prevByKey.get(`michelin:${d.slug}`).address));
    if (known.length >= 20 && moved.length > known.length * 0.2) throw new Error(`주소가 한꺼번에 바뀜 ${moved.length}/${known.length} (표기 변경 의심, 예: ${moved[0].address})`);
    // 목록에는 있는데 상세만 못 읽은 곳은 빠뜨리지 않고 이전 기록을 유지한다.
    const read = new Set(good.map((d) => d.slug));
    const kept = slugs.filter((x) => !read.has(x) && prevByKey.has(`michelin:${x}`)).map((x) => prevByKey.get(`michelin:${x}`));
    const records = good
      .map((d) => ({
        source: 'michelin',
        sourceKey: `michelin:${d.slug}`,
        name: d.name,
        address: d.address,
        lat: d.lat,
        lng: d.lng,
        coordSource: d.lat != null ? 'michelin' : null,
        menu: d.cuisine ? d.cuisine.split(/,\s*/) : [],
        badge: { distinction: distinctionOf.get(d.slug), year: prevByKey.get(`michelin:${d.slug}`)?.badge?.distinction === distinctionOf.get(d.slug) ? prevByKey.get(`michelin:${d.slug}`).badge.year : edition, sourceUrl: `${BASE.replace('/restaurants', '')}/restaurant/${d.slug}`, checkedAt: today },
      }));
    return { records: [...records, ...kept], sourceUrls: Object.values(LISTS).map((p) => `${BASE}/${p}`) };
  },
};
