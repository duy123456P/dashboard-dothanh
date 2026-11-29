// So cách dò địa hình mới (terrainHit, dò trên bản đồ độ cao) với raycast lưới tam giác cũ: cùng tỉnh, lệch tọa độ, thời gian.
const {chromium} = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch({args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
  const p = await b.newPage({viewport: {width: 1000, height: 650}}); const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto('file://' + path.resolve(__dirname, '..', 'index.html'), {timeout: 180000});
  await p.waitForFunction(() => window.__CV && document.querySelector('#stage canvas') && window.__CV.view3d && window.__CV.view3d.terrain, null, {timeout: 180000});
  await p.evaluate(() => window.__CV.view3d.stopIntro()); await p.waitForTimeout(3000);
  const r = await p.evaluate(() => { const V = window.__CV.view3d, rc = V.raycaster, T = V.terrain, cam = V.camera; const out = {n: 0, both: 0, onlyOld: 0, onlyNew: 0, sameProv: 0, maxKm: 0, msOld: 0, msNew: 0};
    const LNG = (h) => h; for (let i = 0; i < 10; i++) for (let j = 0; j < 10; j++) { const x = -0.9 + i * 0.2, y = -0.9 + j * 0.2; rc.setFromCamera({x, y}, cam); out.n++;
      let t = performance.now(); const h = rc.intersectObject(T, false)[0]; out.msOld += performance.now() - t;
      t = performance.now(); const q = V.terrainHit(rc.ray); out.msNew += performance.now() - t;
      if (h && q) { out.both++; const o = window.__CV.lngLatOfUv ? null : null; const lng = 102.0, lat = 0; } else if (h) out.onlyOld++; else if (q) out.onlyNew++;
      if (h && q) { const g = window.__CV.uv2ll(h.uv); const km = Math.hypot((g[0] - q.lng) * 111 * Math.cos(q.lat * Math.PI / 180), (g[1] - q.lat) * 111); out.maxKm = Math.max(out.maxKm, km); if (window.__CV.provAt(g[0], g[1]) === window.__CV.provAt(q.lng, q.lat)) out.sameProv++; } }
    out.msOld = +(out.msOld / out.n).toFixed(2); out.msNew = +(out.msNew / out.n).toFixed(3); out.maxKm = +out.maxKm.toFixed(2); return out; });
  console.log(JSON.stringify(r), 'errs', JSON.stringify(errs));
  const ok = r.onlyOld + r.onlyNew <= 2 && r.sameProv >= r.both - 2; console.log(ok ? 'ĐẠT' : 'LỖI: lệch nhiều so với raycast cũ'); await b.close(); process.exit(ok ? 0 : 1);
})();
