// 진단용: 출처 사이트가 이 실행 환경에 어떤 응답을 주는지 기록한다(본문 일부만).
const UA = 'golmok-misik-updater/1.0 (+weekly data check)';
const urls = process.argv.slice(2);
for (const url of urls) {
  try {
    const res = await fetch(url, { headers: { 'user-agent': UA, 'accept-language': 'ko-KR,ko;q=0.9' }, redirect: 'follow' });
    const t = await res.text();
    const title = (t.match(/<title[^>]*>([\s\S]*?)<\/title>/i) || [])[1]?.trim();
    const scripts = [...t.matchAll(/<script[^>]+src=["']([^"']+)["']/gi)].map((m) => m[1]).slice(0, 15);
    const apis = [...new Set([...t.matchAll(/https?:\/\/[a-z0-9.-]*(?:api|apis)[a-z0-9.-]*\.[a-z]+[^"'\s<>)]*/gi)].map((m) => m[0]))].slice(0, 15);
    console.log(JSON.stringify({ url, status: res.status, finalUrl: res.url, type: res.headers.get('content-type'), server: res.headers.get('server'), len: t.length, title,
      restaurantLinks: (t.match(/\/restaurant\/[a-z0-9-]+/g) || []).length, hasBangsong: t.includes('방송협조'), boardNo: (t.match(/board_no=\d+/g) || []).length,
      scripts, apis, head: t.slice(0, 400).replace(/\s+/g, ' ') }, null, 1));
  } catch (e) {
    console.log(JSON.stringify({ url, error: e.message }));
  }
}

// SBS 게시판: 껍데기 페이지의 게시판 설정과 공개 API 응답 확인
const get = async (u) => { const r = await fetch(u, { headers: { 'user-agent': UA, 'accept-language': 'ko-KR,ko;q=0.9' } }); return { status: r.status, type: r.headers.get('content-type'), text: await r.text() }; };
const codes = new Set();
for (const u of ['1.0/menu/lifemaster', '2.0/menu/lifemaster', '1.0/program/lifemaster', '2.0/program/lifemaster', '2.0/main/lifemaster', '1.0/main/lifemaster'].flatMap((x) => [`https://static.apis.sbs.co.kr/program-api/${x}?platform=mobile`])) {
  try {
    const r = await get(u);
    const i = r.text.indexOf('55736');
    console.log('MENU', u, r.status, r.text.length, i < 0 ? r.text.slice(0, 200) : r.text.slice(Math.max(0, i - 500), i + 700));
    for (const m of r.text.matchAll(/"board_code"\s*:\s*"([\w-]+)"/g)) codes.add(m[1]);
  } catch (e) { console.log('MENU', u, e.message); }
}
console.log('API codes', [...codes].join(','));
for (const c of codes) {
  const r = await get(`https://api.board.sbs.co.kr/bbs/V2.0/basic/board/lists?board_code=${c}&offset=0&limit=3&action_type=callback`);
  console.log('API list', c, r.status, r.text.length, r.text.slice(0, 1800));
  const d = await get(`https://api.board.sbs.co.kr/bbs/V2.0/basic/board/detail/7612?board_code=${c}&action_type=callback`);
  if (d.text.length > 200) console.log('API detail', c, d.status, d.text.length, d.text.slice(0, 9000));
}
