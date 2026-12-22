// 진단용(데이터 변경 없음): SBS '생활의 달인' 방송정보 게시판 공개 API의 방송협조 내용을 한 줄씩 출력한다.
import { htmlToText, mapLimit, makeFetchText } from './sources/util.mjs';
const API = 'https://api.board.sbs.co.kr/bbs/V2.0/basic/board';
const fetchText = makeFetchText();
const body = (t) => JSON.parse(t.slice(t.indexOf('(') + 1, t.lastIndexOf(')')));
const posts = [];
for (let off = 0; ; off += 15) {
  const j = body(await fetchText(`${API}/lists?board_code=lifemaster_bd01&offset=${off}&limit=15&action_type=callback`));
  posts.push(...j.list);
  if (!j.list.length || j.list.at(-1).REG_DATE < '2024-01-01') break;
}
console.log('COUNT', posts.length);
await mapLimit(posts, 3, async (p) => {
  try {
    const d = body(await fetchText(`${API}/detail/${p.NO}?board_code=lifemaster_bd01&action_type=callback`)).Response_Data_For_Detail;
    console.log('POST' + JSON.stringify({ no: p.NO, title: d.TITLE, date: d.REG_DATE, upd: d.UPDATE_DATE, text: htmlToText(d.CONTENT || '') }));
  } catch (e) { console.log('FAIL', p.NO, e.message); }
});
