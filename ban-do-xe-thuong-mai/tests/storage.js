// Số liệu lưu trên máy không được che số liệu chính thức mới: bản lưu kiểu cũ (chép cả bảng) bị bỏ; chỉ giữ ô sửa tay khi số gốc chưa đổi.
const {chromium} = require('playwright'); const path = require('path'); const F = 'file://' + path.resolve(__dirname, '..', 'index.html');
(async () => {
  const b = await chromium.launch({args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
  const ctx = await b.newContext({viewport: {width: 1200, height: 800}}); const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
  const tile = () => p.evaluate(() => { const t = [...document.querySelectorAll('#kpis .kpi, .kpi, .stat')].map(x => x.innerText.replace(/\s+/g, ' ')).find(s => /Bán lẻ lũy kế/.test(s)); return t || ''; });
  const ready = () => p.waitForFunction(() => window.__CV && [...document.querySelectorAll('*')].some(x => x.children.length === 0 && /Bán lẻ lũy kế T1–T11|Bán lẻ lũy kế T10/.test(x.textContent || '')), null, {timeout: 300000});
  await p.goto(F); await ready();
  // 1) bản lưu kiểu cũ: chép cả bảng với số cũ (sales của Hà Nội giảm 61 → tổng cũ 2.191)
  await p.evaluate(() => { const rows = window.__CV.rows.map(r => Object.fromEntries(Object.entries(r).filter(([k]) => !k.startsWith('_')))); const h = rows.find(r => r.name === 'Hà Nội'); h.sales = h.sales - 61; localStorage.setItem('cv-map-v6', JSON.stringify({rows, tam: 126408, uioNat: 1951883})); });
  await p.reload(); await ready(); await p.waitForTimeout(1500);
  const r1 = await tile(); const left1 = await p.evaluate(() => localStorage.getItem('cv-map-v6'));
  // 2) sửa tay kiểu mới: giữ lại khi số gốc chưa đổi
  await p.evaluate(() => { const h = window.__CV.rows.find(r => r.name === 'Hà Nội'); localStorage.setItem('cv-map-v6', JSON.stringify({v: 2, edits: {'Hà Nội': {pop: [9999, h.pop]}}, tam: 126408, tamWas: 126408, uioNat: 1951883, uioWas: 1951883})); });
  await p.reload(); await ready(); const kept = await p.evaluate(() => window.__CV.rows.find(r => r.name === 'Hà Nội').pop);
  // 3) sửa tay nhưng số gốc đã đổi (was khác BASE) → dùng số chính thức
  await p.evaluate(() => localStorage.setItem('cv-map-v6', JSON.stringify({v: 2, edits: {'Hà Nội': {sales: [100, 1]}}})));
  await p.reload(); await ready(); const sales = await p.evaluate(() => window.__CV.rows.find(r => r.name === 'Hà Nội').sales);
  // 4) bản chia sẻ trên Claude (shared/mapdata): kiểu cũ không có số gốc → bỏ qua; v2 số gốc khớp → áp; v2 số gốc đã đổi → bỏ
  const sh = await p.evaluate(() => { const C = window.__CV, H = () => C.rows.find(r => r.name === 'Hà Nội'), base = C.BASE.find(r => r.name === 'Hà Nội'), d0 = C.NET.dealers[0], b0 = C.BASE_DEALERS[0];
    C._applyMapdata({rev: 'a', prov: {'Hà Nội': {sales: base.sales - 61}}, dealer: {[d0.id]: {leCum: 1}}}); const legacy = [H().sales === base.sales, C.NET.dealers[0].leCum === b0.leCum];
    C._applyMapdata({rev: 'b', v: 2, prov: {'Hà Nội': {pop: [7777, base.pop]}}, dealer: {}}); const v2ok = H().pop === 7777;
    C._applyMapdata({rev: 'c', v: 2, prov: {'Hà Nội': {sales: [5, base.sales - 61]}}, dealer: {[d0.id]: {leCum: [1, b0.leCum - 5]}}}); const v2stale = H().sales === base.sales && C.NET.dealers[0].leCum === b0.leCum;
    return {legacyIgnored: legacy.every(Boolean), v2ok, v2stale}; });
  const R = {legacyTile: r1, legacyRemoved: left1 === null, editKept: kept === 9999, officialWins: sales !== 100, shared: sh};
  console.log(JSON.stringify(R), 'errs', JSON.stringify(errs));
  const ok = /2\.453/.test(r1) && !/2\.191|2\.392/.test(r1) && R.legacyRemoved && R.editKept && R.officialWins && sh.legacyIgnored && sh.v2ok && sh.v2stale && !errs.length;
  console.log(ok ? 'ĐẠT' : 'LỖI'); await b.close(); process.exit(ok ? 0 : 1);
})();
