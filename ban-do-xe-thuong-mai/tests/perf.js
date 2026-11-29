// Đo hiệu năng bản đồ 3D (Chromium + SwiftShader, máy không GPU nên số tuyệt đối chậm hơn máy thật; dùng để SO SÁNH trước/sau).
// Dùng: node tests/perf.js [đường dẫn index.html]   → in JSON: thời gian mở, CPU/giây khi để yên và khi xoay, số lần vẽ/giây, bộ nhớ JS
const {chromium} = require('playwright'); const path = require('path');
const F = 'file://' + path.resolve(process.argv[2] || path.join(__dirname, '..', 'index.html'));
(async () => {
  const b = await chromium.launch({args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
  const p = await b.newPage({viewport: {width: 1100, height: 700}}); const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.addInitScript(() => { window.__frames = 0; for (const C of [window.WebGLRenderingContext, window.WebGL2RenderingContext]) { if (!C) continue; const c = C.prototype.clear; C.prototype.clear = function (m) { if (this.canvas && this.canvas.parentElement && this.canvas.parentElement.id === 'stage') window.__frames++; return c.call(this, m); }; } });
  const cdp = await p.context().newCDPSession(p); await cdp.send('Performance.enable');
  const t0 = Date.now(); await p.goto(F); await p.waitForFunction(() => window.__CV && document.querySelector('#stage canvas'), null, {timeout: 180000}); const tOpen = Date.now() - t0;
  await p.waitForTimeout(4000); await p.evaluate(() => window.__CV.view3d && window.__CV.view3d.stopIntro());
  await p.waitForTimeout(2500);
  const m = async () => Object.fromEntries((await cdp.send('Performance.getMetrics')).metrics.map(x => [x.name, x.value]));
  const win = async (ms, act) => { const a = await m(); const f0 = await p.evaluate(() => window.__frames); if (act) await act(); else await p.waitForTimeout(ms); const z = await m(); const f1 = await p.evaluate(() => window.__frames);
    const s = (z.Timestamp - a.Timestamp); return {cpuPerSec: +((z.TaskDuration - a.TaskDuration) / s).toFixed(3), scriptPerSec: +((z.ScriptDuration - a.ScriptDuration) / s).toFixed(3), framesPerSec: +((f1 - f0) / s).toFixed(1)}; };
  const idle = await win(5000); console.error("idle", JSON.stringify(idle));
  const box = await p.locator('#stage').boundingBox(); const cx = box.x + box.width / 2, cy = box.y + box.height / 2;
  const drag = await win(0, async () => { await p.mouse.move(cx, cy); await p.mouse.down(); for (let i = 0; i < 12; i++) { await p.mouse.move(cx + i * 15, cy + Math.sin(i / 3) * 30); await p.waitForTimeout(80); } await p.mouse.up(); });
  const after = await win(3000);
  const mem = await m();
  console.log(JSON.stringify({file: path.basename(path.dirname(F)) + '/' + path.basename(F), openMs: tOpen, idle, drag, settle3s: after, jsHeapMB: +(mem.JSHeapUsedSize / 1048576).toFixed(1), nodes: mem.Nodes, errs}, null, 1));
  await b.close();
})();
