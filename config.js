// 네이버 클라우드 플랫폼 > Application Services > Maps 에서 발급한 Client ID(ncpKeyId)를 넣으세요.
// 비워 두면 기본 지도(OpenStreetMap)로 동작합니다. GitHub Pages 배포 시에는
// 저장소 변수 NAVER_MAPS_CLIENT_ID 값으로 자동 치환됩니다.
window.GOLMOK_CONFIG = {
  naverMapsClientId: '',
  // 기본 지도에서 OpenStreetMap 타일을 쓸지. false면 함께 실린 행정구역·하천·도로 데이터로만 그린다.
  tiles: true,
};
