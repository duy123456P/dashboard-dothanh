const {chromium} = require('playwright'); const fs = require('fs');
(async () => {
  const b = await chromium.launch({proxy: {server: process.env.HTTPS_PROXY || process.env.https_proxy}});
  for (const [tag, u] of process.argv.slice(2).map(x => x.split('|'))) {
    const p = await b.newPage(); const resp = [];
    p.on('response', async r => { try { const ct = r.headers()['content-type'] || ''; if (/json|javascript|csv|text\/plain/.test(ct) && !/google|facebook|gtag|analytics/.test(r.url())) { const t = await r.text(); if (/lat|kinh|address|dia_chi|đại lý/i.test(t) && t.length < 3e6) resp.push({u: r.url(), t: t.slice(0, 600000)}); } } catch (e) {} });
    try { await p.goto(u, {waitUntil: 'networkidle', timeout: 60000}); } catch (e) { console.log(tag, 'goto', e.message.slice(0, 60)); }
    await p.waitForTimeout(5000);
    const text = await p.evaluate(() => document.body.innerText); const htmlx = await p.content();
    fs.writeFileSync('dl/r_' + tag + '.txt', text); fs.writeFileSync('dl/r_' + tag + '.html', htmlx); fs.writeFileSync('dl/r_' + tag + '.json', JSON.stringify(resp));
    console.log(tag, 'text', text.length, 'resp', resp.map(r => r.u.slice(0, 100) + ' ' + r.t.length).join(' | ').slice(0, 900));
    await p.close();
  }
  await b.close();
})();
