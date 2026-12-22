# 골목미식 — Claude 작업 정리 (다른 버전과 합치기용)

- 배포: https://captaincatb-web.github.io/claude-development/
- 코드: https://github.com/captaincatb-web/claude-development/tree/claude/golmok-misik-webapp-kbrk4v/golmok-misik
- 기준일: 2026-12-22 · 빌드 도구 없는 정적 웹앱 + Node.js(20+) 갱신 스크립트, 외부 의존성 없음(Leaflet만 vendor/에 포함)

## 1. 한눈에

| 항목 | 내용 |
|---|---|
| 수록 | 531곳 (지도 핀 180곳, 좌표 없음 351곳, 출처에서 빠져 보관 중 2곳) |
| 미쉐린 | 서울 184곳 = 스타 41(3★1·2★10·1★30) + 빕 구르망 51 + 선정 92. 2026-11-29 공식 목록 기준 |
| 생활의 달인 | 서울·경기 339곳 (917~1060회, 2024년 이후 방송, SBS 공식 게시판 '방송협조' 주소) |
| 백년가게 | 4곳 (누리집·발표에서 직접 확인). 전체 1,511건은 공공데이터 키/CSV 필요 |
| 블루리본 | 0곳 (공개 API 없음, 이용 권한 필요) |
| 나폴리피자협회(AVPN) | 서울·경기 10곳 (볼라레·베라·빠넬로·마리오네·포폴로피자·핏제리아 오·480 그라디·오스테리아 소띠·엘리스 리틀 이태리·이짜). 협회 공식 회원 페이지 기준, 국내 16곳 중 인천·지방 6곳은 범위 밖 |
| 여러 가이드 겹침 | 용금옥(미쉐린+백년가게, 통인동 지점), 교다이야·띤꾸이·사루카메·니시무라멘·서교난면방(미쉐린+생활의 달인) |
| 테스트 | 단위 53개 + 브라우저(Playwright) 11개, 모두 통과 |

## 2. 화면 기능

- 데스크톱: 왼쪽 목록 / 오른쪽 지도. 모바일: 검색·필터 → 지도 → 목록 세로 배치, 상세는 하단 시트
- 서울·경기 → 시·군·구 선택, 상호·메뉴·동네·주소·등급·회차 검색(예: `3스타`, `1049회`)
- 가이드 필터 다중 선택(OR), 즐겨찾기 필터, 칩마다 건수
- 정렬: 추천순(가이드 종류 수·등급) / 가까운 순(내 위치 또는 지도 가운데) / 이름순
- `지도 범위만`(현재 지도 영역 안 식당만 목록), `내 위치` 버튼
- 카드 ↔ 핀 연동, 축소 시 숫자 묶음(자체 격자 클러스터링 — 네이버·Leaflet 공통)
- 상세: 상호, 배지, 메뉴, 주소(복사 버튼), 지번, 이전 주소, 가이드별 출처 링크·확인일·방송일, **네이버지도에서 보기**
- 공유 링크 `#r-<ID>`로 식당 바로 열기(뒤로 가기·합쳐진 옛 ID도 처리)
- 좌표 없는 곳은 핀 없이 `위치 미확인` 표시 + 네이버지도 검색 링크(좌표 추정 안 함)
- `자료 현황` 창: 가이드별 수록 건수(서울/경기/지도 표시), 자료 기준일, 상태(정상/조회 실패·이전 자료 유지/권한 필요), 미확보 범위, 검토 대기 목록
- `함께 보기`: 조선팔도맛집지도(josunclass님 네이버지도 공개 리스트)로 지역별 바로가기. 로그인해야 장소가 보여 데이터로 합치지 않음
- 라이트/다크 테마

## 3. 지도

- 네이버 지도 JS API v3: `https://oapi.map.naver.com/openapi/v3/maps.js?ncpKeyId=<Client ID>`
  - Client ID는 `config.js` 또는 저장소 변수 `NAVER_MAPS_CLIENT_ID`(배포 시 주입), 시험용 `?ncpKeyId=`
  - 인증 실패(`navermap_authFailure`)·로드 실패 시 자동으로 Leaflet 기본 지도로 전환
- 기본 지도: OpenStreetMap 타일 + 그 아래에 자체 벡터 지도(행정구역 경계 통계청 2018, 한강·주요 도로 Natural Earth). 타일이 막혀도 지도 형태가 보임. `config.js`의 `tiles:false`면 벡터만

## 4. 데이터 구조 (`data/restaurants.json`)

```json
{
  "version": 1,
  "restaurants": [{
    "id": "gm-1a2b3c4d",
    "name": "용금옥", "branch": null, "menu": ["추어탕"],
    "sido": "서울", "sigungu": "종로구", "gu": null, "dong": "통인동",
    "roadAddress": "서울 종로구 자하문로 41-2", "jibunAddress": null,
    "entityKey": "용금옥@서울|종로구|자하문로|41-2",
    "lat": 37.57972, "lng": 126.97088, "coordSource": "michelin",
    "badges": [
      {"guide": "michelin", "sourceKey": "michelin:yonggeumok", "distinction": "bib", "year": 2026,
       "sourceUrl": "https://guide.michelin.com/...", "checkedAt": "2026-11-29", "pageCheckedAt": "2026-11-21"},
      {"guide": "baeknyeon", "sourceKey": "baeknyeon:manual:용금옥", "year": 2022,
       "sourceUrl": "...", "checkedAt": "2026-11-24", "note": "...", "evidenceUrls": ["..."]}
    ],
    "firstSeen": "2026-11-24", "addressHistory": [{"address": "...", "until": "..."}]
  }],
  "retired": [{"id": "...", "name": "...", "lastBadges": [], "retiredAt": "2026-11-29"}],
  "idAliases": {"옛ID": "새ID"}
}
```

- 배지 종류: `michelin`(distinction `3star|2star|1star|bib|selected`), `lifemaster`(episode, title, airDate, postedAt, boardNo), `baeknyeon`(year), `bluer`(ribbons, year)
- `data/sources/<출처>.json`: 출처별 원본 스냅숏(정규화 레코드), `data/meta.json`: 자료 현황, `data/address-aliases.json`: 지번→도로명 확인 대응표

## 5. 핵심 규칙 (합칠 때 꼭 지킬 것)

1. **같은 지점 판단** = 상호(지점명 제외 정규화) + 주소 키(`시도|시군구|일반구|도로명|건물번호`)가 모두 같을 때만 병합
   - `인사동 10길`=`인사동10길`, `창룡대로 8 번길`=`창룡대로8번길`, `서울특별시`=`Seoul` 표기 차이 흡수, 층·호수 무시
   - 상호 같고 주소 다름 → 본점·분점 별개(이력 안 옮김). 예: 용금옥 다동 본점 ≠ 통인동 지점
   - 주소 같고 상호 다름 → 별개(윤서울·면서울은 같은 건물)
   - 지번 vs 도로명은 대응표로 확인된 경우만 병합, 아니면 검토 목록
2. **ID 유지**: 출처 키 → 상호+주소 키 순서로 이전 ID 재사용. 주소가 바뀌어도 ID 유지(`addressHistory`). 새 ID는 `gm-` + 상호+주소 키의 FNV 해시 → 반복 실행해도 같음
3. **삭제 금지**: 출처에서 빠지면 `retired`로 이동, 다시 나오면 같은 ID 복귀. 두 ID가 합쳐지면 `idAliases`
4. **좌표**: 출처가 준 좌표만 사용(추정·지오코딩 기본 끔). 좌표가 주소의 구 경계(통계청 2018, 경계 200m 허용) 밖이면 핀에서 빼고 검토 목록에 기록. 실제로 미쉐린 좌표 4곳(역전회관·삼청동 수제비·소바쥬·오부이용)이 다른 동네를 가리켜 제외함
5. **즐겨찾기**: localStorage `golmok:favorites:v1`에 ID + 상호·주소 스냅숏 저장. 합쳐진 ID는 새 ID로 옮기고, 목록 제외·데이터 소실 시에도 스냅숏으로 표시

## 6. 갱신 파이프라인 (`scripts/update.mjs`)

- 매주 화 02:00 UTC(11:00 KST) GitHub Actions + 수동(`npm run update`, `--only=michelin`, `--dry-run`, `--offline`)
- 출처별 조회 → 실패·불완전(이전 대비 30% 넘게 감소, 최소 건수 미달)이면 그 출처만 이전 스냅숏 유지(`failed` 표시)
- 병합 → 임시 폴더에 쓰기 → 검사(ID 형식·중복, 같은 지점 중복, 서울·경기 범위, 좌표-구 경계, 출처 URL, 확인일, 같은 출처 항목 이중 부착, 기존 ID 보존, 활성 수 급감) → 통과 시 한 번에 교체, 실패 시 `data/` 전혀 변경 없이 종료 코드 1
- 같은 자료로 반복 실행 시 파일 바이트 단위 동일(검증됨)
- 출처 수집기(`scripts/sources/`)
  - 미쉐린: 서울 목록 5종(3★·2★·1★·빕·선정) → 상세(JSON-LD 우선, 없으면 본문 좌표 링크). 목록 아래 '새로 선정된 곳' 칸 제외
  - 생활의 달인: 공개 게시판 API(`api.board.sbs.co.kr`, `lifemaster_bd01`) 목록·상세 → '방송협조'의 `<업체>`+주소, 음식 코너만, 누적 저장. 수정된 게시물은 다시 읽음
  - 백년가게: `DATA_GO_KR_SERVICE_KEY`(공공데이터 오픈API) 또는 `data/imports/baeknyeon.csv`(CP949/UTF-8), 서울·경기 음식점만
  - 블루리본: 권한 있는 `data/imports/bluer.json`만
  - 선택: 네이버 지오코딩(`GEOCODE=1`+NCP 키) — 결과 1건 + 도로명 일치일 때만

## 7. 파일 구성

```
index.html styles.css app.js   화면
map.js                         네이버/Leaflet 지도 어댑터, 벡터 기본 지도
lib/address.js                 주소·상호 정규화
lib/merge.js                   병합·ID 유지·retired·idAliases
lib/validate.js                배포 전 검사
lib/geo.js                     구 경계 안 좌표 검사
lib/cluster.js search.js favorites.js links.js guides.js regions.js curated.js
scripts/update.mjs serve.mjs sources/*.mjs
data/  tests/unit  tests/e2e(네이버 지도 대역 스크립트 포함)
.github/workflows/golmok-weekly-update.yml, golmok-pages.yml(gh-pages 브랜치 게시 + Pages 배포)
```

## 8. 아직 못 한 것 / 합칠 때 우선 볼 곳

- 백년가게 전체 목록(키·CSV 필요), 블루리본(권한), 생활의 달인 916회 이전(폐업·이전 많아 제외)
- 미쉐린 자동 갱신: 사이트가 GitHub Actions 접근을 막는 날이 있음(빈 202). 그때는 우회하지 않고 이전 목록 유지
- 조선팔도맛집지도 장소 목록(로그인 필요, 운영자 허락 필요)
- 실제 네이버 지도 Client ID 미설정(대역 스크립트로만 검증)
- 미쉐린·SBS가 사이트 구조를 바꾸거나 자동 접근을 막으면 수집 실패 → 이전 자료 유지 동작만 보장
- 일부 미쉐린 주소·좌표 페이지는 2026-11-29 이전 사본(상세에 '주소·좌표 페이지' 날짜로 표시)

## 9. 합칠 때 제안

- 다른 버전에 식당 데이터가 더 있으면 `data/sources/`에 출처별 레코드로 넣고 `npm run update:offline`을 돌리면 위 규칙대로 병합·검사됨. 레코드 형식:
  `{source, sourceKey, name, address, jibunAddress?, lat?, lng?, coordSource?, menu[], badge:{sourceUrl, checkedAt, ...}}`
- 화면·디자인은 다른 버전이 더 좋으면 그쪽을 쓰고, 이 버전의 `lib/`(병합·검사·주소 정규화·클러스터)와 `scripts/`(갱신 파이프라인)를 붙이는 방식을 권장
