// Chạy toàn bộ kiểm thử bản đồ 3D theo lô (ý tưởng run_checks của agy-fast: nhiều kiểm tra chạy song song, một báo cáo).
// Dùng: node tests/run_all.js [--build] [--lock] [--perf] [--only battle,multi] [-j 3]
//   --build: python3 build.py trước; --lock: khóa mật khẩu (MAP_PASSWORD) rồi chạy offline.js trên bản khóa; --perf: đo hiệu năng
// Kết quả: tests/last_report.md (bảng ĐẠT/LỖI, thời gian, dòng lỗi đầu tiên) và mã thoát 1 nếu có lỗi.
const {spawn, execSync} = require('child_process'); const fs = require('fs'); const path = require('path');
const ROOT = path.resolve(__dirname, '..'), A = process.argv.slice(2), has = k => A.includes(k);
const J = +(A[A.indexOf('-j') + 1] || 0) || 3, ONLY = has('--only') ? A[A.indexOf('--only') + 1].split(',') : null;
const SUITE = ['battle', 'multi', 'interact', 'pick', 'update', 'mktlinks', 'storage', 'recon', 'competitiveness', 'growth', 'finance', 'meeting', 'seal', 'router', 'skills', 'fx', 'mobile', 'demog'].filter(n => !ONLY || ONLY.includes(n));
const BAD = /pageerror|errs":\s*\[\s*"|errs \[\s*'|Error:|ERR |NaN\/undefined|TypeError|ReferenceError|Timeout/;
const run = (name, cmd, args) => new Promise(res => { const t0 = Date.now(); let out = '';
  const p = spawn(cmd, args, {cwd: ROOT}); p.stdout.on('data', d => out += d); p.stderr.on('data', d => out += d);
  const kill = setTimeout(() => p.kill('SIGKILL'), +process.env.TEST_KILL_MS || 1200000);
  p.on('close', code => { clearTimeout(kill); const line = out.split('\n').find(l => BAD.test(l)) || ''; res({name, ok: code === 0 && !line, code, ms: Date.now() - t0, line: line.slice(0, 200), tail: out.trim().split('\n').slice(-3).join(' | ').slice(0, 300)}); }); });
(async () => {
  const R = [];
  if (has('--build')) { try { R.push({name: 'build', ok: true, ms: 0, line: '', tail: execSync('python3 build.py', {cwd: ROOT}).toString().trim()}); } catch (e) { R.push({name: 'build', ok: false, line: String(e.stdout || e.message).slice(0, 300)}); } }
  const q = [...SUITE]; const workers = Array.from({length: J}, async () => { while (q.length) { const n = q.shift(); R.push(await run(n, 'node', ['-r', './tests/_slow.js', path.join('tests', n + '.js')])); } }); await Promise.all(workers);
  if (has('--lock')) { if (!process.env.MAP_PASSWORD) R.push({name: 'lock', ok: false, line: 'thiếu MAP_PASSWORD'}); else { try { execSync('python3 tools_lock.py', {cwd: ROOT, env: process.env}); R.push(await run('offline', 'node', [path.join('tests', 'offline.js'), require('os').tmpdir(), path.resolve(ROOT, '..', 'ban-do', 'index.html')])); } catch (e) { R.push({name: 'lock', ok: false, line: String(e.message).slice(0, 200)}); } } }
  if (has('--perf')) R.push(await run('perf', 'node', [path.join('tests', 'perf.js')]));
  const kb = f => { try { return Math.round(fs.statSync(path.join(ROOT, f)).size / 1024) + ' KB'; } catch (e) { return '-'; } };
  const md = ['# Báo cáo kiểm thử bản đồ 3D', '', 'Thời điểm: ' + new Date().toISOString(), '', `Kích thước: index.html ${kb('index.html')}, bản khóa ../ban-do/index.html ${kb('../ban-do/index.html')}`, '',
    '| Kiểm thử | Kết quả | Thời gian | Ghi chú |', '|---|---|---|---|', ...R.map(r => `| ${r.name} | ${r.ok ? 'ĐẠT' : 'LỖI'} | ${r.ms ? (r.ms / 1000).toFixed(0) + ' s' : ''} | ${(r.ok ? r.tail : r.line || r.tail || '').replace(/\|/g, '/')} |`)].join('\n');
  fs.writeFileSync(path.join(__dirname, 'last_report.md'), md + '\n'); console.log(md);
  process.exit(R.every(r => r.ok) ? 0 : 1);
})();
