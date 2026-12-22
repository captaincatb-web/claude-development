// SBS '생활의 달인' 공식 방송정보 게시판의 "방송협조" 항목에서 서울·경기 음식점을 읽는다.
// 게시판 화면은 스크립트로 그려지므로, 그 화면이 쓰는 공개 게시판 API(JSONP)를 그대로 읽는다.
// 게시판은 회차가 계속 늘어나므로 이전 스냅숏에 새 회차만 더한다(누적).
import { htmlToText, mapLimit } from './util.mjs';

const BOARD = 'lifemaster_bd01'; // program-api/1.0/menu/lifemaster 의 '방송정보'(55736) board_code
const API = 'https://api.board.sbs.co.kr/bbs/V2.0/basic/board';
const PAGE = 15; // API가 한 번에 주는 최대 건수
export const listUrl = (offset) => `${API}/lists?board_code=${BOARD}&offset=${offset}&limit=${PAGE}&action_type=callback`;
export const detailUrl = (no) => `${API}/detail/${no}?board_code=${BOARD}&action_type=callback`;
const LIST_PAGE = 'https://programs.sbs.co.kr/culture/lifemaster/boards/55736?cmd=list&page=1';
const POST_PAGE = 'https://programs.sbs.co.kr/culture/lifemaster/board/55736?cmd=view&page=1&board_no=';

const FOOD = /국수|만두|짜장|짬뽕|탕수육|떡|빵|피자|초밥|스시|우동|냉면|쫄면|밀면|[가-힣]*면관|[가-힣]*면옥|비빔면|라면|라멘|칼국수|김밥|주먹밥|덮밥|비빔밥|볶음밥|솥밥|쌀밥|쌀수저|치킨|통닭|햄버[거그]|함박|버거|도넛|도너츠|케이크|타르트|미고렝|팟타이|불고기|오므라이스|중식|中食|중화요리|식달|김치|족발|보쌈|수육|동파육|국밥|순대|갈비|곱창|찌개|[가-힣]탕(?=\s|$|[·•&,])|전골|돈가스|카츠|카레|분식|베이커리|제과|디저트|커피|맛집|식당|식탁|요리|구이|물회|생선회|(?:^|\s)회(?=\s|$)|오마카세|타코|고로케|설기|두부|도토리|묵밥|바게트|깜빠뉴|치아바타|사워도우|스콘|크루아상|퀸아망|마카롱|꽈배기|빙수|스테이크|파스타|라자냐|뇨키|오코노미야키|베이글|샌드위치|김말이|수플레|카스텔라|테린|레베케제|두쫀쿠|반찬|계란찜|계란말이|달걀말이|가정식|다이닝|뷔페|아이스크림|셰프|백반|직장인 점심|노포 덕후|딤섬|어묵|맛의 달인|롤 달인/;
// 음식 낱말이 들어 있어도 음식점이 아닌 코너·업체
const NOT_FOOD_HEADING = /등산|운동|청소|드론|교습|염색|게임|자전거|휴양림|스토킹|급식|연필|볼펜|필기|벌초|사다리|숨 참|물병 세우기|캠핑|접기 달인|푸달|수저 세우기|장보기|공장|배달 오토바이|아르바이트생 구함/;
const NOT_FOOD_NAME = /연구소|캠핑장|홈푸드|병원|의원|문구|공장|농장|주식회사/;

export function isFood(heading, name) {
  const h = String(heading).replace(/^[\d,]+\s*회\s*/, ''); // 연말 결산의 "884회 …"에서 '회'를 음식으로 읽지 않게
  return FOOD.test(`${h} ${name}`) && !NOT_FOOD_HEADING.test(h) && !NOT_FOOD_NAME.test(name);
}

const DISH = /(?:[가-힣]{1,4} )?(?:칼국수|막국수|쌀국수|비빔국수|잔치국수|콩국수|메밀국수|국수|간짜장|짜장|짬뽕|탕수육|군만두|만두|찹쌀떡|떡볶이|라볶이|호떡|호박떡|시루떡|소금빵|식빵|단팥빵|통밀빵|깜빠뉴|치아바타|사워도우|바게트|스콘|크루아상|베이글|피자|초밥|우동|냉면|쫄면|밀면|라멘|김밥|주먹밥|덮밥|볶음밥|치킨|통닭|햄버거|함박스테이크|햄버그스테이크|스테이크|도넛|꽈배기|케이크|타르트|마카롱|빙수|파스타|뇨키|타코야[키끼]|타코|오코노미야키|오므라이스|돈가스|카레|샌드위치|족발|보쌈|수육|동파육|순대|곱창|찌개|계란찜|계란말이|달걀말이|딤섬|라자냐|팟타이|수제비|떡)/g;
// 코너 제목에 음식이 하나만 나올 때만 메뉴로 적는다(여러 가게·여러 음식이면 어느 집 메뉴인지 알 수 없음).
export function menuFrom(heading) {
  const found = [...new Set((String(heading).match(DISH) || []).map((s) => s.split(' ').at(-1)))];
  return found.length === 1 ? found : [];
}

export function parseJsonp(text) {
  const a = text.indexOf('(');
  const b = text.lastIndexOf(')');
  if (a < 0 || b < a) throw new Error('게시판 API 응답 형식이 다름');
  return JSON.parse(text.slice(a + 1, b));
}

const episodeOf = (s) => { const m = String(s || '').match(/(?:^|\[)\s*([\d,]+)\s*\]?\s*회/); return m ? Number(m[1].replace(/,/g, '')) : null; };

export function parsePost(html, { title = null, date = null } = {}) {
  const text = htmlToText(html);
  const episode = title ? episodeOf(title) : episodeOf((text.match(/\[\s*[\d,]+\s*회\s*\]/) || [])[0]);
  const posted = date ? String(date).slice(0, 10) : (text.match(/등록일\s*(\d{4}\.\d{2}\.\d{2})/) || [])[1]?.replace(/\./g, '-') || null;
  const section = text.split(/\*\s*방송\s*협조\s*\*/)[1];
  if (!section) return { episode, postedAt: posted, hasSection: false, shops: [] };
  const lines = section.split(/촬영에 협조해주신/)[0].split('\n').map((l) => l.trim()).filter(Boolean);
  const out = [];
  let heading = '';
  for (let i = 0; i < lines.length; i++) {
    const h = lines[i].match(/^\d+\s*\.\s*(.+)$/);
    if (h) { heading = h[1].trim(); continue; }
    const n = lines[i].match(/^[*※\s]*<\s*([^<>]+?)\s*>\s*$/);
    if (!n) continue;
    const addr = (lines[i + 1] || '').replace(/^경(?=서울)/, '');
    if (/^(서울|경기)/.test(addr) && /\d/.test(addr)) { out.push({ name: n[1].trim(), address: addr, heading }); i++; }
  }
  return { episode, postedAt: posted, hasSection: true, shops: out.filter((s) => isFood(s.heading, s.name)) };
}

// SBS가 같은 주소의 같은 가게를 회차마다 다르게 적은 이름
const SAME_SHOP = { 아벡제이베이커리: '아벡제이' };

export function shopKey(episode, name) {
  return `lifemaster:${episode}:${String(name).replace(/\s+/g, '')}`;
}

export default {
  id: 'lifemaster',
  minCount: 1,
  scope: '서울·경기. SBS 공식 방송정보 게시판에 방송협조 주소가 공개된 2024년 이후 회차',
  // 평소에는 최근 30건만 본다. LIFEMASTER_SINCE=2024-01-01 처럼 주면 그 날짜까지 거슬러 읽는다.
  async fetch({ fetchText, log, today, prev, env = {}, maxPages = 2 }) {
    const since = env.LIFEMASTER_SINCE || null;
    const prevRecords = prev?.records || [];
    const checked = new Map(prevRecords.map((r) => [r.badge?.boardNo, r.badge?.checkedAt || '']));
    const posts = [];
    for (let page = 0; page < (since ? 60 : maxPages); page++) {
      const list = parseJsonp(await fetchText(listUrl(page * PAGE))).list || [];
      posts.push(...list);
      if (!list.length || (since && list.at(-1).REG_DATE < since)) break;
    }
    if (!posts.length) throw new Error('게시판 목록이 비어 있음');
    // 처음 보는 게시물과, 확인한 뒤에 SBS가 고친 게시물만 연다.
    const todo = posts.filter((p) => (!since || p.REG_DATE >= since)
      && (!checked.has(String(p.NO)) || String(p.UPDATE_DATE || '').slice(0, 10) > checked.get(String(p.NO))));
    let failed = 0;
    const parsed = (await mapLimit(todo, 2, async (p) => {
      try {
        const d = parseJsonp(await fetchText(detailUrl(p.NO))).Response_Data_For_Detail || {};
        return { no: String(p.NO), ...parsePost(d.CONTENT || '', { title: d.TITLE || p.TITLE, date: d.REG_DATE || p.REG_DATE }) };
      } catch (e) { failed++; log(`lifemaster 게시물 ${p.NO} 실패: ${e.message}`); return null; }
    })).filter(Boolean);
    log(`lifemaster: 게시물 ${posts.length}건 확인, ${todo.length}건 열람, 실패 ${failed}건`);
    if (failed && failed >= todo.length / 2) throw new Error(`게시물 ${todo.length}건 중 ${failed}건을 읽지 못함`);
    if (parsed.length >= 3 && !parsed.some((d) => d.hasSection)) throw new Error("게시물에서 '방송협조' 항목을 찾지 못함(형식 변경 의심)");
    const byKey = new Map(prevRecords.map((r) => [r.sourceKey, r]));
    for (const d of parsed) {
      if (!d.episode) continue;
      for (const s of d.shops) {
        const key = shopKey(d.episode, s.name);
        const old = byKey.get(key);
        const badge = { episode: d.episode, title: s.heading, postedAt: d.postedAt, airDate: null, boardNo: d.no, sourceUrl: POST_PAGE + d.no, checkedAt: today };
        byKey.set(key, old
          ? { ...old, address: s.address, badge: { ...old.badge, checkedAt: today } }
          : { source: 'lifemaster', sourceKey: key, name: SAME_SHOP[s.name] || s.name, address: s.address, lat: null, lng: null, menu: menuFrom(s.heading), badge });
      }
    }
    return { records: [...byKey.values()], sourceUrls: [LIST_PAGE] };
  },
};
