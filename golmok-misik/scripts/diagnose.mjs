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
