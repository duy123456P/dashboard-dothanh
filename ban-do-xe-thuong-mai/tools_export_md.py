#!/usr/bin/env python3
"""Ghép file MD hiện trạng kinh doanh Đô Thành Auto + đối thủ từ dữ liệu bản đồ 3D, để nạp vào app kiểm thử.
Dùng:
  python3 build.py
  node tools_export_md.js index.html /tmp/dump.json
  python3 tools_export_md.py /tmp/dump.json <file .md đầu ra>
Bảo vệ dữ liệu: che mọi số điện thoại, tên người trong địa chỉ ("Nhà ông/bà ..."), chuỗi giống số khung;
không xuất danh sách khách hàng, LEAD, tên TVBH."""
import json, os, re, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__))
J = lambda f: json.load(open(os.path.join(HERE, f), encoding="utf-8"))
dump = json.load(open(sys.argv[1], encoding="utf-8")); OUT = sys.argv[2]

PHONE = re.compile(r"(?<![\d.])(?:\+84|0)\d{2,3}[ .\-]?\d{3}[ .\-]?\d{3,4}(?![\d.])")
NAME_ADDR = re.compile(r"(Nhà|nhà)\s+(ông|bà|anh|chị|Ông|Bà|Anh|Chị)\s+[A-ZĐÀ-Ỹ][^\s,;|]*(?:\s+[A-ZĐÀ-Ỹ][^\s,;|]*){0,4}")
VIN = re.compile(r"\b(?=[A-HJ-NPR-Z0-9]*[A-Z])(?=[A-HJ-NPR-Z0-9]*\d)[A-HJ-NPR-Z0-9]{17}\b|…[A-Z]*\d{5,}")
def clean(s):
    s = PHONE.sub("[SĐT ẩn]", s); s = NAME_ADDR.sub(lambda m: m.group(1) + " riêng (ẩn tên)", s); s = VIN.sub("[số khung ẩn]", s)
    return s
def demote(md, by=2):
    return re.sub(r"(?m)^(#{1,4})(\s)", lambda m: "#" * min(6, len(m.group(1)) + by) + m.group(2), md.strip())
def sec(key, title=None, by=2):
    v = dump.get(key)
    if not v: return ""
    return (f"### {title}\n\n" if title else "") + demote(clean(v), by) + "\n\n"
fmt = lambda n: f"{n:,.0f}".replace(",", ".") if isinstance(n, (int, float)) else str(n)

L = []
A = L.append
A("# Bản đồ Thị trường Xe Thương mại DAC: hiện trạng kinh doanh Đô Thành Auto và đối thủ")
A("")
A("> Tệp tổng hợp để nạp vào app chạy kiểm thử. Sinh tự động từ dữ liệu và báo cáo của bản đồ 3D (cùng công cụ Ben trên bản đồ), nên số khớp với bản đồ tại thời điểm xuất.")
A("> Đã che: số điện thoại, tên người trong địa chỉ, số khung. Không gồm danh sách khách hàng, LEAD, tên tư vấn bán hàng.")
A("")
A("## 0. Quy ước và độ tươi dữ liệu")
A("")
A("- **Doanh số chính thức = hóa đơn bán lẻ**: T1–T10/2026 theo báo cáo thưởng 2.252 xe; T11 theo danh sách hóa đơn 201 xe; lũy kế T1–T11 = 2.453 xe; T12 dự báo 346 xe; ước cả năm 2026 = 2.799 xe. TDBH, ERP, CSI chỉ để tham chiếu.")
A("- **Nhãn tin cậy**: *Quan sát* = nguồn chính thức có liên kết; *cần đối chiếu* = đại lý, báo, bên thứ ba; *chưa có* / *chưa có số* = không có nguồn, không được điền thay.")
A("- **Địa giới**: 34 tỉnh, thành mới (sau sáp nhập 2025); kế hoạch phủ đại lý theo 63 tỉnh cũ.")
A("")
A("| Tệp dữ liệu | Nội dung | Ngày số liệu |")
A("|---|---|---|")
for f, what in [("sales.json", "Kế hoạch, bán lẻ, bán sỉ, tồn theo đại lý (TDBH); hóa đơn T11"), ("bonus2026.json", "Báo cáo thưởng T1–T10 (nguồn doanh số chính thức)"), ("reconcile.json", "Đối soát TDBH – hóa đơn – ERP – CSI"), ("inventory.json", "Tồn đại lý từng xe"), ("factory.json", "Kho nhà máy, xe đang sản xuất"), ("debt2026.json", "Công nợ trong hạn, quá hạn"), ("tx.json", "Giao dịch từng xe (gộp)"), ("plan2027.json", "Kế hoạch 2027, cầu nối 5.000 xe, phủ 63 tỉnh cũ"), ("forecast2027.json", "Mô hình dự báo"), ("market2026.json", "Thị trường 2026 theo phân khúc, thương hiệu"), ("network.json", "Mạng lưới đại lý, trạm dịch vụ Đô Thành"), ("compnet.json", "Mạng lưới đối thủ có tọa độ"), ("competitors.json", "Giá, khuyến mãi, tin mới đối thủ"), ("provstats.json", "Kinh tế – xã hội tỉnh"), ("mkt2027.json", "Chiến dịch marketing 2027"), ("products.json", "Sản phẩm, giá công bố Đô Thành")]:
    try:
        d = J(f); asof = d.get("asOf") or d.get("updated") or ""
        if f == "compnet.json": asof = f"{d.get('updated')} (đại lý {d.get('dealersAsOf')})"
    except Exception: asof = "?"
    A(f"| `{f}` | {what} | {asof} |")
A("")

# ===== 1. Mạng lưới Đô Thành
N = J("network.json")
A("## 1. Mạng lưới Đô Thành Auto")
A("")
A(f"Nguồn: {clean(N.get('sourceDealers', ''))[:200]}. Trạm dịch vụ: {clean(N.get('sourceStations', ''))[:160]}.")
A("")
A(f"### 1.1 Đại lý ({len(N['dealers'])} điểm)")
A("")
A("| # | Đại lý | Cấp | Miền | Tỉnh | Khóa doanh số | Địa chỉ | Vĩ độ | Kinh độ |")
A("|---|---|---|---|---|---|---|---|---|")
for d in N["dealers"]:
    A(f"| {d.get('id')} | {d['name']} | {d.get('tier', '')} | {d.get('region', '')} | {d.get('province', '')} | {d.get('salesKey') or ''} | {clean(str(d.get('address') or d.get('addr') or '')).replace('|', '/')} | {d.get('lat')} | {d.get('lng')} |")
A("")
A(f"### 1.2 Trạm dịch vụ ủy quyền ({len(N['stations'])} trạm)")
A("")
A("| # | Trạm | Tỉnh | Địa chỉ | Vĩ độ | Kinh độ |")
A("|---|---|---|---|---|---|")
for s in N["stations"]:
    A(f"| {s.get('id')} | {s['name']} | {s.get('province', '')} | {clean(str(s.get('address', ''))).replace('|', '/')} | {s.get('lat')} | {s.get('lng')} |")
A("")
P = J("products.json")
A("### 1.3 Sản phẩm và giá công bố")
A("")
A(f"{clean(P.get('priceType', ''))}")
A("")
A("| Nhóm | Phân khúc | Mẫu xe | Giá lẻ công bố (triệu đồng) |")
A("|---|---|---|---|")
for g in P.get("groups", []):
    for m in g["models"]:
        pr = P["prices"].get(m)
        pr = (fmt(pr[0]) + (" – " + fmt(pr[1]) if len(pr) > 1 and pr[1] != pr[0] else "")) if isinstance(pr, list) else fmt(pr) if pr else "chưa có"
        A(f"| {g['group']} | {g['seg']} | {m} | {pr} |")
A("")

# ===== 2. Hiện trạng kinh doanh
A("## 2. Hiện trạng kinh doanh Đô Thành Auto (toàn quốc)")
A("")
for k, t in [("g:ops_brief", "2.1 Bản tin điều hành"), ("g:du_bao_doanh_so", "2.2 Doanh số 2026 theo hóa đơn và dự báo"), ("g:ban_le_t11", "2.3 Bán lẻ tháng 11/2026"), ("g:doanh_so_chi_tiet", "2.4 Doanh số chi tiết theo đại lý, tháng"), ("g:doi_soat_doanh_so", "2.5 Đối soát TDBH – hóa đơn – ERP – CSI"), ("g:ton_kho_dai_ly", "2.6 Tồn kho đại lý"), ("g:kho_nha_may", "2.7 Kho nhà máy"), ("g:tai_san_ton_kho", "2.8 Tài sản tồn kho, vốn DAC tại đại lý"), ("g:dong_tien", "2.9 Dòng tiền, công nợ"), ("g:chinh_sach_ban_hang", "2.10 Chính sách bán hàng, thưởng 2026"), ("g:nang_luc_canh_tranh", "2.11 Năng lực cạnh tranh"), ("g:thi_truong_2026", "2.12 Thị trường xe tải 2026"), ("g:radar_kinh_te", "2.13 Radar kinh tế"), ("g:kiem_soat_du_lieu", "2.14 Kiểm soát dữ liệu (độ tin cậy số liệu)")]:
    A(sec(k, t))

A("## 3. Kế hoạch 2027")
A("")
for k, t in [("g:lo_trinh_2027", "3.1 Lộ trình 5.000 xe, thị phần 7%"), ("g:phu_63_tinh_cu", "3.2 Phủ đại lý 63 tỉnh cũ"), ("g:mo_hinh_du_bao_dac", "3.3 Mô hình dự báo"), ("g:chien_dich_mkt", "3.4 Chiến dịch marketing 2027")]:
    A(sec(k, t))

# ===== 4. Đối thủ
C = J("competitors.json"); CN = J("compnet.json")
A("## 4. Đối thủ")
A("")
A(f"### 4.1 Chính sách giá, khuyến mãi hiện hành (cập nhật {C.get('updated')})")
A("")
for b in C["brands"]:
    A(f"#### {b['name']} ({b.get('maker', '')})")
    A("")
    A(f"- **Bảng giá:** {clean(str(b.get('priceDoc') or 'chưa có'))}")
    A(f"- **Khuyến mãi:** {clean(str(b.get('promoDoc') or 'chưa có'))}")
    for r in b.get("promoRules", []): A(f"  - {clean(r)}")
    if b.get("promoHistory"): A("- **Lịch sử khuyến mãi:** " + "; ".join(clean(h) for h in b["promoHistory"]))
    if b.get("insight"): A("- **Nhận định:** " + "; ".join(clean(h) for h in b["insight"][:4]))
    src = [s for s in b.get("sources", []) if s[1]][:6]
    if src: A("- **Nguồn:** " + " · ".join(f"[{s[0]}]({s[1]})" for s in src))
    A("")
nw = C.get("news") or {}
if nw:
    A(f"### 4.2 Tin mới thị trường và đối thủ ({nw.get('asOf')})")
    A("")
    A("| Ngày | Hãng / phạm vi | Nội dung | Nhãn | Nguồn |")
    A("|---|---|---|---|---|")
    for n in nw.get("macro", []) + nw.get("items", []):
        A(f"| {n.get('date')} | {n.get('b', 'thị trường')}{' (điểm ' + str(n['lat']) + ', ' + str(n['lng']) + ')' if n.get('lat') else ''} | {clean(n['t']).replace('|', '/')} | {n.get('lv')} | {('[' + n['src'] + '](' + n['url'] + ')') if n.get('url') else n.get('src') or 'chưa có'} |")
    A("")
A("### 4.3 Mạng lưới đối thủ theo hãng và tỉnh")
A("")
pts = CN["dealers"]
cnt = collections.defaultdict(collections.Counter)
for p in pts: cnt[p.get("province") or "?"][p["b"]] += 1
brands = sorted({p["b"] for p in pts}, key=lambda k: -sum(1 for p in pts if p["b"] == k))
bn = {k: (CN["brands"].get(k) or {}).get("name", k) for k in brands}
A("| Hãng | Tổng điểm | Quy mô theo hãng | Nguồn |")
A("|---|---|---|---|")
for k in brands:
    br = CN["brands"].get(k) or {}; s = br.get("src") or []
    A(f"| {bn[k]} | {sum(1 for p in pts if p['b'] == k)} | {clean(str(br.get('total', '')))} | {('[' + s[0] + '](' + s[1] + ')') if len(s) > 1 and s[1] else 'chưa có'} |")
A("")
A("| Tỉnh | " + " | ".join(bn[k] for k in brands) + " | Tổng |")
A("|---|" + "---|" * (len(brands) + 1))
for pv in sorted(cnt, key=lambda x: -sum(cnt[x].values())):
    A(f"| {pv} | " + " | ".join(str(cnt[pv][k] or "") for k in brands) + f" | {sum(cnt[pv].values())} |")
A("")
for k, t in [("g:mang_luoi_doi_thu", "4.4 Mạng lưới đối thủ (báo cáo)"), ("g:so_sanh_doi_thu", "4.5 So sánh giá, khuyến mãi toàn bộ hãng"), ("g:doi_dau_mau_xe", "4.6 Đối đầu mẫu xe cùng tải trọng"), ("g:doi_thu_4_khia_canh", "4.7 So sánh 4 khía cạnh"), ("g:dai_ly_da_thuong_hieu", "4.8 Đại lý Đô Thành đa thương hiệu")]:
    A(sec(k, t))
for h in ["teraco", "thaco", "jac", "foton", "tmt"]:
    A(sec("brand:" + h, f"4.9.{['teraco', 'thaco', 'jac', 'foton', 'tmt'].index(h) + 1} Chi tiết {h.upper()}"))

# ===== 5. Theo đại lý
A("## 5. Từng đại lý Đô Thành: hồ sơ 360° và chiến lược mặt trận")
A("")
for i, name in enumerate(json.loads(dump["__dealers"]), 1):
    A(f"### 5.{i} {name}")
    A("")
    hs = dump.get("hs:" + name, "")
    if hs and not hs.startswith("Không tìm thấy"): A("#### Hồ sơ 360°\n\n" + demote(clean(hs), 4) + "\n")
    else: A("_Hồ sơ 360°: chưa có số liệu bán hàng riêng (đại lý cấp 2 hoặc mới)._\n")
    A("#### Mặt trận\n\n" + demote(clean(dump.get("dl:" + name, "chưa có")), 4) + "\n")

# ===== 6. Theo tỉnh
A("## 6. Từng tỉnh, thành: phòng chiến lược và đối thủ tại tỉnh")
A("")
for i, name in enumerate(json.loads(dump["__provs"]), 1):
    A(f"### 6.{i} {name}")
    A("")
    A(demote(clean(dump.get("pv:" + name, "chưa có")), 3) + "\n")
    A("#### Đối thủ tại tỉnh\n\n" + demote(clean(dump.get("dt:" + name, "chưa có")), 4) + "\n")

txt = "\n".join(L)
txt = re.sub(r"\n{3,}", "\n\n", txt)
assert not PHONE.search(txt), "còn số điện thoại"
open(OUT, "w", encoding="utf-8").write(txt)
print(f"OK: {OUT} {len(txt.encode()) // 1024} KB, {txt.count(chr(10))} dòng")
