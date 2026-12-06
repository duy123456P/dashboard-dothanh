#!/usr/bin/env python3
"""Tạo file Excel DATA MASTER nội bộ Đô Thành Auto (DAC) để nhập dữ liệu cho bản đồ 3D.
Danh mục (DM_*) điền sẵn từ dữ liệu bản đồ, mã ID cố định; bảng giao dịch có 1 dòng ví dụ.
Dùng: python3 tools_data_master.py <ra.xlsx>"""
import json, os, re, sys, unicodedata, datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.comments import Comment
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter
from openpyxl.formatting.rule import FormulaRule

HERE = os.path.dirname(os.path.abspath(__file__))
J = lambda f: json.load(open(os.path.join(HERE, f), encoding="utf-8"))
OUT = sys.argv[1]
N, P, PV, PL = J("network.json"), J("products.json"), J("provinces.json"), J("plan2027.json")
B = J("bonus2026.json")

F = "Arial"
NAVY, TEAL, SLATE, GREY = "0B2A4F", "137260", "3A4F6B", "6B7280"
f_head = Font(name=F, bold=True, color="FFFFFF", size=10)
f_body = Font(name=F, size=10)
f_ex = Font(name=F, size=10, italic=True, color="0000FF")
f_formula = Font(name=F, size=10, color="000000")
f_title = Font(name=F, bold=True, size=14, color=NAVY)
fill = lambda c: PatternFill("solid", fgColor=c)
thin = Border(bottom=Side(style="thin", color="D0D7E2"))
YEL = fill("FFF7CC")

def fold(s):
    s = unicodedata.normalize("NFD", str(s or "")).replace("đ", "d").replace("Đ", "D")
    return re.sub(r"[^a-z0-9]+", " ", "".join(c for c in s if unicodedata.category(c) != "Mn").lower()).strip()

wb = Workbook(); wb.remove(wb.active)
SHEETS = []   # (tên, mô tả, khóa chính, nguồn, tần suất, người phụ trách)

def sheet(name, desc, cols, rows, pk, owner, freq, kind):
    """cols: list (tiêu đề, loại 'pk'|'fk:SHEET'|'in'|'f'|'opt', độ rộng, chú thích, định dạng)"""
    ws = wb.create_sheet(name); SHEETS.append((name, desc, pk, kind, freq, owner))
    for i, (h, t, w, note, fmt) in enumerate(cols, 1):
        c = ws.cell(1, i, h); c.font = f_head; c.alignment = Alignment(wrap_text=True, vertical="center")
        c.fill = fill(NAVY if t == "pk" else TEAL if t.startswith("fk") else GREY if t == "f" else SLATE)
        tag = {"pk": "KHÓA CHÍNH (duy nhất, không đổi)", "f": "CÔNG THỨC (không nhập)", "opt": "Không bắt buộc", "in": "Bắt buộc"}.get(t, "KHÓA NGOẠI → " + t[3:] + " (chọn trong danh sách)")
        c.comment = Comment(f"{tag}\n{note}", "DAC"); c.comment.width, c.comment.height = 300, 110
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.row_dimensions[1].height = 34
    for r, row in enumerate(rows, 2):
        ex = isinstance(row, dict) and row.get("__ex")
        vals = row["v"] if isinstance(row, dict) else row
        for i, v in enumerate(vals, 1):
            if isinstance(v, str) and re.fullmatch(r"\d{2}/\d{2}/\d{4}", v): v = datetime.datetime.strptime(v, "%d/%m/%Y")
            c = ws.cell(r, i, v); c.border = thin
            c.font = f_formula if isinstance(v, str) and v.startswith("=") else f_ex if ex else f_body
            fmt = cols[i - 1][4]
            if fmt: c.number_format = fmt
    ws.freeze_panes = "B2"; ws.auto_filter.ref = f"A1:{get_column_letter(len(cols))}{max(2, len(rows) + 1)}"
    # kiểm tra trùng khóa chính
    ws.conditional_formatting.add(f"A2:A5000", FormulaRule(formula=["AND(A2<>\"\",COUNTIF($A$2:$A$5000,A2)>1)"], fill=fill("F8C4C4")))
    # danh sách chọn cho khóa ngoại
    for i, (h, t, *_ ) in enumerate(cols, 1):
        if t.startswith("fk:"):
            tgt = t[3:]; L = get_column_letter(i)
            dv = DataValidation(type="list", formula1=f"={tgt}!$A$2:$A$2000", allow_blank=True, showErrorMessage=True,
                                errorTitle="Mã không có trong danh mục", error=f"Chọn mã có trong sheet {tgt}. Mã mới: thêm vào {tgt} trước.")
            ws.add_data_validation(dv); dv.add(f"{L}2:{L}20000")
    return ws

# ---------- Danh mục ----------
regs = {"Miền Bắc": "MB", "Miền Trung - Tây Nguyên": "MT", "Miền Nam": "MN", "Miền Tây": "MTY"}
sheet("DM_MIEN", "Miền kinh doanh", [("MaMien", "pk", 10, "MB, MT, MN, MTY", None), ("TenMien", "in", 28, "", None)],
      [[v, k] for k, v in regs.items()], "MaMien", "Kinh doanh", "Khi đổi cơ cấu", "Danh mục")

pv_rows, pv_id = [], {}
for i, p in enumerate(PV, 1):
    pid = f"T{i:02d}"; pv_id[p["name"]] = pid
    pv_rows.append([pid, p["name"], p.get("region", ""), "; ".join(p.get("merged", [])), p.get("capital", "")])
sheet("DM_TINH", "34 tỉnh, thành mới (từ 01/07/2025)", [("MaTinh", "pk", 9, "T01…T34", None), ("TenTinh", "in", 22, "Tên chính thức", None), ("VungKinhTe", "in", 26, "", None), ("GopTuTinhCu", "opt", 40, "Các tỉnh cũ sáp nhập", None), ("TrungTamHanhChinh", "opt", 20, "", None)],
      pv_rows, "MaTinh", "Kinh doanh", "Khi đổi địa giới", "Danh mục")

old_rows, old_id = [], {}
for i, r in enumerate(sorted(PL["cover63"]["rows"], key=lambda r: fold(r["old"])), 1):
    oid = f"TC{i:02d}"; old_id[r["old"]] = oid
    old_rows.append([oid, r["old"], pv_id.get(r["new"], ""), r["st"]])
sheet("DM_TINH_CU", "63 tỉnh cũ (trước sáp nhập) → tỉnh mới; dùng cho kế hoạch phủ 63 đại lý",
      [("MaTinhCu", "pk", 10, "TC01…TC63", None), ("TenTinhCu", "in", 20, "", None), ("MaTinh", "fk:DM_TINH", 10, "Tỉnh mới chứa tỉnh cũ", None), ("TrangThaiPhu2027", "opt", 16, "c1 = có cấp 1; c2 = có cấp 2; plan = đã có kế hoạch; trong = chưa có đại lý", None)],
      old_rows, "MaTinhCu", "Phát triển đại lý", "Khi đổi kế hoạch", "Danh mục")

# đại lý: cấp 1 trước để gán cấp 2 → cấp 1
dl_rows, dl_id, key_id = [], {}, {}
dealers = sorted(N["dealers"], key=lambda d: (d["tier"] != "C1", d["id"]))
for d in dealers:
    did = f"DL{d['id']:03d}"; dl_id[d["name"]] = did
    if d.get("salesKey"): key_id[d["salesKey"]] = did
par = {}
for p in B["points"]:
    if p.get("c2id"):
        par[fold(p["name"])] = key_id.get(p["c1"], "")
def parent(d):
    if d["tier"] == "C1": return ""
    f = fold(d["name"])
    for k, v in par.items():
        if k and (k in f or f.endswith(k)): return v
    STOP = r"\b(o to|tm|xnk|dv|mtv|dau tu|van tai|xay dung|tmdv|thuong mai|auto|cn|ct|dt|do thanh)\b"
    for c in dealers:
        if c["tier"] != "C1": continue
        k = re.sub(r"\s+", " ", re.sub(STOP, " ", fold(c["name"]))).strip()
        if len(k) >= 4 and re.search(r"\b" + re.escape(k) + r"\b", f): return dl_id[c["name"]]
    return ""
O63 = J("old63.json")["f"]
def pip(x, y, poly):
    ins = False
    for ring in poly:
        for i in range(len(ring)):
            (x1, y1), (x2, y2) = ring[i - 1], ring[i]
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: ins = not ins
    return ins
def old_of(d):
    if fold(d["name"]).find("tan van") >= 0: return old_id.get("Bình Dương", "")   # Dĩ An, sát ranh (giống tools_cover_63.py)
    cand = [r["old"] for r in PL["cover63"]["rows"] if pv_id.get(r["new"]) == pv_id.get(d["province"])]
    for r in PL["cover63"]["rows"]:
        if r["old"] in cand and any(fold(x[0]) and (fold(x[0]) in fold(d["name"]) or fold(d["name"]) in fold(x[0])) for x in r.get("dealers", [])): return old_id[r["old"]]
    for o in O63:
        if o["n"] in cand and any(pip(d["lng"], d["lat"], [ring] if isinstance(ring[0][0], (int, float)) else ring) for ring in o["p"]): return old_id[o["n"]]
    best, bd = "", 9e9
    for o in O63:
        if o["n"] not in cand: continue
        for ring in o["p"]:
            pts = ring if isinstance(ring[0][0], (int, float)) else ring[0]
            for x, y in pts[::3]:
                dd = (x - d["lng"]) ** 2 + (y - d["lat"]) ** 2
                if dd < bd: best, bd = old_id[o["n"]], dd
    return best
for d in dealers:
    dl_rows.append([dl_id[d["name"]], d["name"], d.get("salesKey") or "", d["tier"], parent(d), regs.get(d["region"], ""), pv_id.get(d["province"], ""), old_of(d),
                    re.sub(r"(Nhà|nhà)\s+(ông|bà)\s+[^,]+", r"\1 riêng", d.get("addr") or ""), d["lat"], d["lng"], "HĐMB", "Đang hoạt động", None])
sheet("DM_DAI_LY", "Đại lý cấp 1, cấp 2 Đô Thành (50 điểm hiện có; thêm điểm mới vào cuối, không đổi mã cũ)",
      [("MaDL", "pk", 9, "DL001…; không tái sử dụng mã của đại lý đã ngừng", None), ("TenDaiLy", "in", 30, "Tên giao dịch", None), ("TenTrongBaoCao", "opt", 16, "Tên viết tắt trong TDBH, file thưởng (ví dụ ĐT Đông Nam)", None),
       ("Cap", "in", 6, "C1 hoặc C2", None), ("MaDLCap1", "fk:DM_DAI_LY", 11, "Cấp 2 ghi mã đại lý cấp 1 quản lý; cấp 1 để trống", None), ("MaMien", "fk:DM_MIEN", 8, "", None),
       ("MaTinh", "fk:DM_TINH", 8, "Tỉnh mới", None), ("MaTinhCu", "fk:DM_TINH_CU", 10, "Tỉnh cũ (để tính phủ 63 tỉnh)", None), ("DiaChi", "in", 46, "Địa chỉ doanh nghiệp (không ghi tên người)", None),
       ("ViDo", "opt", 10, "Tọa độ Google Maps", "0.000000"), ("KinhDo", "opt", 10, "", "0.000000"), ("HinhThucMuaChinh", "opt", 12, "HĐMB / MBTB / Ký gửi", None),
       ("TrangThai", "in", 14, "Đang hoạt động / Tạm dừng / Ngừng / Dự kiến", None), ("NgayHopTac", "opt", 12, "dd/mm/yyyy", "dd/mm/yyyy")],
      dl_rows, "MaDL", "Phát triển đại lý", "Khi có thay đổi", "Danh mục")
_w = wb["DM_DAI_LY"]
for rr in range(2, _w.max_row + 1):
    if _w.cell(rr, 4).value == "C2" and not _w.cell(rr, 5).value:
        _w.cell(rr, 5).fill = YEL; _w.cell(rr, 5).comment = Comment("Cần anh xác nhận đại lý cấp 1 quản lý điểm này", "DAC")
for L, vals in [("D", "C1,C2"), ("L", "HĐMB,MBTB,Ký gửi"), ("M", "Đang hoạt động,Tạm dừng,Ngừng,Dự kiến")]:
    dv = DataValidation(type="list", formula1=f'"{vals}"', allow_blank=True); wb["DM_DAI_LY"].add_data_validation(dv); dv.add(f"{L}2:{L}2000")

st_rows = []
for s in N["stations"]:
    st_rows.append([f"TR{s['id']:02d}", s["name"], pv_id.get(s["province"], ""), "", s.get("address", ""), s["lat"], s["lng"]])
sheet("DM_TRAM", "Trạm dịch vụ ủy quyền", [("MaTram", "pk", 8, "TR01…", None), ("TenTram", "in", 34, "", None), ("MaTinh", "fk:DM_TINH", 8, "", None), ("MaDL", "fk:DM_DAI_LY", 9, "Nếu trạm thuộc đại lý", None),
      ("DiaChi", "in", 46, "", None), ("ViDo", "opt", 10, "", "0.000000"), ("KinhDo", "opt", 10, "", "0.000000")], st_rows, "MaTram", "Dịch vụ", "Khi có thay đổi", "Danh mục")

dong = {"MISSU": "MISSU", "IZ Series": "IZ", "JP Series": "JP", "DAEWOO TRUCKS": "DW"}
sheet("DM_DONG_XE", "Dòng xe", [("MaDong", "pk", 9, "", None), ("TenDong", "in", 18, "", None), ("PhanKhuc", "in", 30, "", None)],
      [[dong[g["group"]], g["group"], g["seg"]] for g in P["groups"]], "MaDong", "Kinh doanh", "Khi có dòng mới", "Danh mục")
md_rows = []
for g in P["groups"]:
    for m in g["models"]:
        pr = P["prices"].get(m) or [None, None]
        md_rows.append([re.sub(r"\s+", "-", m.upper()), m, dong[g["group"]], None, None, pr[0], pr[1] if len(pr) > 1 else pr[0], "01/11/2026"])
sheet("DM_MODEL", "Model xe (mã không dấu cách). Giá lẻ công bố T11/2026, triệu đồng, đã gồm VAT",
      [("MaModel", "pk", 14, "Ví dụ IZ50S, IZ50M-PLUS", None), ("TenModel", "in", 16, "", None), ("MaDong", "fk:DM_DONG_XE", 9, "", None), ("TaiTrongKg", "opt", 11, "Tải trọng cho phép, kg", "#,##0"),
       ("NhienLieu", "opt", 10, "Dầu / Xăng / Điện", None), ("GiaLeTu_tr", "opt", 11, "Giá lẻ thấp nhất (triệu)", "#,##0"), ("GiaLeDen_tr", "opt", 11, "Giá lẻ cao nhất (triệu)", "#,##0"), ("NgayHieuLucGia", "opt", 13, "", "dd/mm/yyyy")],
      md_rows, "MaModel", "Kinh doanh", "Khi đổi bảng giá", "Danh mục")
sheet("DM_THUNG", "Loại thùng", [("MaThung", "pk", 9, "", None), ("TenThung", "in", 22, "", None)],
      [["TL", "Thùng lửng"], ["TMB", "Thùng mui bạt"], ["TK", "Thùng kín"], ["CS", "Chassis"], ["XTL", "Xe tập lái"], ["VAN", "Van"], ["TDL", "Thùng đông lạnh"], ["BEN", "Ben tự đổ"], ["DK", "Đầu kéo"], ["KHAC", "Khác"]],
      "MaThung", "Kinh doanh", "Khi có loại mới", "Danh mục")
sheet("DM_TVBH", "Tư vấn bán hàng: CHỈ MÃ. Họ tên, SĐT giữ ở hồ sơ nhân sự, không đưa lên bản đồ",
      [("MaTVBH", "pk", 12, "Mã nhân sự", None), ("MaDL", "fk:DM_DAI_LY", 9, "", None), ("TrangThai", "in", 14, "Đang làm / Nghỉ", None), ("NgayVao", "opt", 12, "", "dd/mm/yyyy")],
      [{"__ex": 1, "v": ["TV0001", "DL001", "Đang làm", "01/03/2025"]}], "MaTVBH", "Nhân sự", "Hằng tháng", "Danh mục")
sheet("DM_KHACH_DN", "Khách hàng DOANH NGHIỆP (thông tin công khai). Khách cá nhân chỉ ghi mã ở hóa đơn",
      [("MaKhach", "pk", 11, "KH000001…", None), ("TenDoanhNghiep", "in", 34, "", None), ("MaSoThue", "opt", 13, "", "@"), ("Nganh", "opt", 18, "Ngành chính", None), ("MaTinh", "fk:DM_TINH", 8, "", None),
       ("DiaChi", "opt", 40, "", None), ("QuyMoDoiXe", "opt", 10, "Số xe đang dùng", "#,##0")],
      [{"__ex": 1, "v": ["KH000001", "Công ty TNHH Vận tải ABC (ví dụ)", "0312345678", "Logistics", "T29", "KCN Tân Bình, TP. Hồ Chí Minh", 12]}], "MaKhach", "Kinh doanh, CSKH", "Hằng tuần", "Danh mục")
alias = [[r[2], "DM_DAI_LY", r[0]] for r in dl_rows if r[2]]
alias += [["Đô Thành LA", "DM_DAI_LY", ""], ["Nhất Tín", "DM_DAI_LY", ""], ["Đô Thành TG", "DM_DAI_LY", ""], ["Hưng Viêt", "DM_DAI_LY", ""], ["Ngọc Thy", "DM_DAI_LY", ""]]
sheet("DM_TEN_KHAC", "Bảng quy đổi tên viết khác trong file cũ → mã chuẩn (xử lý lỗi DC-07: 20 tên chưa có trong danh mục)",
      [("TenGhiTrongFile", "pk", 30, "Tên đúng như trong file nguồn", None), ("LoaiDanhMuc", "in", 14, "DM_DAI_LY / DM_MODEL / DM_TINH", None), ("MaChuan", "in", 12, "Mã chuẩn tương ứng (để trống = cần anh xác nhận)", None)],
      alias, "TenGhiTrongFile", "Kinh doanh", "Khi phát sinh", "Danh mục")

# ---------- Giao dịch ----------
TX = [
 ("KE_HOACH", "Kế hoạch mua sỉ, bán lẻ theo tháng × đại lý × model", [("MaKH", "pk", 18, "KH-YYYYMM-MaDL-MaModel", None), ("Thang", "in", 9, "YYYY-MM", "@"), ("MaDL", "fk:DM_DAI_LY", 9, "", None), ("MaModel", "fk:DM_MODEL", 14, "", None), ("KH_MuaSi", "in", 9, "xe", "#,##0"), ("KH_BanLe", "in", 9, "xe", "#,##0"), ("GhiChu", "opt", 24, "", None)],
  ["KH-202612-DL001-IZ50S", "2026-12", "DL001", "IZ50S", 12, 10, ""], "Kinh doanh", "Đầu tháng"),
 ("HOA_DON_BAN_LE", "Bán lẻ = hóa đơn đại lý xuất cho khách (NGUỒN DOANH SỐ CHÍNH THỨC)", [("MaHDLe", "pk", 16, "Số hóa đơn hoặc mã duy nhất", None), ("NgayHoaDon", "in", 11, "", "dd/mm/yyyy"), ("MaDL", "fk:DM_DAI_LY", 9, "", None), ("MaModel", "fk:DM_MODEL", 14, "", None), ("MaThung", "fk:DM_THUNG", 8, "", None),
   ("SoKhung", "in", 19, "Chỉ để đối chiếu giữa các file; bản đồ KHÔNG lưu, không hiển thị", "@"), ("Mau", "opt", 8, "", None), ("GiaBan_tr", "opt", 9, "triệu, gồm VAT", "#,##0.0"), ("NgayThuDu100", "opt", 12, "Ngày thu đủ 100%", "dd/mm/yyyy"), ("NgayGiaoXe", "opt", 11, "", "dd/mm/yyyy"),
   ("MaTVBH", "fk:DM_TVBH", 10, "", None), ("LoaiKhach", "in", 10, "Cá nhân / Doanh nghiệp", None), ("MaKhach", "fk:DM_KHACH_DN", 11, "Chỉ khi khách là doanh nghiệp", None), ("MaTinhKhach", "fk:DM_TINH", 9, "Tỉnh đăng ký xe", None), ("LaFleet", "opt", 7, "Có nếu đơn ≥ 5 xe", None)],
  ["HD0001234", "15/11/2026", "DL001", "IZ50S", "TMB", "RLDXXXXXXXXX00001", "Trắng", 398, "18/11/2026", "20/11/2026", "TV0001", "Doanh nghiệp", "KH000001", "T29", ""], "Kinh doanh (đại lý gửi)", "Hằng ngày"),
 ("BAN_SI", "Hợp đồng DAC bán cho đại lý (HĐMB / MBTB / Ký gửi)", [("MaHDMB", "pk", 16, "Số hợp đồng", None), ("NgayHD", "in", 11, "", "dd/mm/yyyy"), ("MaDL", "fk:DM_DAI_LY", 9, "", None), ("MaModel", "fk:DM_MODEL", 14, "", None), ("MaThung", "fk:DM_THUNG", 8, "", None),
   ("SoKhung", "in", 19, "Đối chiếu, không lưu lên bản đồ", "@"), ("LoaiHD", "in", 9, "HĐMB (cọc 10%) / MBTB (5%) / Ký gửi", None), ("GiaBanDL_tr", "in", 10, "triệu", "#,##0.0"), ("TienCoc_tr", "opt", 10, "", "#,##0.0"), ("NgayThuDu100", "opt", 12, "", "dd/mm/yyyy")],
  ["HDMB-26-1101", "02/11/2026", "DL001", "IZ50S", "TMB", "RLDXXXXXXXXX00001", "HĐMB", 355, "=H2*10%", "15/11/2026"], "Kế toán", "Hằng ngày"),
 ("TON_DAI_LY", "Tồn tại đại lý từng xe, chốt theo ngày", [("MaTon", "pk", 22, "NgayChot-SoKhung", None), ("NgayChot", "in", 11, "", "dd/mm/yyyy"), ("MaDL", "fk:DM_DAI_LY", 9, "", None), ("SoKhung", "in", 19, "", "@"), ("MaModel", "fk:DM_MODEL", 14, "", None), ("MaThung", "fk:DM_THUNG", 8, "", None),
   ("Mau", "opt", 8, "", None), ("LoaiHD", "in", 9, "", None), ("NgayNhap", "in", 11, "Ngày đại lý nhận xe", "dd/mm/yyyy"), ("TuoiTonNgay", "f", 10, "= NgayChot − NgayNhap", "0"), ("NhomTuoi", "f", 10, "0-90 / 91-180 / 181-365 / >365", None)],
  ["20261130-00001", "30/11/2026", "DL001", "RLDXXXXXXXXX00002", "IZ50S", "TK", "Trắng", "HĐMB", "15/08/2026", "=IF(OR(B2=\"\",I2=\"\"),\"\",B2-I2)", "=IF(J2=\"\",\"\",IF(J2<=90,\"0-90\",IF(J2<=180,\"91-180\",IF(J2<=365,\"181-365\",\">365\"))))"], "Kinh doanh (đại lý gửi)", "Hằng tuần"),
 ("KHO_NHA_MAY", "Kho DAC tại nhà máy từng xe", [("MaKho", "pk", 22, "NgayChot-SoKhung", None), ("NgayChot", "in", 11, "", "dd/mm/yyyy"), ("SoKhung", "in", 19, "", "@"), ("MaModel", "fk:DM_MODEL", 14, "", None), ("MaThung", "fk:DM_THUNG", 8, "", None), ("Mau", "opt", 8, "", None),
   ("TrangThai", "in", 14, "Thành phẩm / Chờ thùng / Chassis / CKD / Ký gửi khách", None), ("NgayNhapKho", "in", 12, "", "dd/mm/yyyy"), ("TuoiNgay", "f", 9, "", "0")],
  ["20261130-00003", "30/11/2026", "RLDXXXXXXXXX00003", "IZ65M-PLUS", "TK", "Trắng", "Thành phẩm", "01/10/2026", "=IF(OR(B2=\"\",H2=\"\"),\"\",B2-H2)"], "Kho, Sản xuất", "Hằng tuần"),
 ("CONG_NO", "Công nợ đại lý theo hợp đồng, chốt theo ngày; kế toán xác nhận", [("MaCN", "pk", 22, "NgayChot-MaHDMB", None), ("NgayChot", "in", 11, "", "dd/mm/yyyy"), ("MaDL", "fk:DM_DAI_LY", 9, "", None), ("MaHDMB", "fk:BAN_SI", 16, "", None),
   ("PhaiThu_tr", "in", 10, "triệu", "#,##0.0"), ("DaThu_tr", "in", 10, "triệu", "#,##0.0"), ("ConNo_tr", "f", 10, "= PhaiThu − DaThu", "#,##0.0"), ("HanThanhToan", "in", 12, "", "dd/mm/yyyy"), ("SoNgayQuaHan", "f", 11, "", "0"), ("NhomQuaHan", "f", 11, "Trong hạn / 1–30 / 31–60 / 61–90 / > 90", None),
   ("KeToanXacNhan", "in", 10, "Có / Chưa", None), ("NgayXacNhan", "opt", 12, "", "dd/mm/yyyy")],
  ["20261130-HDMB-26-1101", "30/11/2026", "DL001", "HDMB-26-1101", 355, 35.5, "=IF(E2=\"\",\"\",E2-F2)", "02/12/2026", "=IF(OR(B2=\"\",H2=\"\"),\"\",MAX(0,B2-H2))", "=IF(I2=\"\",\"\",IF(I2=0,\"Trong hạn\",IF(I2<=30,\"1–30\",IF(I2<=60,\"31–60\",IF(I2<=90,\"61–90\",\"> 90\")))))", "Có", "01/12/2026"], "Kế toán", "Hằng tuần"),
 ("THU_TIEN", "Tiền về từ đại lý", [("MaPhieu", "pk", 14, "", None), ("NgayThu", "in", 11, "", "dd/mm/yyyy"), ("MaDL", "fk:DM_DAI_LY", 9, "", None), ("MaHDMB", "fk:BAN_SI", 16, "", None), ("SoTien_tr", "in", 10, "", "#,##0.0"), ("HinhThuc", "opt", 12, "Chuyển khoản / Ngân hàng tài trợ", None)],
  ["PT-26-0001", "15/11/2026", "DL001", "HDMB-26-1101", 319.5, "Chuyển khoản"], "Kế toán", "Hằng ngày"),
 ("CHINH_SACH", "Chính sách bán hàng, khuyến mãi của DAC", [("MaCS", "pk", 12, "", None), ("SoVanBan", "in", 16, "", None), ("TuNgay", "in", 11, "", "dd/mm/yyyy"), ("DenNgay", "in", 11, "", "dd/mm/yyyy"), ("MaModel", "fk:DM_MODEL", 14, "Để trống = áp dụng mọi model", None),
   ("DoiTuong", "in", 12, "Đại lý / Khách / TVBH", None), ("LoaiHoTro", "in", 16, "Giảm giá / Hỗ trợ lãi / Thưởng / Quà", None), ("SoTien_tr", "opt", 10, "", "#,##0.0"), ("DieuKien", "opt", 40, "", None)],
  ["CS-26-12-01", "TB 250/2026/ĐT-TB", "01/12/2026", "31/12/2026", "IZ50S", "Khách", "Hỗ trợ lãi", 10, "Hóa đơn trong tháng 12"], "Kinh doanh", "Khi ban hành"),
 ("DICH_VU", "Dịch vụ, phụ tùng theo tháng × trạm", [("MaDV", "pk", 18, "DV-YYYYMM-MaTram", None), ("Thang", "in", 9, "YYYY-MM", "@"), ("MaTram", "fk:DM_TRAM", 8, "", None), ("LuotXe", "in", 9, "", "#,##0"), ("DoanhThuDV_tr", "in", 12, "", "#,##0.0"), ("DoanhThuPT_tr", "in", 12, "", "#,##0.0"), ("DiemHaiLong", "opt", 10, "thang 10 hoặc %", "0.0")],
  ["DV-202611-TR01", "2026-11", "TR01", 120, 350, 210, 8.6], "Dịch vụ", "Hằng tháng"),
 ("TAI_CHINH", "Chỉ số tài chính khối (đang thiếu, DC-12)", [("MaTC", "pk", 22, "TC-YYYYMM-ChiTieu", None), ("Thang", "in", 9, "", "@"), ("ChiTieu", "in", 22, "Tiền mặt / Nợ vay / Phải trả / Thuế phải nộp / Lợi nhuận gộp", None), ("GiaTri_tr", "in", 12, "", "#,##0.0"), ("Nguon", "opt", 26, "", None)],
  ["TC-202611-TIENMAT", "2026-11", "Tiền mặt", 1500, "Báo cáo quỹ 30/11"], "Tài chính", "Hằng tháng"),
 ("SU_KIEN_MKT", "Sự kiện marketing: lưu động, hội thảo, lái thử", [("MaSK", "pk", 12, "", None), ("Ngay", "in", 11, "", "dd/mm/yyyy"), ("MaTinh", "fk:DM_TINH", 8, "", None), ("MaDL", "fk:DM_DAI_LY", 9, "", None), ("Loai", "in", 14, "Lưu động / Hội thảo DN / Lái thử", None),
   ("SoKhach", "opt", 9, "", "#,##0"), ("SoLaiThu", "opt", 9, "", "#,##0"), ("SoDatCoc", "opt", 9, "", "#,##0"), ("ChiPhi_tr", "opt", 10, "", "#,##0.0")],
  ["SK-26-0001", "05/12/2026", "T29", "DL010", "Lưu động", 80, 12, 3, 25], "Marketing", "Sau mỗi sự kiện"),
 ("LEAD", "Khách tiềm năng: chỉ mã và thông tin doanh nghiệp; KHÔNG ghi tên, SĐT cá nhân", [("MaLead", "pk", 12, "", None), ("NgayTao", "in", 11, "", "dd/mm/yyyy"), ("Nguon", "in", 14, "Sự kiện / Web / Giới thiệu / Gọi ra", None), ("MaSK", "fk:SU_KIEN_MKT", 11, "", None), ("MaDL", "fk:DM_DAI_LY", 9, "", None),
   ("MaTinh", "fk:DM_TINH", 8, "", None), ("MaKhach", "fk:DM_KHACH_DN", 11, "Nếu là doanh nghiệp", None), ("MaModelQuanTam", "fk:DM_MODEL", 14, "", None), ("Nhom", "in", 6, "A / B / C / D", None), ("TrangThai", "in", 14, "Mới / Đang chăm sóc / Đặt cọc / Mua / Mất", None), ("MaHDLe", "fk:HOA_DON_BAN_LE", 14, "Khi đã mua", None)],
  ["LD-26-00001", "05/12/2026", "Sự kiện", "SK-26-0001", "DL010", "T29", "KH000001", "IZ50S", "A", "Đang chăm sóc", ""], "Kinh doanh, CSKH", "Hằng ngày"),
]
for name, desc, cols, ex, owner, freq in TX:
    sheet(name, desc, cols, [{"__ex": 1, "v": ex}], cols[0][0], owner, freq, "Giao dịch")
    ws = wb[name]
    for i, (h, t, *_ ) in enumerate(cols, 1):   # công thức kéo sẵn 2.000 dòng cho cột công thức
        if t == "f":
            tpl = ws.cell(2, i).value
            for r in range(3, 2001):
                ws.cell(r, i, re.sub(r"([A-Z])2\b", lambda m: m.group(1) + str(r), tpl)).font = f_formula
                ws.cell(r, i).number_format = ws.cell(2, i).number_format
for nm, L, vals in [("BAN_SI", "G", "HĐMB,MBTB,Ký gửi"), ("TON_DAI_LY", "H", "HĐMB,MBTB,Ký gửi"), ("HOA_DON_BAN_LE", "L", "Cá nhân,Doanh nghiệp"), ("CONG_NO", "K", "Có,Chưa"), ("LEAD", "I", "A,B,C,D")]:
    dv = DataValidation(type="list", formula1=f'"{vals}"', allow_blank=True); wb[nm].add_data_validation(dv); dv.add(f"{L}2:{L}20000")

# ---------- KIỂM TRA liên kết ----------
ws = wb.create_sheet("KIEM_TRA", 0)
ws["A1"] = "KIỂM TRA LIÊN KẾT MÃ (tự tính)"; ws["A1"].font = f_title
hdr = ["Sheet", "Cột khóa ngoại", "Trỏ tới", "Số dòng có mã", "Mã không có trong danh mục", "Trạng thái"]
for i, h in enumerate(hdr, 1):
    c = ws.cell(3, i, h); c.font = f_head; c.fill = fill(NAVY)
r = 4
for s in wb.worksheets:
    if s.title == "KIEM_TRA": continue
    for i in range(1, s.max_column + 1):
        cm = s.cell(1, i).comment
        if cm and "KHÓA NGOẠI" in cm.text:
            tgt = cm.text.split("→ ")[1].split(" ")[0]; L = get_column_letter(i)
            ws.cell(r, 1, s.title); ws.cell(r, 2, s.cell(1, i).value); ws.cell(r, 3, tgt)
            ws.cell(r, 4, f"=COUNTA({s.title}!{L}2:{L}5000)")
            ws.cell(r, 5, f"=SUMPRODUCT(({s.title}!{L}2:{L}5000<>\"\")*(COUNTIF({tgt}!$A$2:$A$2000,{s.title}!{L}2:{L}5000)=0))")
            ws.cell(r, 6, f"=IF(E{r}=0,\"Đạt\",\"Sửa \"&E{r}&\" mã\")")
            for c in range(1, 7): ws.cell(r, c).font = f_body
            r += 1
r0 = r + 1
ws.cell(r0, 1, "Trùng khóa chính").font = Font(name=F, bold=True)
for i, h in enumerate(["Sheet", "Khóa chính", "Số dòng", "Số mã trùng", "Trạng thái"], 1):
    c = ws.cell(r0 + 1, i, h); c.font = f_head; c.fill = fill(NAVY)
r = r0 + 2
for s in wb.worksheets:
    if s.title == "KIEM_TRA": continue
    ws.cell(r, 1, s.title); ws.cell(r, 2, s.cell(1, 1).value); ws.cell(r, 3, f"=COUNTA({s.title}!A2:A5000)")
    ws.cell(r, 4, f"=SUMPRODUCT(({s.title}!A2:A5000<>\"\")*(COUNTIF({s.title}!A2:A5000,{s.title}!A2:A5000)>1))")
    ws.cell(r, 5, f"=IF(D{r}=0,\"Đạt\",\"Trùng \"&D{r}&\" dòng\")")
    for c in range(1, 6): ws.cell(r, c).font = f_body
    r += 1
for L, w in zip("ABCDEF", [18, 18, 16, 14, 24, 16]): ws.column_dimensions[L].width = w

# ---------- HƯỚNG DẪN ----------
ws = wb.create_sheet("HUONG_DAN", 0)
ws["A1"] = "DATA MASTER NỘI BỘ ĐÔ THÀNH AUTO (DAC) · nguồn dữ liệu cho Bản đồ thị trường 3D"; ws["A1"].font = f_title
lines = [
 "Mục đích: một nơi nhập chuẩn cho mọi số liệu nội bộ; bản đồ đọc file này từ Google Drive, đối chiếu và cập nhật.",
 "Nguyên tắc 1: mỗi dòng có MÃ duy nhất ở cột A (khóa chính). Không đổi, không tái sử dụng mã cũ.",
 "Nguyên tắc 2: cột màu xanh ngọc là KHÓA NGOẠI: chỉ chọn mã có sẵn trong danh mục (có danh sách thả xuống). Mã mới: thêm vào danh mục trước.",
 "Nguyên tắc 3: doanh số chính thức = HOA_DON_BAN_LE (hóa đơn đại lý xuất cho khách). TDBH, ERP, CSI chỉ để đối chiếu.",
 "Nguyên tắc 4: số khung chỉ dùng để đối chiếu giữa các sheet; bản đồ không lưu, không hiển thị. Không ghi họ tên, SĐT khách cá nhân, biển số. TVBH chỉ ghi mã.",
 "Nguyên tắc 5: ngày dd/mm/yyyy; tháng YYYY-MM; tiền đơn vị TRIỆU đồng; số xe là số nguyên.",
 "Màu tiêu đề: xanh navy = khóa chính · xanh ngọc = khóa ngoại · xanh xám = nhập tay · xám = công thức (không nhập). Rê chuột lên tiêu đề để xem giải thích.",
 "Chữ nghiêng màu xanh dương ở dòng 2 các sheet giao dịch là DÒNG VÍ DỤ: xóa hoặc ghi đè khi nhập thật.",
 "Sau khi nhập: mở sheet KIEM_TRA, mọi dòng phải 'Đạt' (không còn mã lạ, không trùng mã) rồi mới tải lên Google Drive.",
 "Tải lên: Google Drive thư mục chung, giữ nguyên tên sheet và tên cột. Chia sẻ quyền xem cho tài khoản kết nối với Claude.",
]
for i, t in enumerate(lines, 3):
    ws.cell(i, 1, t).font = f_body
r = len(lines) + 4
for i, h in enumerate(["Sheet", "Nội dung", "Khóa chính", "Loại", "Tần suất cập nhật", "Bộ phận phụ trách"], 1):
    c = ws.cell(r, i, h); c.font = f_head; c.fill = fill(NAVY)
for row in SHEETS:
    r += 1
    for i, v in enumerate(row, 1): ws.cell(r, i, v).font = f_body
r += 2
ws.cell(r, 1, "Sơ đồ liên kết chính").font = Font(name=F, bold=True, size=11)
for t in ["DM_MIEN ← DM_DAI_LY → DM_TINH ← DM_TINH_CU", "DM_DAI_LY (cấp 2) → DM_DAI_LY (cấp 1) qua MaDLCap1",
          "KE_HOACH, HOA_DON_BAN_LE, BAN_SI, TON_DAI_LY, CONG_NO, THU_TIEN, SU_KIEN_MKT, LEAD → DM_DAI_LY", "mọi giao dịch xe → DM_MODEL → DM_DONG_XE; DM_THUNG",
          "CONG_NO, THU_TIEN → BAN_SI (MaHDMB) · HOA_DON_BAN_LE → DM_TVBH, DM_KHACH_DN · LEAD → SU_KIEN_MKT, HOA_DON_BAN_LE · DICH_VU → DM_TRAM"]:
    r += 1; ws.cell(r, 1, "• " + t).font = f_body
ws.column_dimensions["A"].width = 20; ws.column_dimensions["B"].width = 70
for L in "CDEF": ws.column_dimensions[L].width = 18
wb.save(OUT); print("OK", OUT, len(wb.sheetnames), "sheet")
