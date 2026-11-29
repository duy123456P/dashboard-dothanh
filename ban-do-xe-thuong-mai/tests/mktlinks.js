// Link địa chỉ khách hàng cho chiến dịch MKT offline: mỗi DN có Bản đồ, Chỉ đường, Tìm tên; nhãn độ tin cậy vị trí; lọc "cần kiểm tra"; tải CSV cho đội đi thị trường.
const {chromium} = require('playwright'); const path = require('path'); const fs = require('fs');
(async () => {
  const b = await chromium.launch({args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
  const ctx = await b.newContext({viewport: {width: 1100, height: 700}, acceptDownloads: true}); const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto('file://' + path.resolve(__dirname, '..', 'index.html'), {timeout: 180000});
  await p.waitForFunction(() => window.__CV && document.querySelector('#mkPr table'), null, {timeout: 180000});
  await p.evaluate(() => { window.__CV.openGroup && window.__CV.openGroup('banhang', true); document.querySelector('#mktSec').classList.remove('folded'); }); await p.waitForTimeout(800);   // khối thu gọn: lần bấm đầu chỉ mở khối
  const r = await p.evaluate(() => { const rows = [...document.querySelectorAll('#mkPr tbody tr')]; const first = rows[0];
    const links = [...first.querySelectorAll('td:nth-child(2) a')].map(a => [a.textContent, a.href]);
    const sel = document.querySelector('#mkGeoQ'); sel.value = 'bad'; sel.dispatchEvent(new Event('change')); const bad = document.querySelectorAll('#mkPr tbody tr').length;
    sel.value = ''; sel.dispatchEvent(new Event('change'));
    return {rows: rows.length, links, bad, sum: document.querySelector('#mkGeoSum').textContent}; });
  const [dl] = await Promise.all([p.waitForEvent('download'), p.evaluate(() => document.querySelector('#mkCsv').click())]);
  const f = await dl.path(); const csv = fs.readFileSync(f, 'utf8'); const lines = csv.trim().split(/\r\n/);
  r.csv = {name: dl.suggestedFilename(), lines: lines.length, head: lines[0].slice(0, 120), hasDir: /maps\/dir\/\?api=1&destination=/.test(csv), bom: csv.charCodeAt(0) === 0xfeff};
  console.log(JSON.stringify(r), 'errs', JSON.stringify(errs));
  const ok = r.rows > 100 && r.links.length === 3 && /search\/\?api=1/.test(r.links[0][1]) && /dir\/\?api=1/.test(r.links[1][1]) && r.bad > 0 && r.bad < 50 && r.csv.lines > 2000 && r.csv.hasDir && r.csv.bom && !errs.length;
  console.log(ok ? 'ĐẠT' : 'LỖI'); await b.close(); process.exit(ok ? 0 : 1);
})();
