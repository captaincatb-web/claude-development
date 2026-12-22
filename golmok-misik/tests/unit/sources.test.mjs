// 출처 파서: 실제 페이지 구조를 본뜬 고정 HTML로 검사
import test from 'node:test';
import assert from 'node:assert/strict';
import lifemaster, { parsePost, isFood, menuFrom } from '../../scripts/sources/lifemaster.mjs';
import { parseListing, parseDetail } from '../../scripts/sources/michelin.mjs';
import { parseAddress } from '../../lib/address.js';
import { rowsToRecords } from '../../scripts/sources/baeknyeon.mjs';
import { parseCsv, makeFetchText } from '../../scripts/sources/util.mjs';

const POST = `<div class="board_view"><h3>[1,049회] 은둔식달- 9년 연속 M슐랭 강북 최고 우동</h3>
<span>등록일</span> 2026.10.06 13:07<div class="text">
<p>&lt; 생활의 달인 1,049 회 방송 정보 &gt;</p><p>* 달인 프로필 *</p><p>1. 은둔식달 - 9 년 연속 M 슐랭 강북 최고 우동</p>
<p>* 방송협조 *</p><p>1. 은둔식달 - 9 년 연속 M 슐랭 강북 최고 우동</p><p>&lt; 교다이야 &gt;</p><p>서울특별시 마포구 성지길 39 1 층</p><p>02-2654-2645</p>
<p>2. 남대문 시장의 모든 것 3 대째 남대문 시장 덕후</p><p>&lt;남대문 한양사&gt;</p><p>서울 중구 남창동 32-1</p>
<p>3. 부산 피자 설기 달인</p><p>&lt;영도다리떡방&gt;</p><p>부산 영도구 남항동 1 가 224-1</p>
<p>촬영에 협조해주신 모든 분께 진심으로 감사드립니다 .</p></div></div>`;

test('생활의 달인 게시물: 회차·게시일·서울경기 음식점만 추출', () => {
  const d = parsePost(POST);
  assert.equal(d.episode, 1049);
  assert.equal(d.postedAt, '2026-10-06');
  assert.deepEqual(d.shops.map((s) => s.name), ['교다이야'], '덕후 코너와 부산 업체는 제외');
  assert.equal(d.shops[0].address, '서울특별시 마포구 성지길 39 1 층');
});

test('생활의 달인: 음식점 판별과 메뉴 추출', () => {
  assert.ok(isFood('꽈배기 덕후', '옥수당'));
  assert.ok(isFood('서울 바게트 BEST4', '따팡'));
  assert.ok(!isFood('884회 캠핑카 끝판왕', '라이카니트레일러'), "'884회'를 음식 '회'로 읽지 않는다");
  assert.ok(!isFood('세차장 덕후 달인', '뉴광크린텍세차'));
  assert.ok(!isFood('비빔면의 달인', '팔도비빔면 연구소'));
  assert.deepEqual(menuFrom('반지하에 숨은 내공 초밥 달인'), ['초밥']);
  assert.deepEqual(menuFrom('은둔식달 - 부천 탕수육 • 간짜장 달인'), [], '음식이 여럿이면 어느 집 메뉴인지 추정하지 않는다');
});

test('생활의 달인: 이름 앞 별표, 경서울 오타 처리', () => {
  const d = parsePost('<p>* 방송협조 *</p><p>1. 은둔식달 – 탕수육 달인</p><p>*&lt;금곡반점&gt;</p><p>경기 파주시 법원읍 술이홀로1333번길 25</p><p>2. 떡 달인</p><p>&lt;앙꼬&gt;</p><p>경서울특별시 강남구 학동로56길 32</p>', { title: '[1,059회] 은둔식달', date: '2026-12-17 10:15:16' });
  assert.equal(d.episode, 1059);
  assert.equal(d.postedAt, '2026-12-17');
  assert.deepEqual(d.shops.map((s) => [s.name, s.address]), [['금곡반점', '경기 파주시 법원읍 술이홀로1333번길 25'], ['앙꼬', '서울특별시 강남구 학동로56길 32']]);
});

test('미쉐린 목록·상세 파싱(JSON-LD 우선, 없으면 본문 좌표 링크)', () => {
  const list = parseListing('<a href="/kr/ko/seoul-capital-area/kr-seoul/restaurant/woo-lae-oak">우래옥</a><a href="/kr/ko/seoul-capital-area/kr-seoul/restaurant/mijin">미진</a><ul class="pagination"><a href="/page/2">2</a></ul>');
  assert.deepEqual(list.slugs, ['woo-lae-oak', 'mijin']);
  const ld = parseDetail('<script type="application/ld+json">{"@type":"Restaurant","name":"우래옥","address":{"streetAddress":"중구 창경궁로 62-29","addressLocality":"Seoul"},"latitude":37.56815,"longitude":126.99866,"servesCuisine":"냉면"}</script>', 'woo-lae-oak');
  assert.equal(ld.name, '우래옥');
  assert.equal(ld.lat, 37.56815);
  assert.equal(parseAddress(ld.address).key, '서울|중구|창경궁로|62-29');
  const fb = parseDetail('<title>안덕 – Seoul - 의 미쉐린 가이드 레스토랑</title><div>종로구 자하문로 17길 18, Seoul, 03035, 한국</div><a href="/kr/ko/restaurants?lat=37.5814300&amp;lon=126.9696900">가까운 레스토랑</a>', 'andeok');
  assert.equal(fb.name, '안덕');
  assert.equal(fb.address, '종로구 자하문로 17길 18, Seoul, 03035, 한국');
  assert.equal(fb.lng, 126.96969);
});

test('백년가게 공공데이터 행 → 서울·경기 음식점만, 좌표 있으면 사용', () => {
  const rows = parseCsv('﻿연번,업체명,시도,시군구,기본주소,상세주소,주요사업\n1,완산정,경기,군포시,경기도 군포시 번영로 508,,"순대국, 해장국"\n2,김옥연한복,경남,창원시,경상남도 창원시 마산합포구 문화남4길 2,,한복\n3,박성구과자점,경기,남양주시,경기 남양주시 금곡동 404-41,1층,제과\n4,평화문구,서울,종로구,서울 종로구 종로 1,,문구\n');
  const recs = rowsToRecords(rows, { today: '2026-11-24' });
  assert.deepEqual(recs.map((r) => r.name), ['완산정', '박성구과자점']);
  assert.equal(recs[0].lat, null);
  assert.deepEqual(recs[0].menu, ['순대국', '해장국']);
});

test('미쉐린 목록: 아래쪽 \'새롭게 선정된 레스토랑\' 칸은 등급 목록에 넣지 않는다', () => {
  const html = '<a href="/kr/ko/seoul-capital-area/kr-seoul/restaurant/mingles">밍글스</a><h2>새롭게 선정된 레스토랑을 찾아보세요</h2><a href="/kr/ko/seoul-capital-area/kr-seoul/restaurant/sapid">사피드</a>';
  assert.deepEqual(parseListing(html).slugs, ['mingles']);
});

const jsonp = (o) => `undefined(${JSON.stringify(o)});`;
const sbs = (list, details) => async (url) => {
  if (url.includes('/lists?')) return jsonp({ list: url.includes('offset=0&') ? list : [] });
  const no = url.match(/detail\/(\d+)/)[1];
  if (!details[no]) throw new Error('HTTP 500');
  return jsonp({ Response_Data_For_Detail: details[no] });
};
const post = (name, addr) => `<p>* 방송협조 *</p><p>1. 칼국수 달인</p><p>&lt;${name}&gt;</p><p>${addr}</p>`;

test('생활의 달인: 공개 API에서 새 회차만 더하고, SBS가 고친 게시물은 주소를 다시 읽는다', async () => {
  const old = (key, name, no) => ({ sourceKey: key, name, address: '서울 중구 옛길 1', menu: ['직접확인'], badge: { episode: 1, boardNo: no, checkedAt: '2026-12-01' } });
  const prev = { records: [old('lifemaster:1049:교다이야', '교다이야', '7568'), old('lifemaster:1048:수정집', '수정집', '7567')] };
  const list = [{ NO: 7569, TITLE: '[1,050회] a', REG_DATE: '2026-12-07 10:00:00', UPDATE_DATE: null }, { NO: 7568, TITLE: '[1,049회] b', REG_DATE: '2026-10-06 10:00:00', UPDATE_DATE: null }, { NO: 7567, TITLE: '[1,048회] c', REG_DATE: '2026-09-14 10:00:00', UPDATE_DATE: '2026-12-05 09:00:00' }];
  const fetchText = sbs(list, { 7569: { TITLE: '[1,050회] a', CONTENT: post('옛진미칼국수', '경기 광명시 오리로 932'), REG_DATE: '2026-12-07 10:00:00' }, 7567: { TITLE: '[1,048회] c', CONTENT: post('수정집', '서울 중구 새길 2') } });
  const res = await lifemaster.fetch({ fetchText, log: () => {}, today: '2026-12-08', prev });
  assert.equal(res.records.length, 3);
  const added = res.records.find((r) => r.name === '옛진미칼국수');
  assert.equal(added.badge.episode, 1050);
  assert.equal(added.badge.postedAt, '2026-12-07');
  const fixed = res.records.find((r) => r.name === '수정집');
  assert.equal(fixed.address, '서울 중구 새길 2');
  assert.deepEqual(fixed.menu, ['직접확인']);
  assert.equal(res.records.find((r) => r.name === '교다이야').badge.checkedAt, '2026-12-01');
});

test('생활의 달인: 목록이 비거나, 열리지 않거나, 형식이 바뀌면 조용히 넘기지 않고 실패로 알린다', async () => {
  const run = (fetchText) => lifemaster.fetch({ fetchText, log: () => {}, today: '2026-12-08', prev: { records: [] } });
  const list = [1, 2, 3].map((n) => ({ NO: n, TITLE: `[${n}회] x`, REG_DATE: '2026-12-01' }));
  await assert.rejects(run(sbs([], {})), /비어 있음/);
  await assert.rejects(run(sbs(list, {})), /읽지 못함/);
  await assert.rejects(run(sbs(list, Object.fromEntries(list.map((p) => [p.NO, { TITLE: p.TITLE, CONTENT: '<p>본문</p>' }])))), /방송협조/);
  await assert.rejects(run(async () => '<html>점검 중</html>'), /형식/);
});

test('빈 202 응답(사이트의 자동 접근 차단)은 성공으로 보지 않고 재시도하지도 않는다', async () => {
  const real = globalThis.fetch;
  let calls = 0;
  globalThis.fetch = async () => { calls++; return new Response('', { status: 202 }); };
  try { await assert.rejects(makeFetchText()('https://example.com'), /자동 접근/); } finally { globalThis.fetch = real; }
  assert.equal(calls, 1);
});

test('AVPN: 회원 목록에서 한국 매장만, 회원 페이지에서 등록일·영문 주소 추출', async () => {
  const { parseKoreaMembers, parseMemberPage } = await import('../../scripts/sources/avpn.mjs');
  const list = `<table><tr><td>386</td><td><a href="https://pizzanapoletana.org/en/associati/332-pizzeria_volare"><strong>Pizzeria Volare</strong></a></td><td>Seoul</td><td></td><td></td><td>Corea del Sud</td><td>Asia</td></tr>
  <tr><td>375</td><td><a href="https://pizzanapoletana.org/en/associati/318-pizzeria_pilaw"><strong>Pizzeria Pilaw</strong></a></td><td>Miyazaki</td><td></td><td></td><td>Giappone</td><td>Asia</td></tr></table>`;
  assert.deepEqual(parseKoreaMembers(list).map((m) => [m.memberNo, m.name, m.slug]), [[386, 'Pizzeria Volare', '332-pizzeria_volare']]);
  const page = '<h4>Member number: 1272</h4><h4>Member since: 09/07/2026</h4><h4>contact details</h4><p>33, Gwangnaru-ro 4ga-gil, Seongdong-gu, Seoul, Republic of Korea,<br>04792 Seoul (SEONG SU) / Corea del Sud</p>';
  const d = parseMemberPage(page);
  assert.equal(d.memberSince, '2026-09-07');
  assert.match(d.addressEn, /Gwangnaru-ro 4ga-gil/);
});

test('AVPN: 이미 한글 주소가 있는 회원은 이전 자료 유지, 목록에서 빠진 회원은 제외', async () => {
  const { default: avpn } = await import('../../scripts/sources/avpn.mjs');
  const prev = { records: [
    { source: 'avpn', sourceKey: 'avpn:386', name: '볼라레', address: '서울 서초구 반포동 107-2', menu: [], badge: { memberNo: 386, sourceUrl: 'https://x', checkedAt: '2026-12-01' } },
    { source: 'avpn', sourceKey: 'avpn:999', name: '폐업', address: '서울 중구 명동길 1', menu: [], badge: { memberNo: 999, sourceUrl: 'https://x', checkedAt: '2026-12-01' } },
  ] };
  const list = '<tr><td>386</td><td><a href="/en/associati/332-pizzeria_volare"><strong>Pizzeria Volare</strong></a></td><td>Seoul</td><td>Corea del Sud</td></tr>';
  const res = await avpn.fetch({ fetchText: async () => list, log: () => {}, today: '2026-12-29', prev });
  assert.deepEqual(res.records.map((r) => r.name), ['볼라레']);
  assert.equal(res.records[0].address, '서울 서초구 반포동 107-2');
  assert.equal(res.records[0].badge.checkedAt, '2026-12-29');
});

test('주소: 도로명과 건물번호가 붙어 있거나 마침표가 붙어도 읽는다', () => {
  assert.equal(parseAddress('서울시 광진구 군자동 동일로304 1층').key, '서울|광진구|동일로|304');
  assert.equal(parseAddress('서울 성북구 한천로76길22').key, '서울|성북구|한천로76길|22');
  assert.equal(parseAddress('경기 부천시 오정구 석천로 397. 203동 지하1층').key, '경기|부천시|오정구|석천로|397');
  assert.equal(parseAddress('경기 부천시 원미구 석천로178 번길 27').key, '경기|부천시|원미구|석천로178번길|27');
  assert.equal(parseAddress('서울 중구 을지로4가 174').key, '서울|중구|을지로4가|174');
});

test('미쉐린: 마지막 쪽에서 멈추고, 상세를 못 읽은 곳은 이전 기록을 유지한다', async () => {
  const { default: michelin } = await import('../../scripts/sources/michelin.mjs');
  const a = (n) => `<a href="/kr/ko/seoul-capital-area/kr-seoul/restaurant/s${n}">x</a>`;
  const nav = '<ul class="pagination"><a href="/x/page/1">1</a><a href="/x/page/2">2</a></ul>';
  const fetchText = async (url) => {
    const d = url.match(/\/restaurant\/s(\d+)$/);
    if (d) {
      if (d[1] === '12') throw new Error('HTTP 503');
      return `<script type="application/ld+json">{"@type":"Restaurant","name":"식당${d[1]}","address":{"streetAddress":"중구 창경궁로 ${d[1]}","addressLocality":"Seoul"}}</script>`;
    }
    if (url.includes('bib-gourmand')) {
      if (url.endsWith('/page/2')) return a(12) + nav;
      if (url.includes('/page/')) throw new Error(`HTTP 404 ${url}`);
      return [5, 6, 7, 8, 9, 10, 11].map(a).join('') + nav;
    }
    return a(['3-stars', '2-stars', '1-star', 'the-plate'].findIndex((k) => url.includes(k)) + 1);
  };
  const prev = { records: [{ sourceKey: 'michelin:s12', name: '이전기록', badge: { distinction: 'bib', year: 2026 } }] };
  const res = await michelin.fetch({ fetchText, log: () => {}, today: '2026-12-22', prev });
  assert.equal(res.records.length, 12);
  assert.ok(res.records.some((r) => r.name === '이전기록'));
  const english = async (url) => (await fetchText(url)).replace(/중구 창경궁로 (\d+)/, '$1, Changgyeonggung-ro, Jung-gu');
  await assert.rejects(michelin.fetch({ fetchText: english, log: () => {}, today: '2026-12-22', prev }), /주소 표기를 읽지 못함/);
  await assert.rejects(michelin.fetch({ fetchText: async () => '<html></html>', log: () => {}, today: '2026-12-22', prev }), /찾지 못함/);
});
