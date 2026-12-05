// Xuất toàn bộ báo cáo của bản đồ (công cụ Ben) ra JSON để tools_export_md.py ghép thành file MD hiện trạng.
// Dùng: node tools_export_md.js index.html out.json   (không xuất công cụ khách hàng, LEAD, sửa dữ liệu)
const {chromium} = require('playwright'); const fs = require('fs'); const path = require('path');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({viewport: {width: 1400, height: 900}});
  await p.goto('file://' + path.resolve(process.argv[2])); await p.waitForFunction(() => window.__CV && document.getElementById('loadmsg').hidden, null, {timeout: 180000}); await p.waitForTimeout(1500);
  const out = await p.evaluate(async () => { const CV = window.__CV, T = n => CV.tools.find(t => t.name === n), R = {};
    const run = async (k, n, a) => { try{ const t = T(n); if(!t){ R[k] = '(không có công cụ ' + n + ')'; return ''; } let r = await t.execute(a || {}); if(typeof r !== 'string') r = JSON.stringify(r, null, 1); R[k] = r; return r; }catch(e){ R[k] = '(lỗi: ' + e.message + ')'; return ''; } };
    const glob = ['du_bao_doanh_so', 'ban_le_t11', 'doanh_so_chi_tiet', 'doi_soat_doanh_so', 'ton_kho_dai_ly', 'kho_nha_may', 'tai_san_ton_kho', 'dong_tien', 'chinh_sach_ban_hang', 'nang_luc_canh_tranh', 'lo_trinh_2027', 'phu_63_tinh_cu', 'chien_dich_mkt', 'thi_truong_2026', 'radar_kinh_te', 'mo_hinh_du_bao_dac', 'kiem_soat_du_lieu', 'mang_luoi_doi_thu', 'so_sanh_doi_thu', 'doi_thu_4_khia_canh', 'dai_ly_da_thuong_hieu', 'doi_dau_mau_xe', 'ops_brief'];
    for(const n of glob) await run('g:' + n, n, {});
    for(const h of ['teraco', 'thaco', 'jac', 'foton', 'tmt']) await run('brand:' + h, 'so_sanh_doi_thu', {brand: h});
    const miss = r => /^# Chiến trường\nChọn/.test(r);
    for(const d of CV.NET.dealers){
      let r = await run('dl:' + d.name, 'chien_truong', {dai_ly: d.name});
      for(const c of [d.salesKey, d.name.replace(/^(Ô Tô|Ô tô|TM|Đầu Tư|MTV|TMDV|XNK)\s+/, ''), d.name.split(' ').slice(-2).join(' ')].filter(Boolean)){ if(!miss(r)) break; r = await run('dl:' + d.name, 'chien_truong', {dai_ly: c}); }
      await run('hs:' + d.name, 'ho_so_dai_ly', {dai_ly: d.salesKey || d.name}); }
    for(const n of (CV.rows || []).map(x => x.name)){ await run('pv:' + n, 'phong_chien_luoc', {tinh: n}); await run('dt:' + n, 'doi_thu_tai_tinh', {tinh: n}); }
    R.__dealers = JSON.stringify(CV.NET.dealers.map(d => d.name)); R.__provs = JSON.stringify((CV.rows || []).map(x => x.name));
    return R; });
  fs.writeFileSync(process.argv[3], JSON.stringify(out)); console.log(Object.keys(out).length + ' mục'); await b.close();
})();
