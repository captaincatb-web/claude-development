// 외부 큐레이션 맛집 지도(개인이 만든 네이버지도 저장 목록).
// 목록 내용은 로그인한 네이버 사용자만 볼 수 있어 데이터로 가져오지 않고, 지역별 바로가기로만 연결한다.
export const CURATED = {
  id: 'josunclass',
  name: '조선팔도맛집지도',
  owner: 'josunclass',
  home: 'https://litt.ly/josunclass_map',
  publicList: 'https://naver.me/FWT5eAul',
  regions: {
    서울: 'https://litt.ly/josunclass_map',
    경기: 'https://naver.me/xxo1AfsZ',
    '서울 강남구': 'https://naver.me/GctQNDXb',
    '서울 강동구': 'https://naver.me/FDGjjfwu',
    '서울 강북구': 'https://naver.me/xF2Tizj2',
    '서울 강서구': 'https://naver.me/Fx2ZXVk7',
  },
};

// 지금 고른 지역에 맞는 링크. 구 단위 링크가 없으면 시·도 링크, 지역을 안 골랐으면 공개 리스트.
export function curatedLink(sido, sigungu) {
  const r = CURATED.regions;
  if (sido && sigungu && r[`${sido} ${sigungu}`]) return { url: r[`${sido} ${sigungu}`], label: `${sigungu} 맛집` };
  if (sido === '경기') return { url: r.경기, label: '경기 맛집' };
  if (sido === '서울') return { url: r.서울, label: '서울 구별 맛집' };
  return { url: CURATED.publicList, label: '공개 리스트' };
}
