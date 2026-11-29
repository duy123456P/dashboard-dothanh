// Thao tác bản đồ kiểu Google Maps: 3D (cuộn phóng tại con trỏ, nút + − ⌂, phím, vẽ theo nhu cầu) và 2D (cuộn, kéo, chụm, bấm đúp, kéo không mở link, ký hiệu giữ cỡ).
const {chromium} = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch({args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
  const p = await b.newPage({viewport: {width: 1000, height: 650}}); const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto('file://' + path.resolve(__dirname, '..', 'index.html'), {timeout: 180000});
  await p.waitForFunction(() => window.__CV && document.querySelector('#stage canvas') && window.__CV.view3d, null, {timeout: 180000});
  await p.evaluate(() => window.__CV.view3d.stopIntro()); await p.waitForTimeout(2500);
  const R = {};
  // 3D: cuộn tại một điểm lệch tâm → khoảng cách giảm và tâm nhìn dịch về phía con trỏ
  const s0 = await p.evaluate(() => { const V = window.__CV.view3d; return {d: V.camera.position.distanceTo(V.controls.target), t: V.controls.target.toArray()}; });
  const box = await p.locator('#stage').boundingBox();
  await p.evaluate(([x, y]) => { const st = document.getElementById('stage'); for (let i = 0; i < 3; i++) st.dispatchEvent(new WheelEvent('wheel', {clientX: x, clientY: y, deltaY: -240, bubbles: true, cancelable: true})); }, [box.x + box.width * 0.75, box.y + box.height * 0.6]);
  await p.waitForFunction(() => !window.__CV.view3d.renderBusy || true, null); await p.waitForTimeout(9000);
  const s1 = await p.evaluate(() => { const V = window.__CV.view3d; return {d: V.camera.position.distanceTo(V.controls.target), t: V.controls.target.toArray()}; });
  R.wheel3d = {before: +s0.d.toFixed(1), after: +s1.d.toFixed(1), targetShift: +Math.hypot(s1.t[0] - s0.t[0], s1.t[2] - s0.t[2]).toFixed(1)};
  // vừa giữ chuột trái kéo vừa lăn chuột (3D): khoảng cách giảm và tâm dịch
  { const q0 = await p.evaluate(() => { const V = window.__CV.view3d; return {d: V.camera.position.distanceTo(V.controls.target), t: V.controls.target.toArray()}; });
    await p.evaluate(() => document.getElementById('stage').scrollIntoView({block: 'center'})); await p.waitForTimeout(500);
    const bx = await p.locator('#stage').boundingBox(); const cx = bx.x + bx.width * 0.5, cy = bx.y + bx.height * 0.5; await p.mouse.move(cx, cy); await p.mouse.down();
    for (let i = 1; i <= 4; i++){ await p.mouse.move(cx - i * 25, cy - i * 10); await p.mouse.wheel(0, -150); }
    await p.mouse.up(); await p.waitForTimeout(6000);
    const q1 = await p.evaluate(() => { const V = window.__CV.view3d; return {d: V.camera.position.distanceTo(V.controls.target), t: V.controls.target.toArray()}; });
    R.dragWheel3d = {before: +q0.d.toFixed(1), after: +q1.d.toFixed(1), panned: +Math.hypot(q1.t[0] - q0.t[0], q1.t[2] - q0.t[2]).toFixed(1)}; }
  // nút + / − / ⌂
  const d = async () => p.evaluate(() => { const V = window.__CV.view3d; return V.camera.position.distanceTo(V.controls.target); });
  const btn = async z => { await p.evaluate(z => document.querySelector('.mapzoom [data-z="' + z + '"]').click(), z); await p.waitForTimeout(8000); return +(await d()).toFixed(1); };
  R.btn = {out: await btn('out'), in: await btn('in'), home: await btn('home')};
  // phím mũi tên
  const t0 = await p.evaluate(() => window.__CV.view3d.controls.target.toArray()); await p.evaluate(() => document.getElementById('stage').dispatchEvent(new KeyboardEvent('keydown', {key: 'ArrowRight', bubbles: true}))); await p.waitForTimeout(2500);
  const t1 = await p.evaluate(() => window.__CV.view3d.controls.target.toArray()); R.keyPan = +Math.hypot(t1[0] - t0[0], t1[2] - t0[2]).toFixed(2);
  // vẽ theo nhu cầu: để yên 6 giây → nghỉ
  await p.waitForTimeout(6000); R.idleBusy = await p.evaluate(() => window.__CV.view3d.renderBusy); R.idleWhy = await p.evaluate(() => window.__CV.view3d.renderWhy);
  // 2D
  await p.evaluate(() => { window.__opened = 0; window.open = () => { window.__opened++; return null; }; window.__CV.openBattle('Cần Thơ'); }); await p.waitForTimeout(2500);
  const vb = () => p.evaluate(() => document.querySelector('#warSvg').getAttribute('viewBox').split(' ').map(Number));
  const v0 = await vb(); const sb = await p.locator('#warSvg').boundingBox();
  await p.evaluate(([x, y]) => { const s = document.querySelector('#warSvg'); for (let i = 0; i < 3; i++) s.dispatchEvent(new WheelEvent('wheel', {clientX: x, clientY: y, deltaY: -200, bubbles: true, cancelable: true})); }, [sb.x + sb.width * 0.4, sb.y + sb.height * 0.5]);
  await p.waitForTimeout(800); const v1 = await vb();
  const ptScale = await p.evaluate(() => { const g = document.querySelector('#warSvg .wpt'); return g ? g.getAttribute('transform') : null; });
  // kéo bằng con trỏ (pointer events) rồi thả lên một điểm: không được mở link
  await p.evaluate(([x, y]) => { const s = document.querySelector('#warSvg'); const ev = (t, dx) => s.dispatchEvent(new PointerEvent(t, {pointerId: 1, clientX: x + dx, clientY: y, bubbles: true, isPrimary: true, button: 0, buttons: t === 'pointerup' ? 0 : 1}));
    ev('pointerdown', 0); for (let i = 1; i <= 10; i++) ev('pointermove', i * 12); ev('pointerup', 120); s.dispatchEvent(new MouseEvent('click', {clientX: x + 120, clientY: y, bubbles: true})); }, [sb.x + sb.width * 0.5, sb.y + sb.height * 0.5]);
  await p.waitForTimeout(800); const v2 = await vb(); const opened = await p.evaluate(() => window.__opened);
  // vừa kéo vừa lăn (2D): sau lần lăn, kéo tiếp không bị giật về vị trí cũ
  const dw = await p.evaluate(([x, y]) => { const s = document.querySelector('#warSvg'); const vb = () => s.getAttribute('viewBox').split(' ').map(Number);
    const ev = (t, dx) => s.dispatchEvent(new PointerEvent(t, {pointerId: 5, clientX: x + dx, clientY: y, bubbles: true, isPrimary: true, button: 0, buttons: t === 'pointerup' ? 0 : 1}));
    ev('pointerdown', 0); ev('pointermove', 20); const a = vb(); s.dispatchEvent(new WheelEvent('wheel', {clientX: x + 20, clientY: y, deltaY: -200, bubbles: true, cancelable: true}));
    return new Promise(res => requestAnimationFrame(() => { const b = vb(); ev('pointermove', 30); requestAnimationFrame(() => { const c = vb(); ev('pointerup', 30); res({wAfterWheel: b[2] < a[2], jumpX: +(c[0] - b[0]).toFixed(1), unitPx: +(b[2] / s.getBoundingClientRect().width).toFixed(3)}); }); })); }, [sb.x + sb.width * 0.5, sb.y + sb.height * 0.5]);
  R.dragWheel2d = dw;
  // chụm 2 ngón (thu nhỏ)
  await p.evaluate(([x, y]) => { const s = document.querySelector('#warSvg'); const ev = (t, id, px) => s.dispatchEvent(new PointerEvent(t, {pointerId: id, clientX: px, clientY: y, bubbles: true}));
    ev('pointerdown', 11, x - 100); ev('pointerdown', 12, x + 100); for (let i = 1; i <= 6; i++){ ev('pointermove', 11, x - 100 + i * 10); ev('pointermove', 12, x + 100 - i * 10); } ev('pointerup', 11, x - 40); ev('pointerup', 12, x + 40); }, [sb.x + sb.width * 0.5, sb.y + sb.height * 0.5]);
  await p.waitForTimeout(800); const v3 = await vb();
  await p.evaluate(() => document.querySelector('.wzoom [data-wz="home"]').click()); await p.waitForTimeout(600); const v4 = await vb();
  R.svg = {w0: v0[2], wheelIn: +v1[2].toFixed(0), dragPanX: +(v2[0] - v1[0]).toFixed(1), clickAfterDragOpened: opened, pinchOutW: +v3[2].toFixed(0), homeW: v4[2], markerCounterScaled: !!ptScale};
  const ok = R.dragWheel3d.after < R.dragWheel3d.before && R.dragWheel3d.panned > 0.3 && R.dragWheel2d.wAfterWheel && Math.abs(R.dragWheel2d.jumpX) < 30 * R.dragWheel2d.unitPx + 1 && R.wheel3d.after < R.wheel3d.before * 0.8 && R.wheel3d.targetShift > 1 && R.btn.out > R.btn.in && R.keyPan > 0 && R.idleBusy === false && R.svg.wheelIn < R.svg.w0 * 0.8 && R.svg.dragPanX < 0 && R.svg.clickAfterDragOpened === 0 && R.svg.pinchOutW > R.svg.wheelIn && R.svg.homeW === R.svg.w0 && R.svg.markerCounterScaled && !errs.length;
  console.log(JSON.stringify(R), 'errs', JSON.stringify(errs)); console.log(ok ? 'ĐẠT' : 'LỖI'); await b.close(); process.exit(ok ? 0 : 1);
})();
