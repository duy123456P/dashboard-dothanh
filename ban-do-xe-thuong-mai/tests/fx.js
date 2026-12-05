// Hiệu ứng pixel (fx.js, pixelfx MIT): mở màn, bấm chọn, pháo hoa mốc kế hoạch, nút và lệnh Ben bật/tắt, vòng vẽ nghỉ khi xong, giảm chuyển động
const {chromium} = require('playwright');
(async () => {
  const b = await chromium.launch({args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']}); const errs = [];
  const url = 'file://' + require('path').resolve(__dirname, '..', 'index.html');
  const p = await b.newPage({viewport: {width: 1400, height: 900}});
  p.on('pageerror', e => errs.push('PE ' + e.message)); p.on('console', m => { if (m.type() === 'error') errs.push('CE ' + m.text()); });
  await p.goto(url); await p.waitForFunction(() => window.__CV && window.__CV.fx && document.getElementById('loadmsg').hidden, null, {timeout: 180000});
  await p.waitForTimeout(150);
  const o = {lib: await p.evaluate(() => !!window.PixelFX), intro: await p.evaluate(() => window.__CV.fx.active)};
  await p.waitForTimeout(2500); o.idle = await p.evaluate(() => [window.__CV.fx.active, document.getElementById('fxLayer').style.display]);
  o.burst = await p.evaluate(() => { window.__CV.fx.burst(300, 300, 'prov'); window.__CV.fx.burst(500, 300, 'dealer'); return window.__CV.fx.active; });
  o.cheer = await p.evaluate(async () => { const t = document.querySelector('#p27tabs button[data-t="k"]'); t.click(); await new Promise(r => setTimeout(r, 900)); return window.__CV.fx.active; });
  o.btn = await p.evaluate(() => { const t = document.getElementById('btnFx'); t.click(); const off = [window.__CV.fx.on, t.getAttribute('aria-pressed'), window.__CV.fx.active]; t.click(); return off.concat(window.__CV.fx.on); });
  o.ben = await p.evaluate(() => { let r = ''; for (const h of window.__CV.localHooks){ r = h('tắt hiệu ứng'); if (r) break; } const off = window.__CV.fx.on; for (const h of window.__CV.localHooks){ if (h('bật hiệu ứng')) break; } return [/tắt/.test(r), off, window.__CV.fx.on]; });
  const q = await b.newPage({viewport: {width: 1000, height: 700}, reducedMotion: 'reduce'});
  await q.goto(url); await q.waitForFunction(() => window.__CV && window.__CV.fx && document.getElementById('loadmsg').hidden, null, {timeout: 180000});
  o.reduce = await q.evaluate(() => [window.__CV.fx.on, window.__CV.fx.burst(10, 10), window.__CV.fx.active]);
  console.log('fx', JSON.stringify(o));
  if (!o.lib || o.intro < 1 || o.idle[0] !== 0 || o.idle[1] !== 'none' || o.burst !== 2 || o.cheer < 1) errs.push('fx chạy sai: ' + JSON.stringify(o));
  if (o.btn[0] !== false || o.btn[1] !== 'false' || o.btn[2] !== 0 || o.btn[3] !== true) errs.push('nút Hiệu ứng sai: ' + JSON.stringify(o.btn));
  if (!o.ben[0] || o.ben[1] !== false || o.ben[2] !== true) errs.push('lệnh Ben sai: ' + JSON.stringify(o.ben));
  if (o.reduce[0] !== false || o.reduce[1] !== false || o.reduce[2] !== 0) errs.push('giảm chuyển động sai: ' + JSON.stringify(o.reduce));
  console.log('errs', JSON.stringify(errs)); await b.close(); process.exit(errs.length ? 1 : 0);
})();
