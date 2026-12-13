/* ===== Trung tâm cập nhật (nút "Cập nhật từ mạng") =====
   1. Kiểm tra mọi link Google Maps ngay trong máy (không gọi Google): đúng dạng Maps URLs, có tọa độ hoặc từ khóa, tọa độ trong Việt Nam,
      đúng tỉnh (đa giác 34 tỉnh), trùng lặp.
   2. Kiểm tra website, kênh số đối thủ và nguồn dẫn chứng có truy cập được không (cần mạng; trình duyệt chỉ biết "tới được hay không",
      không đọc được nội dung trang của hãng khác).
   3. Mở nhanh các kênh tìm tin mới nhất: chương trình bán hàng tháng này, tin tức, Facebook, YouTube, TikTok, trang khuyến mãi từng hãng;
      nhờ Ben (khi chạy trong Claude) hoặc AI ngoài tổng hợp, bắt buộc kèm nguồn và ngày.
   Kết quả lần kiểm tra lưu trong máy (localStorage "dac.updcheck") để so lần sau. Không gửi số liệu nội bộ ra ngoài. */
(function(){
"use strict";
const CV = window.__CV; if(!CV) return;
const esc = CV.esc || (s => String(s ?? "").replace(/[&<>"']/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c])));
const J = id => { try{ return JSON.parse(document.getElementById(id).textContent); }catch(e){ return null; } };
const BM = (J("bmedia-data") || {}).brands || {}, COMP = (J("comp-data") || {}).brands || [], SRCD = (J("src-data") || {}).sources || [];
const LS = "dac.updcheck", now = new Date(), MM = String(now.getMonth() + 1).padStart(2, "0"), YY = now.getFullYear(), today = now.toLocaleDateString("vi-VN");
const load = () => { try{ return JSON.parse(localStorage.getItem(LS) || "null"); }catch(e){ return null; } };
const save = o => { try{ localStorage.setItem(LS, JSON.stringify(o)); }catch(e){} };
const BRAND_KEYS = Object.keys(BM).filter(k => k !== "dt");
const bname = k => (BM[k] && BM[k].name) || ((CV.CNET && CV.CNET.brands && CV.CNET.brands[k]) || {}).name || k;

/* ---------- 0. Độ mới dữ liệu (build.py ghi ngày của từng file; Ben làm mới phần nguồn công khai) ---------- */
const FRESH = /*__FRESH__*/null || {built: null, files: {}};
const LIVE_URL = "https://claude.ai/artifact/7KQJQAi7i9Mu3zHZc4qdYc";
const DAY = 864e5;
function pdate(v){ if(!v) return null; let m = /(\d{4})-(\d{2})-(\d{2})/.exec(v); if(m) return new Date(+m[1], m[2] - 1, +m[3]);
  m = /(\d{1,2})\/(\d{1,2})\/(\d{4})/.exec(v); if(m) return new Date(+m[3], m[2] - 1, +m[1]);
  m = /T(\d{1,2})\/(\d{4})/.exec(v); if(m) return new Date(+m[2], +m[1], 0); return null; }
// auto: nguồn công khai, Ben làm mới (tác vụ mỗi sáng nếu được bật); dm: anh cung cấp qua Data Master (Google Drive); lim: số ngày được coi là còn mới
const FGROUPS = [
  {k: "thitruong", t: "Thị trường xe, kinh tế tỉnh", auto: true, lim: 35, files: [["market2026.json", "Thị trường xe tải theo tháng (báo cáo IZ, VAMA)"], ["provstats.json", "GRDP, FDI, đầu tư công, thu nhập tỉnh (Cục Thống kê, tỉnh)"], ["radar.json", "Radar chỉ số tỉnh"]]},
  {k: "doithu", t: "Đối thủ", auto: true, lim: 3, files: [["competitors.json", "Giá, chính sách bán hàng hiện hành"], ["competitors.news.json", "Tin mới mặt trận"], ["compnet.json", "Điểm bán, xưởng đối thủ"], ["brandmedia.json", "Logo, kênh số, video"]]},
  {k: "chinhphu", t: "Chính phủ, pháp lý", auto: true, lim: 7, files: [["legal.json", "Văn bản pháp luật, lệ phí, đăng kiểm"], ["infra.json", "Hạ tầng, dự án trọng điểm"]]},
  {k: "danso", t: "Dân số, lao động", auto: true, lim: 400, files: [["demog.json", "Cơ cấu tuổi, giới tính, già hóa, lao động (Cục Thống kê)"]]},
  {k: "khach", t: "Khách hàng", auto: false, lim: 14, files: [["customers.json", "Khách tiềm năng doanh nghiệp công khai, khách mua xe (nội bộ)"], ["mkt2027.json", "Chiến dịch marketing 2027"]]},
  {k: "noibo", t: "Nội bộ Đô Thành (Data Master)", auto: false, lim: 3, files: [["sales.json", "Kế hoạch, bán lẻ"], ["tx.json", "Giao dịch bán hàng"], ["inventory.json", "Tồn đại lý"], ["factory.json", "Kho thành phẩm"], ["debt2026.json", "Công nợ"], ["reconcile.json", "Đối chiếu hóa đơn"], ["plan2027.json", "Kế hoạch 2027"], ["network.json", "Đại lý, trạm dịch vụ"], ["products.json", "Sản phẩm, giá"], ["bonus2026.json", "Thưởng đại lý"]]}];
function freshness(){ const t0 = new Date(); t0.setHours(0, 0, 0, 0);
  return FGROUPS.map(g => { const items = g.files.map(([f, n]) => { const raw = FRESH.files[f], d = pdate(raw), age = d ? Math.max(0, Math.round((t0 - d) / DAY)) : null;
      return {f, n, raw: raw || "chưa có", d, age, ok: age != null && age <= g.lim}; });
    const ages = items.map(i => i.age).filter(a => a != null); return Object.assign({}, g, {items, newest: ages.length ? Math.min(...ages) : null, stale: items.filter(i => !i.ok).length}); }); }
const builtAt = () => FRESH.built ? new Date(FRESH.built) : null;
const pressedToday = () => { const p = load(); return !!(p && p.at && new Date(p.at).toDateString() === new Date().toDateString()); };
CV.freshness = freshness;

/* ---------- 1. Link Google Maps (trong máy) ---------- */
function mapLinks(){
  const out = [], C = CV.CNET || {dealers: [], points: []}, N = CV.NET || {dealers: [], stations: []};
  C.dealers.forEach(d => out.push({kind: "Đối thủ · " + bname(d.b), name: d.name, prov: d.province, lat: d.lat, lng: d.lng, url: CV.gmNorm ? CV.gmNorm(d.map, d.lat, d.lng) : (d.map || "")}));
  N.dealers.forEach(d => { const g = d.gm || [d.lat, d.lng]; out.push({kind: "Đại lý Đô Thành", name: d.salesKey || d.name, prov: d.province, lat: g[0], lng: g[1], url: CV.gmPlace ? CV.gmPlace(d.name, g[0], g[1]) : "https://www.google.com/maps/search/?api=1&query=" + g[0] + "," + g[1]}); });
  N.stations.forEach(d => { const g = d.gm || [d.lat, d.lng]; out.push({kind: "Trạm dịch vụ", name: d.name, prov: d.province, lat: g[0], lng: g[1], url: CV.gmPlace ? CV.gmPlace(d.name, g[0], g[1]) : "https://www.google.com/maps/search/?api=1&query=" + g[0] + "," + g[1]}); });
  const GN = {chung: "nhiều DN chung một chấm (vị trí gần đúng): dùng Tìm tên khi đi thị trường", lech: "tọa độ ngoài tỉnh ghi trong danh sách: kiểm tra tỉnh, đại lý phụ trách", gan: "nguồn ghi vị trí gần đúng", thieu: "chưa định vị: dùng Tìm tên"};
  ((CV.MKT && CV.MKT.prospects) || []).forEach(x => out.push({kind: "Khách tiềm năng (chiến dịch MKT)", kh: true, name: x.name, prov: x.province, lat: x.lat, lng: x.lng, note: GN[x.geoq] || "",
    url: x.lat != null ? (CV.gmPlace ? CV.gmPlace(x.name, x.lat, x.lng) : "https://www.google.com/maps/search/?api=1&query=" + x.lat + "," + x.lng) : "https://www.google.com/maps/search/?api=1&query=" + encodeURIComponent([x.name, x.addr || x.area, x.province].filter(Boolean).join(", "))}));
  return out;
}
function checkMaps(){
  const L = mapLinks(), bad = [], seen = new Map(), st = {tong: L.length, toaDo: 0, timTheoTen: 0, trangDiaDiem: 0, rutGon: 0, chuaDinhVi: 0, loi: 0};
  const prov = (lng, lat) => { try{ return CV.provAt ? CV.provAt(lng, lat) : null; }catch(e){ return null; } };
  L.forEach(o => {
    const u = o.url; let ok = true, why = "";
    if(!/^https:\/\/(www\.google\.com\/maps|maps\.app\.goo\.gl\/)/.test(u) || /\s/.test(u)){ ok = false; why = "link sai dạng"; }
    else if(/maps\.app\.goo\.gl/.test(u)) st.rutGon++;
    else if(/\/maps\/place\//.test(u) || /\/maps\/search\/[^?\/]+\/@-?\d/.test(u)) st.trangDiaDiem++;
    else if(/query=-?\d+\.\d+,-?\d+\.\d+/.test(u)) st.toaDo++;
    else if(/query=[^&]{3,}/.test(u)) st.timTheoTen++;
    else { ok = false; why = "thiếu tọa độ, từ khóa"; }
    if(o.lat == null || o.lng == null){ st.chuaDinhVi++; if(ok) why = "chưa định vị (không hiện trên bản đồ), link tìm theo tên"; }
    else if(o.lat < 7 || o.lat > 24 || o.lng < 101 || o.lng > 118){ ok = false; why = "tọa độ ngoài Việt Nam"; }
    else { const p = prov(o.lng, o.lat); if(p && o.prov && p !== o.prov && !String(o.prov).includes(p) && !String(p).includes(o.prov)) why = why || ("tọa độ nằm ở " + p + ", bản ghi ghi " + o.prov); }
    if(o.kh && o.note) why = o.note;   // khách hàng: dùng kết quả rà tools_audit_customers.py (ranh giới giản lược không báo nhầm)
    if(o.kh && !o.note && /tọa độ nằm ở/.test(why)) why = "";
    const k = o.kind + "|" + o.name + "|" + (o.lat || 0).toFixed(4) + "|" + (o.lng || 0).toFixed(4); if(seen.has(k)) why = why || "trùng tên và tọa độ"; seen.set(k, 1);
    if(!ok) st.loi++;
    if(!ok || why) bad.push(Object.assign({}, o, {ok, why}));
  });
  st.kh = L.filter(o => o.kh).length; st.khOk = st.kh - bad.filter(o => o.kh).length;
  return {st, bad};
}

/* ---------- 2. Website, kênh số, nguồn dẫn chứng (cần mạng) ---------- */
function webTargets(){
  const m = new Map(), add = (u, t, k) => { if(!u || !/^https?:\/\//.test(u) || /google\.com\/maps|maps\.app\.goo\.gl/.test(u)) return; const key = u.replace(/#.*$/, ""); if(!m.has(key)) m.set(key, {u: key, t, k}); };
  Object.entries(BM).forEach(([k, b]) => { add(b.site, "Website", k); (b.links || []).forEach(l => add(l.u, l.t, k)); add(b.posSrc, "Nguồn định vị", k); add(b.lineupSrc, "Danh mục xe", k); });
  COMP.forEach(c => (c.sources || []).forEach(s => add(s[1], s[0], c.k)));
  ((CV.CNET && CV.CNET.brands) ? Object.entries(CV.CNET.brands) : []).forEach(([k, b]) => b.src && add(b.src[1], b.src[0], k));
  Object.values((CV.CNET && CV.CNET.sources) || {}).forEach(s => s && add(s[1], s[0], ""));
  SRCD.forEach(s => add(s.url, s.name, s.id));
  return [...m.values()];
}
function probe(u, ms){ const ac = new AbortController(), t0 = performance.now(), tm = setTimeout(() => ac.abort(), ms);
  return fetch(u, {mode: "no-cors", cache: "no-store", redirect: "follow", signal: ac.signal, credentials: "omit", referrerPolicy: "no-referrer"})
    .then(() => ({ok: true, ms: Math.round(performance.now() - t0)}), e => ({ok: false, ms: Math.round(performance.now() - t0), err: ac.signal.aborted ? "quá 10 giây" : "không tới được"}))
    .finally(() => clearTimeout(tm)); }
async function checkWeb(onProgress){
  const T = webTargets(), res = []; let i = 0;
  const work = async () => { while(i < T.length){ const o = T[i++]; const r = await probe(o.u, 10000); res.push(Object.assign({}, o, r)); onProgress && onProgress(res.length, T.length); } };
  await Promise.all(Array.from({length: 6}, work));
  const ok = res.filter(r => r.ok).length, blocked = ok === 0 && res.length > 0;
  return {res: res.sort((a, b) => (a.ok - b.ok) || a.ms - b.ms), ok, total: res.length, blocked};
}

/* ---------- 3. Kênh tìm tin mới nhất ---------- */
const gs = (q, news) => "https://www.google.com/search?q=" + encodeURIComponent(q) + (news ? "&tbm=nws" : "") + "&tbs=qdr:m";
function newsLinks(k){
  const b = BM[k] || {}, n = b.q || bname(k), L = [];
  L.push(["Chương trình bán hàng tháng " + MM + "/" + YY, gs(n + " khuyến mãi chương trình bán hàng tháng " + MM + "/" + YY)]);
  L.push(["Bảng giá mới nhất", gs(n + " bảng giá xe tải mới nhất " + YY)]);
  L.push(["Tin tức 30 ngày", gs(n, true)]);
  L.push(["Đại lý mới mở", gs(n + " khai trương đại lý showroom mới " + YY)]);
  (b.links || []).filter(l => /Facebook|YouTube|TikTok|Zalo|khuyến mãi|Ưu đãi|giá|Hệ thống đại lý|Tìm đại lý/i.test(l.t)).forEach(l => L.push([l.t, l.u]));
  if(b.site) L.push(["Website", b.site]);
  return L;
}
const MARKET = [
  ["Thị trường xe tải tháng " + MM + "/" + YY, gs("thị trường xe tải tháng " + MM + "/" + YY + " doanh số")],
  ["VAMA: doanh số ô tô mới nhất", gs("VAMA doanh số ô tô tháng " + MM + " " + YY)],
  ["Lệ phí trước bạ, ưu đãi thuế xe", gs("lệ phí trước bạ ô tô " + YY + " nghị định mới")],
  ["Đăng kiểm, niên hạn xe tải", gs("đăng kiểm niên hạn xe tải quy định mới " + YY)],
  ["Lãi suất vay mua xe", gs("lãi suất vay mua ô tô tải ngân hàng tháng " + MM + "/" + YY)],
  ["Giá dầu diesel", gs("giá dầu diesel hôm nay petrolimex", true)],
];

/* ---------- giao diện ---------- */
const dlg = document.createElement("dialog"); dlg.className = "odlg"; dlg.id = "updDlg"; dlg.style.width = "min(1100px,97vw)"; dlg.setAttribute("aria-labelledby", "updT");
dlg.innerHTML = `<header><h3 id="updT">Trung tâm cập nhật: link, nguồn, tin mới đối thủ</h3><button type="button" class="x" data-close>Đóng</button></header><div class="body" id="updBody"></div>`;
document.body.appendChild(dlg);
const S = {maps: null, web: null, running: false, prog: ""};
const A = (u, t) => `<a href="${esc(u)}" target="_blank" rel="noopener">${esc(t)}</a>`;
function render(){
  const prev = load(), M = S.maps, W = S.web, body = dlg.querySelector("#updBody");
  const pill = (ok, t) => `<b style="color:${ok ? "#4ee2a0" : "#ff7a3c"}">${esc(t)}</b>`;
  body.innerHTML = `
  <p class="small muted" style="margin:0 0 8px">Hôm nay ${esc(today)}. ${prev ? `Lần kiểm tra trước: ${esc(new Date(prev.at).toLocaleString("vi-VN"))} (link bản đồ lỗi ${prev.mapErr}, nguồn truy cập được ${prev.webOk}/${prev.webTotal}).` : "Chưa có lần kiểm tra trước trên máy này."} ${navigator.onLine ? "Đang có mạng." : "<b>Đang offline</b>: chỉ kiểm tra được link bản đồ."}</p>
  <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:10px"><button type="button" class="primary" data-run="all" ${S.running ? "disabled" : ""}>Kiểm tra tất cả</button><button type="button" data-run="maps">Chỉ link Google Maps</button><button type="button" data-run="web" ${navigator.onLine ? "" : "disabled"}>Chỉ website, nguồn</button><button type="button" data-run="ben">Nhờ Ben tổng hợp tin mới (kèm nguồn)</button><button type="button" data-run="ai">Deep research bằng AI ngoài</button><span class="small muted">${esc(S.prog)}</span></div>
  <div class="hudgrid">
   <div class="hp w12" id="updFresh"><h3>0. Độ mới dữ liệu <span>bản đang mở dựng lúc ${builtAt() ? esc(builtAt().toLocaleString("vi-VN")) : "chưa rõ"}</span></h3>
     <p class="small" style="margin:4px 0">Nhóm <b>nguồn công khai</b> (thị trường, đối thủ, chính phủ, dân số): Ben rút số mới, dựng lại và đăng lên bản trực tuyến (khi anh nhờ Ben, hoặc qua tác vụ chạy mỗi sáng nếu anh bật). Dữ liệu nội bộ (kế hoạch, bán lẻ, tồn, công nợ, khách mua xe) lấy từ <b>Data Master trên Google Drive</b> khi anh cập nhật file.
     ${A(LIVE_URL, "Mở bản trực tuyến mới nhất ↗")}${/claude\.ai|claudeusercontent/.test(location.href) ? ` · <button type="button" data-run="reload">Tải lại trang</button>` : ""}</p>
     <div style="overflow-x:auto"><table class="tasktbl small"><thead><tr><th>Nhóm</th><th>Cách làm mới</th><th>Dữ liệu (ngày số liệu)</th><th>Trạng thái</th></tr></thead><tbody>${freshness().map(g => `<tr><td><b>${esc(g.t)}</b></td><td class="tiny">${g.auto ? "Nguồn công khai: Ben làm mới" : "Anh cập nhật Data Master"}</td><td class="tiny">${g.items.map(i => `<span style="color:${i.ok ? "inherit" : "#ffb020"}">${esc(i.n)}: ${esc(i.raw)}${i.age != null ? ` (${i.age} ngày)` : ""}</span>`).join("<br>")}</td><td>${pill(!g.stale, g.stale ? g.stale + " mục cũ" : "Mới")}</td></tr>`).join("")}</tbody></table></div></div>
   <div class="hp w6"><h3>1. Link Google Maps <span>kiểm tra trong máy, không gọi Google</span></h3>${M ? `<p class="small">${M.st.tong} link: ${M.st.trangDiaDiem} mở trang showroom, doanh nghiệp (ảnh, biển hiệu) · ${M.st.toaDo} chỉ tọa độ · ${M.st.timTheoTen} tìm theo tên, địa chỉ · ${M.st.rutGon} link rút gọn · ${M.st.chuaDinhVi} chưa định vị. ${pill(!M.st.loi, M.st.loi ? M.st.loi + " link lỗi" : "Không có link lỗi")}</p><p class="small">Trong đó khách tiềm năng chiến dịch MKT: ${M.st.kh} link, ${M.st.khOk} vị trí đúng, ${M.st.kh - M.st.khOk} cần kiểm tra. Danh sách đi thị trường kèm link Bản đồ, Chỉ đường, Tìm tên: mục "Chiến dịch MKT offline" → "Tải danh sách đi thị trường (CSV)".</p>
     ${M.bad.length ? `<div style="max-height:260px;overflow:auto"><table class="tasktbl small"><thead><tr><th>Điểm</th><th>Tỉnh</th><th>Ghi chú</th></tr></thead><tbody>${M.bad.slice(0, 200).map(o => `<tr><td>${A(o.url || "#", o.name)}<div class="tiny muted">${esc(o.kind)}</div></td><td>${esc(o.prov || "")}</td><td class="tiny" style="color:${o.ok ? "#ffb020" : "#ff7a3c"}">${esc(o.why)}</td></tr>`).join("")}</tbody></table></div>` : ""}` : `<p class="small muted">Bấm "Kiểm tra tất cả" hoặc "Chỉ link Google Maps".</p>`}</div>
   <div class="hp w6"><h3>2. Website, kênh số, nguồn dẫn chứng <span>cần mạng; chỉ biết tới được hay không</span></h3>${W ? (W.blocked ? `<p class="small" style="color:#ffb020">Không tới được trang nào (${W.total} trang). Thường do môi trường chặn kết nối ra ngoài (ví dụ bản mở trong Claude chạy trong khung bảo mật) hoặc mạng công ty chặn. Mở file bản đồ bằng Chrome trên máy có mạng rồi kiểm tra lại.</p>` :
     `<p class="small">${W.ok}/${W.total} trang tới được. ${pill(W.ok === W.total, W.ok === W.total ? "Tất cả tới được" : (W.total - W.ok) + " trang không tới được")}</p>`) +
     `<div style="max-height:260px;overflow:auto"><table class="tasktbl small"><thead><tr><th>Trang</th><th>Hãng</th><th class="num">Thời gian</th><th>Kết quả</th></tr></thead><tbody>${W.res.map(r => `<tr><td>${A(r.u, (r.t || r.u).slice(0, 60))}</td><td>${esc(bname(r.k) || "")}</td><td class="num">${r.ms} ms</td><td>${pill(r.ok, r.ok ? "tới được" : r.err)}</td></tr>`).join("")}</tbody></table></div>` : `<p class="small muted">${navigator.onLine ? "Bấm \"Kiểm tra tất cả\" hoặc \"Chỉ website, nguồn\"." : "Cần mạng."}</p>`}</div>
   <div class="hp w12"><h3>3. Tìm tin mới nhất <span>mở đúng kênh bằng một cú bấm; tin lọc 30 ngày gần nhất</span></h3>
     <p class="small" style="margin:4px 0">${MARKET.map(([t, u]) => A(u, t)).join(" · ")}</p>
     <div style="overflow-x:auto"><table class="tasktbl small"><tbody>${BRAND_KEYS.map(k => `<tr><td style="min-width:120px"><b>${esc(bname(k))}</b></td><td class="tiny">${newsLinks(k).map(([t, u]) => A(u, t)).join(" · ")}</td></tr>`).join("")}</tbody></table></div>
     <p class="tiny muted" style="margin-top:6px">Thông tin tìm được chỉ đưa vào bản đồ khi có nguồn và ngày. Nhập qua "Nhập dữ liệu" hoặc gửi file cho Ben. Không dán số liệu nội bộ vào công cụ bên ngoài.</p></div>
  </div>`;
}
async function run(what){
  if(S.running) return; S.running = true;
  if(what === "all" || what === "maps"){ S.prog = "Đang kiểm tra link bản đồ…"; render(); await new Promise(r => setTimeout(r, 20)); S.maps = checkMaps(); }
  if((what === "all" || what === "web") && navigator.onLine){ S.prog = "Đang kiểm tra website, nguồn…"; render(); S.web = await checkWeb((n, t) => { S.prog = `Đang kiểm tra website, nguồn ${n}/${t}…`; const e = dlg.querySelector("#updBody .muted.small"); if(e) e.textContent = S.prog; }); }
  S.running = false; S.prog = "Xong lúc " + new Date().toLocaleTimeString("vi-VN");
  save({at: Date.now(), mapErr: S.maps ? S.maps.st.loi : null, mapNote: S.maps ? S.maps.bad.length : null, webOk: S.web ? S.web.ok : null, webTotal: S.web ? S.web.total : null});
  render(); badge();
}
function benAsk(){ dlg.close(); CV.openAi && CV.openAi(true); CV.benTab && CV.benTab("Chat");
  if(!navigator.onLine || !CV.askAi){ CV.addMsg && CV.addMsg("a", "Máy đang offline hoặc Ben chưa có kết nối AI, nên chưa tổng hợp được tin mới từ mạng. Dùng mục 3 trong Trung tâm cập nhật để mở từng kênh tìm kiếm."); return; }
  CV.askAi("Cập nhật thông tin mới nhất từ mạng đến ngày " + today + ": (1) chương trình bán hàng, khuyến mãi, bảng giá tháng " + MM + "/" + YY + " của " + BRAND_KEYS.map(bname).join(", ") + "; (2) tin mới về đối thủ: đại lý, showroom mới mở hoặc đóng, sản phẩm mới, nhân sự, hợp tác; (3) thị trường xe thương mại: doanh số, đăng ký mới; (4) văn bản pháp luật mới về xe thương mại, đăng kiểm, thuế, phí, lãi suất. Mỗi ý ghi nguồn bấm được và ngày đăng; ý nào chưa kiểm chứng được thì ghi rõ chưa kiểm chứng, không suy đoán."); }
dlg.addEventListener("click", e => { const t = e.target;
  if(t.closest("[data-close]")) return dlg.close();
  const r = t.closest("[data-run]"); if(!r) return; const w = r.dataset.run;
  if(w === "ben") return benAsk();
  if(w === "reload") return location.reload();
  if(w === "ai"){ dlg.close(); return CV.openResearch ? CV.openResearch("km", ["Thaco", "Teraco (Daehan Motors)", "JAC"]) : null; }
  run(w); });
function open(auto){ render(); if(!dlg.open) dlg.showModal(); if(auto && !S.maps) run(navigator.onLine ? "all" : "maps"); }
CV.updatePacks = () => open(true); CV.openUpdate = open; CV.checkMapLinks = checkMaps;
function badge(){ const b = document.getElementById("btnUpd"); if(!b) return; const st = freshness().reduce((a, g) => a + g.stale, 0), done = pressedToday();
  b.textContent = "Cập nhật" + (st ? ` (${st} mục cũ)` : ""); b.classList.toggle("primary", !done); b.dataset.stale = st; b.dataset.today = done ? "1" : "0";
  b.title = (done ? "Sáng nay đã kiểm tra. " : "Hôm nay chưa bấm cập nhật. ") + "Xem độ mới từng nhóm dữ liệu, mở bản trực tuyến mới nhất, kiểm tra link, nguồn, tin mới đối thủ, thị trường, chính phủ"; }
CV.updBadge = badge;
const tools = document.querySelector(".maptools"); if(tools && !document.getElementById("btnUpd")){ const b = document.createElement("button"); b.type = "button"; b.id = "btnUpd"; b.textContent = "Cập nhật"; b.addEventListener("click", () => open(true)); const i = document.getElementById("btnInput"); i ? i.after(b) : tools.appendChild(b); } badge();
CV.tools.push({name: "kiem_tra_cap_nhat", label: "Đang kiểm tra link và nguồn…", description: "Báo độ mới của từng nhóm dữ liệu (thị trường, đối thủ, chính phủ, dân số, khách hàng, nội bộ) và kiểm tra toàn bộ link Google Maps trong bản đồ (đúng dạng, tọa độ, đúng tỉnh, trùng) và liệt kê kênh tìm tin mới nhất về đối thủ, chương trình bán hàng. mo: true để mở Trung tâm cập nhật.", inputSchema: {type: "object", properties: {mo: {type: "boolean"}}},
  execute: async a => { const M = checkMaps(); if(a && a.mo) open(true);
    return `# Độ mới dữ liệu (bản dựng ${builtAt() ? builtAt().toLocaleString("vi-VN") : "chưa rõ"})\n${freshness().map(g => `- ${g.t} (${g.auto ? "nguồn công khai" : "Data Master"}): ${g.stale ? g.stale + " mục cũ: " + g.items.filter(i => !i.ok).map(i => i.n + " " + i.raw).join("; ") : "mới"}`).join("\n")}\n\n# Kiểm tra link Google Maps (${today})\n- ${M.st.tong} link: ${M.st.trangDiaDiem} mở trang showroom, doanh nghiệp; ${M.st.toaDo} chỉ tọa độ, ${M.st.timTheoTen} tìm theo tên, ${M.st.rutGon} rút gọn, ${M.st.chuaDinhVi} chưa định vị.\n- Link lỗi: ${M.st.loi}. Cần xem: ${M.bad.length} điểm.\n${M.bad.slice(0, 15).map(o => `  - ${o.name} (${o.prov || ""}): ${o.why}`).join("\n")}\n\nMở **Cập nhật từ mạng** để kiểm tra website, nguồn (cần mạng) và mở kênh tìm tin mới nhất từng hãng.`; }});
})();
