// Đối soát doanh số: 3 tab (tháng, dòng xe, chênh lệch), lọc đại lý, CSV, công cụ Ben doi_soat_doanh_so; tổng khớp nguồn.
const {chromium} = require('playwright'); const path = require('path'); const fs = require('fs');
(async () => {
  const b = await chromium.launch({args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
  const ctx = await b.newContext({viewport: {width: 1300, height: 850}, acceptDownloads: true}); const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto('file://' + path.resolve(__dirname, '..', 'index.html'));
  await p.waitForFunction(() => window.__CV && document.querySelector('#reconSec table'), null, {timeout: 300000});
  await p.evaluate(() => { window.__CV.openGroup && window.__CV.openGroup('banhang', true); const s = document.querySelector('#reconSec'); s.classList.remove('folded'); });
  const r = await p.evaluate(async () => { const s = document.querySelector('#reconSec'), out = {};
    out.head = s.querySelector('h2').textContent + ' | ' + s.querySelector('.opshead p').textContent;
    out.rowsM = s.querySelectorAll('tbody tr').length; out.totRow = [...s.querySelectorAll('tbody tr')].pop().textContent.replace(/\s+/g, ' ').slice(0, 160);
    s.querySelector('[data-rt="md"]').click(); out.mdRows = s.querySelectorAll('tbody tr').length; out.mdTot = [...s.querySelectorAll('tbody tr')].pop().textContent.replace(/\s+/g, ' ');
    const sel = s.querySelector('#rcDl'); sel.value = 'Phú Mỹ'; sel.dispatchEvent(new Event('change', {bubbles: true})); s.querySelector('[data-rt="i"]').click();
    out.pmIssues = [...s.querySelectorAll('tbody tr')].slice(0, 3).map(x => x.textContent.replace(/\s+/g, ' ').slice(0, 160));
    const md = await window.__CV.tools.find(t => t.name === 'doi_soat_doanh_so').execute({dai_ly: 'Trường Vũ'}); out.md = md.slice(0, 260);
    return out; });
  const [dl] = await Promise.all([p.waitForEvent('download'), p.evaluate(() => document.querySelector('#rcCsv').click())]);
  const csv = fs.readFileSync(await dl.path(), 'utf8'); r.csv = {name: dl.suggestedFilename(), lines: csv.trim().split(/\r\n/).length};
  console.log(JSON.stringify(r, null, 1), 'errs', JSON.stringify(errs));
  const ok = /2\.270/.test(r.head) && /2\.252/.test(r.head) && r.rowsM > 20 && r.mdRows > 10 && r.pmIssues.length > 0 && /Trường Vũ/.test(r.md) && r.csv.lines > 1 && !errs.length;
  console.log(ok ? 'ĐẠT' : 'LỖI'); await b.close(); process.exit(ok ? 0 : 1);
})();
