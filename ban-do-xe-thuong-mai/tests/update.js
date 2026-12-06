// Trung tâm cập nhật: kiểm tra link Google Maps trong máy, kiểm tra website khi mất mạng (phải báo offline, không treo), kênh tìm tin mới, công cụ Ben.
const {chromium} = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch({args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
  const ctx = await b.newContext({viewport: {width: 1100, height: 700}}); const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto('file://' + path.resolve(__dirname, '..', 'index.html'), {timeout: 180000});
  await p.waitForFunction(() => window.__CV && window.__CV.openUpdate && window.__CV.view3d, null, {timeout: 180000});
  await ctx.setOffline(true);
  const r = await p.evaluate(async () => { const CV = window.__CV; const M = CV.checkMapLinks(); CV.openUpdate(true); await new Promise(r => setTimeout(r, 1500));
    const d = document.getElementById('updDlg'), txt = d.innerText, links = d.querySelectorAll('a[href^="https://www.google.com/search"]').length;
    const t = CV.tools.find(x => x.name === 'kiem_tra_cap_nhat'); const md = await t.execute({});
    const route = CV.offlineBen ? await CV.offlineBen('kiểm tra link google map') : null;
    return {st: M.st, bad: M.bad.length, open: d.open, offlineNote: /offline/i.test(txt), searchLinks: links, md: md.slice(0, 160), mdLink: /# Kiểm tra link/.test(md), mdFresh: /# Độ mới dữ liệu/.test(md), route: route && (route.tool || route.name || JSON.stringify(route).slice(0, 80))}; });
  console.log(JSON.stringify(r), 'errs', JSON.stringify(errs));
  const ok = r.open && r.st.tong > 700 && r.st.loi === 0 && r.offlineNote && r.searchLinks > 40 && r.mdLink && r.mdFresh && !errs.length;
  console.log(ok ? 'ĐẠT' : 'LỖI'); await b.close(); process.exit(ok ? 0 : 1);
})();
