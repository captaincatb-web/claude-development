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
const shell = (await get('https://programs.sbs.co.kr/culture/lifemaster/boards/55736?cmd=list&page=1')).text;
for (const m of shell.matchAll(/board/gi)) if (!globalThis.lastIdx || m.index - globalThis.lastIdx > 300) { globalThis.lastIdx = m.index; console.log('SHELL', shell.slice(Math.max(0, m.index - 100), m.index + 300).replace(/\s+/g, ' ')); }
const codes = new Set([...shell.matchAll(/board[_-]?code["']?\s*[:=]\s*["']([\w-]+)["']/gi)].map((m) => m[1]));
codes.add('lifemaster_info');
for (const c of codes) for (const u of [
  `https://api.board.sbs.co.kr/bbs/V2.0/basic/board/lists?board_code=${c}&offset=0&limit=5&action_type=callback`,
  `https://api.board.sbs.co.kr/bbs/V2.0/basic/board/detail/7612?board_code=${c}&action_type=callback`,
]) { try { const r = await get(u); console.log('API', u, r.status, r.type, r.text.length, r.text.slice(0, 3000)); } catch (e) { console.log('API', u, e.message); } }
