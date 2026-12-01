/* ===== Đối soát doanh số 2026: đại lý × tháng × dòng xe giữa TDBH, hóa đơn bán lẻ (báo cáo thưởng, danh sách T11), ERP (thanh toán 100%), CSI =====
   Dữ liệu: reconcile.json (tools_reconcile_sales.py). Chỉ số đếm tổng hợp, không có số khung. */
(function(){
"use strict";
const CV = window.__CV; if(!CV) return;
const {esc, fmtInt} = CV; let R = null; try{ R = JSON.parse(document.getElementById("recon-data").textContent); }catch(e){} if(!R) return;
const ML = m => "T" + (+m.slice(5)), n0 = v => v == null ? "—" : fmtInt(v);
const off = (a, b, t) => a != null && b != null && (Math.abs(a - b) >= 3 || (t >= 10 && Math.abs(a - b) / Math.max(t, 1) >= 0.10));
const S = {tab: "m", dl: ""};
const sec = document.createElement("section"); sec.className = "glass pad"; sec.id = "reconSec"; sec.setAttribute("aria-label", "Đối soát doanh số");
function cellM(x){
  const t = x.tdbh, h = x.hd, e = x.erp, bad = off(t, h, t || 0) || off(t, e, t || 0) || (t == null && off(h, e, h || 0) && x.m !== "2026-11");
  const tip = `${ML(x.m)}: TDBH ${n0(t)} · hóa đơn ${n0(h)} · ERP ${n0(e)}${x.m === "2026-11" ? " (ERP chốt " + R.erpCut + ")" : ""}`;
  return `<td class="num" style="${bad ? "background:rgba(255,122,60,.22)" : ""}" data-tip="${esc(tip)}"><b>${n0(t ?? h)}</b><div class="tiny muted">${h == null ? "·" : n0(h)} / ${n0(e)}</div></td>`; }
function tabM(){
  const ds = R.dealers.filter(d => !S.dl || d.name === S.dl);
  return `<p class="small muted">Mỗi ô: số đậm = TDBH (T11 = hóa đơn); dòng nhỏ = hóa đơn / ERP. Nền cam = các nguồn lệch ≥ 3 xe hoặc ≥ 10%. Rê chuột xem chi tiết.</p>
  <div style="overflow-x:auto"><table class="tasktbl small"><thead><tr><th>Đại lý</th>${R.monthsTot.map(m => `<th class="num">${ML(m.m)}</th>`).join("")}<th class="num">T1–T10<br><span class="tiny">TDBH / HĐ / ERP</span></th><th class="num">T1–T11</th></tr></thead><tbody>
  ${ds.map(d => `<tr><td><b>${CV.gmapA ? CV.gmapA(d.name, esc(d.name)) : esc(d.name)}</b><div class="tiny muted">${esc(d.region || "")}</div></td>${d.months.map(cellM).join("")}
    <td class="num" style="${off(d.tot.tdbh, d.tot.hd, d.tot.tdbh) || off(d.tot.tdbh, d.tot.erp, d.tot.tdbh) ? "background:rgba(255,122,60,.22)" : ""}"><b>${n0(d.tot.tdbh)}</b><div class="tiny">${n0(d.tot.hd)} / ${n0(d.tot.erp)}</div></td>
    <td class="num"><b>${n0((d.tot.hd ?? d.tot.tdbh) + (d.months[10].hd || 0))}</b><div class="tiny muted">HĐ T1–T10 + T11</div></td></tr>`).join("")}
  ${S.dl ? "" : `<tr style="font-weight:700"><td>Tổng</td>${R.monthsTot.map(m => `<td class="num">${n0(m.tdbh ?? m.hd)}<div class="tiny muted">${n0(m.m === "2026-11" ? m.hd : null)} / ${n0(m.erp)}</div></td>`).join("")}<td class="num">${n0(R.totals.tdbh)}<div class="tiny">${n0(R.totals.hd)} / ${n0(R.totals.erp)}</div></td><td class="num">${n0(R.totals.hd + (R.totals.t11hd || 0))}</td></tr>`}</tbody></table></div>
  <p class="note">${esc(R.hdNote)} Hóa đơn theo tháng chỉ hiện cho: ${esc(R.hdMonthDealers.join(", "))}. ERP T11 chỉ đến ${esc(R.erpCut)}.</p>`; }
function tabMd(){
  const ds = R.dealers.filter(d => !S.dl || d.name === S.dl), agg = {};
  ds.forEach(d => { d.models.forEach(r => { const a = agg[r.model] = agg[r.model] || {line: r.line, erp: 0, csi: 0, hd11: 0, erp11: 0}; a.erp += r.erp; a.csi += r.csi; });
    d.t11.forEach(r => { const a = agg[r.model] = agg[r.model] || {line: r.model.startsWith("JP") ? "JP" : "IZ", erp: 0, csi: 0, hd11: 0, erp11: 0}; a.hd11 += r.hd; a.erp11 += r.erp; }); });
  const rows = Object.entries(agg).sort((a, b) => a[1].line.localeCompare(b[1].line) || (b[1].erp + b[1].hd11) - (a[1].erp + a[1].hd11));
  const T = k => rows.reduce((s, [, x]) => s + x[k], 0);
  return `<p class="small muted">${S.dl ? esc(S.dl) : "Toàn hệ thống"}: T1–T10 so ERP (thanh toán 100%) với CSI (danh sách khách hàng theo số khung); T11 so hóa đơn đủ tháng với ERP (chốt ${esc(R.erpCut)}). Nền cam = lệch ≥ 3 xe hoặc ≥ 10%.</p>
  <div style="overflow-x:auto"><table class="tasktbl small"><thead><tr><th>Dòng xe</th><th>Nhóm</th><th class="num">ERP T1–T10</th><th class="num">CSI 2026</th><th class="num">Chênh (CSI − ERP)</th><th class="num">Hóa đơn T11</th><th class="num">ERP T11 (đến ${esc(R.erpCut.slice(8))}/11)</th></tr></thead><tbody>
  ${rows.map(([m, x]) => `<tr><td><b>${esc(m)}</b></td><td>${esc(x.line)}</td><td class="num">${n0(x.erp)}</td><td class="num">${n0(x.csi)}</td><td class="num" style="${off(x.erp, x.csi, Math.max(x.erp, x.csi)) ? "background:rgba(255,122,60,.22)" : ""}">${x.csi - x.erp > 0 ? "+" : ""}${n0(x.csi - x.erp)}</td><td class="num"><b>${x.hd11 ? n0(x.hd11) : "—"}</b></td><td class="num">${x.erp11 ? n0(x.erp11) : "—"}</td></tr>`).join("")}
  <tr style="font-weight:700"><td>Tổng</td><td></td><td class="num">${n0(T("erp"))}</td><td class="num">${n0(T("csi"))}</td><td class="num">${n0(T("csi") - T("erp"))}</td><td class="num">${n0(T("hd11"))}</td><td class="num">${n0(T("erp11"))}</td></tr></tbody></table></div>
  <p class="note">CSI ghi theo ngày kích hoạt bảo hành, ERP theo ngày thanh toán 100%: lệch nhỏ theo tháng là do thời điểm; lệch lớn theo model cần kiểm tra ghi nhầm model (ví dụ ĐT Hậu Giang tráo IZ50S, IZ65M-PLUS).</p>`; }
function tabI(){
  const L = R.issues.filter(i => !S.dl || i.dl === S.dl);
  return `<p class="small">${L.length} chênh lệch cần xử lý${S.dl ? " của " + esc(S.dl) : ""} (≥ 3 xe hoặc ≥ 10%), xếp theo mức lệch. <button type="button" id="rcCsv">Tải danh sách (CSV)</button></p>
  <div style="max-height:460px;overflow:auto"><table class="tasktbl small"><thead><tr><th>Đại lý</th><th>Nội dung</th><th class="num">Nguồn 1</th><th class="num">Nguồn 2</th><th class="num">Chênh</th><th>Nguyên nhân đã biết (báo cáo thưởng)</th></tr></thead><tbody>
  ${L.map(i => `<tr><td><b>${esc(i.dl)}</b></td><td>${esc(i.kind)}</td><td class="num">${n0(i.a)}</td><td class="num">${n0(i.b)}</td><td class="num" style="color:${Math.abs(i.d) >= 10 ? "#ff7a3c" : "#ffb020"}"><b>${i.d > 0 ? "+" : ""}${n0(i.d)}</b></td><td class="tiny">${esc((i.known || []).join(" · ")) || '<span class="muted">chưa rõ: cần đối chiếu từng số khung</span>'}</td></tr>`).join("")}</tbody></table></div>`; }
function render(){
  sec.innerHTML = `<div class="opshead"><div><h2>Đối soát doanh số 2026</h2><p class="muted" style="margin:4px 0 0">So từng tháng, từng dòng xe, từng đại lý giữa 4 nguồn: TDBH · hóa đơn bán lẻ (báo cáo thưởng, danh sách T11) · ERP (thanh toán 100%) · CSI. Tổng T1–T10: TDBH ${n0(R.totals.tdbh)} · hóa đơn ${n0(R.totals.hd)} · ERP ${n0(R.totals.erp)}; T11: hóa đơn ${n0(R.totals.t11hd)} xe.</p></div>
    <div class="toolbar" style="margin:0"><label class="field">Đại lý<select id="rcDl"><option value="">Tất cả</option>${R.dealers.map(d => `<option ${S.dl === d.name ? "selected" : ""}>${esc(d.name)}</option>`).join("")}</select></label>
    ${[["m", "Theo tháng"], ["md", "Theo dòng xe"], ["i", `Chênh lệch (${R.issues.length})`]].map(([k, t]) => `<button type="button" data-rt="${k}" aria-pressed="${S.tab === k}">${t}</button>`).join("")}
    <button type="button" id="rcBen" class="primary">Ben báo cáo đối soát</button></div></div>
    <div class="hp w12">${S.tab === "m" ? tabM() : S.tab === "md" ? tabMd() : tabI()}</div>
    <p class="note">Nguồn: ${esc(Object.values(R.sources).join(" · "))}.</p>`; }
sec.addEventListener("change", e => { if(e.target.id === "rcDl"){ S.dl = e.target.value; render(); } });
sec.addEventListener("click", e => { const b = e.target.closest("[data-rt]"); if(b){ S.tab = b.dataset.rt; render(); return; }
  if(e.target.id === "rcBen"){ CV.openAi(true); CV.benTab("Chat"); CV.addMsg("u", "Đối soát doanh số " + (S.dl || "toàn hệ thống")); const m = CV.addMsg("a", ""); CV.finishBubble(m, md(S.dl), false, "Đối soát doanh số", true); }
  if(e.target.id === "rcCsv"){ const q = v => '"' + String(v ?? "").replace(/"/g, '""') + '"', L = R.issues.filter(i => !S.dl || i.dl === S.dl);
    const csv = "﻿" + [["Đại lý", "Nội dung", "Nguồn 1", "Nguồn 2", "Chênh", "Nguyên nhân đã biết"].map(q).join(",")].concat(L.map(i => [i.dl, i.kind, i.a, i.b, i.d, (i.known || []).join(" · ")].map(q).join(","))).join("\r\n");
    const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([csv], {type: "text/csv;charset=utf-8"})); a.download = "DAC_doi_soat_doanh_so_2026.csv"; document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 800); } });
function md(dl){
  const ds = R.dealers.filter(d => !dl || d.name === dl), L = R.issues.filter(i => !dl || i.dl === dl);
  return `# Đối soát doanh số 2026${dl ? ": " + dl : ""}\n_Nguồn: TDBH, hóa đơn bán lẻ (báo cáo thưởng; T11 danh sách đủ tháng), ERP (thanh toán 100%, chốt ${R.erpCut}), CSI._\n\n| Đại lý | T1–T10 TDBH | Hóa đơn | ERP | T11 hóa đơn | Lũy kế T1–T11 |\n|---|---:|---:|---:|---:|---:|\n${ds.map(d => `| ${d.name} | ${n0(d.tot.tdbh)} | ${n0(d.tot.hd)} | ${n0(d.tot.erp)} | ${n0(d.months[10].hd)} | ${n0((d.tot.hd ?? d.tot.tdbh) + (d.months[10].hd || 0))} |`).join("\n")}\n\n## Chênh lệch cần xử lý (${L.length})\n${L.slice(0, 25).map(i => `- **${i.dl}** · ${i.kind}: ${n0(i.a)} → ${n0(i.b)} (${i.d > 0 ? "+" : ""}${n0(i.d)})${(i.known || []).length ? " · đã biết: " + i.known.join("; ") : ""}`).join("\n")}${L.length > 25 ? `\n- … và ${L.length - 25} mục khác (mở mục Đối soát doanh số để xem đủ, tải CSV).` : ""}`; }
render();
const anchor = document.getElementById("salesSec") || document.getElementById("mktSec"); if(anchor) anchor.after(sec); else document.body.appendChild(sec);
CV.openRecon = dl => { S.dl = dl || ""; render(); sec.scrollIntoView({behavior: "smooth", block: "start"}); };
CV.tools.push({name: "doi_soat_doanh_so", label: "Đang đối soát doanh số…", description: "Đối soát bán lẻ 2026 theo đại lý, tháng, dòng xe giữa TDBH, hóa đơn bán lẻ, ERP (thanh toán 100%), CSI; danh sách chênh lệch cần xử lý kèm nguyên nhân đã biết. dai_ly: tên đại lý (tùy chọn).", inputSchema: {type: "object", properties: {dai_ly: {type: "string"}}},
  execute: ({dai_ly} = {}) => { const d = dai_ly ? R.dealers.find(x => x.name.toLowerCase().includes(String(dai_ly).toLowerCase())) : null; return md(d ? d.name : ""); }});
})();
