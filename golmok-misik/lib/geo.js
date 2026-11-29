// 행정구역 경계(통계청 2018) 안에 좌표가 있는지 검사. 경계선 위 식당을 고려해 bufferM 이내는 허용.
export function makeDistrictChecker(geojson, { bufferM = 200 } = {}) {
  const byKey = new Map();
  for (const f of geojson.features) {
    const k = `${f.properties.sido}|${f.properties.name}`;
    if (!byKey.has(k)) byKey.set(k, []);
    byKey.get(k).push(...f.geometry.coordinates);
  }
  const inRing = (x, y, ring) => {
    let inside = false;
    for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
      const [xi, yi] = ring[i];
      const [xj, yj] = ring[j];
      if (yi > y !== yj > y && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) inside = !inside;
    }
    return inside;
  };
  const distToRingM = (x, y, ring) => {
    const kx = 111320 * Math.cos((y * Math.PI) / 180);
    const ky = 110540;
    let best = Infinity;
    for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
      const ax = ring[j][0] * kx, ay = ring[j][1] * ky, bx = ring[i][0] * kx, by = ring[i][1] * ky;
      const px = x * kx, py = y * ky;
      const dx = bx - ax, dy = by - ay;
      const t = Math.max(0, Math.min(1, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy || 1)));
      best = Math.min(best, Math.hypot(px - (ax + t * dx), py - (ay + t * dy)));
    }
    return best;
  };
  return function fits(sido, sigungu, lat, lng) {
    const polys = byKey.get(`${sido}|${sigungu}`);
    if (!polys) return null; // 경계 자료 없음 → 판단 보류
    for (const poly of polys) if (inRing(lng, lat, poly[0]) && !poly.slice(1).some((h) => inRing(lng, lat, h))) return true;
    return polys.some((poly) => distToRingM(lng, lat, poly[0]) <= bufferM);
  };
}
