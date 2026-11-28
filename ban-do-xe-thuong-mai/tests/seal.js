const {chromium} = require('playwright');
(async () => {
  const b = await chromium.launch({args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
  const ctx = await b.newContext({viewport: {width: 1400, height: 1000}, offline: true}); const p = await ctx.newPage(); const errs = [];
  p.on('pageerror', e => errs.push('PE ' + e.message)); p.on('console', m => { if (m.type() === 'error') errs.push('CE ' + m.text().slice(0, 150)); });
  await p.addInitScript(() => { const F = function(){ const o = this; window.__inst = o; o.start = () => {}; o.stop = () => { setTimeout(() => o.onend && o.onend(), 10); }; }; window.webkitSpeechRecognition = F; window.SpeechRecognition = F; });
  await p.goto('file:///home/user/dashboard-dothanh/ban-do-xe-thuong-mai/index.html'); await p.waitForTimeout(6000);
  await p.evaluate(() => { window.__CV.view3d.stopIntro(); window.__CV.openAi(true); window.__CV.benTab('Meet'); }); await p.waitForTimeout(400);
  const T = (s, v) => p.evaluate(([s, v]) => { const e = document.querySelector(s); e.value = v; e.dispatchEvent(new Event('input', {bubbles: true})); e.dispatchEvent(new Event('change', {bubbles: true})); }, [s, v]);
  const K = s => p.evaluate(s => document.querySelector(s).click(), s);
  const o = {};
  // --- DC-05 ---
  await p.evaluate(() => window.__CV.dataControl.open('sys')); await p.waitForTimeout(500);
  o.dc05 = await p.evaluate(() => { const b = document.getElementById('ctrlDlg'); const i = b.innerText.indexOf('Xử lý lỗi DC-05'); return i < 0 ? 'KHÔNG CÓ' : b.innerText.slice(i, i + 700); });
  await K('#dcTask'); await p.waitForTimeout(800);
  o.task = await p.evaluate(() => ({btn: document.getElementById('dcTask') && document.getElementById('dcTask').innerText, tasks: window.__CV.tools.find(t => t.name === 'list_tasks').execute({q: 'DC-05'}).then ? 'promise' : 'x'}));
  o.tasks = await p.evaluate(async () => JSON.stringify(await window.__CV.tools.find(t => t.name === 'list_tasks').execute({q: 'DC-05'})).slice(0, 300));
  await p.evaluate(() => document.getElementById('ctrlDlg').close());
  // --- họp: ghi giọng giả lập, tạo biên bản, chốt, niêm phong ---
  await T('#mTitle', 'Giao ban tuần 48'); await T('#mHost', 'Phạm Văn Duy'); await T('#mPeople', 'Phạm Văn Duy\nAnh Hùng\nChị Lan'); await T('#mGoal', 'Chốt xử lý tồn Hậu Giang'); await T('#mAgenda', 'Tồn kho Hậu Giang\nCông nợ');
  await p.evaluate(() => { document.querySelector('#mConsent').checked = true; }); await K('#mRec'); await p.waitForTimeout(400);
  const say = t => p.evaluate(t => { window.__inst.onresult({resultIndex: 0, results: [Object.assign([{transcript: t}], {isFinal: true})]}); }, t);
  await say('Chốt giảm tồn Hậu Giang xuống dưới 3 tháng bán trước ngày 05/12.'); await say('Đang vướng công nợ Hậu Giang chưa có lịch thanh toán rõ ràng.'); await say('Giao chị Lan phụ trách kiểm kê phụ tùng Hậu Giang hạn 02/12.');
  await K('#mRec'); await p.waitForTimeout(2500);
  // điền đủ việc giao trong biên bản nháp
  await p.evaluate(() => { const d = document.getElementById('minDlg'); const row = d.querySelector('[data-t]'); }); 
  o.dl = await p.evaluate(() => [...document.querySelectorAll('dialog[open]')].map(d => d.id).join(',') + ' state=' + document.getElementById('mState').textContent); console.log(JSON.stringify(o));
  o.nTasks = await p.evaluate(() => document.querySelectorAll('#minDlg tr[data-ti]').length);
  await p.evaluate(() => { document.querySelectorAll('#minDlg tr[data-ti]').forEach(tr => { const set = (k, v) => { const e = tr.querySelector(`[data-t="${k}"]`); if (e) { e.value = v; e.dispatchEvent(new Event('input', {bubbles: true})); } }; set('owner', 'Lan'); set('kpiName', 'Số phiếu kiểm kê'); set('evidenceReq', 'Biên bản kiểm kê'); set('due', '2026-12-02'); set('dept', 'Phụ tùng'); }); document.querySelectorAll('#minDlg tr[data-bi]').forEach(tr => { const set = (k, v) => { const e = tr.querySelector(`[data-b="${k}"]`); if (e) { e.value = v; e.dispatchEvent(new Event('input', {bubbles: true})); } }; set('owner', 'Chị Lan'); set('due', '2026-12-01'); set('solution', 'Lập lịch thanh toán 3 đợt'); }); });
  await K('#mnConfirm'); await p.waitForTimeout(1500);
  o.toast = await p.evaluate(() => [...document.querySelectorAll('[class*=toast],#toast,.tst')].map(e => e.innerText).join('/'));
  o.status = await p.evaluate(() => { const k = JSON.parse(localStorage.getItem('cv-ops-v1')); const m = Object.values(k.meetings)[0]; return {status: m.status, seal: m.seal && m.seal.hash.slice(0, 16), lines: m.seal && m.seal.lines}; });
  o.view = await p.evaluate(() => { const b = document.getElementById('minBody'); const i = b.innerText.toLowerCase().indexOf('bằng chứng xác thực'); return i < 0 ? 'KHÔNG CÓ KHỐI' : b.innerText.slice(i, i + 900); });
  await K('#mnVerify'); await p.waitForTimeout(500); o.verify1 = await p.evaluate(() => document.getElementById('mnVerOut').innerText);
  await K('#mnSign'); await p.waitForTimeout(600);
  o.signs = await p.evaluate(() => { const k = JSON.parse(localStorage.getItem('cv-ops-v1')); const m = Object.values(k.meetings)[0]; return Object.values(k.signoffs).map(s => (s.meetings[m.id] || {}).hash === m.seal.hash); });
  await p.evaluate(() => { const k = JSON.parse(localStorage.getItem('cv-ops-v1')); const id = Object.keys(k.parts)[0]; const part = Object.values(k.parts[id])[0]; part.lines[0].text += ' (SỬA TRỘM)'; localStorage.setItem('cv-ops-v1', JSON.stringify(k)); });
  await p.reload(); await p.waitForTimeout(6000); await p.evaluate(() => { window.__CV.view3d.stopIntro(); document.querySelector('[data-otab="M"]').click(); }); 
  await p.evaluate(() => { const b = document.querySelector('#opsMeetings [data-mtg]'); b && b.click(); }); await p.waitForTimeout(600);
  await K('#mnVerify'); await p.waitForTimeout(500); o.verify2 = await p.evaluate(() => document.getElementById('mnVerOut').innerText);
  o.table = await p.evaluate(() => document.getElementById('opsMeetings').innerText.slice(0, 500));
  console.log(JSON.stringify(o, null, 1)); console.log('errs', errs); await b.close();
})();
