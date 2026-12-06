// Giao diện điện thoại (360 px, cảm ứng): không tràn ngang, hàng chỉ số rộng hết màn hình và vuốt ngang được, thẻ báo cáo không tràn
const {chromium} = require('playwright');
(async () => {
  const b = await chromium.launch({args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']}); const errs = [];
  for (const W of [360, 390]) {
    const c = await b.newContext({viewport: {width: W, height: 760}, isMobile: true, hasTouch: true, reducedMotion: 'reduce'}); const p = await c.newPage();
    p.on('pageerror', e => errs.push('PE ' + e.message));
    await p.goto('file://' + require('path').resolve(__dirname, '..', 'index.html')); await p.waitForFunction(() => window.__CV && document.getElementById('loadmsg').hidden, null, {timeout: 180000});
    const r = await p.evaluate(() => { const W = innerWidth, bad = [];
      document.querySelectorAll('body *').forEach(e => { const s = getComputedStyle(e); if (s.display === 'none' || e.closest('dialog:not([open])') || e.closest('[hidden]') || e.closest('#metrics')) return; const q = e.getBoundingClientRect(); if (q.width && q.right > W + 1 && !/(auto|scroll|hidden)/.test(getComputedStyle(e.parentElement).overflowX)) bad.push(e.id || e.className || e.tagName); });
      const m = document.getElementById('metrics'); return {sw: document.documentElement.scrollWidth, W, mw: m.clientWidth, scroll: m.scrollWidth > m.clientWidth, ox: getComputedStyle(m).overflowX, hint: getComputedStyle(m.closest('.field'), '::after').content, bad: [...new Set(bad)].slice(0, 8)}; });
    console.log('mobile', W, JSON.stringify(r));
    if (r.sw > W || r.mw < W - 60 || !r.scroll || r.ox !== 'auto' || !/Vuốt ngang/.test(r.hint) || r.bad.length) errs.push('giao diện ' + W + ' px sai: ' + JSON.stringify(r));
    await c.close(); }
  console.log('errs', JSON.stringify(errs)); await b.close(); process.exit(errs.length ? 1 : 0);
})();
