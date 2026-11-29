const {chromium} = require('playwright'); const fs = require('fs');
(async () => {
  const b = await chromium.launch({proxy: {server: process.env.HTTPS_PROXY || process.env.https_proxy}});
  for (const [tag, u] of [['jac', 'https://otojac.com/pages/dai-ly'], ['foton', 'https://foton-dcc.vn/he-thong-dai-ly'], ['veam', 'https://veam-motor.com/dai-ly'], ['tmt', 'https://tmt-vietnam.com/danh-sach-dai-ly/']]) {
    const p = await b.newPage(); const resp = [];
    p.on('response', async r => { try { const ct = r.headers()['content-type'] || ''; if (/json|javascript/.test(ct) && !/google|facebook|gtag|analytics|haravan.*\.js$/.test(r.url())) { const t = await r.text(); if (/lat|kinh|vi_do|address|dia_chi/i.test(t) && t.length < 3e6) resp.push({u: r.url(), t: t.slice(0, 400000)}); } } catch (e) {} });
    try { await p.goto(u, {waitUntil: 'networkidle', timeout: 60000}); } catch (e) { console.log(tag, 'goto', e.message.slice(0, 60)); }
    await p.waitForTimeout(4000);
    for (let i = 0; i < 6; i++) { await p.mouse.wheel(0, 3000); await p.waitForTimeout(500); }
    const text = await p.evaluate(() => document.body.innerText);
    fs.writeFileSync('dl/r_' + tag + '.txt', text); fs.writeFileSync('dl/r_' + tag + '.json', JSON.stringify(resp));
    console.log(tag, 'text', text.length, 'resp', resp.map(r => r.u.slice(0, 90) + ' ' + r.t.length).join(' | '));
    await p.close();
  }
  await b.close();
})();
