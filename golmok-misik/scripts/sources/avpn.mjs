// 나폴리피자협회(AVPN, Associazione Verace Pizza Napoletana) 공식 회원 목록에서 한국 매장을 확인한다.
// 협회 페이지 주소는 영문이라, 이미 한글 주소로 옮겨 둔 회원은 이전 스냅숏의 주소를 그대로 쓰고
// 새로 생긴 한국 회원은 영문 주소로 넣어 '주소 해석 불가'로 갱신 보고서에 올린다(사람이 한글 주소를 채움).
import { decodeEntities, mapLimit } from './util.mjs';

const LIST = 'https://www.pizzanapoletana.org/en/associati';
const BASE = 'https://www.pizzanapoletana.org/en/associati/';

export function parseKoreaMembers(html) {
  const out = [];
  const re = /<tr[^>]*>([\s\S]*?)<\/tr>/gi;
  for (const m of html.matchAll(re)) {
    const row = m[1];
    if (!/Corea del Sud/.test(row)) continue;
    const no = (row.match(/>\s*(\d{2,5})\s*</) || [])[1];
    const link = row.match(/associati\/([0-9]+-[^"'?#]+)["']/);
    const name = (row.match(/<strong>([^<]+)<\/strong>/) || [])[1];
    const cells = [...row.matchAll(/<td[^>]*>([\s\S]*?)<\/td>/gi)].map((c) => decodeEntities(c[1].replace(/<[^>]+>/g, '')).trim());
    if (no && link) out.push({ memberNo: Number(no), slug: link[1], name: decodeEntities(name || cells[1] || ''), city: cells[2] || '', province: cells[3] || '' });
  }
  return out;
}

export function parseMemberPage(html) {
  const text = decodeEntities(html.replace(/<br\s*\/?>/gi, '\n').replace(/<[^>]+>/g, '\n'));
  const since = text.match(/Member since:\s*(\d{2})\/(\d{2})\/(\d{4})/);
  const addr = text.match(/contact details\s*\n[\s\S]*?\n\s*([^\n]*\d[^\n]*)\n\s*([^\n]*Corea del Sud)/);
  return { memberSince: since ? `${since[3]}-${since[1]}-${since[2]}` : null, addressEn: addr ? `${addr[1].trim()} ${addr[2].trim()}` : null };
}

export default {
  id: 'avpn',
  minCount: 5,
  scope: '서울·경기 AVPN 인증 피자집(협회 공식 회원 목록)',
  async fetch({ fetchText, log, today, prev }) {
    const members = parseKoreaMembers(await fetchText(LIST));
    if (!members.length) throw new Error('협회 회원 목록에서 한국 매장을 찾지 못함');
    const prevByNo = new Map((prev?.records || []).map((r) => [r.badge?.memberNo, r]));
    const records = [];
    const fresh = members.filter((m) => !prevByNo.has(m.memberNo));
    const details = await mapLimit(fresh, 2, async (m) => {
      try { return { m, d: parseMemberPage(await fetchText(BASE + m.slug)) }; } catch (e) { log(`avpn ${m.memberNo} 실패: ${e.message}`); return { m, d: {} }; }
    });
    for (const m of members) {
      const p = prevByNo.get(m.memberNo);
      if (p) { records.push({ ...p, badge: { ...p.badge, checkedAt: today } }); continue; }
      const d = details.find((x) => x.m.memberNo === m.memberNo)?.d || {};
      // 서울·경기 회원만(도시명으로 1차 판단), 주소는 영문 그대로 → 병합 단계에서 '주소 해석 불가'로 보고됨
      if (!/seoul|seul|goyang|suwon|seongnam|yongin|bucheon|ansan|anyang|hwaseong|paju|gimpo|gyeonggi/i.test(`${m.city} ${m.province} ${d.addressEn || ''}`)) continue;
      records.push({
        source: 'avpn', sourceKey: `avpn:${m.memberNo}`, name: m.name, address: d.addressEn || m.city, lat: null, lng: null, menu: ['나폴리 피자'],
        badge: { memberNo: m.memberNo, memberSince: d.memberSince, year: d.memberSince ? Number(d.memberSince.slice(0, 4)) : null, registeredName: m.name, sourceUrl: BASE + m.slug, checkedAt: today, note: '새 회원: 한글 주소 확인 필요' },
      });
    }
    log(`avpn: 한국 회원 ${members.length}곳, 서울·경기 ${records.length}곳(새 회원 ${fresh.length})`);
    return { records, sourceUrls: [LIST] };
  },
};
