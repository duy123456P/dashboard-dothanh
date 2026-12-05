/* ===== Hiệu ứng pixel theo ngôn ngữ thiết kế Đô Thành (navy, cyan, vàng amber)
   Thư viện: pixelfx (MIT, https://github.com/patch-gg/pixelfx), đóng gói bằng tools_pixelfx.sh → vendor/pixelfx-dac.min.js.
   Ba khoảnh khắc: mở màn bản đồ (khối pixel tan dần), bấm chọn tỉnh, đại lý (vòng sáng cyan), mốc kế hoạch 2027 (pháo hoa vàng–cyan).
   Chỉ chạy vòng vẽ khi có hiệu ứng, xong thì nghỉ; tắt theo prefers-reduced-motion hoặc nút "Hiệu ứng" (nhớ theo trình duyệt). */
(function(){
"use strict";
const CV = window.__CV, PF = window.PixelFX; if(!CV || !PF) return;
const CYAN = ["#04101f", "#0a2a4f", "#11508a", "#1f8fd0", "#46e3ff", "#a8f4ff", "#e8fbff", "#ffffff"];
const GOLD = ["#3a2606", "#6e4a0c", "#b07a14", "#e0a62a", "#ffc35a", "#ffe6a8", "#ffffff"];
const TEAL = ["#062018", "#0b3d33", "#137260", "#22a88e", "#3fe0c5", "#a6f5e6", "#ffffff"];
const PX = 3;                                         // 1 pixel hiệu ứng = 3 px màn hình: hạt rõ nét kiểu pixel art
const KEY = "dac.fx.on", reduce = matchMedia("(prefers-reduced-motion: reduce)");
let on = (() => { try{ const v = localStorage.getItem(KEY); return v == null ? true : v === "1"; }catch(e){ return true; } })();
let btn = null, introDone = false;
const enabled = () => on && !reduce.matches;

const cv = document.createElement("canvas"); cv.id = "fxLayer"; cv.setAttribute("aria-hidden", "true");
cv.style.cssText = "position:fixed;inset:0;width:100vw;height:100vh;pointer-events:none;z-index:60;image-rendering:pixelated;display:none";
document.body.appendChild(cv);
const ctx = cv.getContext("2d");
let frame = null, img = null, scr = null, scrImg = null, scrCv = null, W = 0, H = 0;
function size(){ W = Math.max(1, Math.ceil(innerWidth / PX)); H = Math.max(1, Math.ceil(innerHeight / PX)); cv.width = W; cv.height = H; frame = PF.createFrame(W, H); img = new ImageData(W, H); }

const live = [];                                       // {fx, screen}: screen = hiệu ứng toàn màn hình 320×180, kéo giãn
let raf = 0, last = 0;
function tick(now){
  const dt = Math.min(0.05, (now - last) / 1000 || 0.016); last = now;
  if(W !== Math.ceil(innerWidth / PX) || H !== Math.ceil(innerHeight / PX)) size();
  PF.clearFrame(frame); ctx.clearRect(0, 0, W, H);
  let any = false, scrOn = false;
  if(scr) PF.clearFrame(scr);
  for(let i = live.length - 1; i >= 0; i--){ const L = live[i]; L.fx.update(dt);
    if(L.screen){ L.fx.draw(scr); scrOn = true; } else { L.fx.draw(frame); any = true; }
    if(L.fx.t >= L.fx.meta.duration) live.splice(i, 1); }
  if(any){ PF.composite(frame, img.data, null); ctx.putImageData(img, 0, 0); }
  if(scrOn){ PF.composite(scr, scrImg.data, null); scrCv.getContext("2d").putImageData(scrImg, 0, 0); ctx.imageSmoothingEnabled = false; ctx.drawImage(scrCv, 0, 0, W, H); }
  if(live.length) raf = requestAnimationFrame(tick); else { raf = 0; cv.style.display = "none"; }
}
function play(mod, opts, screen){
  if(!enabled()) return false;
  if(!frame) size();
  if(live.length > 6) live.shift();                   // giới hạn số hiệu ứng cùng lúc để giữ khung hình
  if(screen && !scr){ scr = PF.createFrame(320, 180); scrImg = new ImageData(320, 180); scrCv = document.createElement("canvas"); scrCv.width = 320; scrCv.height = 180; }
  const fx = PF.createFx(mod, opts || {}); live.push({fx, screen: !!screen});
  cv.style.display = "block"; if(!raf){ last = performance.now(); raf = requestAnimationFrame(tick); } return fx;
}
const at = (x, y) => ({x: Math.round(x / PX), y: Math.round(y / PX)});

const api = {
  /** vòng sáng tại điểm bấm (tọa độ màn hình); kind "dealer" dùng vàng, "prov" dùng cyan */
  burst(x, y, kind){ return play(PF.burst, Object.assign(at(x, y), {palette: kind === "dealer" ? GOLD.concat("#ffffff") : CYAN, seed: (x * 7 + y) | 0})); },
  /** pháo hoa mốc thành tích, mặc định ở giữa vùng nhìn */
  celebrate(x, y, n){ n = n || 3; const cx = x ?? innerWidth / 2, cy = y ?? innerHeight * .42;
    for(let i = 0; i < n; i++) setTimeout(() => play(PF.firework, Object.assign(at(cx + (i - (n - 1) / 2) * Math.min(260, innerWidth / (n + 1)), cy + (i % 2 ? 40 : -10)), {palette: i % 2 ? TEAL : CYAN, core: GOLD, seed: 11 + i * 5})), i * 380); },
  /** mở màn: khối pixel navy phủ kín rồi tan dần lộ bản đồ */
  intro(){ if(introDone) return null; introDone = true; const fx = play(PF.dissolve, {palette: CYAN, color: "#050b16", seed: 7}, true); if(fx) fx.update(1.05); return fx; },
  get on(){ return enabled(); },
  set(v){ on = !!v; try{ localStorage.setItem(KEY, on ? "1" : "0"); }catch(e){} if(!on){ live.length = 0; ctx.clearRect(0, 0, W, H); cv.style.display = "none"; } btn && btn.setAttribute("aria-pressed", String(on)); },
  get active(){ return live.length; }
};
CV.fx = api;

// nút bật/tắt cạnh "Đổi góc nhìn"
const view = document.getElementById("btnView");
if(view){ btn = document.createElement("button"); btn.type = "button"; btn.id = "btnFx"; btn.textContent = "Hiệu ứng"; btn.title = "Hiệu ứng pixel: mở màn, bấm chọn tỉnh, mốc kế hoạch (thư viện pixelfx, MIT)";
  btn.setAttribute("aria-pressed", String(enabled())); btn.addEventListener("click", () => { api.set(!on); if(on) api.burst(btn.getBoundingClientRect().left + 30, btn.getBoundingClientRect().top + 10); }); view.after(btn); }

// sự kiện từ bản đồ 3D và các module
document.addEventListener("cv:fx", e => { const d = e.detail || {}; if(d.k === "pick") api.burst(d.x, d.y, d.kind); else if(d.k === "intro") api.intro(); else if(d.k === "celebrate") api.celebrate(d.x, d.y, d.n); });
// Ben: "tắt hiệu ứng" / "bật hiệu ứng"
CV.localHooks && CV.localHooks.unshift(raw => { const m = /^(bật|tắt|mở)\s+hiệu ứng/i.exec(raw.trim()); if(!m) return null; api.set(!/tắt/i.test(m[1]));
  return on ? (reduce.matches ? "Đã bật hiệu ứng, nhưng máy đang đặt **giảm chuyển động** nên hiệu ứng vẫn tạm ẩn." : "Đã **bật** hiệu ứng pixel: mở màn, vòng sáng khi bấm tỉnh, đại lý và pháo hoa ở mốc kế hoạch 2027.") : "Đã **tắt** hiệu ứng pixel. Gõ *bật hiệu ứng* để mở lại."; });
// bản đồ có thể dựng xong trước khi module này nạp: tự mở màn nếu đã sẵn sàng (chỉ một lần)
{ const lm = document.getElementById("loadmsg"); if(lm && lm.hidden) api.intro(); }
})();
