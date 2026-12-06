#!/usr/bin/env python3
"""DAC DIRP DATABASE: một database thống nhất cho toàn khối kinh doanh Đô Thành Auto (Google Sheets trước, PostgreSQL sau).
Gộp 3 nguồn: (1) file mẫu "DAC Database – Google Sheets Edition" của anh Duy (31 sheet), (2) Data Master nội bộ (tools_data_master.py),
(3) đặc tả DAC Intelligent Revenue Platform (DIRP v1.0): lead, sự kiện, SLA, lái thử, giao xe, clawback có bằng chứng, POSM, khuyến mãi
có baseline, chi phí quảng cáo, attribution, đối soát, AI Agent có phê duyệt, Web Intelligence.
- Danh mục điền sẵn từ dữ liệu bản đồ: 34 tỉnh, 63 tỉnh cũ, 50 đại lý (cấp 1, cấp 2), trạm dịch vụ, dòng xe, model, giá, đối thủ.
- Bảng giao dịch: 1 chuỗi ví dụ (chữ nghiêng xanh) nối mã xuyên suốt từ lead đến hóa đơn, công nợ, dịch vụ, clawback.
- Tên sheet, tên cột snake_case tiếng Anh (giữ theo file mẫu, chuyển thẳng sang PostgreSQL/Prisma); giải thích tiếng Việt ở chú thích tiêu đề,
  sheet 02_data_dictionary.
Dùng: python3 tools_dirp_master.py <ra.xlsx> [--users danh_sach_nhan_su.xlsx]"""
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
USERS_XLSX = sys.argv[sys.argv.index("--users") + 1] if "--users" in sys.argv else None   # danh sách nhân sự anh gửi
N, P, PV, PL, B = J("network.json"), J("products.json"), J("provinces.json"), J("plan2027.json"), J("bonus2026.json")
COMP, CNET = J("competitors.json"), J("compnet.json")
ROWS_F = 1000                      # số dòng kéo sẵn công thức

F = "Arial"
NAVY, TEAL, SLATE, GREY, RED = "0B2A4F", "137260", "3A4F6B", "6B7280", "8B1E2D"
f_head = Font(name=F, bold=True, color="FFFFFF", size=10)
f_body = Font(name=F, size=10)
f_ex = Font(name=F, size=10, italic=True, color="0000FF")
f_formula = Font(name=F, size=10, color="000000")
f_title = Font(name=F, bold=True, size=14, color=NAVY)
f_h2 = Font(name=F, bold=True, size=11, color=NAVY)
fill = lambda c: PatternFill("solid", fgColor=c)
thin = Border(bottom=Side(style="thin", color="D0D7E2"))
YEL = fill("FFF7CC")
DT, D, VND, INT, PCT = "dd/mm/yyyy hh:mm", "dd/mm/yyyy", "#,##0", "#,##0", "0.0%"

def fold(s):
    s = unicodedata.normalize("NFD", str(s or "")).replace("đ", "d").replace("Đ", "D")
    return re.sub(r"[^a-z0-9]+", " ", "".join(c for c in s if unicodedata.category(c) != "Mn").lower()).strip()
q = lambda name: "'%s'" % name    # tên sheet bắt đầu bằng số phải đặt trong nháy đơn

wb = Workbook(); wb.remove(wb.active)
META = []      # (sheet, module, mô tả, khóa chính, nguồn nhập, tần suất, bộ phận, mức bảo mật)
COLS = []      # (sheet, cột, loại, bắt buộc, khóa ngoại, PII, định dạng, mô tả)
FKS = []       # (sheet, cột, sheet đích)
TYPE_TAG = {"pk": "KHÓA CHÍNH (duy nhất, không đổi)", "f": "CÔNG THỨC (không nhập)", "opt": "Không bắt buộc", "in": "Bắt buộc",
            "pii": "DỮ LIỆU CÁ NHÂN (PII): chỉ người có quyền xem; KHÔNG đưa lên bản đồ, báo cáo, AI bên ngoài", "piio": "DỮ LIỆU CÁ NHÂN (PII), không bắt buộc"}

def sheet(name, module, desc, cols, rows, owner, freq, source, sec="Nội bộ"):
    """cols: (tên cột, loại, độ rộng, ghi chú, định dạng). loại: pk | fk:SHEET | fko:SHEET (không bắt buộc) | in | opt | f | pii | piio"""
    ws = wb.create_sheet(name); META.append((name, module, desc, cols[0][0], source, freq, owner, sec))
    for i, (h, t, w, note, fmt) in enumerate(cols, 1):
        c = ws.cell(1, i, h); c.font = f_head; c.alignment = Alignment(wrap_text=True, vertical="center")
        isfk = t.startswith("fk")
        c.fill = fill(NAVY if t == "pk" else TEAL if isfk else GREY if t == "f" else RED if t.startswith("pii") else SLATE)
        tag = TYPE_TAG.get(t) or ("KHÓA NGOẠI → " + t.split(":")[1] + (" (chọn trong danh sách)" if t.startswith("fk:") else " (không bắt buộc, chọn trong danh sách)"))
        c.comment = Comment(f"{tag}\n{note}", "DAC"); c.comment.width, c.comment.height = 320, 120
        ws.column_dimensions[get_column_letter(i)].width = w
        COLS.append((name, h, "khóa chính" if t == "pk" else "khóa ngoại" if isfk else "công thức" if t == "f" else "nhập",
                     "Có" if t in ("pk", "in", "pii") or t.startswith("fk:") else "Không", t.split(":")[1] if isfk else "", "Có" if t.startswith("pii") else "", fmt or "", note))
        if isfk: FKS.append((name, h, t.split(":")[1]))
    ws.row_dimensions[1].height = 34
    for r, row in enumerate(rows, 2):
        ex = isinstance(row, dict) and row.get("__ex"); vals = row["v"] if isinstance(row, dict) else row
        for i, v in enumerate(vals, 1):
            if isinstance(v, str) and re.fullmatch(r"\d{2}/\d{2}/\d{4}", v): v = datetime.datetime.strptime(v, "%d/%m/%Y")
            elif isinstance(v, str) and re.fullmatch(r"\d{2}/\d{2}/\d{4} \d{2}:\d{2}", v): v = datetime.datetime.strptime(v, "%d/%m/%Y %H:%M")
            c = ws.cell(r, i, v); c.border = thin
            c.font = f_formula if isinstance(v, str) and v.startswith("=") else f_ex if ex else f_body
            fmt = cols[i - 1][4]
            if fmt: c.number_format = fmt
    # công thức kéo sẵn
    for i, (h, t, *_ ) in enumerate(cols, 1):
        if t == "f" and rows:
            tpl = ws.cell(2, i).value
            if isinstance(tpl, str) and tpl.startswith("="):
                for r in range(3, ROWS_F + 1):
                    ws.cell(r, i, re.sub(r"(?<![A-Za-z'!$])([A-Z]{1,2})2\b", lambda m: m.group(1) + str(r), tpl)).font = f_formula
                    ws.cell(r, i).number_format = ws.cell(2, i).number_format
    ws.freeze_panes = "B2"; ws.auto_filter.ref = f"A1:{get_column_letter(len(cols))}{max(2, len(rows) + 1)}"
    ws.conditional_formatting.add("A2:A5000", FormulaRule(formula=['AND(A2<>"",COUNTIF($A$2:$A$5000,A2)>1)'], fill=fill("F8C4C4")))
    for i, (h, t, *_ ) in enumerate(cols, 1):
        if t.startswith("fk"):
            tgt = t.split(":")[1]; L = get_column_letter(i)
            dv = DataValidation(type="list", formula1=f"={q(tgt)}!$A$2:$A$3000", allow_blank=True, showErrorMessage=True,
                                errorTitle="Mã không có trong danh mục", error=f"Chọn mã có trong sheet {tgt}. Mã mới: thêm vào {tgt} trước.")
            ws.add_data_validation(dv); dv.add(f"{L}2:{L}20000")
    return ws

def pick(name, col, values):
    """danh sách chọn cố định cho cột trạng thái"""
    ws = wb[name]; hdr = [c.value for c in ws[1]]; L = get_column_letter(hdr.index(col) + 1)
    dv = DataValidation(type="list", formula1='"%s"' % ",".join(values), allow_blank=True, showErrorMessage=True, error="Chọn giá trị trong danh sách")
    ws.add_data_validation(dv); dv.add(f"{L}2:{L}20000")
EX = lambda *v: {"__ex": 1, "v": list(v)}
fk = lambda s: "fk:" + s
fko = lambda s: "fko:" + s

# =====================================================================  10 – DANH MỤC (MASTER DATA)
regs = {"Miền Bắc": "MB", "Miền Trung - Tây Nguyên": "MT", "Miền Nam": "MN", "Miền Tây": "MTY"}
sheet("10_regions", "Danh mục", "Miền kinh doanh", [("region_id", "pk", 10, "MB, MT, MN, MTY", None), ("region_name", "in", 26, "", None), ("manager_user_id", fko("16_users"), 14, "Giám đốc vùng (08_org_positions CV-VG-xx)", None)],
      [[v, k, None] for k, v in regs.items()], "Kinh doanh", "Khi đổi cơ cấu", "Có sẵn")
pv_id, rows = {}, []
for i, p in enumerate(PV, 1):
    pid = f"T{i:02d}"; pv_id[p["name"]] = pid
    rows.append([pid, p["name"], p.get("region", ""), "; ".join(p.get("merged", [])), p.get("capital", "")])
sheet("11_provinces", "Danh mục", "34 tỉnh, thành mới (từ 01/07/2025)", [("province_id", "pk", 10, "T01…T34", None), ("province_name", "in", 22, "", None), ("economic_region", "in", 26, "Vùng kinh tế", None),
      ("merged_from", "opt", 40, "Tỉnh cũ sáp nhập", None), ("admin_center", "opt", 20, "", None)], rows, "Kinh doanh", "Khi đổi địa giới", "Có sẵn")
old_id, rows = {}, []
for i, r in enumerate(sorted(PL["cover63"]["rows"], key=lambda r: fold(r["old"])), 1):
    oid = f"TC{i:02d}"; old_id[r["old"]] = oid; rows.append([oid, r["old"], pv_id.get(r["new"], ""), r["st"]])
sheet("12_old_provinces", "Danh mục", "63 tỉnh cũ → tỉnh mới; dùng cho kế hoạch phủ 63 đại lý", [("old_province_id", "pk", 12, "TC01…TC63", None), ("old_province_name", "in", 20, "", None),
      ("province_id", fk("11_provinces"), 11, "", None), ("coverage_2027", "opt", 14, "c1 / c2 / plan / trong", None)], rows, "Phát triển đại lý", "Khi đổi kế hoạch", "Có sẵn")

# đại lý (logic gán cấp 1, tỉnh cũ giống tools_data_master.py)
dl_id, key_id = {}, {}
dealers = sorted(N["dealers"], key=lambda d: (d["tier"] != "C1", d["id"]))
for d in dealers:
    dl_id[d["name"]] = f"DL{d['id']:03d}"
    if d.get("salesKey"): key_id[d["salesKey"]] = dl_id[d["name"]]
par = {fold(p["name"]): key_id.get(p["c1"], "") for p in B["points"] if p.get("c2id")}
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
    if fold(d["name"]).find("tan van") >= 0: return old_id.get("Bình Dương", "")
    cand = [r["old"] for r in PL["cover63"]["rows"] if pv_id.get(r["new"]) == pv_id.get(d["province"])]
    for r in PL["cover63"]["rows"]:
        if r["old"] in cand and any(fold(x[0]) and (fold(x[0]) in fold(d["name"]) or fold(d["name"]) in fold(x[0])) for x in r.get("dealers", [])): return old_id[r["old"]]
    for o in O63:
        if o["n"] in cand and any(pip(d["lng"], d["lat"], [ring] if isinstance(ring[0][0], (int, float)) else ring) for ring in o["p"]): return old_id[o["n"]]
    best, bd = "", 9e9
    for o in O63:
        if o["n"] not in cand: continue
        for ring in o["p"]:
            for x, y in (ring if isinstance(ring[0][0], (int, float)) else ring[0])[::3]:
                dd = (x - d["lng"]) ** 2 + (y - d["lat"]) ** 2
                if dd < bd: best, bd = old_id[o["n"]], dd
    return best
rows = [[dl_id[d["name"]], d["name"], d.get("salesKey") or "", d["tier"], parent(d), regs.get(d["region"], ""), pv_id.get(d["province"], ""), old_of(d),
         re.sub(r"(Nhà|nhà)\s+(ông|bà)\s+[^,]+", r"\1 riêng", d.get("addr") or ""), d["lat"], d["lng"], "HĐMB", "ACTIVE", None, None] for d in dealers]
sheet("13_dealers", "Danh mục", "Đại lý cấp 1, cấp 2 (50 điểm; thêm điểm mới vào cuối, không đổi mã cũ). Cấp 2 chưa gắn cấp 1 thì để trống: chính là đại lý cấp 2",
      [("dealer_id", "pk", 9, "DL001…; không tái sử dụng mã đã ngừng", None), ("dealer_name", "in", 30, "Tên giao dịch", None), ("report_name", "opt", 16, "Tên viết tắt trong TDBH, file thưởng", None),
       ("tier", "in", 6, "C1 / C2", None), ("parent_dealer_id", fko("13_dealers"), 12, "Cấp 2 có cấp 1 quản lý thì ghi mã cấp 1; trống = đại lý cấp 2 (không qua cấp 1)", None), ("region_id", fk("10_regions"), 9, "", None),
       ("province_id", fk("11_provinces"), 10, "Tỉnh mới", None), ("old_province_id", fk("12_old_provinces"), 12, "Tỉnh cũ (phủ 63 tỉnh)", None), ("address", "in", 44, "Địa chỉ doanh nghiệp (không ghi tên người)", None),
       ("lat", "opt", 10, "", "0.000000"), ("lng", "opt", 10, "", "0.000000"), ("main_contract_type", "opt", 12, "HĐMB / MBTB / Ký gửi", None),
       ("status", "in", 11, "ACTIVE / PAUSED / CLOSED / PLANNED", None), ("start_date", "opt", 11, "", D), ("manager_user_id", fko("16_users"), 13, "Người quản lý đại lý", None)],
      rows, "Phát triển đại lý", "Khi có thay đổi", "Có sẵn")
pick("13_dealers", "tier", ["C1", "C2"]); pick("13_dealers", "status", ["ACTIVE", "PAUSED", "CLOSED", "PLANNED"]); pick("13_dealers", "main_contract_type", ["HĐMB", "MBTB", "Ký gửi"])
sheet("14_service_stations", "Danh mục", "Trạm dịch vụ ủy quyền", [("station_id", "pk", 9, "TR01…", None), ("station_name", "in", 34, "", None), ("province_id", fk("11_provinces"), 10, "", None),
      ("dealer_id", fko("13_dealers"), 10, "Nếu trạm thuộc đại lý", None), ("address", "in", 44, "", None), ("lat", "opt", 10, "", "0.000000"), ("lng", "opt", 10, "", "0.000000"), ("is_3s", "opt", 7, "Có / Không", None)],
      [[f"TR{s['id']:02d}", s["name"], pv_id.get(s["province"], ""), "", s.get("address", ""), s["lat"], s["lng"], ""] for s in N["stations"]], "Dịch vụ", "Khi có thay đổi", "Có sẵn")

# ---- SƠ ĐỒ TỔ CHỨC theo "Đô Thành AI Company" (136 AI, 16 khối; data_src/ai136.json) + nhân sự thật (--users: Báo cáo danh sách lao động)
AI = J("data_src/ai136.json")["K"]
KCODE = [k["a"][0]["id"].split("-")[0] for k in AI]           # DH, KD, VG, DL, FL, MK, CS, DV, PT, KH, TT, TC, PC, PL, NS, IT
HEAD_TITLE = "PGĐ Khối Kinh doanh"
DEPTS = [(c, k["name"], "" if c == "DH" else "DH", k["rev"], len(k["a"])) for c, k in zip(KCODE, AI)]
DEPTS.insert(2, ("HT", "Hỗ trợ hành chính bán hàng", "KD", "Phó phòng Bộ phận hỗ trợ", 0))   # anh Duy xác nhận 06/12/2026: bộ phận hỗ trợ (admin, phân tích dữ liệu) thuộc Phòng Kinh doanh
REV = {c: r for c, _, _, r, _ in DEPTS}
sheet("09_departments", "Tổ chức", "16 khối theo sơ đồ 136 AI của anh Duy: mỗi khối có một vị trí duyệt (quản lý khối); trên các khối là PGĐ Khối Kinh doanh",
      [("department_id", "pk", 9, "Mã khối = tiền tố mã AI (DH-01…)", None), ("department_name", "in", 32, "Tên theo sơ đồ 136 AI", None), ("parent_department_id", fko("09_departments"), 9, "", None),
       ("manager_position", "in", 28, "Vị trí duyệt của khối (theo sơ đồ)", None), ("ai_agents", "in", 7, "Số AI trong khối", INT),
       ("manager_user_id", fko("16_users"), 12, "Người đang giữ vị trí (từ 08_org_positions; khối 4 vùng: vùng đầu tiên có người)", None), ("staffing", "f", 22, "", None)],
      [list(d) + [None, None] for d in DEPTS], "Khối Kinh doanh", "Khi đổi cơ cấu", "Sơ đồ 136 AI")

# vai trò: cấp duyệt 3 PGĐ Khối · 2 quản lý khối/vùng · 1 phó phòng, tổ trưởng (khi được ủy quyền), quản lý đại lý · 0 nhân viên
ROLES = [
 ("HEAD_SALES", "PGĐ Khối Kinh doanh", 3, "DH", "Duyệt cấp cuối mọi việc HIGH, CRITICAL của khối; vượt thẩm quyền khối thì trình Ban Tổng giám đốc bằng văn bản", "ALL"),
 ("DEPT_MGR", "Quản lý khối (trưởng phòng, kế toán trưởng, phụ trách)", 2, None, "Duyệt cấp 1 việc thuộc khối mình (owner_department_id ở 03_approval_matrix) trong hạn mức phân quyền; vượt hạn mức chuyển PGĐ Khối", "DEPARTMENT"),
 ("REGION_MGR", "Giám đốc vùng / khu vực", 2, "VG", "Như quản lý khối, trong phạm vi vùng: kế hoạch, báo giá, lead của đại lý trong vùng", "REGION"),
 ("DEPUTY", "Phó phòng / Tổ trưởng", 1, None, "Duyệt thay quản lý khối khi được ủy quyền bằng văn bản; còn lại như nhân viên", "DEPARTMENT"),
 ("STAFF", "Chuyên viên / Nhân viên", 0, None, "Nhập, xử lý, đề xuất trong khối mình; không tự duyệt", "DEPARTMENT"),
 ("ASSISTANT", "Trợ lý / Thư ký", 0, "DH", "Theo dõi việc, biên bản, văn bản điều hành; không duyệt", "ALL"),
 ("DEALER_MGR", "Quản lý đại lý (phía đại lý)", 1, None, "Xác nhận trong đại lý: phân lead, lịch hẹn, báo giá theo chính sách, giao xe, tồn kho", "DEALER"),
 ("SALES", "Tư vấn bán hàng đại lý (TVBH)", 0, None, "Lead, lịch hẹn, lái thử, báo giá của mình", "OWN"), ("SVC_ADV", "Cố vấn dịch vụ (trạm)", 0, "DV", "Lệnh sửa chữa, bảo hành", "DEALER"),
 ("TECH", "Kỹ thuật viên (trạm)", 0, "DV", "Công việc trong lệnh sửa chữa", "DEALER"),
 ("AI_AGENT", "AI (136 AI theo sơ đồ)", 0, "IT", "Tự chạy (T) trong nội bộ; Cần duyệt (D) soạn sẵn, người duyệt mới gửi; Tham mưu (R) chỉ đề xuất. Mọi việc ghi 92_ai_agent_actions", "DEPARTMENT")]
sheet("15_roles", "Tổ chức", "Vai trò và cấp duyệt: 3 PGĐ Khối · 2 quản lý khối/vùng · 1 phó phòng, tổ trưởng, quản lý đại lý · 0 nhân viên. Phạm vi: ALL / DEPARTMENT / REGION / DEALER / OWN",
      [("role_id", "pk", 12, "", None), ("role_name", "in", 34, "", None), ("approval_level", "in", 8, "0–3", INT), ("department_id", fko("09_departments"), 10, "Trống = theo khối của người dùng", None),
       ("permissions", "in", 64, "", None), ("data_scope", "in", 11, "", None)], [list(r) for r in ROLES], "Quản trị dữ liệu", "Khi đổi quy trình", "Có sẵn")

# ---- nhân sự (báo cáo danh sách lao động của HCNS). Chỉ lấy mã NV, họ tên, chức danh, khối, liên hệ công việc; KHÔNG lấy ngày sinh, giới tính
DEPT_BY_TITLE = [(r"pho giam doc", "DH"), (r"tro ly|thu ky", "DH"), (r"giam doc khu vuc|quan ly vung|phu trach vung", "VG"), (r"phat trien dai ly", "DL"),
                 (r"dich vu va phu tung|bao hanh|ky thuat", "DV"), (r"phu tung|khach hang du an", "PT"), (r"phan tich du lieu|admin|bo phan ho tro", "HT"), (r"cskh|cham soc", "CS"),
                 (r"su kien|marketing|digital|content", "MK"), (r"kinh doanh", "KD")]
DEPT_BY_UNIT = [(r"phu tung", "PT"), (r"dich vu", "DV"), (r"marketing", "MK"), (r"dai ly", "DL"), (r"ban giam doc|tro ly|thu ky", "DH"), (r"kinh doanh|ho tro", "KD")]
REGION_BY_TITLE = [(r"mien bac", "MB"), (r"mien trung|tay nguyen", "MT"), (r"mien nam", "MN"), (r"mien tay", "MTY")]
def role_of(t):
    if re.search(r"pho giam doc", t): return "HEAD_SALES", 1
    if re.search(r"^(quyen )?truong phong", t): return "DEPT_MGR", 2
    if re.search(r"giam doc khu vuc|quan ly vung|phu trach vung", t): return "REGION_MGR", 2
    if re.search(r"pho phong|to truong", t): return "DEPUTY", 3
    if re.search(r"tro ly|thu ky", t): return "ASSISTANT", 4
    return "STAFF", 4
# vị trí duyệt của sơ đồ ← chức danh thật (vị trí không có trong bảng = Trống – bổ sung sau)
POST_FILL = {"DH": [r"^pho giam doc khoi kinh doanh$"], "KD": [r"truong phong kinh doanh"], "DL": [r"truong phong quan ly .*phat trien dai ly"],
             "MK": [r"pho phong marketing"], "HT": [r"pho phong bo phan ho tro"], "DV": [r"truong phong dich vu va phu tung"], "PT": [r"truong phong dich vu va phu tung"]}
STAFF, HEAD = [], None
# xác nhận của anh Duy 06/12/2026 (theo mã nhân viên HCNS)
EXCLUDE = {"02011": "Chuyển sang công ty phụ tùng khác", "03453A": "Bản ghi thứ hai của PGĐ Khối (trùng NV03453)"}
REGION_OF = {"02469": "MB", "03448": "MN", "02656": "MTY"}     # Miền Trung – Tây Nguyên: chưa có người
if USERS_XLSX:
    from openpyxl import load_workbook
    ws0 = load_workbook(USERS_XLSX, data_only=True).worksheets[0]
    hr = next(r for r in range(1, 20) if fold(ws0.cell(r, 4).value) == "ho va ten")
    H = {fold(ws0.cell(hr, c).value): c for c in range(1, ws0.max_column + 1) if ws0.cell(hr, c).value}
    col = lambda *ks: next((c for k, c in H.items() if any(x in k for x in ks)), None)
    cM, cN, cV, cB, cP, cCV, cT = col("mnv"), col("ho va ten"), col("ngay vao"), col("bo phan"), col("phong ban"), col("chuc vu"), col("chuc danh")
    cTel, cMail = cT + 4, cT + 5            # dưới nhóm "Thông tin liên hệ": SĐT, Email
    if fold(ws0.cell(hr + 1, cTel).value) != "sdt": cTel, cMail = next(c for c in range(1, ws0.max_column + 1) if fold(ws0.cell(hr + 1, c).value) == "sdt"), next(c for c in range(1, ws0.max_column + 1) if fold(ws0.cell(hr + 1, c).value) == "email")
    cDOB = col("ngay sinh")
    cMale = next((c for c in range(1, ws0.max_column + 1) if fold(ws0.cell(hr + 1, c).value) == "nam"), None)
    cFem = next((c for c in range(1, ws0.max_column + 1) if fold(ws0.cell(hr + 1, c).value) == "nu"), None)
    for r in range(hr + 2, ws0.max_row + 1):
        mnv, name = ws0.cell(r, cM).value, ws0.cell(r, cN).value
        if not mnv or not name or not re.search(r"[^\W\d_]", str(name)): continue
        if str(mnv).strip() in EXCLUDE: continue
        title = str(ws0.cell(r, cT).value or ws0.cell(r, cCV).value or "").strip(); t = fold(title)
        unit = fold(ws0.cell(r, cB).value) + " " + fold(ws0.cell(r, cP).value)
        dept = next((d for rx, d in DEPT_BY_TITLE if re.search(rx, t)), None) or next((d for rx, d in DEPT_BY_UNIT if re.search(rx, fold(ws0.cell(r, cB).value))), None) or next((d for rx, d in DEPT_BY_UNIT if re.search(rx, unit)), "DH")
        if re.search(r"pho phong ho tro", t) and "dich vu" in unit: dept = "DV"
        role, lvl = role_of(t)
        reg = REGION_OF.get(str(mnv).strip()) or next((g for rx, g in REGION_BY_TITLE if re.search(rx, t)), "")
        sd = ws0.cell(r, cV).value
        if isinstance(sd, str) and re.fullmatch(r"\d{1,2}/\d{1,2}/\d{4}", sd.strip()): sd = datetime.datetime.strptime(sd.strip(), "%d/%m/%Y")
        nm = " ".join(w.capitalize() for w in str(name).split())
        STAFF.append(dict(uid="NV" + str(mnv).strip(), name=nm, title=title, unit=str(ws0.cell(r, cP).value or ""), dept=dept, role=role, lvl=lvl, reg=reg,
                          tel=str(ws0.cell(r, cTel).value or "").strip(), mail=str(ws0.cell(r, cMail).value or "").strip() or None, start=sd if isinstance(sd, datetime.datetime) else None,
                          by=(lambda v: v.year if isinstance(v, datetime.datetime) else (int(re.search(r"(19|20)\d\d", str(v)).group()) if v and re.search(r"(19|20)\d\d", str(v)) else None))(ws0.cell(r, cDOB).value if cDOB else None),
                          xh="chị" if cFem and ws0.cell(r, cFem).value else ("anh" if cMale and ws0.cell(r, cMale).value else "")))
    HEAD = next((u["uid"] for u in STAFF if u["role"] == "HEAD_SALES" and fold(u["name"]) == "pham van duy"), None)
HEAD = HEAD or "U0001"
HEAD_BY = next((u.get("by") for u in STAFF if u["uid"] == HEAD), None)
for u in STAFF:   # xưng hô: Ben luôn xưng "em", gọi anh/chị + tên; anh Duy gọi người lớn tuổi hơn hoặc cùng năm là anh/chị, nhỏ hơn là em
    ten = u["name"].split()[-1] if u["name"] else ""
    u["ten"] = ten
    u["ben"] = f"{u.get('xh') or 'anh/chị'} {ten}".strip()
    u["duy"] = "" if u["uid"] == HEAD else (f"{u.get('xh') or 'anh/chị'} {ten}" if (u.get("by") and HEAD_BY and u["by"] <= HEAD_BY) else (f"em {ten}" if u.get("by") and HEAD_BY else ""))
if not STAFF: STAFF = [dict(uid="U0001", name="Phạm Văn Duy", title="Phó Giám đốc khối kinh doanh", unit="", dept="DH", role="HEAD_SALES", lvl=1, reg="", tel="", mail=None, start=None)]

# vị trí: 19 vị trí duyệt theo sơ đồ (Giám đốc vùng tách 4 vùng) + vị trí hiện có của từng nhân sự
POS, taken = [], set()
def holder(code, region=None):
    if code == "DH": return next((u for u in STAFF if u["uid"] == HEAD), None)
    if code == "VG": return next((u for u in STAFF if u["dept"] == "VG" and u["reg"] == region and u["uid"] not in taken), None)
    return next((u for u in STAFF if any(re.search(rx, fold(u["title"])) for rx in POST_FILL.get(code, [])) and (u["uid"] not in taken or code == "PT")), None)
for c, nm, par, rev, n in DEPTS:
    slots = [(f"CV-{c}-00", rev, None)] if c != "VG" else [(f"CV-VG-{i:02d}", f"Giám đốc vùng {k}", g) for i, (k, g) in enumerate((("Miền Bắc", "MB"), ("Miền Trung – Tây Nguyên", "MT"), ("Miền Nam", "MN"), ("Miền Tây", "MTY")), 1)]
    for pid, ttl, g in slots:
        u = holder(c, g)
        if u: taken.add(u["uid"])
        st = "Trống – bổ sung sau" if not u else ("Đã có người" if fold(u["title"]).startswith(("truong phong", "pho giam doc", "quan ly vung", "giam doc khu vuc")) else f"Người phụ trách: {u['title']}")
        POS.append([pid, c, ttl, 1 if c == "DH" else 2, "" if c == "DH" else f"CV-{par}-00", g or "", u["uid"] if u else "", st, n if pid.endswith(("-00", "-01")) else None,
                    "Duyệt các AI của khối" + (" (dùng chung 4 vùng)" if c == "VG" else "")])
DEPT_MGR_POS = {p[1]: p[0] for p in POS if p[0].endswith("-00")}; DEPT_MGR_POS["VG"] = "CV-DH-00"
k = {}
for u in STAFF:
    if u["uid"] in taken and u["uid"] != HEAD: continue
    if u["uid"] == HEAD: continue
    k[u["dept"]] = k.get(u["dept"], 0) + 1
    note = "Cần anh xác nhận vùng phụ trách" if u["dept"] == "VG" and not u["reg"] else ("Phòng hiện tại: " + u["unit"] if u["unit"] and fold(u["unit"]) not in fold(REV.get(u["dept"], "")) else "")
    POS.append([f"CV-{u['dept']}-{k[u['dept']] + 10:02d}", u["dept"], u["title"], u["lvl"], "" if u["role"] == "HEAD_SALES" else DEPT_MGR_POS.get(u["dept"], "CV-DH-00"), u["reg"], u["uid"], "Đã có người", None, note])
sheet("08_org_positions", "Tổ chức", "Sơ đồ tổ chức Khối Kinh doanh: vị trí duyệt của 16 khối theo sơ đồ 136 AI (tên giữ nguyên) và vị trí của từng nhân sự. Vị trí chưa có người: 'Trống – bổ sung sau'",
      [("position_id", "pk", 11, "CV-<khối>-00 = vị trí duyệt của khối", None), ("department_id", fk("09_departments"), 8, "", None), ("position_title", "in", 40, "", None),
       ("level", "in", 6, "1 PGĐ · 2 quản lý khối/vùng · 3 phó phòng, tổ trưởng · 4 chuyên viên, nhân viên", INT), ("reports_to_position_id", fko("08_org_positions"), 11, "", None),
       ("region_id", fko("10_regions"), 7, "", None), ("user_id", fko("16_users"), 10, "Trống = chưa có người", None), ("status", "in", 30, "", None),
       ("ai_agents", "opt", 7, "Số AI khối này quản lý", INT), ("note", "opt", 34, "", None)], POS, "Nhân sự", "Khi có biến động", "Danh sách lao động + sơ đồ 136 AI")
_w = wb["08_org_positions"]
for rr in range(2, _w.max_row + 1):
    if _w.cell(rr, 8).value == "Trống – bổ sung sau": _w.cell(rr, 8).fill = fill("F8C4C4")
    elif str(_w.cell(rr, 8).value).startswith("Người phụ trách") or "xác nhận" in str(_w.cell(rr, 10).value or ""): _w.cell(rr, 8).fill = YEL
w9 = wb["09_departments"]
mgr = {p[1]: p[6] for p in POS if p[0].endswith("-00")}
mgr["VG"] = next((p[6] for p in POS if p[0].startswith("CV-VG-0") and p[6]), None)
for rr in range(2, w9.max_row + 1):
    c = w9.cell(rr, 1).value; w9.cell(rr, 6, mgr.get(c) or None).font = f_body
    w9.cell(rr, 7, f"=IF(F{rr}=\"\",\"Trống – bổ sung sau\",COUNTIFS('08_org_positions'!$B$2:$B$500,A{rr},'08_org_positions'!$G$2:$G$500,\"<>\")&\" người\")").font = f_formula
    if not mgr.get(c): w9.cell(rr, 6).fill = fill("F8C4C4")

UROWS = [[u["uid"], u["name"], u.get("by"), u.get("ten"), u.get("ben"), u.get("duy"), u["title"], u["role"], u["dept"], "", u["reg"], u["mail"], u["tel"], None, "ACTIVE", u["start"]] for u in STAFF]
EXU = [EX("U9001", "(ví dụ: họ tên TVBH đại lý)", 1995, "(tên)", "anh (tên)", "em (tên)", "Tư vấn bán hàng", "SALES", "", "DL001", "MN", "tvbh@daily.vn", "", "U9002", "ACTIVE", "01/03/2025"),
       EX("U9002", "(ví dụ: quản lý đại lý)", 1980, "(tên)", "chị (tên)", "chị (tên)", "Quản lý đại lý", "DEALER_MGR", "", "DL001", "MN", "", "", "", "ACTIVE", "01/01/2024")]
sheet("16_users", "Tổ chức", "Người dùng: nhân sự Khối Kinh doanh (mã NV + mã nhân viên HCNS, danh sách 04/12/2026) và nhân sự đại lý. Họ tên, năm sinh, email, SĐT là dữ liệu nội bộ (PII). Chỉ lưu năm sinh (theo HCNS) và cách xưng hô, không lưu ngày sinh, giới tính",
      [("user_id", "pk", 10, "NV + mã nhân viên HCNS; nhân sự đại lý U…", None), ("full_name", "pii", 24, "", None), ("birth_year", "piio", 8, "Năm sinh theo hồ sơ HCNS", "0"), ("call_name", "opt", 9, "Tên gọi", None), ("ben_calls", "opt", 12, "Ben (AI) gọi: anh/chị + tên; Ben xưng em", None), ("duy_calls", "opt", 12, "Anh Duy gọi: lớn tuổi hơn hoặc cùng năm = anh/chị, nhỏ hơn = em", None), ("title", "opt", 34, "Chức danh công việc (HCNS)", None), ("role_id", fk("15_roles"), 11, "", None),
       ("department_id", fko("09_departments"), 8, "Khối theo sơ đồ 136 AI", None), ("dealer_id", fko("13_dealers"), 9, "Nhân sự đại lý", None), ("region_id", fko("10_regions"), 7, "", None),
       ("email", "piio", 26, "", None), ("phone", "piio", 13, "", "@"), ("backup_user_id", fko("16_users"), 11, "Người thay khi vắng (SLA, duyệt thay)", None),
       ("status", "in", 9, "ACTIVE / INACTIVE", None), ("start_date", "opt", 11, "Ngày vào", D)], UROWS + EXU, "Nhân sự", "Khi có biến động", "Danh sách lao động HCNS (--users)", "Hạn chế (PII)")
pick("16_users", "status", ["ACTIVE", "INACTIVE"])
_w = wb["16_users"]
for rr in range(2, _w.max_row + 1):
    if _w.cell(rr, 9).value == "VG" and not _w.cell(rr, 11).value: _w.cell(rr, 11).fill = YEL; _w.cell(rr, 11).comment = Comment("Cần anh xác nhận vùng phụ trách", "DAC")

# ---- ma trận phê duyệt: quản lý khối (theo sơ đồ) duyệt cấp 1 → PGĐ Khối Kinh doanh (anh Duy) duyệt cấp cuối
H2 = "PGĐ Khối Kinh doanh (anh Duy)"
APM = [("AM01", "Gắn tag, tạo việc, gửi nhắc nội bộ", "LOW", "Tự chạy", "IT", "", "", "Ghi nhật ký"),
       ("AM02", "Gán lại lead do quá SLA / sai khu vực", "MEDIUM", "Tự chạy theo quy tắc", "KD", " (xem lại trong ngày)", "", "Có người dự phòng"),
       ("AM03", "Gộp 2 hồ sơ khách", "MEDIUM", "Tự chạy khi độ tin cậy ≥ 0,95", "CS", " (dưới 0,95)", "", ""),
       ("AM04", "Từ chối lead HOT", "HIGH", "Không", "KD", "", "", "Bắt buộc lý do + bằng chứng"),
       ("AM05", "Giảm giá vượt chính sách trên báo giá", "HIGH", "Không", "KD", " / Giám đốc vùng (trong hạn mức)", H2 + " (vượt hạn mức)", "Theo 57_sales_policies"),
       ("AM06", "Tăng, giảm ngân sách / tạm dừng chiến dịch", "HIGH", "Chỉ đề xuất", "MK", "", H2 + " (khi đổi tổng ngân sách)", "Đủ ≥ 5 chuyển đổi mới đánh giá"),
       ("AM07", "Mở / kết thúc khuyến mãi; đổi baseline", "HIGH", "Không", "MK", "", H2, "Phải có baseline"),
       ("AM08", "Clawback hoa hồng, thưởng", "HIGH", "Không", "KD", " (L1) → Kế toán trưởng (L2)", H2 + " (L3)", "Thiếu bằng chứng = chặn"),
       ("AM09", "Hoàn tiền khách, đại lý", "CRITICAL", "Không", "TC", "", H2, ""),
       ("AM10", "Đổi bảng giá, chính sách bán hàng", "CRITICAL", "Không", "KD", "", H2, "Thêm dòng giá mới, không sửa dòng cũ; trình Ban TGĐ bằng văn bản khi vượt thẩm quyền khối"),
       ("AM11", "Xóa dữ liệu", "CRITICAL", "Không (chỉ đánh dấu)", "IT", "", H2, "Chỉ soft-delete"),
       ("AM12", "Gửi tin hàng loạt cho khách", "HIGH", "Không", "MK", "", "Trưởng phòng CSKH (kiểm tra đồng ý nhận tin)", "Chỉ khách có 32_consents"),
       ("AM13", "Xác nhận công nợ đại lý tháng", "HIGH", "Không", "TC", "", H2, "Đại lý ký xác nhận"),
       ("AM14", "Chốt số liệu tháng ngày 10 (bán lẻ theo hóa đơn)", "HIGH", "Không (DH-06 soạn)", "DH", "", "", "Chỉ khi 95_reconciliation_jobs đạt; PGĐ Khối chốt"),
       ("AM15", "Kế hoạch tháng, chỉ tiêu đại lý", "HIGH", "Không", "KD", " / Giám đốc vùng", H2, "Tổng chỉ tiêu khớp kế hoạch khối"),
       ("AM16", "Mở quyền khẩn cấp (break-glass)", "CRITICAL", "Không", "IT", "", H2, "2 người duyệt; hết hạn tự động, đổi khóa sau dùng"),
       ("AM17", "Mở mới, nâng cấp, loại đại lý", "HIGH", "Không", "DL", "", H2, "Theo tiêu chuẩn đại lý cấp 1"),
       ("AM18", "Chấm KPI tháng cá nhân, bộ phận, đại lý", "HIGH", "Tự tính (NS-04), không tự chốt", "NS", "", H2, "Theo 07_kpi_rules"),
       ("AM19", "Duyệt bảo hành gửi nhà máy", "MEDIUM", "Không (DV-05 soạn hồ sơ)", "DV", "", "", ""),
       ("AM20", "Hỗ trợ xả xe tồn trên 180 ngày, điều chuyển xe", "HIGH", "Chỉ đề xuất (KH-05)", "KH", "", H2, "Có thời hạn, trong ngân sách"),
       ("AM21", "Đề xuất dừng giao xe đại lý nợ quá hạn", "HIGH", "Chỉ đề xuất (TC-05)", "TC", "", H2, ""),
       ("AM22", "Ký hợp đồng mua bán, hợp đồng đại lý, nhà cung cấp", "HIGH", "Soạn sẵn (PC-01, PC-04, PC-05)", "PC", "", H2, "Người có thẩm quyền ký"),
       ("AM23", "Đăng bài, trả lời công khai trên fanpage, Zalo OA, YouTube", "MEDIUM", "Soạn sẵn (MK-04…MK-06)", "MK", "", "", "Đăng đúng bản đã duyệt"),
       ("AM24", "Kết quả AI chế độ 'Cần duyệt' gửi ra ngoài", "HIGH", "Soạn sẵn", "IT", " của khối sở hữu AI", "", "Theo 90_ai_agents.reviewer_position_id")]
rows = [[c, a, r, ai, d, (REV[d] + x) if r != "LOW" else "", y, z] for c, a, r, ai, d, x, y, z in APM]
sheet("03_approval_matrix", "Quy trình", "Ma trận phê duyệt: máy chỉ tự làm việc rủi ro thấp; việc quan trọng do quản lý khối phụ trách (tên vị trí theo sơ đồ 136 AI) duyệt cấp 1, PGĐ Khối Kinh doanh (anh Duy) duyệt cấp cuối",
      [("action_code", "pk", 9, "", None), ("action", "in", 44, "", None), ("risk_level", "in", 10, "LOW / MEDIUM / HIGH / CRITICAL", None), ("ai_may_do", "in", 22, "", None),
       ("owner_department_id", fk("09_departments"), 9, "Khối chịu trách nhiệm", None), ("approver_1", "in", 40, "Duyệt cấp 1 (vị trí duyệt của khối)", None), ("approver_2", "opt", 34, "Duyệt cấp cuối", None), ("condition", "opt", 40, "", None)],
      rows, "Khối Kinh doanh", "Khi đổi quy trình", "Có sẵn")

dong = {"MISSU": "MISSU", "IZ Series": "IZ", "JP Series": "JP", "DAEWOO TRUCKS": "DW"}
sheet("17_product_lines", "Danh mục", "Dòng xe", [("product_line_id", "pk", 12, "", None), ("product_line_name", "in", 18, "", None), ("segment", "in", 34, "", None)],
      [[dong[g["group"]], g["group"], g["seg"]] for g in P["groups"]], "Kinh doanh", "Khi có dòng mới", "Có sẵn")
rows, model_ids = [], []
for g in P["groups"]:
    for m in g["models"]:
        mid = re.sub(r"\s+", "-", m.upper()); model_ids.append(mid)
        sp = P["specs"].get(m) or []; kg = max((x[1] for x in sp if isinstance(x[1], (int, float))), default=None)
        rows.append([mid, m, dong[g["group"]], round(kg * 1000) if kg else None, None, "ACTIVE"])
sheet("18_models", "Danh mục", "Model xe (mã không dấu cách)", [("model_id", "pk", 14, "Ví dụ IZ50S, IZ50M-PLUS", None), ("model_name", "in", 16, "", None), ("product_line_id", fk("17_product_lines"), 13, "", None),
      ("max_payload_kg", "opt", 12, "Tải trọng cho phép lớn nhất theo loại thùng (dothanhauto.com)", INT), ("margin_percent", "opt", 11, "Biên lợi nhuận gộp chuẩn, dùng cho Promotion ROI", PCT), ("status", "in", 9, "ACTIVE / EOL", None)],
      rows, "Kinh doanh", "Khi có model mới", "Có sẵn")
sheet("19_body_types", "Danh mục", "Loại thùng", [("body_type_id", "pk", 10, "", None), ("body_type_name", "in", 22, "", None)],
      [["TL", "Thùng lửng"], ["TMB", "Thùng mui bạt"], ["TK", "Thùng kín"], ["CS", "Chassis"], ["XTL", "Xe tập lái"], ["VAN", "Van"], ["TDL", "Thùng đông lạnh"], ["BEN", "Ben tự đổ"], ["DK", "Đầu kéo"], ["KHAC", "Khác"]],
      "Kinh doanh", "Khi có loại mới", "Có sẵn")
rows = []
for m, pr in P["prices"].items():
    mid = re.sub(r"\s+", "-", m.upper())
    if mid in model_ids: rows.append([f"PR-{mid}-202611", mid, "", "01/11/2026", pr[0], pr[-1], None, "Bảng giá công bố DOTHANH T11/2026"])
sheet("20_price_list", "Danh mục", "Bảng giá theo model × loại thùng × ngày hiệu lực (triệu đồng, gồm VAT). Giá mới = thêm dòng mới, không sửa dòng cũ",
      [("price_id", "pk", 22, "PR-MODEL-YYYYMM", None), ("model_id", fk("18_models"), 14, "", None), ("body_type_id", fko("19_body_types"), 10, "Trống = mọi loại thùng", None), ("effective_date", "in", 12, "", D),
       ("retail_price_from_m", "in", 12, "Giá lẻ thấp nhất (triệu)", "#,##0.0"), ("retail_price_to_m", "opt", 12, "Giá lẻ cao nhất (triệu)", "#,##0.0"), ("dealer_price_m", "opt", 12, "Giá bán cho đại lý (triệu)", "#,##0.0"), ("source_doc", "in", 30, "Số văn bản bảng giá", None)],
      rows, "Kinh doanh", "Khi đổi bảng giá", "Có sẵn")
rows = []
for b in COMP["brands"]:
    rows.append([("CMP-" + b["k"]).upper(), b["name"], b.get("maker", ""), "Xe tải", "", (CNET["brands"].get(b["k"]) or {}).get("src", ["", ""])[1] if CNET["brands"].get(b["k"]) else "", "ACTIVE"])
for k, v in CNET["brands"].items():
    if not any(r[0] == ("CMP-" + k).upper() for r in rows): rows.append([("CMP-" + k).upper(), v["name"], "", "Xe tải", "", (v.get("src") or ["", ""])[1], "ACTIVE"])
sheet("21_competitors", "Danh mục", "Đối thủ (từ hồ sơ đối thủ trên bản đồ)", [("competitor_id", "pk", 15, "", None), ("competitor_name", "in", 20, "", None), ("maker", "opt", 40, "", None),
      ("segment", "in", 10, "", None), ("main_products", "opt", 24, "", None), ("official_url", "opt", 36, "Website chính thức", None), ("status", "in", 9, "", None)], rows, "Marketing", "Khi có hãng mới", "Có sẵn")
SRC = [("S01", "Zalo OA", "DIGITAL", 30, 5), ("S02", "Facebook / Meta Ads", "DIGITAL", 20, 10), ("S03", "TikTok Ads", "DIGITAL", 15, 10), ("S04", "Google Search / Ads", "DIGITAL", 30, 5),
       ("S05", "Hotline / gọi nhỡ", "OFFLINE", 35, 5), ("S06", "Website form", "DIGITAL", 25, 5), ("S07", "Giới thiệu (referral)", "OFFLINE", 40, 5), ("S08", "Sự kiện / QR lưu động", "EVENT", 20, 1440),
       ("S09", "Khách đến showroom (walk-in)", "OFFLINE", 35, 0), ("S10", "Đại lý tự khai thác", "DEALER", 20, 60), ("S11", "Web Intelligence (prospect)", "WEB", 10, 1440), ("S12", "Khách cũ quay lại / dịch vụ", "SERVICE", 40, 60)]
sheet("22_lead_sources", "Danh mục", "Nguồn lead; SLA phút theo đặc tả DIRP 10.1 (walk-in: ghi CRM trước khi khách rời = 0)",
      [("source_id", "pk", 9, "", None), ("source_name", "in", 26, "", None), ("channel", "in", 10, "DIGITAL / OFFLINE / EVENT / DEALER / WEB / SERVICE", None),
       ("base_score", "in", 10, "Điểm nền khi chấm lead", INT), ("sla_minutes", "in", 10, "Thời hạn liên hệ đầu tiên (phút)", INT), ("status", "in", 9, "", None)],
      [list(r) + ["ACTIVE"] for r in SRC], "Marketing", "Khi có kênh mới", "Có sẵn")
REASONS = [("R01", "REJECT", "Sai số / không liên lạc được sau 3 lần gọi khác ngày", "Có"), ("R02", "REJECT", "Trùng lead đang mở", "Không"), ("R03", "REJECT", "Không có nhu cầu xe tải", "Có"),
           ("R04", "REJECT", "Ngoài khu vực đại lý", "Không"), ("L01", "LOST", "Mua xe đối thủ", "Có"), ("L02", "LOST", "Không được duyệt vay", "Có"), ("L03", "LOST", "Giá cao", "Có"),
           ("L04", "LOST", "Hoãn kế hoạch mua", "Có"), ("L05", "LOST", "Không có xe đúng cấu hình / màu", "Có"), ("C01", "CLAWBACK", "Khách hủy hợp đồng sau giao xe", "Có"), ("C02", "CLAWBACK", "Hồ sơ sai, phải xuất lại hóa đơn", "Có"), ("C03", "CLAWBACK", "Bán sai khu vực / sai kênh", "Có")]
sheet("23_reason_codes", "Danh mục", "Lý do từ chối lead, mất khách, clawback (bắt buộc chọn, không gõ tự do)", [("reason_id", "pk", 9, "", None), ("reason_group", "in", 11, "REJECT / LOST / CLAWBACK", None),
      ("reason_name", "in", 46, "", None), ("requires_evidence", "in", 12, "Có = phải đính kèm bằng chứng (ghi âm, ảnh, văn bản)", None)], [list(r) for r in REASONS], "Kinh doanh", "Khi đổi quy trình", "Có sẵn")
sheet("24_campaigns", "Danh mục", "Chiến dịch marketing", [("campaign_id", "pk", 12, "CP26-0001…", None), ("campaign_name", "in", 30, "", None), ("product_line_id", fko("17_product_lines"), 11, "", None),
      ("channel", "in", 14, "", None), ("objective", "opt", 14, "LEAD / AWARENESS / TEST_DRIVE / SERVICE", None), ("start_date", "in", 11, "", D), ("end_date", "in", 11, "", D),
      ("budget_m", "in", 11, "Ngân sách (triệu)", "#,##0.0"), ("owner_user_id", fk("16_users"), 11, "", None), ("status", "in", 10, "DRAFT / ACTIVE / PAUSED / DONE", None)],
      [EX("CP26-0001", "Lead xe tải nhẹ IZ T12/2026 (ví dụ)", "IZ", "Facebook + Zalo", "LEAD", "01/12/2026", "31/12/2026", 80, "U9002", "ACTIVE")], "Marketing", "Khi mở chiến dịch", "Marketing nhập")

# =====================================================================  30 – KHÁCH HÀNG, LEAD, BÁN HÀNG
sheet("30_customers", "CRM", "Hồ sơ khách: MỘT khách đa kênh = MỘT customer_id. Cột đỏ là dữ liệu cá nhân: chỉ người có quyền xem, không đưa lên bản đồ",
      [("customer_id", "pk", 11, "CU000001…", None), ("customer_type", "in", 11, "COMPANY / HOUSEHOLD / INDIVIDUAL", None), ("company_name", "opt", 30, "Doanh nghiệp, hộ kinh doanh", None),
       ("tax_code", "opt", 12, "", "@"), ("industry", "opt", 16, "Ngành chính (ICP)", None), ("contact_name", "piio", 18, "", None), ("primary_phone", "pii", 13, "Khóa nhận diện chính", "@"),
       ("zalo_user_id", "piio", 14, "", "@"), ("email", "piio", 20, "", None), ("province_id", fk("11_provinces"), 10, "", None), ("address", "piio", 30, "", None),
       ("segment", "opt", 10, "FLEET (≥5 xe) / SME / RETAIL", None), ("fleet_size", "opt", 9, "Số xe đang dùng", INT), ("consent_marketing", "in", 10, "Có / Không (theo 32_consents)", None),
       ("created_at", "in", 15, "", DT), ("status", "in", 9, "ACTIVE / MERGED / INACTIVE", None)],
      [EX("CU000001", "COMPANY", "Công ty TNHH Vận tải An Phát (ví dụ)", "0312345678", "Logistics", "(người liên hệ)", "0900000001", "", "", "T29", "(địa chỉ)", "FLEET", 12, "Có", "05/12/2026 08:10", "ACTIVE")],
      "BDC, Kinh doanh", "Theo sự kiện", "Tự động: Zalo OA, form, hotline, đại lý", "Hạn chế (PII)")
pick("30_customers", "customer_type", ["COMPANY", "HOUSEHOLD", "INDIVIDUAL"]); pick("30_customers", "status", ["ACTIVE", "MERGED", "INACTIVE"])
sheet("31_customer_identities", "CRM", "Các định danh của một khách (SĐT, Zalo, Facebook, email, mã số thuế) để gộp trùng; merge chỉ khi confidence ≥ 0,95",
      [("identity_id", "pk", 12, "", None), ("customer_id", fk("30_customers"), 11, "", None), ("identity_type", "in", 12, "PHONE / ZALO / FACEBOOK / EMAIL / TAX_CODE", None),
       ("identity_value", "pii", 20, "Duy nhất theo (identity_type, identity_value)", "@"), ("confidence", "in", 10, "0–1", "0.00"), ("is_primary", "opt", 9, "", None), ("created_at", "in", 15, "", DT)],
      [EX("ID000001", "CU000001", "PHONE", "0900000001", 1, "Có", "05/12/2026 08:10")], "Quản trị dữ liệu", "Theo sự kiện", "Tự động", "Hạn chế (PII)")
sheet("32_consents", "CRM", "Đồng ý nhận tin (Nghị định 13/2023 bảo vệ dữ liệu cá nhân). Không có đồng ý: không gửi tin marketing, AI không tự liên hệ",
      [("consent_id", "pk", 12, "", None), ("customer_id", fk("30_customers"), 11, "", None), ("channel", "in", 10, "ZALO / SMS / CALL / EMAIL", None), ("granted", "in", 8, "Có / Không", None),
       ("granted_at", "in", 15, "", DT), ("evidence", "in", 30, "Form, ghi âm, tin nhắn", None), ("revoked_at", "opt", 15, "", DT)],
      [EX("CS000001", "CU000001", "ZALO", "Có", "05/12/2026 08:10", "Form Zalo OA", None)], "CSKH", "Theo sự kiện", "Tự động", "Hạn chế (PII)")
sheet("33_leads", "CRM", "Lead: mỗi lead hoạt động chỉ có MỘT người phụ trách; quá SLA tự cảnh báo, chuyển người dự phòng",
      [("lead_id", "pk", 11, "LD26-000001…", None), ("customer_id", fk("30_customers"), 11, "", None), ("source_id", fk("22_lead_sources"), 9, "", None), ("campaign_id", fko("24_campaigns"), 11, "", None),
       ("dealer_id", fk("13_dealers"), 9, "Đại lý được giao", None), ("model_id", fko("18_models"), 13, "Model quan tâm", None), ("owner_user_id", fk("16_users"), 11, "", None),
       ("status", "in", 12, "NEW / CONTACTED / QUALIFIED / APPOINTMENT / TEST_DRIVE / QUOTED / WON / LOST / REJECTED", None), ("temperature", "in", 9, "HOT / WARM / COLD", None),
       ("lead_score", "opt", 8, "0–100 (Lead Scoring)", INT), ("intent", "opt", 14, "BUY_NOW / 3_MONTHS / RESEARCH / FLEET", None), ("province_id", fk("11_provinces"), 9, "", None),
       ("created_at", "in", 15, "", DT), ("sla_due_at", "f", 15, "= created_at + sla_minutes của nguồn", DT), ("first_contact_at", "opt", 15, "", DT),
       ("sla_status", "f", 11, "OK / BREACH / OPEN", None), ("reason_id", fko("23_reason_codes"), 9, "Bắt buộc khi LOST / REJECTED", None), ("note", "opt", 28, "Không ghi SĐT, tên khách ở đây", None)],
      [EX("LD26-000001", "CU000001", "S01", "CP26-0001", "DL001", "IZ50S", "U9001", "QUALIFIED", "HOT", 82, "FLEET", "T29", "05/12/2026 08:10",
          "=IF(M2=\"\",\"\",M2+IFERROR(INDEX('22_lead_sources'!$E$2:$E$200,MATCH(C2,'22_lead_sources'!$A$2:$A$200,0)),60)/1440)", "05/12/2026 08:13",
          "=IF(M2=\"\",\"\",IF(O2=\"\",IF(NOW()>N2,\"BREACH\",\"OPEN\"),IF(O2<=N2,\"OK\",\"BREACH\")))", "", "Cần 5 xe tải chở hàng tuyến cố định")],
      "BDC, Kinh doanh", "Theo sự kiện", "Tự động: Zalo OA, Meta, TikTok, Google, hotline, QR")
pick("33_leads", "status", ["NEW", "CONTACTED", "QUALIFIED", "APPOINTMENT", "TEST_DRIVE", "QUOTED", "WON", "LOST", "REJECTED"]); pick("33_leads", "temperature", ["HOT", "WARM", "COLD"])
sheet("34_lead_events", "CRM", "Nhật ký sự kiện lead (event-driven): MỌI đổi trạng thái, gọi, nhắn, gán lại đều ghi 1 dòng, không sửa, không xóa",
      [("event_id", "pk", 12, "", None), ("lead_id", fk("33_leads"), 11, "", None), ("event_type", "in", 16, "LEAD_CREATED / CALL / ZALO / STATUS_CHANGED / REASSIGNED / SLA_BREACH / NOTE", None),
       ("old_value", "opt", 12, "", None), ("new_value", "opt", 12, "", None), ("actor_user_id", fko("16_users"), 11, "Trống nếu do hệ thống", None), ("actor_agent_id", fko("90_ai_agents"), 10, "Nếu do AI Agent", None),
       ("occurred_at", "in", 15, "", DT), ("evidence_url", "opt", 26, "Ghi âm, ảnh chụp", None)],
      [EX("EV26-0000001", "LD26-000001", "LEAD_CREATED", "", "NEW", "", "KD-10", "05/12/2026 08:10", ""), EX("EV26-0000002", "LD26-000001", "CALL", "NEW", "CONTACTED", "U9001", "", "05/12/2026 08:13", ""),
       EX("EV26-0000003", "LD26-000001", "STATUS_CHANGED", "CONTACTED", "QUALIFIED", "U9001", "", "05/12/2026 08:20", "")], "Hệ thống", "Theo sự kiện", "Tự động")
sheet("35_lead_owner_history", "CRM", "Lịch sử đổi người phụ trách lead", [("history_id", "pk", 12, "", None), ("lead_id", fk("33_leads"), 11, "", None), ("old_owner_user_id", fko("16_users"), 12, "", None),
      ("new_owner_user_id", fk("16_users"), 12, "", None), ("change_reason", "in", 16, "SLA_BREACH / WRONG_AREA / LEAVE / MANAGER", None), ("changed_by", fko("16_users"), 11, "", None), ("changed_at", "in", 15, "", DT)],
      [EX("OH26-000001", "LD26-000001", "", "U9001", "INITIAL_ROUTING", "", "05/12/2026 08:10")], "Hệ thống", "Theo sự kiện", "Tự động")
sheet("36_appointments", "Bán hàng", "Lịch hẹn: gọi, showroom, lái thử, khảo sát tại doanh nghiệp", [("appointment_id", "pk", 12, "", None), ("lead_id", fk("33_leads"), 11, "", None), ("dealer_id", fk("13_dealers"), 9, "", None),
      ("sales_user_id", fk("16_users"), 11, "", None), ("type", "in", 12, "CALL / SHOWROOM / TEST_DRIVE / SITE_VISIT", None), ("scheduled_at", "in", 15, "", DT), ("confirmed_at", "opt", 15, "", DT),
      ("checkin_at", "opt", 15, "", DT), ("status", "in", 11, "SCHEDULED / CONFIRMED / SHOWED / NO_SHOW / CANCELLED", None)],
      [EX("AP26-000001", "LD26-000001", "DL001", "U9001", "SITE_VISIT", "06/12/2026 09:00", "05/12/2026 16:00", "06/12/2026 09:05", "SHOWED")], "Kinh doanh", "Theo sự kiện", "TVBH nhập trên điện thoại")
pick("36_appointments", "status", ["SCHEDULED", "CONFIRMED", "SHOWED", "NO_SHOW", "CANCELLED"])
sheet("37_test_drives", "Bán hàng", "Lái thử", [("test_drive_id", "pk", 12, "", None), ("appointment_id", fko("36_appointments"), 12, "", None), ("lead_id", fk("33_leads"), 11, "", None), ("dealer_id", fk("13_dealers"), 9, "", None),
      ("sales_user_id", fk("16_users"), 11, "", None), ("model_id", fk("18_models"), 13, "", None), ("started_at", "opt", 15, "", DT), ("completed_at", "opt", 15, "", DT), ("status", "in", 10, "PENDING / DONE / CANCELLED", None)],
      [EX("TD26-000001", "AP26-000001", "LD26-000001", "DL001", "U9001", "IZ50S", "06/12/2026 09:20", "06/12/2026 09:50", "DONE")], "Kinh doanh", "Theo sự kiện", "TVBH nhập")
sheet("38_quotes", "Bán hàng", "Báo giá: giá phải ≥ giá sàn theo 20_price_list và chính sách; giảm vượt mức cần duyệt", [("quote_id", "pk", 12, "", None), ("lead_id", fk("33_leads"), 11, "", None), ("model_id", fk("18_models"), 13, "", None),
      ("body_type_id", fk("19_body_types"), 9, "", None), ("dealer_id", fk("13_dealers"), 9, "", None), ("created_by", fk("16_users"), 11, "", None), ("quote_date", "in", 11, "", D), ("quantity", "in", 8, "", INT),
      ("unit_price_m", "in", 11, "Giá/xe (triệu, gồm VAT)", "#,##0.0"), ("discount_m", "opt", 10, "Giảm/xe (triệu)", "#,##0.0"), ("policy_id", fko("57_sales_policies"), 12, "Chính sách áp dụng", None),
      ("total_m", "f", 12, "= số xe × (giá − giảm)", "#,##0.0"), ("status", "in", 10, "DRAFT / SENT / ACCEPTED / REJECTED / EXPIRED", None), ("approval_id", fko("93_approvals"), 12, "Khi giảm vượt hạn mức", None)],
      [EX("QT26-000001", "LD26-000001", "IZ50S", "TMB", "DL001", "U9001", "06/12/2026", 5, 398, 5, "CS-26-12-01", "=IF(H2=\"\",\"\",H2*(I2-N(J2)))", "ACCEPTED", "")], "Kinh doanh", "Theo sự kiện", "TVBH nhập")
sheet("39_orders", "Bán hàng", "Đơn hàng / hợp đồng mua bán với khách (deal)", [("order_id", "pk", 12, "", None), ("quote_id", fk("38_quotes"), 12, "", None), ("customer_id", fk("30_customers"), 11, "", None),
      ("dealer_id", fk("13_dealers"), 9, "", None), ("sales_user_id", fk("16_users"), 11, "", None), ("order_date", "in", 11, "", D), ("quantity", "in", 8, "", INT), ("order_amount_m", "in", 12, "triệu", "#,##0.0"),
      ("deposit_m", "opt", 10, "", "#,##0.0"), ("financing", "opt", 14, "Tiền mặt / Ngân hàng (tên)", None), ("gross_margin_m", "opt", 11, "Lợi nhuận gộp (Finance)", "#,##0.0"), ("status", "in", 11, "OPEN / CONFIRMED / DELIVERED / CANCELLED", None)],
      [EX("OR26-000001", "QT26-000001", "CU000001", "DL001", "U9001", "07/12/2026", 5, 1965, 200, "Ngân hàng (ví dụ)", None, "CONFIRMED")], "Kinh doanh, Kế toán đại lý", "Theo sự kiện", "Đại lý nhập")
sheet("40_vehicles", "Bán hàng", "Xe theo số khung (VIN). Số khung chỉ dùng nội bộ để đối chiếu; bản đồ KHÔNG lưu, không hiển thị", [("vin", "pk", 19, "Số khung 17 ký tự", "@"), ("model_id", fk("18_models"), 13, "", None),
      ("body_type_id", fk("19_body_types"), 9, "", None), ("color", "opt", 8, "", None), ("production_date", "opt", 11, "", D), ("current_location", "in", 14, "FACTORY / IN_TRANSIT / DEALER / CUSTOMER", None),
      ("dealer_id", fko("13_dealers"), 9, "Đại lý đang giữ xe", None), ("order_id", fko("39_orders"), 12, "Khi đã bán", None), ("status", "in", 11, "IN_STOCK / RESERVED / SOLD / DELIVERED", None), ("last_updated", "in", 15, "", DT)],
      [EX("RLDXXXXXXXXX00001", "IZ50S", "TMB", "Trắng", "01/10/2026", "CUSTOMER", "DL001", "OR26-000001", "DELIVERED", "10/12/2026 15:00")], "Kho, Kinh doanh", "Theo sự kiện", "Tự động: ERP nhà máy, đại lý quét mã", "Hạn chế (số khung)")
sheet("41_deliveries", "Bán hàng", "Giao xe: căn cứ ghi nhận bán lẻ cùng hóa đơn; sau giao xe tự tạo việc chăm sóc", [("delivery_id", "pk", 12, "", None), ("order_id", fk("39_orders"), 12, "", None), ("vin", fk("40_vehicles"), 19, "", None),
      ("dealer_id", fk("13_dealers"), 9, "", None), ("customer_id", fk("30_customers"), 11, "", None), ("delivered_at", "opt", 15, "", DT), ("status", "in", 10, "PENDING / DELIVERED / RETURNED", None),
      ("retail_invoice_id", fko("42_retail_invoices"), 13, "", None), ("handover_doc_url", "opt", 26, "Biên bản giao xe (ảnh)", None)],
      [EX("DV26-000001", "OR26-000001", "RLDXXXXXXXXX00001", "DL001", "CU000001", "10/12/2026 15:00", "DELIVERED", "HD0001234", "")], "Kinh doanh", "Theo sự kiện", "Đại lý nhập")
sheet("42_retail_invoices", "Bán hàng", "HÓA ĐƠN BÁN LẺ đại lý xuất cho khách = NGUỒN DOANH SỐ CHÍNH THỨC (TDBH, ERP, CSI chỉ để đối chiếu)",
      [("retail_invoice_id", "pk", 13, "Số hóa đơn", None), ("order_id", fk("39_orders"), 12, "", None), ("vin", fk("40_vehicles"), 19, "", None), ("dealer_id", fk("13_dealers"), 9, "", None),
       ("customer_id", fk("30_customers"), 11, "", None), ("sales_user_id", fk("16_users"), 11, "", None), ("invoice_date", "in", 11, "", D), ("amount_m", "in", 11, "triệu, gồm VAT", "#,##0.0"),
       ("paid_m", "opt", 11, "", "#,##0.0"), ("outstanding_m", "f", 11, "= amount − paid", "#,##0.0"), ("paid_full_date", "opt", 12, "Ngày thu đủ 100%", D), ("registration_province_id", fk("11_provinces"), 12, "Tỉnh đăng ký xe", None),
       ("is_fleet", "opt", 7, "Có nếu đơn ≥ 5 xe", None), ("status", "in", 9, "ISSUED / PAID / CANCELLED", None)],
      [EX("HD0001234", "OR26-000001", "RLDXXXXXXXXX00001", "DL001", "CU000001", "U9001", "10/12/2026", 393, 393, "=IF(H2=\"\",\"\",H2-N(I2))", "10/12/2026", "T29", "Có", "PAID")], "Kinh doanh (đại lý gửi)", "Hằng ngày", "Đại lý nhập / hóa đơn điện tử")
sheet("43_payments", "Bán hàng", "Khách thanh toán cho đại lý", [("payment_id", "pk", 12, "", None), ("retail_invoice_id", fk("42_retail_invoices"), 13, "", None), ("payment_date", "in", 11, "", D),
      ("amount_m", "in", 11, "", "#,##0.0"), ("method", "in", 14, "BANK_TRANSFER / CASH / LOAN", None), ("status", "in", 10, "COMPLETED / PENDING / FAILED", None)],
      [EX("PY26-000001", "HD0001234", "10/12/2026", 393, "LOAN", "COMPLETED")], "Kế toán đại lý", "Theo sự kiện", "Đại lý nhập / ngân hàng")

# =====================================================================  50 – ĐẠI LÝ, TRADE, KHO, CÔNG NỢ
sheet("50_sales_plan", "Đại lý & Trade", "Kế hoạch mua sỉ, bán lẻ theo tháng × đại lý × model", [("plan_id", "pk", 22, "KH-YYYYMM-MaDL-MaModel", None), ("month", "in", 9, "YYYY-MM", "@"), ("dealer_id", fk("13_dealers"), 9, "", None),
      ("model_id", fk("18_models"), 13, "", None), ("plan_sell_in", "in", 10, "xe", INT), ("plan_sell_out", "in", 10, "xe", INT), ("approved_by", fko("16_users"), 11, "", None)],
      [EX("KH-202612-DL001-IZ50S", "2026-12", "DL001", "IZ50S", 12, 10, "")], "Kinh doanh", "Đầu tháng", "Kinh doanh nhập, Giám đốc duyệt")
sheet("51_wholesale_contracts", "Đại lý & Trade", "DAC bán cho đại lý (sell-in): HĐMB (cọc 10%) / MBTB (5%) / Ký gửi", [("contract_id", "pk", 15, "Số hợp đồng", None), ("contract_date", "in", 11, "", D), ("dealer_id", fk("13_dealers"), 9, "", None),
      ("vin", fk("40_vehicles"), 19, "", None), ("model_id", fk("18_models"), 13, "", None), ("contract_type", "in", 9, "HĐMB / MBTB / Ký gửi", None), ("dealer_price_m", "in", 11, "triệu", "#,##0.0"),
      ("deposit_m", "f", 10, "= giá × tỷ lệ cọc", "#,##0.0"), ("paid_full_date", "opt", 12, "", D), ("status", "in", 10, "OPEN / PAID / CANCELLED", None)],
      [EX("HDMB-26-1101", "02/11/2026", "DL001", "RLDXXXXXXXXX00001", "IZ50S", "HĐMB", 355, "=IF(G2=\"\",\"\",G2*IF(F2=\"HĐMB\",0.1,IF(F2=\"MBTB\",0.05,0)))", "15/11/2026", "PAID")], "Kế toán", "Hằng ngày", "Tự động: ERP DAC")
pick("51_wholesale_contracts", "contract_type", ["HĐMB", "MBTB", "Ký gửi"])
sheet("52_dealer_inventory", "Đại lý & Trade", "Tồn đại lý từng xe, chốt theo ngày (đại lý quét/xác nhận, không nhập số tổng)", [("snapshot_id", "pk", 24, "YYYYMMDD-VIN", None), ("stock_date", "in", 11, "", D), ("dealer_id", fk("13_dealers"), 9, "", None),
      ("vin", fk("40_vehicles"), 19, "", None), ("model_id", fk("18_models"), 13, "", None), ("contract_type", "in", 9, "", None), ("inbound_date", "in", 11, "Ngày đại lý nhận xe", D),
      ("days_in_stock", "f", 9, "= stock_date − inbound_date", "0"), ("age_band", "f", 10, "0-90 / 91-180 / 181-365 / >365", None)],
      [EX("20261130-RLDXXXXXXXXX00002", "30/11/2026", "DL001", "RLDXXXXXXXXX00001", "IZ50S", "HĐMB", "15/08/2026", "=IF(OR(B2=\"\",G2=\"\"),\"\",B2-G2)",
          "=IF(H2=\"\",\"\",IF(H2<=90,\"0-90\",IF(H2<=180,\"91-180\",IF(H2<=365,\"181-365\",\">365\"))))")], "Kinh doanh (đại lý)", "Hằng tuần", "Đại lý xác nhận trên app")
sheet("53_factory_stock", "Đại lý & Trade", "Kho thành phẩm DAC tại nhà máy", [("snapshot_id", "pk", 24, "YYYYMMDD-VIN", None), ("stock_date", "in", 11, "", D), ("vin", fk("40_vehicles"), 19, "", None),
      ("model_id", fk("18_models"), 13, "", None), ("stage", "in", 14, "FINISHED / WAIT_BODY / CHASSIS / CKD / CONSIGN", None), ("inbound_date", "in", 11, "", D), ("days_in_stock", "f", 9, "", "0")],
      [EX("20261130-RLDXXXXXXXXX00003", "30/11/2026", "RLDXXXXXXXXX00001", "IZ65M-PLUS", "FINISHED", "01/10/2026", "=IF(OR(B2=\"\",F2=\"\"),\"\",B2-F2)")], "Kho, Sản xuất", "Hằng ngày", "Tự động: ERP nhà máy")
sheet("54_dealer_debt", "Đại lý & Trade", "Công nợ đại lý theo hợp đồng, chốt theo ngày; kế toán xác nhận", [("debt_id", "pk", 24, "YYYYMMDD-contract_id", None), ("as_of_date", "in", 11, "", D), ("dealer_id", fk("13_dealers"), 9, "", None),
      ("contract_id", fk("51_wholesale_contracts"), 15, "", None), ("receivable_m", "in", 11, "", "#,##0.0"), ("collected_m", "in", 11, "", "#,##0.0"), ("outstanding_m", "f", 11, "", "#,##0.0"),
      ("due_date", "in", 11, "", D), ("days_overdue", "f", 9, "", "0"), ("overdue_band", "f", 11, "", None), ("confirmed_by_acc", "in", 9, "Có / Chưa", None), ("confirmed_at", "opt", 11, "", D)],
      [EX("20261130-HDMB-26-1101", "30/11/2026", "DL001", "HDMB-26-1101", 355, 35.5, "=IF(E2=\"\",\"\",E2-F2)", "02/12/2026", "=IF(OR(B2=\"\",H2=\"\"),\"\",MAX(0,B2-H2))",
          "=IF(I2=\"\",\"\",IF(I2=0,\"Trong hạn\",IF(I2<=30,\"1–30\",IF(I2<=60,\"31–60\",IF(I2<=90,\"61–90\",\"> 90\")))))", "Có", "01/12/2026")], "Kế toán", "Hằng tuần", "Tự động: phần mềm kế toán; kế toán xác nhận")
sheet("55_dealer_collections", "Đại lý & Trade", "Tiền đại lý trả DAC", [("collection_id", "pk", 13, "", None), ("collection_date", "in", 11, "", D), ("dealer_id", fk("13_dealers"), 9, "", None),
      ("contract_id", fk("51_wholesale_contracts"), 15, "", None), ("amount_m", "in", 11, "", "#,##0.0"), ("method", "opt", 14, "Chuyển khoản / Ngân hàng tài trợ", None)],
      [EX("PT-26-0001", "15/11/2026", "DL001", "HDMB-26-1101", 319.5, "Chuyển khoản")], "Kế toán", "Hằng ngày", "Tự động: sao kê ngân hàng")
sheet("56_promotions", "Đại lý & Trade", "Chương trình khuyến mãi: BẮT BUỘC có kỳ baseline để đo lợi nhuận tăng thêm (incremental profit), không chỉ doanh thu",
      [("promotion_id", "pk", 13, "", None), ("promotion_name", "in", 30, "", None), ("start_date", "in", 11, "", D), ("end_date", "in", 11, "", D), ("mechanic_type", "in", 14, "DISCOUNT / GIFT / INTEREST / BONUS", None),
       ("baseline_start", "in", 11, "", D), ("baseline_end", "in", 11, "", D), ("model_scope", "opt", 16, "Trống = mọi model", None), ("budget_m", "in", 10, "", "#,##0.0"), ("approved_by", fko("16_users"), 11, "", None), ("status", "in", 9, "DRAFT / ACTIVE / ENDED", None)],
      [EX("PM26-12-01", "Hỗ trợ lãi suất IZ tháng 12 (ví dụ)", "01/12/2026", "31/12/2026", "INTEREST", "01/09/2026", "30/11/2026", "IZ50S", 300, "", "ACTIVE")], "Trade marketing", "Khi ban hành", "Trade nhập, Giám đốc duyệt")
sheet("57_sales_policies", "Đại lý & Trade", "Văn bản chính sách bán hàng của DAC (giá, chiết khấu, thưởng)", [("policy_id", "pk", 12, "", None), ("doc_number", "in", 16, "", None), ("promotion_id", fko("56_promotions"), 12, "", None),
      ("start_date", "in", 11, "", D), ("end_date", "in", 11, "", D), ("model_id", fko("18_models"), 13, "Trống = mọi model", None), ("target", "in", 10, "DEALER / CUSTOMER / SALES", None),
      ("support_type", "in", 14, "", None), ("amount_m", "opt", 10, "", "#,##0.0"), ("conditions", "opt", 36, "", None)],
      [EX("CS-26-12-01", "TB 250/2026/ĐT-TB", "PM26-12-01", "01/12/2026", "31/12/2026", "IZ50S", "CUSTOMER", "Hỗ trợ lãi", 10, "Hóa đơn trong tháng 12")], "Kinh doanh", "Khi ban hành", "Kinh doanh nhập")
sheet("58_promotion_costs", "Đại lý & Trade", "Chi phí khuyến mãi thực tế theo đại lý", [("cost_id", "pk", 12, "", None), ("promotion_id", fk("56_promotions"), 12, "", None), ("dealer_id", fko("13_dealers"), 9, "", None),
      ("cost_type", "in", 14, "DISCOUNT / GIFT / INTEREST / MEDIA", None), ("amount_m", "in", 10, "", "#,##0.0"), ("cost_date", "in", 11, "", D), ("retail_invoice_id", fko("42_retail_invoices"), 13, "Gắn với xe nào", None)],
      [EX("PC26-000001", "PM26-12-01", "DL001", "INTEREST", 10, "10/12/2026", "HD0001234")], "Kế toán", "Theo sự kiện", "Tự động từ hóa đơn")
sheet("59_posm_checks", "Đại lý & Trade", "Kiểm tra trưng bày, POSM tại điểm bán (ảnh bắt buộc)", [("check_id", "pk", 12, "", None), ("dealer_id", fk("13_dealers"), 9, "", None), ("promotion_id", fko("56_promotions"), 12, "", None),
      ("check_date", "in", 11, "", D), ("display_score", "in", 9, "0–100", INT), ("posm_score", "in", 9, "0–100", INT), ("photo_url", "in", 26, "", None), ("auditor_user_id", fk("16_users"), 11, "", None), ("status", "in", 10, "PASS / FAIL / PENDING", None)],
      [EX("PO26-000001", "DL001", "PM26-12-01", "05/12/2026", 85, 90, "(link ảnh)", "U9002", "PASS")], "Trade marketing", "Hằng tháng", "Trade nhập trên điện thoại")
sheet("60_events", "Đại lý & Trade", "Sự kiện: lưu động, hội thảo doanh nghiệp, lái thử", [("event_id", "pk", 12, "", None), ("event_date", "in", 11, "", D), ("province_id", fk("11_provinces"), 9, "", None),
      ("dealer_id", fk("13_dealers"), 9, "", None), ("campaign_id", fko("24_campaigns"), 11, "", None), ("event_type", "in", 14, "ROADSHOW / SEMINAR / TEST_DRIVE_DAY", None), ("visitors", "opt", 8, "", INT),
      ("test_drives", "opt", 8, "", INT), ("deposits", "opt", 8, "", INT), ("cost_m", "opt", 9, "", "#,##0.0")],
      [EX("SK-26-0001", "05/12/2026", "T29", "DL001", "CP26-0001", "ROADSHOW", 80, 12, 3, 25)], "Marketing", "Sau mỗi sự kiện", "Marketing nhập")

# =====================================================================  65 – MARKETING HIỆU QUẢ
sheet("65_ad_sets", "Marketing", "Nhóm quảng cáo theo nền tảng", [("ad_set_id", "pk", 12, "", None), ("campaign_id", fk("24_campaigns"), 11, "", None), ("platform", "in", 10, "META / TIKTOK / GOOGLE / ZALO", None),
      ("external_ad_set_id", "opt", 18, "Mã trên nền tảng", "@"), ("ad_set_name", "in", 26, "", None), ("daily_budget_m", "opt", 10, "", "#,##0.0"), ("status", "in", 9, "", None)],
      [EX("AS26-0001", "CP26-0001", "META", "120000000000", "IZ T12 – chủ xe tải TP.HCM", 2, "ACTIVE")], "Marketing", "Hằng ngày", "Tự động: API nền tảng")
sheet("66_media_spend", "Marketing", "Chi phí quảng cáo theo ngày; CPA tính trên xe GIAO (sau dedupe, attribution), không trên lead", [("spend_id", "pk", 22, "YYYYMMDD-ad_set_id", None), ("campaign_id", fk("24_campaigns"), 11, "", None),
      ("ad_set_id", fko("65_ad_sets"), 11, "", None), ("source_id", fk("22_lead_sources"), 9, "", None), ("spend_date", "in", 11, "", D), ("spend_m", "in", 10, "", "#,##0.00"), ("leads", "in", 7, "", INT),
      ("cpl_k", "f", 9, "Chi phí/lead (nghìn đồng)", "#,##0")],
      [EX("20261205-AS26-0001", "CP26-0001", "AS26-0001", "S02", "05/12/2026", 2, 4, "=IF(N(G2)=0,\"\",F2*1000/G2)")], "Marketing", "Hằng ngày", "Tự động: API nền tảng")
sheet("67_attribution_touchpoints", "Marketing", "Điểm chạm đa kênh của khách (phân bổ công cho chiến dịch)", [("touchpoint_id", "pk", 13, "", None), ("customer_id", fk("30_customers"), 11, "", None), ("lead_id", fko("33_leads"), 11, "", None),
      ("channel", "in", 10, "", None), ("campaign_id", fko("24_campaigns"), 11, "", None), ("ad_set_id", fko("65_ad_sets"), 11, "", None), ("touchpoint_type", "in", 12, "IMPRESSION / CLICK / MESSAGE / CALL / VISIT", None),
      ("occurred_at", "in", 15, "", DT), ("conversion_order_id", fko("39_orders"), 12, "", None)],
      [EX("TP26-0000001", "CU000001", "LD26-000001", "ZALO", "CP26-0001", "AS26-0001", "MESSAGE", "05/12/2026 08:09", "OR26-000001")], "Marketing", "Theo sự kiện", "Tự động")

# =====================================================================  70 – DỊCH VỤ, PHỤ TÙNG, CSKH
sheet("70_service_orders", "Dịch vụ", "Lệnh sửa chữa (RO)", [("ro_id", "pk", 11, "", None), ("vin", fk("40_vehicles"), 19, "", None), ("customer_id", fk("30_customers"), 11, "", None), ("station_id", fk("14_service_stations"), 9, "", None),
      ("advisor_user_id", fk("16_users"), 11, "", None), ("ro_date", "in", 11, "", D), ("odometer_km", "opt", 10, "", INT), ("service_type", "in", 12, "MAINTENANCE / REPAIR / WARRANTY / ACCIDENT", None),
      ("labor_m", "opt", 9, "", "#,##0.00"), ("parts_m", "opt", 9, "", "#,##0.00"), ("status", "in", 11, "OPEN / IN_PROGRESS / DONE / DELIVERED", None), ("closed_at", "opt", 15, "", DT)],
      [EX("RO26-000001", "RLDXXXXXXXXX00001", "CU000001", "TR01", "U9001", "10/03/2027", 5000, "MAINTENANCE", 0.8, 1.2, "DONE", "10/03/2027 16:00")], "Dịch vụ", "Theo sự kiện", "Trạm nhập / DMS")
sheet("71_service_tasks", "Dịch vụ", "Công việc trong lệnh sửa chữa", [("task_id", "pk", 11, "", None), ("ro_id", fk("70_service_orders"), 11, "", None), ("task_name", "in", 24, "", None),
      ("technician_user_id", fk("16_users"), 11, "", None), ("labor_hours", "opt", 8, "", "0.0"), ("status", "in", 10, "", None)], [EX("ST26-000001", "RO26-000001", "Bảo dưỡng 5.000 km", "U9001", 1.5, "DONE")], "Dịch vụ", "Theo sự kiện", "Trạm nhập")
sheet("72_parts_catalog", "Dịch vụ", "Danh mục phụ tùng", [("part_id", "pk", 12, "Mã phụ tùng nhà máy", None), ("part_name", "in", 24, "", None), ("category", "in", 12, "", None), ("model_scope", "opt", 16, "", None), ("list_price_k", "in", 10, "nghìn đồng", VND), ("status", "in", 9, "", None)],
      [EX("PT-OILF-01", "Lọc dầu động cơ", "ENGINE", "IZ", 150, "ACTIVE")], "Phụ tùng", "Khi đổi giá", "Phụ tùng nhập")
sheet("73_parts_inventory", "Dịch vụ", "Tồn phụ tùng theo kho", [("stock_id", "pk", 18, "", None), ("part_id", fk("72_parts_catalog"), 12, "", None), ("station_id", fk("14_service_stations"), 9, "", None),
      ("qty_on_hand", "in", 9, "", INT), ("reorder_point", "in", 9, "", INT), ("need_reorder", "f", 9, "", None), ("last_updated", "in", 15, "", DT)],
      [EX("TR01-PT-OILF-01", "PT-OILF-01", "TR01", 120, 80, "=IF(D2=\"\",\"\",IF(D2<=E2,\"Đặt hàng\",\"\"))", "05/12/2026 18:00")], "Phụ tùng", "Hằng ngày", "Tự động: DMS phụ tùng")
sheet("74_parts_transactions", "Dịch vụ", "Nhập, xuất phụ tùng", [("transaction_id", "pk", 12, "", None), ("part_id", fk("72_parts_catalog"), 12, "", None), ("station_id", fk("14_service_stations"), 9, "", None),
      ("ro_id", fko("70_service_orders"), 11, "Khi xuất cho lệnh sửa chữa", None), ("type", "in", 8, "IN / OUT / ADJUST", None), ("qty", "in", 7, "", INT), ("txn_date", "in", 11, "", D), ("created_by", fk("16_users"), 11, "", None)],
      [EX("PX26-000001", "PT-OILF-01", "TR01", "RO26-000001", "OUT", 1, "10/03/2027", "U9001")], "Phụ tùng", "Theo sự kiện", "Tự động")
sheet("75_warranty_claims", "Dịch vụ", "Yêu cầu bảo hành gửi nhà máy", [("claim_id", "pk", 11, "", None), ("vin", fk("40_vehicles"), 19, "", None), ("ro_id", fk("70_service_orders"), 11, "", None),
      ("issue_category", "in", 12, "", None), ("claim_date", "in", 11, "", D), ("amount_m", "opt", 9, "", "#,##0.00"), ("status", "in", 10, "PENDING / APPROVED / REJECTED / PAID", None), ("approved_by", fko("16_users"), 11, "", None)],
      [EX("WC27-000001", "RLDXXXXXXXXX00001", "RO26-000001", "BRAKE", "10/03/2027", 0.85, "PENDING", "")], "Dịch vụ", "Theo sự kiện", "Trạm nhập, nhà máy duyệt")
sheet("76_surveys", "Dịch vụ", "Khảo sát NPS/CSAT sau giao xe, sau dịch vụ; điểm thấp tự tạo việc cho CSKH", [("survey_id", "pk", 12, "", None), ("customer_id", fk("30_customers"), 11, "", None),
      ("touchpoint", "in", 12, "DELIVERY / SERVICE / COMPLAINT", None), ("delivery_id", fko("41_deliveries"), 12, "", None), ("ro_id", fko("70_service_orders"), 11, "", None), ("nps", "opt", 6, "0–10", INT),
      ("csat", "opt", 6, "1–5", INT), ("comment", "opt", 30, "", None), ("survey_date", "in", 11, "", D), ("follow_up_needed", "f", 10, "NPS ≤ 6 hoặc CSAT ≤ 2", None)],
      [EX("SV26-000001", "CU000001", "DELIVERY", "DV26-000001", "", 9, 5, "Giao xe đúng hẹn", "12/12/2026", "=IF(AND(F2=\"\",G2=\"\"),\"\",IF(OR(AND(F2<>\"\",F2<=6),AND(G2<>\"\",G2<=2)),\"Có\",\"\"))")], "CSKH", "Theo sự kiện", "Tự động: Zalo khảo sát")

# =====================================================================  80 – TÀI CHÍNH
sheet("80_clawback_cases", "Tài chính", "Clawback (thu hồi hoa hồng/thưởng): KHÔNG duyệt khi thiếu bằng chứng; duyệt 3 cấp", [("clawback_id", "pk", 11, "", None), ("order_id", fk("39_orders"), 12, "", None),
      ("delivery_id", fko("41_deliveries"), 12, "", None), ("dealer_id", fk("13_dealers"), 9, "", None), ("sales_user_id", fko("16_users"), 11, "", None), ("reason_id", fk("23_reason_codes"), 9, "Nhóm CLAWBACK", None),
      ("responsibility", "in", 12, "SALES / DEALER / DAC / CUSTOMER", None), ("clawback_percent", "in", 9, "", PCT), ("amount_m", "in", 10, "", "#,##0.0"), ("evidence_url", "in", 26, "Bắt buộc", None),
      ("status", "in", 13, "PENDING_L1 / PENDING_L2 / PENDING_L3 / APPROVED / REJECTED", None), ("approval_id", fko("93_approvals"), 12, "", None), ("created_at", "in", 15, "", DT),
      ("evidence_ok", "f", 9, "Chặn duyệt nếu thiếu bằng chứng", None)],
      [EX("CB26-000001", "OR26-000001", "DV26-000001", "DL001", "U9001", "C02", "SALES", 0.5, 2, "(link biên bản)", "PENDING_L2", "AP-000002", "15/12/2026 10:00", "=IF(A2=\"\",\"\",IF(J2=\"\",\"THIẾU – chặn duyệt\",\"Đủ\"))")],
      "Tài chính", "Theo sự kiện", "Kinh doanh lập, Tài chính duyệt")
sheet("81_finance_monthly", "Tài chính", "Chỉ số tài chính khối theo tháng (đang thiếu trên bản đồ, DC-12)", [("finance_id", "pk", 22, "FN-YYYYMM-metric", None), ("month", "in", 9, "YYYY-MM", "@"), ("metric", "in", 22, "CASH / LOAN / PAYABLE / TAX / GROSS_PROFIT / DSO", None),
      ("value_m", "in", 12, "", "#,##0.0"), ("source", "opt", 26, "", None), ("confirmed_by", fko("16_users"), 11, "", None)], [EX("FN-202611-CASH", "2026-11", "CASH", 1500, "Báo cáo quỹ 30/11", "")], "Tài chính", "Hằng tháng", "Tài chính nhập")

# =====================================================================  85 – THỊ TRƯỜNG, WEB INTELLIGENCE
sheet("85_competitor_prices", "Thị trường", "Giá, khuyến mãi đối thủ: mỗi dòng có URL nguồn và ngày (không có nguồn = không nhập)", [("price_id", "pk", 13, "", None), ("competitor_id", fk("21_competitors"), 15, "", None),
      ("model_name", "in", 18, "", None), ("segment", "in", 12, "", None), ("listed_price_m", "opt", 11, "", "#,##0.0"), ("promotion_text", "opt", 30, "", None), ("effective_date", "in", 11, "", D),
      ("source_url", "in", 30, "Bắt buộc", None), ("trust_level", "in", 12, "Chính thức / Cần đối chiếu", None)],
      [EX("CPR26-0001", "CMP-TERACO", "Tera 190SL", "Tải nhẹ", None, "Quà 5–10 triệu/xe, hóa đơn 01–31/12/2026", "01/12/2026", "https://daehan.vn/", "Chính thức")], "Marketing", "Hằng ngày", "Tự động: Market Intelligence Agent")
sheet("86_market_signals", "Thị trường", "Tín hiệu thị trường (giá, khuyến mãi, model mới, nhu cầu, sentiment)", [("signal_id", "pk", 12, "", None), ("signal_type", "in", 16, "PRICE_CHANGE / PROMOTION / NEW_MODEL / DEMAND_SPIKE / SENTIMENT / FINANCING / INVENTORY", None),
      ("signal_date", "in", 11, "", D), ("competitor_id", fko("21_competitors"), 15, "", None), ("model_id", fko("18_models"), 13, "Model DAC bị ảnh hưởng", None), ("province_id", fko("11_provinces"), 9, "", None),
      ("summary", "in", 36, "", None), ("impact", "in", 8, "LOW / MEDIUM / HIGH", None), ("confidence", "in", 9, "0–1", "0.00"), ("source_url", "in", 28, "", None), ("owner_dept", "in", 10, "SALES / MARKETING / PRODUCT", None), ("status", "in", 9, "OPEN / ACTIONED / CLOSED", None)],
      [EX("MS26-0001", "PROMOTION", "01/12/2026", "CMP-TERACO", "IZ50S", "", "Teraco tặng quà 5–10 triệu/xe tháng 12", "MEDIUM", 0.9, "https://daehan.vn/", "SALES", "OPEN")], "Marketing", "Hằng ngày", "Tự động: Market Intelligence Agent")
sheet("87_web_sources", "Thị trường", "Nguồn web công khai được phép theo dõi (tôn trọng điều khoản, không vượt chặn)", [("web_source_id", "pk", 12, "", None), ("source_name", "in", 22, "", None), ("source_type", "in", 12, "OFFICIAL / PRESS / GOV / DIRECTORY / SOCIAL", None),
      ("base_url", "in", 30, "", None), ("crawl_frequency", "in", 10, "DAILY / WEEKLY", None), ("allowed", "in", 8, "Có / Không (theo điều khoản)", None), ("status", "in", 9, "", None)],
      [["WS-NSO", "Cục Thống kê", "GOV", "https://www.nso.gov.vn/", "WEEKLY", "Có", "ACTIVE"], ["WS-CHINHPHU", "Báo Chính phủ", "GOV", "https://baochinhphu.vn/", "DAILY", "Có", "ACTIVE"],
       ["WS-DAEHAN", "Daehan Motors (Teraco)", "OFFICIAL", "https://daehan.vn/", "DAILY", "Có", "ACTIVE"], ["WS-THACO", "Thaco Truck", "OFFICIAL", "https://thacotruck.com.vn/", "DAILY", "Có", "ACTIVE"],
       ["WS-JAC", "JAC Việt Nam", "OFFICIAL", "https://otojac.com/", "DAILY", "Có", "ACTIVE"], ["WS-OSM", "OpenStreetMap (doanh nghiệp công khai)", "DIRECTORY", "https://www.openstreetmap.org/", "WEEKLY", "Có", "ACTIVE"]],
      "Marketing", "Khi có nguồn mới", "Có sẵn")
sheet("88_prospects", "Thị trường", "Khách tiềm năng DOANH NGHIỆP từ web công khai (ICP); không thu dữ liệu cá nhân; AI không tự liên hệ", [("prospect_id", "pk", 12, "", None), ("company_name", "in", 30, "", None),
      ("icp_group", "in", 14, "DISTRIBUTION / TRANSPORT / CONSTRUCTION / LOGISTICS / AGRI / OLD_TRUCK_OWNER", None), ("province_id", fk("11_provinces"), 9, "", None), ("web_source_id", fk("87_web_sources"), 12, "", None),
      ("evidence_url", "in", 28, "", None), ("fit_score", "in", 8, "0–100", INT), ("intent_score", "in", 8, "0–100", INT), ("priority", "f", 8, "A / B / C", None), ("assigned_dealer_id", fko("13_dealers"), 11, "", None),
      ("lead_id", fko("33_leads"), 11, "Khi chuyển thành lead (có người duyệt)", None), ("status", "in", 10, "NEW / REVIEWED / CONVERTED / DISCARDED", None)],
      [EX("PR26-0001", "Công ty CP Phân phối Thực phẩm XYZ (ví dụ)", "DISTRIBUTION", "T29", "WS-OSM", "https://www.openstreetmap.org/", 80, 40, "=IF(G2=\"\",\"\",IF(G2+H2>=140,\"A\",IF(G2+H2>=100,\"B\",\"C\")))", "DL001", "", "NEW")],
      "Marketing, BDC", "Hằng tuần", "Tự động: Prospect Discovery Agent; người duyệt")

# =====================================================================  90 – AI AGENT, PHÊ DUYỆT, KIỂM SOÁT
MODE = {"T": "Tự chạy", "D": "Cần duyệt", "R": "Tham mưu"}
AGR = []
for c, kk in zip(KCODE, AI):
    for a in kk["a"]:
        AGR.append([a["id"], c, a["ten"], a["nv"], a["kn"], a["tools"], a["vao"], a["ra"], a["kpi"], MODE[a["mode"]], f"CV-VG-{a['id'][-2:]}" if c == "VG" else f"CV-{c}-00",
                    "Người duyệt bản soạn trước khi gửi ra ngoài" if a["mode"] == "D" else ("Chỉ đề xuất, người quyết" if a["mode"] == "R" else "Chạy nội bộ, ghi nhật ký"), "Chờ anh phê duyệt", None, f"=IF(A{len(AGR) + 2}=\"\",\"\",IF(COUNTIF('91_agent_owners'!$B$2:$B$1000,A{len(AGR) + 2})=0,\"Trống – bổ sung sau\",COUNTIF('91_agent_owners'!$B$2:$B$1000,A{len(AGR) + 2})&\" người\"))"])
sheet("90_ai_agents", "AI & Kiểm soát", "136 AI theo sơ đồ 'Đô Thành AI Company' (16 khối; giữ nguyên mã, tên). Tự chạy: chỉ trong nội bộ · Cần duyệt: soạn sẵn, người duyệt mới gửi · Tham mưu: chỉ đề xuất",
      [("agent_id", "pk", 8, "Mã theo sơ đồ", None), ("department_id", fk("09_departments"), 8, "", None), ("agent_name", "in", 24, "Tên theo sơ đồ", None), ("duty", "in", 44, "Nhiệm vụ", None),
       ("skills", "opt", 24, "", None), ("tools", "opt", 26, "Công cụ mã nguồn mở", None), ("inputs", "opt", 24, "", None), ("schedule", "opt", 18, "", None), ("kpi", "opt", 18, "", None),
       ("mode", "in", 10, "Tự chạy / Cần duyệt / Tham mưu", None), ("reviewer_position_id", fk("08_org_positions"), 11, "Vị trí duyệt", None), ("guardrail", "in", 26, "", None),
       ("approval_status", "in", 16, "Chờ anh phê duyệt / Đã duyệt / Tạm dừng", None), ("name_by_owner", "opt", 16, "Tên anh đặt", None), ("human_staffing", "f", 18, "Người phụ trách vị trí (91_agent_owners)", None)], AGR, "CNTT, dữ liệu", "Khi đổi sơ đồ", "Sơ đồ 136 AI")
pick("90_ai_agents", "mode", ["Tự chạy", "Cần duyệt", "Tham mưu"]); pick("90_ai_agents", "approval_status", ["Chờ anh phê duyệt", "Đã duyệt", "Tạm dừng"])

# người phụ trách từng vị trí trong sơ đồ 136 AI: ráp theo chức danh thật; vị trí không có người khớp = trống, bổ sung sau
AI_OWN = [(r"^pho giam doc khoi", ["DH-01"]), (r"^tro ly", ["DH-08", "DH-09", "DH-10"]), (r"^thu ky", ["DH-07", "DH-03"]),
          (r"quyen truong phong kinh doanh", ["KD-01", "KD-05"]), (r"daewoo", ["KD-06", "KD-09"]), (r"^nhan vien kinh doanh$", ["KD-03", "KD-10"]),
          (r"^nhan vien admin", ["KD-02", "DL-08"]), (r"pho phong bo phan ho tro", ["DH-06"]), (r"phan tich du lieu", ["DH-02", "DH-04", "TT-01", "TT-02", "TT-03"]),
          (r"truong phong quan ly .*phat trien dai ly", ["DL-01", "DL-02", "DL-06"]), (r"to chuc su kien", ["MK-02", "FL-06"]),
          (r"pho phong marketing", ["MK-01", "MK-09"]), (r"to truong marketing", ["MK-03", "MK-10"]), (r"digital marketing", ["MK-06", "MK-07"]),
          (r"content", ["MK-04", "MK-05"]), (r"^nhan vien marketing$", ["MK-08"]), (r"cskh", ["CS-01", "CS-02", "CS-03", "CS-09"]),
          (r"truong phong dich vu va phu tung", ["DV-07"]), (r"bao hanh va dao tao", ["DV-05", "NS-06"]), (r"dich vu bao hanh", ["DV-05", "DV-08"]),
          (r"ky thuat", ["DV-06", "DV-03"]), (r"^chuyen vien dich vu va phu tung", ["DV-01", "DV-02"]), (r"^pho phong ho tro$", ["DV-04"]),
          (r"kinh doanh dich vu phu tung", ["PT-02", "PT-03"]), (r"khach hang du an", ["PT-06"]), (r"hanh chinh kinh doanh phu tung", ["PT-05"]),
          (r"kho phu tung", ["PT-01", "PT-04"]), (r"^nhan vien ke toan", ["PT-06"])]
OWN = []
for u in STAFF:
    t = fold(u["title"]); ids = next((v for rx, v in AI_OWN if re.search(rx, t)), [])
    if u["role"] == "REGION_MGR" and u["reg"]: ids = ["VG-0%d" % (["MB", "MT", "MN", "MTY"].index(u["reg"]) + 1)]
    for a in ids: OWN.append([f"{a}-{u['uid']}", a, u["uid"], "Phụ trách", u["title"]])
sheet("91_agent_owners", "AI & Kiểm soát", "Người phụ trách từng vị trí trong sơ đồ 136 AI (người làm cùng AI, chịu trách nhiệm kết quả). Vị trí chưa có dòng nào ở đây = trống, bổ sung sau",
      [("owner_id", "pk", 18, "", None), ("agent_id", fk("90_ai_agents"), 8, "", None), ("user_id", fk("16_users"), 10, "", None), ("relation", "in", 10, "Phụ trách / Hỗ trợ", None), ("title_at_assign", "opt", 40, "Chức danh khi ráp", None)],
      OWN, "Khối Kinh doanh", "Khi có biến động", "Ráp theo chức danh; anh duyệt")
sheet("92_ai_agent_actions", "AI & Kiểm soát", "Nhật ký hành động của AI Agent (audit log)", [("action_id", "pk", 13, "", None), ("agent_id", fk("90_ai_agents"), 12, "", None), ("action_code", fk("03_approval_matrix"), 9, "", None),
      ("target_sheet", "in", 18, "", None), ("target_id", "in", 16, "", None), ("payload", "opt", 30, "Nội dung thay đổi (JSON)", None), ("risk_level", "in", 9, "", None),
      ("approval_status", "in", 14, "AUTO_APPROVED / PENDING / APPROVED / REJECTED", None), ("approval_id", fko("93_approvals"), 12, "", None), ("executed_at", "opt", 15, "", DT), ("result", "opt", 20, "", None), ("feedback", "opt", 14, "ĐÚNG / SAI (đo false positive)", None)],
      [EX("AA26-000001", "KD-10", "AM02", "33_leads", "LD26-000001", "{\"owner\":\"U9001\"}", "MEDIUM", "AUTO_APPROVED", "", "05/12/2026 08:10", "OK", "ĐÚNG")], "Hệ thống", "Theo sự kiện", "Tự động")
sheet("93_approvals", "AI & Kiểm soát", "Hàng chờ phê duyệt chung (báo giá, clawback, khuyến mãi, chiến dịch, AI)", [("approval_id", "pk", 12, "", None), ("action_code", fk("03_approval_matrix"), 9, "", None),
      ("target_sheet", "in", 18, "", None), ("target_id", "in", 16, "", None), ("requested_by_user_id", fko("16_users"), 12, "", None), ("requested_by_agent_id", fko("90_ai_agents"), 12, "", None),
      ("requested_at", "in", 15, "", DT), ("level_1_user_id", fko("16_users"), 11, "", None), ("level_1_at", "opt", 15, "", DT), ("level_2_user_id", fko("16_users"), 11, "", None), ("level_2_at", "opt", 15, "", DT),
      ("decision", "in", 10, "PENDING / APPROVED / REJECTED", None), ("reason", "opt", 26, "", None), ("due_at", "f", 15, "Hạn duyệt 24 giờ", DT)],
      [EX("AP-000001", "AM05", "38_quotes", "QT26-000001", "U9001", "", "06/12/2026 10:00", "U9002", "06/12/2026 10:30", "", None, "APPROVED", "Đơn 5 xe fleet", "=IF(G2=\"\",\"\",G2+1)"),
       EX("AP-000002", "AM08", "80_clawback_cases", "CB26-000001", "U9002", "", "15/12/2026 10:00", "U9002", "15/12/2026 11:00", "", None, "PENDING", "", "=IF(G3=\"\",\"\",G3+1)")],
      "Các bộ phận", "Theo sự kiện", "Tự động tạo, người duyệt")
DQ = [("DC-01", "Tồn kho", "Tồn đại lý khớp giữa tổng và chi tiết từng đại lý", "ERROR"), ("DC-02", "Thị trường", "Tổng UIO 34 tỉnh bằng tổng cả nước", "ERROR"), ("DC-03", "Thị trường", "Tổng ĐK mới 34 tỉnh khớp tổng thị trường", "WARN"),
      ("DC-04", "Công nợ", "Số xe HĐMB còn tồn so với số xe HĐMB còn nợ", "ERROR"), ("DC-05", "Công nợ", "Giao dịch ghi cọc 10% chưa thanh toán đủ so với kế toán", "ERROR"), ("DC-06", "Tồn kho", "Đại lý báo tồn bằng số tổng, không có từng số khung", "WARN"),
      ("DC-07", "Danh mục", "Tên đại lý giữa các nguồn khớp danh mục", "WARN"), ("DC-08", "Độ mới", "Dữ liệu nội bộ quá hạn cập nhật", "ERROR"), ("DC-09", "Bán sỉ", "Bán sỉ kho nhà máy so với TDBH", "WARN"),
      ("DC-10", "Công nợ", "Tổng dư nợ bằng cộng từng đại lý", "ERROR"), ("DC-11", "Công nợ", "MBTB chưa có số tiền, đang ước", "WARN"), ("DC-12", "Số liệu nền", "Chỉ số chưa có số nền (không thay bằng 0)", "WARN"),
      ("DC-13", "Doanh thu", "Ghi nhận doanh thu theo hóa đơn, ngày thu đủ, ngày giao", "ERROR"), ("DC-14", "Dẫn chứng nguồn", "Thông tin thị trường có liên kết nguồn", "ERROR"), ("DC-15", "Liên kết bản đồ", "Điểm có tọa độ đúng tỉnh", "ERROR"),
      ("DC-16", "Kỷ luật họp", "Biên bản chốt trong 24 giờ", "WARN"), ("DQ-L01", "Lead", "Lead thiếu SĐT hoặc Zalo", "ERROR"), ("DQ-L02", "Lead", "Lead không có người phụ trách", "ERROR"),
      ("DQ-L03", "Lead", "Lead quá SLA chưa liên hệ", "ERROR"), ("DQ-L04", "Lead", "LOST/REJECTED không có lý do", "ERROR"), ("DQ-L05", "Khách", "Trùng SĐT giữa 2 hồ sơ khách", "WARN"),
      ("DQ-S01", "Bán hàng", "Hóa đơn không có lead/đơn hàng gốc", "WARN"), ("DQ-S02", "Bán hàng", "Số khung bán 2 lần", "ERROR"), ("DQ-M01", "Marketing", "Chiến dịch có chi phí nhưng 0 lead 3 ngày", "WARN"),
      ("DQ-P01", "Khuyến mãi", "Khuyến mãi thiếu baseline", "ERROR"), ("DQ-F01", "Tài chính", "Clawback thiếu bằng chứng", "ERROR"), ("DQ-K01", "KPI", "KPI tính khi dữ liệu dưới ngưỡng tối thiểu", "ERROR")]
sheet("94_data_quality_rules", "AI & Kiểm soát", "Quy tắc chất lượng dữ liệu (DC-xx đang chạy trên bản đồ + DQ-xx cho CRM)", [("rule_id", "pk", 9, "", None), ("area", "in", 14, "", None), ("rule", "in", 50, "", None),
      ("severity", "in", 9, "ERROR / WARN", None), ("auto_fix", "in", 10, "Có / Không", None), ("owner_department_id", fko("09_departments"), 10, "", None)],
      [list(r) + ["Không", "IT"] for r in DQ], "Quản trị dữ liệu", "Khi đổi quy tắc", "Có sẵn")
sheet("95_reconciliation_jobs", "AI & Kiểm soát", "Đối soát định kỳ: CHƯA đạt thì KHÔNG dùng số để tính KPI, thưởng", [("job_id", "pk", 14, "", None), ("job_type", "in", 22, "RETAIL_vs_TDBH / DEBT_vs_ACC / STOCK_vs_VIN / SPEND_vs_PLATFORM", None),
      ("period_start", "in", 11, "", D), ("period_end", "in", 11, "", D), ("total_records", "in", 9, "", INT), ("matched", "in", 9, "", INT), ("mismatch", "f", 9, "", INT), ("match_rate", "f", 9, "", PCT),
      ("status", "f", 9, "PASS khi ≥ 98%", None), ("run_at", "in", 15, "", DT)],
      [EX("RJ-202611-RETAIL", "RETAIL_vs_TDBH", "01/11/2026", "30/11/2026", 201, 196, "=IF(E2=\"\",\"\",E2-F2)", "=IF(N(E2)=0,\"\",F2/E2)", "=IF(H2=\"\",\"\",IF(H2>=0.98,\"PASS\",\"FAIL\"))", "01/12/2026 06:00")],
      "Quản trị dữ liệu", "Hằng ngày / tháng", "Tự động")
sheet("96_self_healing_incidents", "AI & Kiểm soát", "Sự cố dữ liệu, vận hành: phát hiện → nguyên nhân → đề xuất → duyệt → sửa → kiểm tra", [("incident_id", "pk", 13, "", None), ("incident_type", "in", 14, "DATA / ROUTING / SLA / TRACKING / ATTRIBUTION / PROMOTION / CLAWBACK / INTEGRATION", None),
      ("severity", "in", 8, "P1 / P2 / P3", None), ("rule_id", fko("94_data_quality_rules"), 9, "", None), ("target_sheet", "opt", 16, "", None), ("target_id", "opt", 14, "", None), ("detected_at", "in", 15, "", DT),
      ("root_cause", "opt", 26, "", None), ("fix_proposal", "opt", 26, "", None), ("auto_fix", "in", 8, "Có / Không", None), ("approval_id", fko("93_approvals"), 12, "", None), ("status", "in", 10, "OPEN / FIXED / VERIFIED / CLOSED", None), ("resolved_at", "opt", 15, "", DT)],
      [EX("INC26-000001", "SLA", "P2", "DQ-L03", "33_leads", "LD26-000002", "05/12/2026 08:20", "TVBH nghỉ phép", "Chuyển người dự phòng U9002", "Có", "", "VERIFIED", "05/12/2026 08:21")], "Quản trị dữ liệu", "Theo sự kiện", "Tự động")
INT_ = [("ZALO_OA", 50, 40, 20, 50, 60), ("META_GRAPH_API", 50, 40, 20, 50, 60), ("TIKTOK_API", 50, 40, 20, 50, 60), ("GOOGLE_ADS_API", 50, 40, 20, 50, 60), ("CRM_INTERNAL_API", 40, 35, 20, 50, 30),
        ("ERP_DAC", 40, 35, 10, 30, 120), ("E_INVOICE", 40, 35, 10, 30, 120), ("BANK_STATEMENT", 40, 35, 5, 20, 300), ("GOOGLE_SHEETS", 50, 40, 10, 30, 60), ("WEB_INTEL", 60, 50, 10, 30, 300)]
sheet("97_integrations", "AI & Kiểm soát", "Kết nối ngoài và ngắt mạch (circuit breaker): lỗi nhiều thì tạm ngắt, xếp hàng, báo động; không mất lead",
      [("integration_id", "pk", 18, "", None), ("failure_rate_threshold", "in", 10, "%", INT), ("slow_call_rate_threshold", "in", 10, "%", INT), ("minimum_calls", "in", 9, "", INT), ("sliding_window_size", "in", 9, "", INT),
       ("open_duration_seconds", "in", 10, "", INT), ("fallback", "in", 22, "", None), ("owner_department_id", fko("09_departments"), 10, "", None), ("status", "in", 9, "", None)],
      [list(r) + ["Xếp hàng + báo động", "IT", "ACTIVE"] for r in INT_], "Quản trị dữ liệu", "Khi đổi kết nối", "Có sẵn")
sheet("98_api_events", "AI & Kiểm soát", "Nhật ký lỗi, phục hồi kết nối", [("event_id", "pk", 12, "", None), ("integration_id", fk("97_integrations"), 18, "", None), ("event_time", "in", 15, "", DT),
      ("event_type", "in", 10, "FAILURE / FALLBACK / RECOVERY", None), ("error_code", "opt", 14, "", None), ("latency_ms", "opt", 9, "", INT), ("circuit_state", "in", 10, "OPEN / HALF_OPEN / CLOSED", None),
      ("incident_id", fko("96_self_healing_incidents"), 13, "", None), ("correlation_id", "opt", 12, "", None)],
      [EX("AE26-000001", "ZALO_OA", "01/12/2026 10:00", "FAILURE", "TIMEOUT", 12000, "OPEN", "", "CORR001")], "Hệ thống", "Theo sự kiện", "Tự động")
sheet("99_break_glass", "AI & Kiểm soát", "Mở quyền khẩn cấp: 2 người duyệt, tự hết hạn, đổi khóa sau khi dùng", [("break_glass_id", "pk", 12, "", None), ("incident_id", fk("96_self_healing_incidents"), 13, "", None),
      ("requested_by", fk("16_users"), 11, "", None), ("approver_1", fk("16_users"), 11, "", None), ("approver_2", fk("16_users"), 11, "", None), ("requested_at", "in", 15, "", DT), ("approved_at", "opt", 15, "", DT),
      ("ttl_expires_at", "in", 15, "", DT), ("status", "in", 10, "REQUESTED / GRANTED / EXPIRED / REVOKED", None), ("rotation_status", "in", 10, "PENDING / ROTATED", None)],
      [EX("BG26-0001", "INC26-000001", "U9001", "U9002", "U9002", "05/12/2026 08:25", "05/12/2026 08:27", "05/12/2026 08:57", "EXPIRED", "ROTATED")], "Quản trị dữ liệu", "Theo sự kiện", "Người yêu cầu, 2 người duyệt")
# KPI theo "Kế hoạch phát triển Khối Kinh doanh DAC 2027" (ke-hoach-2027/build.js): số nền chốt 30/11/2026, cam kết, KPI 100%
X, PC, TY, TH = "xe", "%", "tỷ đồng", "tháng bán"
KPI = [ # id, cấp, phòng, trụ, tên, công thức, đơn vị, chiều, số nền 2026, nguồn số nền, cam kết, KPI 100%, trọng số, sheet nguồn, mốc
 ("K-KHOI-01", "KHỐI", "KD", "Doanh số", "Bán lẻ toàn hệ thống so kế hoạch", "Số xe có hóa đơn bán lẻ trong kỳ / kế hoạch kỳ", X, "Cao hơn tốt", 2799, "Ước 2026: T1–T11 2.453 theo hóa đơn + T12 dự báo", 4200, 5000, 0.25, "42_retail_invoices", "Q1 1.052 · Q2 1.348 · Q3 1.215 · Q4 1.385 xe"),
 ("K-KHOI-02", "KHỐI", "KD", "Doanh số", "Thị phần 5 phân khúc", "Bán lẻ DAC / thị trường 5 phân khúc", PC, "Cao hơn tốt", 0.041, "Báo cáo thị trường 10T/2026 (hạng 9)", 0.059, 0.07, 0.05, "Báo cáo thị trường", ""),
 ("K-KHOI-03", "KHỐI", "DL", "Doanh số", "Đại lý cấp 1 đúng lịch", "Số đại lý cấp 1 đang hoạt động", "đại lý", "Cao hơn tốt", 21, "Danh mục đại lý 11/2026", 30, 34, 0.05, "13_dealers", "31/03: 24 · 30/06: 30 · 31/08: 34"),
 ("K-KHOI-04", "KHỐI", "NS", "Doanh số", "Tư vấn đủ số, đạt chứng chỉ", "Tư vấn có hợp đồng, đạt chứng chỉ DAC", "người", "Cao hơn tốt", 131, "Danh mục đại lý 11/2026", 181, 231, 0.05, "16_users", "31/03: 176 · 30/06: 211 · 31/08: 231"),
 ("K-KHOI-05", "KHỐI", "TC", "Dòng tiền", "Nợ quá hạn / dư nợ", "Nợ quá hạn / tổng dư nợ đại lý", PC, "Thấp hơn tốt", 0.617, "Kế toán 20/11/2026: 85,9 / 139,2 tỷ", 0.15, 0.10, 0.10, "54_dealer_debt", "Nợ trên 90 ngày = 0 từ 31/01/2027"),
 ("K-KHOI-06", "KHỐI", "KH", "Dòng tiền", "Tồn đại lý", "Tồn đại lý / bán lẻ bình quân tháng", TH, "Thấp hơn tốt", 4.1, "Tồn SR 21/11/2026: 957 xe", 2.5, 2, 0.10, "52_dealer_inventory", "Từ Q2/2027"),
 ("K-KHOI-07", "KHỐI", "TC", "Dòng tiền", "Xe thanh toán đúng hạn (HĐMB 30 ngày, MBTB 95 ngày)", "Xe trả đủ trong hạn / xe đến hạn", PC, "Cao hơn tốt", None, "Chưa có số nền", None, 0.90, 0.05, "51_wholesale_contracts", ""),
 ("K-KHOI-08", "KHỐI", "CS", "Chất lượng dịch vụ", "Điểm hài lòng sau mua, sau dịch vụ", "Điểm bình quân thang 10", "điểm/10", "Cao hơn tốt", None, "Chưa có số nền", 8.0, 8.5, 0.05, "76_surveys", ""),
 ("K-KHOI-09", "KHỐI", "DV", "Chất lượng dịch vụ", "Xe quay lại xưởng ủy quyền", "Xe có lệnh sửa chữa / xe đã bán", PC, "Cao hơn tốt", None, "Giả định, chờ Phòng DV cung cấp", 0.40, 0.55, 0.05, "70_service_orders", ""),
 ("K-KHOI-10", "KHỐI", "PT", "Chất lượng dịch vụ", "Phụ tùng đáp ứng ngay", "Dòng phụ tùng có sẵn tại trạm / dòng yêu cầu", PC, "Cao hơn tốt", None, "Chưa có số nền", 0.85, 0.92, 0.05, "74_parts_transactions", ""),
 ("K-KHOI-11", "KHỐI", "TC", "Lợi nhuận", "Lợi nhuận gộp Khối Kinh doanh", "Theo báo cáo tài chính", TY, "Cao hơn tốt", None, "Theo kế hoạch Tài chính giao", None, None, 0.10, "81_finance_monthly", ""),
 ("K-KHOI-12", "KHỐI", "TC", "Lợi nhuận", "Chi phí bán hàng + thưởng / doanh thu xe", "", PC, "Thấp hơn tốt", None, "Chưa có số nền", None, 0.015, 0.05, "81_finance_monthly", ""),
 ("K-KHOI-13", "KHỐI", "DV", "Lợi nhuận", "Doanh thu dịch vụ + phụ tùng", "", TY, "Cao hơn tốt", None, "Giả định 2,5 triệu/lượt", 55, 100, 0.05, "70_service_orders", ""),
 ("K-KD-01", "PHÒNG", "KD", "", "Bán lẻ theo vùng, đại lý", "Hóa đơn bán lẻ theo vùng", X, "Cao hơn tốt", 2799, "Như K-KHOI-01", 4200, 5000, None, "42_retail_invoices", "Chỉ tiêu từng tháng, đại lý ở 06_kpi_targets"),
 ("K-DL-01", "PHÒNG", "DL", "", "Tỉnh cũ có điểm bán", "Tỉnh cũ có đại lý / 63", "tỉnh", "Cao hơn tốt", 37, "Ranh giới tỉnh cũ 11/2026", None, 63, None, "12_old_provinces", "01/04 · 01/07 · 01/10/2027: 8 · 7 · 8 điểm"),
 ("K-NS-01", "PHÒNG", "NS", "", "Giờ đào tạo / tư vấn / năm", "", "giờ", "Cao hơn tốt", None, "Chưa có số nền", 24, 40, None, "16_users", ""),
 ("K-NS-02", "PHÒNG", "NS", "", "Kỹ thuật viên đạt chuẩn nhà máy / trạm", "", "người/trạm", "Cao hơn tốt", None, "Chưa có số nền", 2, 3, None, "16_users", ""),
 ("K-NS-03", "PHÒNG", "NS", "", "Đạt bài kiểm tra so sánh đối thủ", "", PC, "Cao hơn tốt", None, "Chưa có số nền", 0.80, 0.95, None, "16_users", ""),
 ("K-DV-01", "PHÒNG", "DV", "", "Lượt xe vào xưởng ủy quyền", "", "lượt", "Cao hơn tốt", None, "Chờ Phòng DV cung cấp", 12000, 22000, None, "70_service_orders", "Chấm theo quý"),
 ("K-DV-02", "PHÒNG", "DV", "", "Doanh thu dịch vụ", "", TY, "Cao hơn tốt", None, "Giả định 2,5 triệu/lượt", 30, 55, None, "70_service_orders", ""),
 ("K-DV-03", "PHÒNG", "DV", "", "Trạm ủy quyền", "", "trạm", "Cao hơn tốt", 25, "Danh mục trạm 11/2026", 30, 34, None, "14_service_stations", "Xe dịch vụ lưu động 4 / 8"),
 ("K-DV-04", "PHÒNG", "DV", "", "Sửa xong trong ngày (việc nhỏ)", "", PC, "Cao hơn tốt", None, "Chưa có số nền", 0.80, 0.90, None, "70_service_orders", ""),
 ("K-PT-01", "PHÒNG", "PT", "", "Doanh thu phụ tùng DAC bán ra", "", TY, "Cao hơn tốt", None, "Chờ Phòng PT cung cấp", 25, 45, None, "74_parts_transactions", "Chấm theo quý"),
 ("K-PT-02", "PHÒNG", "PT", "", "Giao phụ tùng thiếu đến trạm", "", "giờ", "Thấp hơn tốt", None, "Chưa có số nền", 48, 24, None, "74_parts_transactions", ""),
 ("K-PT-03", "PHÒNG", "PT", "", "Vòng quay tồn kho phụ tùng", "", "lần/năm", "Cao hơn tốt", None, "Chưa có số nền", 4, 6, None, "73_parts_inventory", ""),
 ("K-MK-01", "PHÒNG", "MK", "", "Khách ghi nhận (offline + kênh số)", "", "khách", "Cao hơn tốt", None, "Chưa có số nền", 35400, 41700, None, "30_customers", "Hằng tháng theo lịch sự kiện"),
 ("K-MK-02", "PHÒNG", "MK", "", "Xe bán có mã chiến dịch", "", X, "Cao hơn tốt", None, "Chưa có số nền", 383, 600, None, "67_attribution_touchpoints", ""),
 ("K-MK-03", "PHÒNG", "MK", "", "Lái thử", "", "lượt", "Cao hơn tốt", None, "Chưa có số nền", 1280, 2000, None, "37_test_drives", ""),
 ("K-MK-04", "PHÒNG", "MK", "", "Buổi lưu động; hội thảo doanh nghiệp", "", "buổi", "Cao hơn tốt", None, "Chưa có số nền", 120, 150, None, "60_events", "Hội thảo 36 / 48"),
 ("K-MK-05", "PHÒNG", "MK", "", "Chi phí marketing / xe bán", "", "triệu/xe", "Thấp hơn tốt", None, "Chưa có số nền", 7, 7, None, "66_media_spend", "Ngân sách 2.622 / 4.200 triệu"),
 ("K-CS-01", "PHÒNG", "CS", "", "Xe giao được gọi khảo sát sau 30 ngày", "", PC, "Cao hơn tốt", None, "Chưa có số nền", 0.90, 1.00, None, "76_surveys", ""),
 ("K-CS-02", "PHÒNG", "CS", "", "Phàn nàn xử lý xong trong 48 giờ", "", PC, "Cao hơn tốt", None, "Chưa có số nền", 0.85, 0.95, None, "76_surveys", ""),
 ("K-CS-03", "PHÒNG", "CS", "", "Tỷ lệ khách mua lại", "Khách cũ mua thêm / 4.695 khách cũ", PC, "Cao hơn tốt", 0.053, "Dữ liệu TVBH 2023–2026: 251 khách", 0.06, 0.08, None, "42_retail_invoices", ""),
 ("K-CS-04", "PHÒNG", "CS", "", "Khách theo dõi Zalo OA", "", "khách", "Cao hơn tốt", None, "Chưa có số nền", 3000, 6000, None, "32_consents", ""),
 ("K-KH-01", "PHÒNG", "KH", "", "Xe tồn đại lý trên 180 ngày", "", X, "Thấp hơn tốt", 107, "Tồn SR 21/11/2026", 30, 15, None, "52_dealer_inventory", "Từ 31/03/2027"),
 ("K-TC-01", "PHÒNG", "TC", "", "Nợ quá hạn trên 90 ngày", "", TY, "Thấp hơn tốt", 36, "Kế toán 20/11/2026 (90 xe)", 0, 0, None, "54_dealer_debt", "Cam kết từ 31/03, KPI từ 31/01/2027"),
 ("K-KH-02", "PHÒNG", "KH", "", "Tồn toàn hệ thống", "", TH, "Thấp hơn tốt", 8.2, "Kho thành phẩm 20/11/2026", 4, 3, None, "53_factory_stock", ""),
 ("K-TT-01", "PHÒNG", "TT", "", "Sai số dự báo bán lẻ", "|Thực − dự báo| / thực", PC, "Thấp hơn tốt", None, "Chưa có số nền", 0.20, 0.15, None, "50_sales_plan", ""),
 ("K-IT-01", "PHÒNG", "IT", "", "Tỷ lệ khớp kho – kế toán – bán hàng", "Bản ghi khớp / tổng bản ghi", PC, "Cao hơn tốt", 0.96, "Đối soát 02/12/2026: TDBH 2.270 · hóa đơn 2.252 · ERP 2.262; 91 chênh lệch", 0.95, 0.99, None, "95_reconciliation_jobs", "Chốt số ngày 10 hằng tháng"),
]
OPS = [("K-VH-01", "CS", "Liên hệ lead đúng hạn SLA", "Lead liên hệ trong sla_minutes / tổng lead", "33_leads"), ("K-VH-02", "CS", "Lead chưa xử lý quá 24 giờ", "Đếm lead NEW quá 24 giờ", "33_leads"),
       ("K-VH-03", "KD", "Lịch hẹn / lead đã liên hệ", "", "36_appointments"), ("K-VH-04", "KD", "Lái thử / khách đến", "", "37_test_drives"), ("K-VH-05", "KD", "Đơn / lái thử", "", "39_orders"),
       ("K-VH-06", "IT", "Lead đủ trường bắt buộc", "", "33_leads"), ("K-VH-07", "MK", "Lợi nhuận tăng thêm / chi phí khuyến mãi", "", "58_promotion_costs"), ("K-VH-08", "IT", "AI sửa sai / tổng AI sửa", "", "92_ai_agent_actions")]
rows = [list(k[:14]) + [20 if k[13] in ("33_leads", "36_appointments", "76_surveys") else 1, k[14]] for k in KPI]
rows += [[o[0], "VẬN HÀNH", o[1], "", o[2], o[3], PC, "", None, "Chưa có số nền: theo dõi 3 tháng rồi mới giao chỉ tiêu", None, None, None, o[4], 30, ""] for o in OPS]
w5 = sheet("05_kpi_definitions", "Quy trình", "KPI theo Kế hoạch phát triển Khối Kinh doanh DAC 2027: thẻ điểm khối 13 chỉ số (tổng trọng số 100%), chỉ số riêng từng phòng, chỉ số vận hành. Không có số thì để trống, không điền 0",
      [("kpi_id", "pk", 11, "", None), ("level", "in", 9, "KHỐI / PHÒNG / VẬN HÀNH", None), ("department_id", fk("09_departments"), 9, "Phòng chịu trách nhiệm", None), ("pillar", "opt", 14, "Trụ thẻ điểm khối", None),
       ("kpi_name", "in", 34, "", None), ("formula", "opt", 34, "", None), ("unit", "in", 9, "", None), ("direction", "in", 11, "", None), ("baseline_2026", "opt", 10, "Số nền chốt 30/11/2026", "#,##0.0##"),
       ("baseline_source", "opt", 34, "", None), ("commit_2027", "opt", 10, "Mức cam kết", "#,##0.0##"), ("target_2027", "opt", 10, "KPI 100%", "#,##0.0##"), ("weight", "opt", 8, "Trọng số trong thẻ điểm khối", PCT),
       ("source_sheet", "in", 20, "Bảng tính KPI (tự tính, không nhập tay)", None), ("min_records", "in", 8, "Dưới ngưỡng: ghi 'chưa đủ dữ liệu'", INT), ("checkpoints", "opt", 34, "Mốc kiểm tra", None)],
      rows, "Khối Kinh doanh", "Khi đổi kế hoạch", "Kế hoạch 2027 (Ban TGĐ duyệt)")
for rr in range(2, w5.max_row + 1):
    if w5.cell(rr, 7).value == PC:
        for cc in (9, 11, 12): w5.cell(rr, cc).number_format = PCT
n = w5.max_row + 1
w5.cell(n + 1, 5, "Tổng trọng số thẻ điểm khối").font = Font(name=F, bold=True, size=10)
w5.cell(n + 1, 13, f"=SUMIFS(M2:M{n - 1},B2:B{n - 1},\"KHỐI\")").number_format = PCT
T = []
for i, v in enumerate(PL["monthly27"], 1):
    T.append([f"K-KHOI-01-2027-{i:02d}-ALL", "K-KHOI-01", f"2027-{i:02d}", "", "", None, v, "Kế hoạch 2027: chia theo mùa vụ ERP"])
for qq, v in zip(("Q1", "Q2", "Q3", "Q4"), (1052, 1348, 1215, 1385)):
    T.append([f"K-KHOI-01-2027{qq}-ALL", "K-KHOI-01", f"2027-{qq}", "", "", None, v, "Kế hoạch 2027 mục VII"])
for kid, ms in (("K-KHOI-03", ((24, "2027-03-31"), (30, "2027-06-30"), (34, "2027-08-31"))), ("K-KHOI-04", ((176, "2027-03-31"), (211, "2027-06-30"), (231, "2027-08-31")))):
    for v, d in ms: T.append([f"{kid}-{d}", kid, d, "", "", None, v, "Mốc kiểm tra kế hoạch 2027"])
miss = []
for nm, r12, tv, cam, kpi, add in PL["dealerPlan"]["dealers"]:
    did = key_id.get(nm) or next((i for dn, i in dl_id.items() if fold(nm) in fold(dn) or fold(dn) in fold(nm)), "")
    if not did: miss.append(nm); continue
    T.append([f"K-KD-01-2027-{did}", "K-KD-01", "2027", "", did, cam, kpi, f"Bán lẻ 12 tháng {r12} xe; tư vấn {tv} + bổ sung {add}"])
REGQ = {"MB": (1646, 346, 444, 400, 456), "MT": (684, 144, 184, 166, 190), "MN": (972, 205, 262, 236, 269), "MTY": (1602, 337, 432, 389, 444)}
for rg, (yr, *qs) in REGQ.items():
    T.append([f"K-KD-01-2027-{rg}", "K-KD-01", "2027", rg, "", None, yr, "Sơ đồ 136 AI (VG-01…04), Kế hoạch 2027: chỉ tiêu vùng; 96 xe điểm khác"])
    for qn, v in zip(("Q1", "Q2", "Q3", "Q4"), qs): T.append([f"K-KD-01-2027{qn}-{rg}", "K-KD-01", f"2027-{qn}", rg, "", None, v, "Chỉ tiêu vùng theo quý"])
if miss: print("Chưa ghép mã đại lý cho chỉ tiêu:", miss)
sheet("06_kpi_targets", "Quy trình", "Chỉ tiêu theo kỳ, đại lý (Kế hoạch 2027). Chỉ tiêu đại lý chia theo bán lẻ 12 tháng 11/2025–10/2026; khi giao chính thức điều chỉnh theo dư địa tỉnh, tồn, nợ",
      [("target_id", "pk", 26, "", None), ("kpi_id", fk("05_kpi_definitions"), 10, "", None), ("period", "in", 11, "YYYY / YYYY-MM / YYYY-Qn / ngày mốc", "@"), ("region_id", fko("10_regions"), 8, "Vùng", None), ("dealer_id", fko("13_dealers"), 9, "Trống = toàn khối", None),
       ("commit_target", "opt", 10, "Cam kết", "#,##0"), ("kpi_target", "in", 10, "KPI 100%", "#,##0"), ("basis", "opt", 40, "", None)], T, "Khối Kinh doanh", "Hằng quý", "Kế hoạch 2027")
RULES = [("KPI-R00", "KPI bộ phận = 60% điểm thẻ điểm khối + 40% chỉ số riêng (tối đa 5 chỉ số riêng mỗi vị trí)"),
         ("KPI-R01", "KPI từ 75% đến 130%: Tiền KPI = 50.000.000 + 1.500.000 × (KPI − 85); bộ phận: Quỹ cơ sở × [1 + 0,03 × (KPI − 85)]"), ("KPI-R02", "KPI dưới 75%: tiền KPI = 0"),
         ("KPI-R03", "KPI trên 130%: tính như 130%"), ("KPI-R04", "Trần theo bán lẻ xe: dưới 75% → KPI tối đa 74%; 75% – dưới 85% → 85%; 85% – 100% → 100%"),
         ("KPI-R05", "Trần dòng tiền: phát sinh nợ mới quá 90 ngày → KPI tối đa 90%"), ("KPI-R06", "Làm tròn KPI 1 chữ số thập phân; tiền đến 1.000 đồng"),
         ("KPI-R07", "Quyết toán quý trên số lũy kế quý; cao hơn số đã chi thì chi bổ sung, thấp hơn không truy thu"),
         ("KPI-R08", "Số chưa đối soát đạt (95_reconciliation_jobs) không được tính KPI; chỉ số chưa có số nền không tính đánh giá phát triển"),
         ("KPI-R09", "Tháng 1/2027 chấm thử, không ảnh hưởng thu nhập; chính thức từ tháng 2/2027")]
sheet("07_kpi_rules", "Quy trình", "Quy tắc chấm KPI, thưởng (Kế hoạch 2027 mục VIII)", [("rule_id", "pk", 10, "", None), ("rule", "in", 110, "", None)], [list(r) for r in RULES], "Khối Kinh doanh", "Khi đổi cơ chế", "Kế hoạch 2027")
FLOW = [("lead", "NEW → CONTACTED → QUALIFIED → APPOINTMENT → TEST_DRIVE → QUOTED → WON", "LOST / REJECTED từ mọi bước (bắt buộc reason_id)", "SALES, BDC", "Từ chối lead HOT: Trưởng phòng Kinh doanh duyệt (AM04)"),
        ("appointment", "SCHEDULED → CONFIRMED → SHOWED", "NO_SHOW (quá 30 phút tự đánh dấu) / CANCELLED", "SALES", ""),
        ("quote", "DRAFT → SENT → ACCEPTED", "REJECTED / EXPIRED", "SALES", "Giảm vượt hạn mức: AM05"), ("order", "OPEN → CONFIRMED → DELIVERED", "CANCELLED", "DEALER_MGR, Kế toán đại lý", "Hủy sau giao: clawback"),
        ("vehicle", "IN_STOCK → RESERVED → SOLD → DELIVERED", "", "Kho, đại lý", "Số khung chỉ đi một chiều; bán 2 lần = lỗi DQ-S02"),
        ("retail_invoice", "ISSUED → PAID", "CANCELLED (xuất lại cần lý do)", "Kế toán đại lý", "Doanh số chính thức tính theo hóa đơn"),
        ("wholesale_contract", "OPEN → PAID", "CANCELLED", "ACC", ""), ("promotion", "DRAFT → ACTIVE → ENDED", "", "TRADE", "Không ACTIVE khi thiếu baseline (AM07)"),
        ("clawback", "PENDING_L1 → PENDING_L2 → PENDING_L3 → APPROVED", "REJECTED", "Trưởng phòng Kinh doanh → Kế toán trưởng → PGĐ Khối Kinh doanh (anh Duy)", "Thiếu bằng chứng: chặn ở mọi cấp"),
        ("service_order", "OPEN → IN_PROGRESS → DONE → DELIVERED", "", "SVC_ADV", "DELIVERED tự tạo khảo sát 76_surveys"),
        ("approval", "PENDING → APPROVED", "REJECTED; quá 24 giờ tự nhắc cấp trên", "Theo 03_approval_matrix", ""), ("incident", "OPEN → FIXED → VERIFIED → CLOSED", "", "DATA", "")]
sheet("04_status_flows", "Quy trình", "Luồng trạng thái hợp lệ (không nhảy cóc; mọi lần đổi ghi sự kiện)", [("entity", "pk", 18, "", None), ("main_flow", "in", 56, "", None), ("exit_states", "opt", 36, "", None),
      ("responsible", "in", 26, "", None), ("control", "opt", 40, "", None)], [list(f) for f in FLOW], "Ban Giám đốc", "Khi đổi quy trình", "Cần anh thống nhất")

# =====================================================================  sắp xếp sheet + sheet tổng
order = sorted(wb.sheetnames, key=lambda s: (int(s.split("_")[0]), s))
wb._sheets = [wb[s] for s in order]

# 02 – từ điển dữ liệu
ws = wb.create_sheet("02_data_dictionary", 0)
hdr = ["sheet", "column", "kind", "required", "references", "pii", "format", "description"]
for i, h in enumerate(hdr, 1):
    c = ws.cell(1, i, h); c.font = f_head; c.fill = fill(NAVY)
for r, row in enumerate(COLS, 2):
    for i, v in enumerate(row, 1): ws.cell(r, i, ("Công thức: " + v[1:].strip()) if isinstance(v, str) and v.startswith("=") else v).font = f_body
for L, w in zip("ABCDEFGH", [22, 22, 11, 8, 20, 5, 14, 70]): ws.column_dimensions[L].width = w
ws.freeze_panes = "A2"; ws.auto_filter.ref = f"A1:H{len(COLS) + 1}"

# 01 – quan hệ (ERD) tự sinh từ khóa ngoại
ws = wb.create_sheet("01_erd_relationships", 0)
for i, h in enumerate(["table_parent", "relation", "table_child", "fk_column", "meaning"], 1):
    c = ws.cell(1, i, h); c.font = f_head; c.fill = fill(NAVY)
for r, (s, col, tgt) in enumerate(sorted(FKS, key=lambda x: (x[2], x[0])), 2):
    for i, v in enumerate([tgt, "1-N", s, col, f"Một dòng {tgt} có nhiều dòng {s}"], 1): ws.cell(r, i, v).font = f_body
for L, w in zip("ABCDE", [24, 8, 24, 22, 50]): ws.column_dimensions[L].width = w
ws.freeze_panes = "A2"; ws.auto_filter.ref = f"A1:E{len(FKS) + 1}"

# 00_kiem_tra – liên kết mã, trùng khóa
ws = wb.create_sheet("00_kiem_tra", 0)
ws["A1"] = "KIỂM TRA LIÊN KẾT MÃ VÀ TRÙNG KHÓA (tự tính, mọi dòng phải 'Đạt')"; ws["A1"].font = f_title
for i, h in enumerate(["Sheet", "Cột khóa ngoại", "Trỏ tới", "Số dòng có mã", "Mã không có trong danh mục", "Trạng thái"], 1):
    c = ws.cell(3, i, h); c.font = f_head; c.fill = fill(NAVY)
r = 4
for s, col, tgt in FKS:
    w2 = wb[s]; L = get_column_letter([c.value for c in w2[1]].index(col) + 1)
    rng = f"{q(s)}!{L}2:{L}3000"
    ws.cell(r, 1, s); ws.cell(r, 2, col); ws.cell(r, 3, tgt); ws.cell(r, 4, f"=COUNTA({rng})")
    ws.cell(r, 5, f"=SUMPRODUCT(({rng}<>\"\")*(COUNTIF({q(tgt)}!$A$2:$A$3000,{rng})=0))"); ws.cell(r, 6, f"=IF(E{r}=0,\"Đạt\",\"Sửa \"&E{r}&\" mã\")")
    for c in range(1, 7): ws.cell(r, c).font = f_body
    r += 1
r += 1; ws.cell(r, 1, "Trùng khóa chính").font = f_h2; r += 1
for i, h in enumerate(["Sheet", "Khóa chính", "Số dòng", "Số mã trùng", "Trạng thái"], 1):
    c = ws.cell(r, i, h); c.font = f_head; c.fill = fill(NAVY)
r += 1
for name, *_ in META:
    w2 = wb[name]; rng = f"{q(name)}!A2:A3000"
    ws.cell(r, 1, name); ws.cell(r, 2, w2.cell(1, 1).value); ws.cell(r, 3, f"=COUNTA({rng})")
    ws.cell(r, 4, f"=SUMPRODUCT(({rng}<>\"\")*(COUNTIF({rng},{rng})>1))"); ws.cell(r, 5, f"=IF(D{r}=0,\"Đạt\",\"Trùng \"&D{r}&\" dòng\")")
    for c in range(1, 6): ws.cell(r, c).font = f_body
    r += 1
for L, w in zip("ABCDEF", [26, 22, 22, 13, 24, 14]): ws.column_dimensions[L].width = w

# 00_readme – hướng dẫn, danh sách bảng, lộ trình
ws = wb.create_sheet("00_readme", 0)
ws["A1"] = "DAC DIRP DATABASE · Google Sheets Edition v2 (thống nhất)"; ws["A1"].font = f_title
ws["A2"] = "Một database cho toàn khối kinh doanh Đô Thành Auto: Marketing – BDC – Bán hàng – Đại lý & Trade – Dịch vụ – Tài chính – Thị trường – AI Agent. Gộp file mẫu của anh, Data Master nội bộ và đặc tả DIRP v1.0."
ws["A2"].font = f_body
lines = [
 ("Nguyên tắc", "1 sheet = 1 bảng; cột A là khóa chính duy nhất, không đổi, không tái sử dụng. Cột xanh ngọc là khóa ngoại: chọn trong danh sách thả xuống; mã mới thêm vào danh mục trước."),
 ("Một nguồn sự thật", "Doanh số chính thức = 42_retail_invoices (hóa đơn đại lý xuất cho khách). TDBH, ERP, CSI chỉ để đối chiếu trong 95_reconciliation_jobs."),
 ("Sự kiện", "Mọi đổi trạng thái ghi 1 dòng ở 34_lead_events (không sửa, không xóa); luồng hợp lệ ở 04_status_flows."),
 ("Con người giữ quyền", "03_approval_matrix: máy chỉ tự làm việc rủi ro thấp, trung bình theo quy tắc; giá, khuyến mãi, clawback, hoàn tiền, xóa dữ liệu, chốt doanh số do quản lý khối phụ trách duyệt cấp 1 và PGĐ Khối Kinh doanh (anh Duy) duyệt cấp cuối (93_approvals)."),
 ("Dữ liệu cá nhân", "Cột đỏ = PII (Nghị định 13/2023): chỉ người có quyền xem; không đưa lên bản đồ 3D, báo cáo chung, AI bên ngoài. Số khung chỉ dùng đối chiếu nội bộ."),
 ("Định dạng", "Ngày dd/mm/yyyy, ngày giờ dd/mm/yyyy hh:mm; tháng YYYY-MM; tiền TRIỆU đồng (_m), phụ tùng nghìn đồng (_k); số xe nguyên. Màu tiêu đề: navy khóa chính · xanh ngọc khóa ngoại · xanh xám nhập · đỏ dữ liệu cá nhân · xám công thức (không nhập)."),
 ("Dòng ví dụ", "Chữ nghiêng xanh dương là chuỗi ví dụ nối mã xuyên suốt (CU000001 → LD26-000001 → AP → TD → QT → OR → xe → giao xe → HD0001234 → khảo sát, dịch vụ, clawback). Xóa khi nhập thật."),
 ("Trước khi tải lên", "Mở 00_kiem_tra: mọi dòng 'Đạt'. Đại lý cấp 2 chưa gắn cấp 1 thì để trống cột parent_dealer_id. 08_org_positions: sơ đồ tổ chức theo 16 khối của sơ đồ 136 AI; vị trí trống ghi 'Trống – bổ sung sau'. Ô vàng ở 16_users: cần anh xác nhận."),
 ("Tải lên Google Drive", "Tải file lên, mở bằng Google Sheets (Tệp → Lưu dưới dạng Google Trang tính), giữ nguyên tên sheet, tên cột; chia sẻ quyền xem cho tài khoản kết nối Claude."),
]
r = 4
for k, v in lines:
    ws.cell(r, 1, k).font = Font(name=F, bold=True, size=10); ws.cell(r, 2, v).font = f_body; ws.cell(r, 2).alignment = Alignment(wrap_text=True, vertical="top"); r += 1
r += 1; ws.cell(r, 1, "Lộ trình thành phần mềm quản trị (đề xuất để anh thống nhất)").font = f_h2; r += 1
ROAD = [("Giai đoạn 0 (tháng 12/2026)", "Thống nhất database này; tải lên Google Drive; Ben rút dữ liệu vào bản đồ 3D (một màn hình cho Ban Giám đốc); 00_kiem_tra, DC-xx chạy mỗi lần nạp."),
        ("Giai đoạn 1 (Q1/2027)", "Tuyến đầu nhập tại nguồn, không nhập lại: form/app cho đại lý (lead, lịch hẹn, lái thử, giao xe, tồn từng số khung, hóa đơn) ghi thẳng vào sheet; Zalo OA, form web, hotline tự tạo lead; SLA, nhắc việc tự động; hàng chờ phê duyệt theo 03_approval_matrix."),
        ("Giai đoạn 2 (Q2/2027)", "Kết nối tự động: ERP DAC (bán sỉ, kho), phần mềm kế toán (công nợ, thu tiền), hóa đơn điện tử (bán lẻ), API Meta/TikTok/Google (chi phí), DMS dịch vụ; đối soát hằng ngày 95_reconciliation_jobs; AI Agent theo 90_ai_agents."),
        ("Giai đoạn 3 (H2/2027)", "Chuyển sang nền tảng riêng theo đặc tả DIRP (PostgreSQL, NestJS, hàng đợi, phân quyền theo vai trò, nhật ký kiểm toán): giữ nguyên tên bảng, tên cột, mã của file này nên không phải làm lại dữ liệu.")]
for k, v in ROAD:
    ws.cell(r, 1, k).font = Font(name=F, bold=True, size=10); ws.cell(r, 2, v).font = f_body; ws.cell(r, 2).alignment = Alignment(wrap_text=True, vertical="top"); r += 1
r += 1; ws.cell(r, 1, "Danh sách bảng").font = f_h2; r += 1
for i, h in enumerate(["Sheet", "Phân hệ", "Nội dung", "Khóa chính", "Nguồn nhập", "Tần suất", "Bộ phận phụ trách", "Bảo mật"], 1):
    c = ws.cell(r, i, h); c.font = f_head; c.fill = fill(NAVY)
for row in sorted(META, key=lambda m: int(m[0].split("_")[0])):
    r += 1
    for i, v in enumerate(row, 1):
        c = ws.cell(r, i, v); c.font = f_body; c.alignment = Alignment(wrap_text=True, vertical="top")
ws.column_dimensions["A"].width = 26; ws.column_dimensions["B"].width = 70
for L, w in zip("CDEFGH", [50, 18, 30, 16, 20, 14]): ws.column_dimensions[L].width = w
for s in wb.worksheets: s.sheet_properties.tabColor = {"00": NAVY, "01": NAVY, "02": NAVY, "03": "B07A14", "04": "B07A14", "05": "B07A14", "06": "B07A14"}.get(s.title[:2], {"1": "137260", "2": "137260", "3": "1F8FD0", "4": "1F8FD0", "5": "6E4A0C", "6": "9568D6", "7": "22A88E", "8": "D0731D", "9": "6B7280"}.get(s.title[0], "6B7280"))
wb.save(OUT); print("OK", OUT, len(wb.sheetnames), "sheet,", len(COLS), "cột,", len(FKS), "khóa ngoại")
