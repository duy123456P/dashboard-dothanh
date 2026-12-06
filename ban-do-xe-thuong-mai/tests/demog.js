// Lớp Dân số (demog.json): cơ cấu tuổi, giới tính, già hóa, phụ thuộc, lao động theo tuổi, ngành; Ben get_indicators; nút Cập nhật: bảng độ mới dữ liệu
const {chromium} = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch({args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']}); const errs = [];
  const p = await b.newPage({viewport: {width: 1400, height: 900}}); p.on('pageerror', e => errs.push('PE ' + e.message));
  await p.goto('file://' + path.resolve(__dirname, '..', 'index.html'), {timeout: 180000});
  await p.waitForFunction(() => window.__CV && window.__CV.setLens && window.__CV.freshness && document.getElementById('loadmsg').hidden, null, {timeout: 180000});
  const o = await p.evaluate(async () => { const CV = window.__CV, D = CV.DEMOG, P = D.prov;
    const names = Object.keys(P), sum = names.reduce((a, n) => a + P[n].pop24, 0);
    const shareOk = names.every(n => Math.abs(P[n].a014 + P[n].a1564 + P[n].a65 - 100) <= 0.3 && P[n].aging > 10 && P[n].aging < 120 && P[n].sex_ratio > 90 && P[n].sex_ratio < 110);
    CV.setLens('danso', 'Thái Bình'); await new Promise(r => setTimeout(r, 300));
    const pane = document.getElementById('paneP').innerText;
    let hook = ''; for (const h of CV.localHooks){ const r = h('hiện cơ cấu tuổi Nam Định'); if (r){ hook = typeof r === 'string' ? r : JSON.stringify(r); break; } }
    const lensNow = CV.lens; CV.setLens(null);
    const t = CV.tools.find(x => x.name === 'get_indicators'); const ind = t ? await t.execute({name: 'TP. Hồ Chí Minh'}) : '';
    const indS = typeof ind === 'string' ? ind : JSON.stringify(ind);
    const F = CV.freshness(), btn = document.getElementById('btnUpd');
    CV.openUpdate(false); await new Promise(r => setTimeout(r, 300)); const dlg = document.getElementById('updFresh').innerText; document.getElementById('updDlg').close();
    const md = await CV.tools.find(x => x.name === 'kiem_tra_cap_nhat').execute({});
    return {n: names.length, sum, shareOk, hung: P['Hưng Yên'], hcm: [P['TP. Hồ Chí Minh'].a65, P['TP. Hồ Chí Minh'].aging, P['TP. Hồ Chí Minh'].dep],
      pane: [/Thái Bình|Hưng Yên/.test(pane), /chỉ số già hóa/i.test(pane), /độ tuổi nào làm ngành nào/i.test(pane), /nso\.gov\.vn|Cục Thống kê/.test(pane), /chưa có/.test(pane)],
      hook: [lensNow, /Dân số/.test(hook)], ind: [/chi_so_gia_hoa/.test(indS), /tuoi_65_plus_pct/.test(indS)],
      fresh: F.map(g => [g.k, g.items.length, g.stale]), btn: btn && btn.textContent, dlg: [/Độ mới dữ liệu|Data Master/.test(dlg), /Nguồn công khai: Ben làm mới/.test(dlg)], md: /# Độ mới dữ liệu/.test(md)}; });
  console.log('demog', JSON.stringify(o));
  if (o.n !== 34 || Math.abs(o.sum - 101112656) > 5 || !o.shareOk) errs.push('dữ liệu 34 tỉnh sai');
  // Hưng Yên mới = Hưng Yên + Thái Bình: già hóa giữa 69,3 và 98,6
  if (!(o.hung.aging > 69.3 && o.hung.aging < 98.6) || !o.hung.est) errs.push('gộp tỉnh sai ' + JSON.stringify(o.hung).slice(0, 200));
  if (!o.pane.every(Boolean)) errs.push('lớp Dân số thiếu mục ' + JSON.stringify(o.pane));
  if (o.hook[0] !== 'danso' || !o.hook[1]) errs.push('lệnh Ben sai ' + JSON.stringify(o.hook));
  if (!o.ind.every(Boolean)) errs.push('get_indicators thiếu dân số');
  if (o.fresh.length !== 6 || !o.fresh.every(g => g[1] > 0) || !/^Cập nhật/.test(o.btn || '') || !o.dlg.every(Boolean) || !o.md) errs.push('nút Cập nhật / độ mới sai ' + JSON.stringify([o.fresh, o.btn, o.dlg, o.md]));
  console.log('errs', JSON.stringify(errs)); await b.close(); process.exit(errs.length ? 1 : 0);
})();
