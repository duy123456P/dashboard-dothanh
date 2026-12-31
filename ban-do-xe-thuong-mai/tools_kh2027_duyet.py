#!/usr/bin/env python3
"""Áp bộ chỉ tiêu Kế hoạch kinh doanh 2027 ĐÃ DUYỆT vào dữ liệu bản đồ (một nguồn duy nhất, thay lộ trình 5.000 xe cũ).

    python3 tools_kh2027_duyet.py      (chạy sau tools_sync_erp.py, tools_plan_2027.py, tools_cover_63.py; rồi python3 build.py)

Nguồn: Kế hoạch phát triển Khối Kinh doanh DAC 2027, bản cập nhật 12/12/2026, mục 1.4 "Chỉ tiêu Bán lẻ 2027 đã chốt"
và phụ lục "Thứ tự ưu tiên đại lý cấp 1 mới" (anh Duy duyệt thứ tự ngày 12/12/2026).
Ghi vào:
- plan2027.json: target (3 mốc, vùng, quý, nhóm model, đại lý cấp 1 mới), bridge, monthly27 (KPI), monthly27c (cam kết),
  dealerPlan (chỉ tiêu đại lý hiện hữu = phân bổ tham chiếu tổng vùng theo tỷ trọng bán lẻ 12 tháng; 10 điểm cấp 1 mới), cover63 (trạng thái tỉnh cũ).
- sales.json: plan.kh27 = KPI 3.638, kh27c, kh27x, kh27m, kh27model, plan.dealers[].kh27 (thay KH ERP 5.795 xe cũ).
Số đại lý từng nơi CHƯA được duyệt riêng: ghi rõ "phân bổ tham chiếu", chờ phòng Kinh doanh chốt.
Không dùng dữ liệu cá nhân.
"""
import json, os, math

HERE = os.path.dirname(os.path.abspath(__file__))
J = lambda f: json.load(open(os.path.join(HERE, f), encoding="utf-8"))
W = lambda f, o, **kw: json.dump(o, open(os.path.join(HERE, f), "w", encoding="utf-8"), ensure_ascii=False, **(kw or {"separators": (",", ":")}))

SRC = "KH phát triển Khối Kinh doanh DAC 2027 (cập nhật 12/12/2026), mục 1.4 và phụ lục đại lý cấp 1 mới"
# BỘ CŨ 12/12/2026. Tổng mới 01/01/2027: cam kết 3.688, KPI 5.188 (plan2027.json → target); chạy lại tệp này sẽ ghi đè số mới.
LV = {"camKet": 3168, "kpi": 3638, "kyVong": 5678}
MKT5 = 71644                       # thị trường 5 phân khúc có sản phẩm (cơ sở của mốc kỳ vọng ~7,9%)
NEN26 = 2700                       # nền 2026 ước cả năm theo KHKD (T1–T11 thực 2.471 xe hóa đơn)
REG = {"Bắc": (1018, 1169), "Trung": (386, 443), "Nam": (673, 773), "Tây": (1091, 1253)}
QTR = {"camKet": [697, 937, 790, 744], "kpi": [800, 1077, 907, 854]}
MODELS = [["IZ45S, IZ50S", 880, 1018], ["IZ50M, IZ62M (bán hết tồn, dừng nhập)", 160, 160], ["IZ50M-PLUS, IZ65M-PLUS", 790, 913], ["IZ60SL-PLUS, IZ71SL-PLUS", 430, 497],
          ["JP120SL, JP120EXL", 120, 139], ["JP mới", 200, 231], ["T26", 190, 220], ["T33L", 258, 298], ["V56, V65", 140, 162]]
L1MS = {"camKet": [2, 4, 5], "kpi": [3, 7, 10], "dates": ["31/03/2027", "30/06/2027", "30/09/2027"]}
# [tên, tỉnh (34), hình thức, nâng cấp từ (tên trong network.json) | None, mỏ neo (infra.json) | None, hạn hoàn thành, thị phần tỉnh %, mục tiêu %, tỉnh cũ phủ, mức, thứ tự]
NEW_L1 = [
    ["Bắc Ninh (chọn 1 trong 3 đại lý cấp 2: Quang Phát, Hùng Ngân Phát, Nhật Dương)", "Bắc Ninh", "Nâng cấp", "Ô Tô Nhật Dương", None, "31/03/2027", ["Bắc Ninh", "Bắc Giang"], "cam kết"],
    ["Auto Đông Nam – CN Chương Mỹ", "Hà Nội", "Nâng cấp", "Auto Đông Nam - CN Chương Mỹ", None, "31/03/2027", ["Hà Nội"], "cam kết"],
    ["Ô Tô Hiền Nhung", "Phú Thọ", "Nâng cấp", "Ô Tô Hiền Nhung", None, "30/06/2027", ["Phú Thọ", "Vĩnh Phúc", "Hòa Bình"], "cam kết"],
    ["Ô Tô Trường Vũ – CN Cà Mau", "Cà Mau", "Nâng cấp", "Ô Tô Trường Vũ - CN Cà Mau", None, "30/06/2027", ["Cà Mau", "Bạc Liêu"], "cam kết"],
    ["Hải Phòng – mở mới (16 điểm bán đối thủ)", "Hải Phòng", "Mở mới", None, "Cảng Lạch Huyện – Đình Vũ", "30/09/2027", ["Hải Phòng"], "cam kết"],
    ["Auto Đông Nam – CN Nam Định", "Ninh Bình", "Nâng cấp", "Auto Đông Nam - CN Nam Định", None, "31/03/2027", ["Nam Định", "Hà Nam"], "KPI"],
    ["Ô Tô Trường Vũ – CN An Giang", "An Giang", "Nâng cấp", "Ô Tô Trường Vũ - CN An Giang", None, "30/06/2027", ["An Giang"], "KPI"],
    ["TM & XNK Ô Tô Mỹ An", "Hưng Yên", "Nâng cấp", "TM & XNK Ô Tô Mỹ An", None, "30/06/2027", ["Hưng Yên", "Thái Bình"], "KPI"],
    ["Khu vực cảng Cái Mép – Thị Vải", "TP. Hồ Chí Minh", "Mở mới", None, "Cảng Cái Mép – Thị Vải", "30/09/2027", ["Bà Rịa – Vũng Tàu"], "KPI"],
    ["Ô Tô Tây Nguyên – CN Khánh Hòa", "Khánh Hòa", "Nâng cấp", "Ô Tô Tây Nguyên - CN Khánh Hòa", None, "30/09/2027", ["Khánh Hòa", "Ninh Thuận"], "KPI"]]
# bán lẻ 12 tháng 11/2025–10/2026 và tư vấn hiện có (giữ từ bảng đại lý KHKD), dùng làm tỷ trọng phân bổ tổng vùng
BASE = {"ĐT Đông Nam": (602, 7), "Trường Vũ": (466, 21), "Quang Dương": (214, 6), "ĐT Đà Nẵng": (172, 7), "Tân Vạn": (155, 9), "Vũ Hùng": (149, 5), "ĐT Hậu Giang": (125, 6), "Phú Mỹ": (117, 9),
        "ĐT Long An": (98, 6), "ĐT Kiên Giang": (92, 5), "Phi Hưng": (84, 4), "Việt Nhật Anh": (71, 5), "Mỹ Phú Hưng": (68, 5), "Ô Tô 19/5": (63, 5), "Hưng Vượng": (48, 2), "Ô Tô Tây Nguyên": (38, 9),
        "Hồng Vinh": (36, 1), "ĐT Tiền Giang": (35, 4), "Phúc Châu": (34, 3), "Dũng Lạc": (22, 3), "Hùng Tuyến": (14, 2), "Cương Nguyễn": (14, 2), "ĐT Bình Thuận": (14, 5)}
RMAP = {"Miền Bắc": "Bắc", "Miền Trung - Tây Nguyên": "Trung", "Miền Nam": "Nam", "Miền Tây": "Tây"}
XE_TV = 4.5                        # xe bán lẻ / tư vấn / tháng dùng để ước tư vấn cần thêm (giả định, sửa được)


def split(total, weights):
    """Chia total theo trọng số, làm tròn phần dư lớn nhất (tổng đúng bằng total)."""
    s = sum(weights) or 1; raw = [total * w / s for w in weights]; out = [math.floor(x) for x in raw]
    for i in sorted(range(len(raw)), key=lambda i: -(raw[i] - out[i]))[: total - sum(out)]: out[i] += 1
    return out


S, P, PV, NET, INFRA = J("sales.json"), J("plan2027.json"), J("provinces.json"), J("network.json"), J("infra.json")
season = S["plan"].get("kh27m") or [1] * 12
mon = {k: [x for q in range(4) for x in split(QTR[k][q], season[3 * q: 3 * q + 3])] for k in ("camKet", "kpi")}

# đại lý hiện hữu: phân bổ tổng vùng theo tỷ trọng bán lẻ 12 tháng
reg = {d["name"]: RMAP.get(d["region"], d["region"]) for d in S["dealers"]}
dealers = []
for r, (ck, kp) in REG.items():
    ns = [n for n in BASE if reg.get(n) == r]
    for n, c, k in zip(ns, split(ck, [BASE[n][0] for n in ns]), split(kp, [BASE[n][0] for n in ns])):
        tv = BASE[n][1]; dealers.append([n, BASE[n][0], tv, c, k, max(0, math.ceil(k / 12 / XE_TV) - tv)])
dealers.sort(key=lambda x: -x[4])
missing = [n for n in BASE if n not in reg]
assert not missing, missing
assert sum(d[3] for d in dealers) == LV["camKet"] and sum(d[4] for d in dealers) == LV["kpi"]

shr = {r["name"]: (round(r["regT10dtAddr"] / r["regT10addr"] * 100, 1) if r.get("regT10addr") else None) for r in PV}
newL1 = [[n, p, m, f, a, o, shr.get(p), round(shr[p] * 1.2, 1) if shr.get(p) else None, cov, lv, i + 1] for i, (n, p, m, f, a, o, cov, lv) in enumerate(NEW_L1)]

P["target"] = {"src": SRC, "approved": "12/12/2026", **LV, "nen26": NEN26, "mkt5": MKT5, "shareX": round(LV["kyVong"] / MKT5 * 100, 1),
               "regions": [[{"Trung": "Trung – Tây Nguyên"}.get(r, r), c, k] for r, (c, k) in REG.items()], "quarters": QTR, "models": MODELS, "l1": L1MS,
               "note": "Chỉ tiêu ký là mốc khả thi (cam kết); KPI 100% dùng giao việc, chấm thi đua; kỳ vọng theo thị trường để định hướng. Đại lý từng nơi: phân bổ tham chiếu, chờ phòng Kinh doanh chốt."}
P["est26"] = NEN26
P["bridge"] = [
    {"k": "nen", "src": "Nền 2026 (bán lẻ ước cả năm)", "n": NEN26, "how": "KHKD 2027: T1–T11 thực 2.471 xe theo TDBH (báo cáo thưởng theo hóa đơn: 2.453 xe, lệch 18 xe T1–T10 đang đối soát) + T12 ước; TDBH đến 12/12/2026: T12 67 xe"},
    {"k": "camKet", "src": "Tăng đến mốc khả thi (cam kết) 3.168 xe", "n": LV["camKet"] - NEN26,
     "how": "Đại lý hiện hữu nâng năng suất (tư vấn, xe mẫu, lái thử); 5 đại lý cấp 1 mới theo thứ tự đã duyệt (lũy kế 2 · 4 · 5 tại 31/03 · 30/06 · 30/09/2027); chăm sóc khách cũ, đội xe doanh nghiệp"},
    {"k": "kpi", "src": "Thêm đến KPI 100% 3.638 xe", "n": LV["kpi"] - LV["camKet"],
     "how": "Thêm 5 đại lý cấp 1 (Nam Định, An Giang, Hưng Yên, Cái Mép – Thị Vải, Khánh Hòa; lũy kế 3 · 7 · 10); chiến dịch MKT offline 2027; JP mới, Van"}]
P["bridgeTotal"] = LV["kpi"]
P["monthly27"], P["monthly27c"] = mon["kpi"], mon["camKet"]
P["dealerPlan"] = {"dealers": dealers, "newL1": newL1, "src": SRC,
                   "note": f"Chỉ tiêu đại lý = phân bổ tham chiếu tổng vùng đã duyệt theo tỷ trọng bán lẻ 12 tháng (chưa duyệt riêng từng đại lý); tư vấn cần thêm ước {XE_TV} xe/tư vấn/tháng theo KPI. Điểm mở mới: vị trí dự kiến (cảng, khu công nghiệp), chưa phải địa chỉ thật."}

# phủ 63 tỉnh cũ: cập nhật trạng thái theo 10 điểm cấp 1 đã duyệt (giữ phần tính bằng ranh giới của tools_cover_63.py)
C = P.get("cover63")
if C:
    cov = {o: x for x in newL1 for o in x[8]}
    nodes = {n["name"]: n for n in INFRA["nodes"]}
    OLD_SITE = {"Quảng Ninh": "Cảng Cái Lân", "Hà Tĩnh": "Cảng Vũng Áng"}   # điểm trước đây nằm trong danh sách 13 điểm cũ
    for r in C["rows"]:
        if r["st"] in ("trong", "plan"):
            x = cov.get(r["old"])
            if x:
                r.update({"st": "plan", "planned": [[x[0], x[2], x[5]]], "act": f"Có trong 10 điểm cấp 1 mới 2027 (#{x[10]}, {x[9]}, hạn {x[5]})"})
                for k in ("open", "months", "y1", "v27", "inBase"): r.pop(k, None)
            elif r["st"] == "plan":
                nd = nodes.get(OLD_SITE.get(r["old"], ""))
                r.update({"st": "trong", "planned": [], "act": "Mở mới (tuyển đại lý cấp 2 hoặc chi nhánh của đại lý gần nhất)"})
                if nd and r.get("lng") is None: r.update({"lng": nd["lng"], "lat": nd["lat"], "why": f"gần {nd['name']} (vị trí dự kiến)"})
    blank = sorted([r for r in C["rows"] if r["st"] == "trong"], key=lambda r: -r["mkt"])
    WAVES = [("01/04/2027", 9), ("01/07/2027", 6), ("01/10/2027", 3)]; n3 = len(blank); cut = [round(n3 / 3), round(2 * n3 / 3)]
    for i, r in enumerate(blank):
        w = 0 if i < cut[0] else 1 if i < cut[1] else 2
        r.update({"open": WAVES[w][0], "months": WAVES[w][1], "y1": max(round(r["mkt"] * .03), 12), "v27": round(max(r["mkt"] * .03, 12) * WAVES[w][1] / 12)})
    order = {"trong": 0, "plan": 1, "c2": 2, "c1": 3}; C["rows"].sort(key=lambda r: (order[r["st"]], -r["mkt"]))
    cnt = {k: sum(1 for r in C["rows"] if r["st"] == k) for k in order}
    C.update({"count": cnt, "target": C["dealers"] + len(newL1) + cnt["trong"], "v27": sum(r.get("v27", 0) for r in C["rows"]),
              "waves": [[w, sum(1 for r in blank if r["open"] == w)] for w, _ in WAVES], "asOf": "2026-12-12",
              "note": C["note"].split(" Sản lượng")[0] + " Sản lượng các điểm phủ tỉnh cũ thuộc mốc kỳ vọng 5.678 xe, không cộng vào cam kết / KPI."})
W("plan2027.json", P)

# ---------------- toàn văn KHKD 2027 theo bản mới nhất (anh Duy gửi 12/12/2026, cập nhật chỉ tiêu đã chốt), đủ 6 khối / phòng ban ----------------
# Nguyên văn số liệu; tên cá nhân thay bằng vai trò (không đưa thông tin cá nhân lên bản đồ).
KHKD = {
    "src": "Kế hoạch phát triển Khối Kinh doanh năm 2027 – Đô Thành Auto (DAC), bản anh Duy gửi 12/12/2026, đã cập nhật chỉ tiêu chốt ngày 12/12/2026",
    "version": "Tổng hợp bám sát Biên bản họp & Hồ sơ kế hoạch 2027; cập nhật chỉ tiêu đã chốt ngày 12/12/2026",
    "coord": "Lãnh đạo Khối Kinh doanh điều phối, phối hợp Chính sách – Bảng giá, Dịch vụ – Phụ tùng, CI, Kế toán",
    "warn": "Chỉ tiêu Số lượt dịch vụ và Bình quân giá tiền dịch vụ chưa có số liệu đo đếm đầy đủ. Sẽ cập nhật chính xác sau Q1/2027 khi chuẩn hóa báo cáo xưởng.",
    "market": [
        "Quy mô: 134.208 xe (10T/2026, +29,9% YoY) và 145.632 xe (11T/2026, +25,4% YoY). Tháng 11 đạt 11.424 đăng ký.",
        "Cơ cấu: Trung cấp 72,2% (96.828 xe) – vùng lõi của Đô Thành; Cao cấp giảm còn 27,9%. Cạnh tranh giá/trước bạ và xe điện ngày càng gay gắt.",
        "Vị thế Đô Thành: 2.320 xe (10T, +28,7% YoY, 4,12% TP 5 phân khúc lõi) và 2.504 xe (11T, +22,7% YoY); phủ 34/34 tỉnh/thành mới."],
    "segments": [
        "Light Trucks I (~3,5T): 853 xe (12,00% TP). Mũi nhọn IZ62M/IZ65M-PLUS (600 xe, 23,76% TP) và IZ71SL-PLUS (253 xe). Cạnh tranh JAC N350S, Thaco Linker, Tera 345SL.",
        "Small Trucks II (1,4–2,5T): 971 xe (4,12% TP). IZ45S/IZ50S (666 xe) đấu Kia K200/K250; IZ50M-PLUS (238 xe); IZ60SL-PLUS (67 xe).",
        "MISSU (tân binh): 309 xe tải nhỏ (T26 133, T33L 176) + 127 xe Van (V56/V65). Thị phần còn nhỏ.",
        "JP Series & XTL: JP120SL 36 xe, JP120EXL 26 xe. XTL có chính sách riêng, cần kiểm soát chặt biên LN."],
    "levers": [
        "Khai thác Vùng trũng & Miền Bắc: Giữ thành trì Tây Nam Bộ (An Giang 10,34%, Đồng Tháp 10,50%…) đồng thời bứt phá 6 vùng trũng (TP.HCM, Hà Nội, Bắc Ninh, Đồng Nai, Hải Phòng, Hưng Yên) và 5 phân khúc lõi Miền Bắc (dư địa 438 xe).",
        "Đẩy mạnh MISSU & xe hoàn thiện: Mở rộng T26, T33L, V56, V65; chuẩn hóa bảng giá sát-xi + thùng cho DOTHANH và DAEWOO.",
        "Tái cấu trúc tồn kho – công nợ – hậu mãi – pháp lý: Xử lý dứt điểm ~87 tỷ nợ ngoài trước 31/03/2027; giải phóng 160–180 xe tồn cũ; kéo vòng quay tồn kho từ hệ số 8,2 về 60–75 ngày; chuẩn hóa 100% báo cáo xưởng và vá lỗi HĐ trước 31/03/2027."],
    "pillars": [  # [trụ cột, mục tiêu 100% KH, ngưỡng cam kết (khả thi), nguyên tắc điều hành]
        ["Sản lượng & TP", "3.638 xe bán lẻ (~5,5% TP); IZ ~2.588, JP ~370, MISSU ~680", "3.168 xe khả thi (+17% so với 2026, ước 2.700 xe)", "Sàn an toàn; ngăn chạy số ảo, giữ dòng tiền thực thu; kỳ vọng theo thị trường 5.678 xe (~7,9% TP)"],
        ["Cơ cấu kênh", "WS 60–70% / Retail 30–40%", "Lương cứng độc lập quỹ thưởng", "Thưởng lũy tiến 70%→100%→≥105%; trần nợ 10–15%"],
        ["Công nợ ngoài", "Nợ quá hạn ≤ 10%", "Nợ quá hạn ≤ 15%", "Xử lý ~87 tỷ trước 31/03/2027; chặn giao hàng tự động"],
        ["Tồn kho", "60 ngày (hệ số 2,0 tháng)", "≤ 75 ngày (hệ số 2,5 tháng)", "Giảm từ 8,2; cắt 160–180 xe tồn cũ"],
        ["Mạng lưới & Trạm", "+10 ĐL cấp 1 mới; 45/63 tỉnh cũ có điểm bán; 69 ĐL (23C1+46C2) & 48 trạm", "+5 ĐL cấp 1 mới; 42/63 tỉnh cũ; ≥ 60 ĐL & ≥ 42 trạm", "Tham vọng 63/63 tỉnh cũ, 34/34 tỉnh mới; mốc ĐL cấp 1: 31/03 · 30/06 · 30/09; 3 trạm đạt QCVN 121; Bộ tiêu chí ĐL ≤ 31/01/2027"],
        ["CSI & Kỷ luật", "CSI ≥ 60%; 100% xưởng BC chuẩn", "CSI ≥ 50%; 100% xưởng từ Q1", "Trễ sau 18:00 trừ 10 điểm thi đua/ngày"]],
    "stock": "Tồn hệ thống 30/11–03/12/2026 khoảng 1.920 xe (~8 tháng bán); nhập mới 2027 khoảng 2.020 xe theo mốc khả thi (thay cho 5.184 xe trong bảng phân bổ cũ); tồn hệ thống ≤ 3 tháng từ 30/09/2027; vượt mốc khả thi thì S&OP tháng bổ sung đơn hàng.",
    "mktProduct": [  # [chỉ số, cam kết, KPI]
        ["Model mới có đủ bộ công cụ bán hàng trước ngày mở bán", "100%", "100%"], ["ĐL cấp 1 có xe trưng bày JP mới trong 30 ngày", "80%", "100%"],
        ["Báo cáo đối thủ (kỳ/năm)", "4", "12"], ["Phản ánh chất lượng chuyển nhà máy", "≤ 7 ngày", "≤ 3 ngày"], ["Lỗi khi kiểm tra trước giao xe (PDI)", "≤ 1,5%", "≤ 1%"],
        ["Hài lòng sản phẩm (điểm)", "≥ 8,0", "≥ 8,5"], ["Đề xuất cải tiến sản phẩm (đề xuất/năm)", "2", "4"]],
    "margin": [  # [nhóm SP, tỷ trọng, biên LN gộp, promo cap, biên ròng MT, định hướng 2027]
        ["IZ Series", "~71% (2.588 xe)", "14,5–16,5%", "7,5–8,5%", "≥ 7,5–8,5%", "Khóa chênh giá ≥5tr; margin ĐL 17–29tr"],
        ["JP Series", "~10% (370 xe)", "15,5–18,0%", "8,0–9,5%", "≥ 8,0–9,0%", "Tài trợ đóng thùng & hỗ trợ lãi vay"],
        ["MISSU", "~19% (680 xe)", "12,5–14,5%", "7,5–9,0%", "≥ 5,5–6,5%", "Margin ĐL 14–21tr; mở đô thị & vùng trũng"],
        ["Phụ tùng", "21,138 tỷ", "52,8% Cost", "≤ 4,5% CK", "~18,4% Cost", "Long Phước lãi ròng ~1,80 tỷ (khung 10–25%)"],
        ["Dầu nhớt", "5,49 tỷ", "14–16%", "5% CK (NCC 2%)", "~5,8%", "Lãi dự kiến 281 triệu sau CK NCC"]],
    "bonus": [
        "Hạ sàn thưởng hiệu quả xuống 65%: 65–<75% = 600k/xe/tháng + 200k/quý; 75–<85% = 1tr + 300k + 200k/năm; 85–<95% = 1,5tr + 400k + 400k; 95–<105% = 2,2tr + 600k + 600k; ≥105% = 3tr + 800k + 1tr (tối đa 4,8tr/xe).",
        "Thanh toán nhanh: CK 1,0–1,5% (3,5–7,5tr/xe) khi TT 100% trước xuất HĐ; thưởng quay vòng ≤30 ngày = 1,5tr/xe, 31–45 ngày = 800k; xe trưng bày kéo dài lên 120 ngày (tối đa 10 xe, ĐL đạt CI mới, không nợ quá hạn).",
        "Thưởng vùng & Flex-Promo: 2tr/xe bán lẻ đúng vùng (đạt 50–70% DS) + thêm 1tr tại 6 vùng trũng; Ví KM linh hoạt 10–25tr/xe; hỗ trợ 50% CI mới (tối đa 600tr/ĐL).",
        "Hoa hồng TVBH: 3–4tr (xe 1–2), 5–7tr (từ xe 3 IZ/MISSU), 8–10tr (JP120); trừ 10% TNCN; HĐLĐ ≥ 08 tháng (xử lý 61,8% TVBH chưa rõ tình trạng)."],
    "depts": [  # [khối / phòng ban, chỉ tiêu đỉnh 100%, ngưỡng cam kết (khả thi), điểm nghẽn cốt lõi]
        ["1. Kinh doanh khu vực & Bán hàng", "3.638 xe bán lẻ; WS 60–70% / Retail 30–40%; MB ≥1.169, TNB ≥1.253", "3.168 xe; nợ ≤15%", "Chưa chốt DT tổng, trần ngày quá hạn, lộ trình 160–180 xe cũ + 87 tỷ nợ"],
        ["2. Dịch vụ sau bán hàng", "39 tỷ DT; 100% xưởng BC chuẩn; CSI ≥60%", "25,35–27,30 tỷ; 100% xưởng Q1; CSI ≥50%", "40% xưởng chưa BC chuẩn; thiếu baseline BH"],
        ["3. Phụ tùng & Vật tư", "21,138 tỷ (LP 20,488 tỷ); biên LN 10–25%", "65–<70% KH DT; biên đạt mức duyệt", "Chồng chéo NM vs Mega Dealer; thiếu baseline giao đơn"],
        ["4. Marketing", "Quỹ ≤7,69 tỷ; ≥2.600 VL, CV ≥22%; ≥85% ĐL chuẩn; lỗi PDI ≤1%, phản ánh chất lượng chuyển NM ≤3 ngày", "NS ≤1,32tr/xe; CV ≥15%; ≥70% ĐL chuẩn; 100% model mới có bộ công cụ bán hàng; lỗi PDI ≤1,5%", "Thiếu baseline 4 chỉ số MKT gắn bán lẻ"],
        ["5. Phát triển đại lý (DMS)", "+10 ĐL cấp 1 mới (lũy kế 3·7·10); 45/63 tỉnh cũ; 69 ĐL & 48 trạm; ≥90% đạt tiêu chí", "+5 ĐL cấp 1 mới (lũy kế 2·4·5); 42/63 tỉnh cũ; ≥60 ĐL & ≥42 trạm; ≥75% đạt", "Ban hành Bộ tiêu chí ≤31/01/2027; đồng bộ số trạm"],
        ["6. Chăm sóc khách hàng & Nhân sự", "100% mẫu độc lập có ghi âm (CSI≥60%); 100% rõ TVBH", "≥85% mẫu; 100% rõ TVBH", "Thiếu nguồn dữ liệu chuẩn; 61,8% TVBH chưa rõ"]],
    "risks": [  # [nhóm, mức, rủi ro, ứng phó]
        ["Vĩ mô – Pháp lý", "Cao", "Lãi suất, tỷ giá, đăng kiểm; HĐ thiếu dấu/sai MST", "Rà soát & ký phụ lục toàn bộ trước 31/03/2027; cấm sửa tay không ký nháy."],
        ["Cạnh tranh – SP", "Cao", "Đối thủ hạ giá, xe điện; tồn kho 8,2 với 160–180 xe cũ", "Khóa Promo Cap 7,5–9,5%; cắt mốc xe tồn cũ, đưa tồn kho về 60–75 ngày."],
        ["Quyền điều hành", "Cao", "Chồng chéo NM vs Mega Dealer; bán lấn vùng", "Họp phân quyền T12/2026; chặn giao hàng; phạt 20tr/xe sai vùng, trừ 10 điểm/ngày trễ hạn."],
        ["Quản trị – Minh bạch", "Cao", "Lỗi công thức, lệch số liệu, 52,2% ĐL chưa đạt chuẩn TT", "“Một nguồn dữ liệu chuẩn”; chuẩn hóa 7 nhóm CS trước 01/01/2027."]],
    "roadmap": [
        ["T12/2026", "Bàn giao 7 nhóm CS/bảng giá; chốt DT tổng + đầu mối KT; phân quyền PT; bộ KPI 2 ngưỡng; cắt mốc 160–180 xe tồn & trần nợ 10–15%."],
        ["T01/2027", "Chính sách & bảng giá sạch lỗi (15/01); ban hành Bộ tiêu chí ĐL ≤31/01; baseline BH, giao đơn PT, 4 chỉ số MKT; thẩm định Đề án Van DV."],
        ["Q1/2027", "100% xưởng BC chuẩn; CSI ≥50% có ghi âm; xử lý dứt điểm ~87 tỷ nợ cũ & vá toàn bộ HĐ trước 31/03."],
        ["Q2–Q4/2027", "Tập trung 6 vùng trũng + MISSU; 3 trạm đạt QCVN 121; ĐL cấp 1 mới theo mốc 31/03 · 30/06 · 30/09, hướng tới 63/63 tỉnh cũ; tồn kho NM 60–75 ngày; KH 2028 trước 31/10."]],
    "kpi3": [  # [mảng, KPI chính, thận trọng, cơ sở, tham vọng]
        ["KD KV & BH", "% HT WS/Retail; Nợ quá hạn; Tồn kho TP", "85%; ≤15%; 75 ngày", "95–100%; ≤12%; 68 ngày", "≥105%; ≤10%; 60 ngày"],
        ["Dịch vụ", "% xưởng BC chuẩn; CSI", "100% cuối Q1; ≥50%", "100% trong Q1; ≥60%", "100% cả năm; ≥70%"],
        ["Phụ tùng", "DT & % LN (khung 10–25%)", "≥85% KH; đạt duyệt", "100% KH; +1 đ%", "≥115% KH; +2 đ%"],
        ["Marketing", "4 chỉ số MKT gắn bán lẻ; KPI sản phẩm & chất lượng SP", "≥80% định mức", "100% định mức", "Vượt & tối ưu CP/xe"],
        ["DMS", "Phủ mạng lưới & % đạt tiêu chí", "+5 ĐL cấp 1; 42/63 tỉnh cũ; ≥80%", "+10 ĐL cấp 1; 45/63 tỉnh cũ; ≥90%", "63/63 tỉnh cũ; 34/34 tỉnh mới; 100% + CI"],
        ["CSKH & NS", "% mẫu ghi âm; % bàn giao đúng hạn; % rõ TVBH", "≥85%; ≥90%; 100%", "≥95%; ≥98%; 100%", "100%; 100%; 100%"]],
    "gaps": [
        "DT tổng 2027 & đầu mối Kế toán: Chờ BLĐ cung cấp và chỉ định đầu mối phối hợp Lãnh đạo Khối chốt trần ngày nợ (30/60/90) + phương án ~87 tỷ trước 31/03/2027.",
        "Tỷ lệ LN Phụ tùng & ranh giới Segment: Chờ phê duyệt khung 10–25%, phân quyền NM vs Mega Dealer, ranh giới MKTS.",
        "Baseline còn thiếu: Thời gian BH, giao đơn PT, tồn kho PT tối thiểu, 4 chỉ số MKT gắn bán lẻ.",
        "Đối chiếu chéo: Sổ TVBH 2.115 vs vùng 2.276 vs ĐK 2.504 xe; Tồn PV 828 vs SR 693 (chênh 135); nhớt chênh 11tr; trạm DV 44 vs 48; 94/152 TVBH chưa rõ tình trạng."],
    "dossiers": [
        "7 nhóm chính sách & bảng giá (đầu mối Chính sách – Bảng giá): Sỉ, lẻ, thưởng vùng, DV, PT, giá ĐL & công bố (gồm Daewoo, xe có thùng), file đăng kiểm, sửa lỗi công thức & tên người ký.",
        "Bộ tiêu chí đánh giá ĐL (MKT+KD+DV) & quỹ thưởng: Trình duyệt T12/2026, áp dụng ≤31/01/2027.",
        "Đề án xe Van DV cho thuê (Lãnh đạo Khối & Dịch vụ): Thẩm định hiện trạng, chi phí, khấu hao, thanh lý IZ50.",
        "Hồ sơ pháp lý & lộ trình nợ cũ / xe tồn cũ: Sửa đổi, ký phụ lục HĐ/BBTT/HĐ 3 bên; xử lý dứt điểm ~87 tỷ trước 31/03/2027."],
    "sign": "Lãnh đạo Khối Kinh doanh và Ban Lãnh đạo Công ty (P.TGĐ thường trực) ký xác nhận; hiệu lực từ ngày ký."}
P["khkd"] = KHKD
W("plan2027.json", P)

# sales.json: thay KH ERP 2027 cũ bằng bộ đã duyệt (dự báo, xác suất đạt kế hoạch tính theo KPI 3.638)
pl = S["plan"]
pl.update({"kh27": LV["kpi"], "kh27c": LV["camKet"], "kh27x": LV["kyVong"], "kh27m": mon["kpi"], "kh27Src": SRC})
# nhóm model trong sales.json chi tiết hơn bộ duyệt: chia nhóm duyệt theo tỷ trọng KH cũ (tham chiếu)
GM = {"IZ45S/IZ50S": 0, "IZ50M/IZ62M": 1, "IZ50M-PLUS/IZ65-PLUS": 2, "IZ60SL-PLUS/IZ71SL-PLUS": 3, "JP45S/JP50S": 5, "JP50M/JP55M/JP65M": 5, "JP50SL/JP60SL/JP71S/JP75SL": 5,
      "JP120SL": 4, "JP120EXL": 4, "T26": 6, "T33L": 7, "V56": 8, "V65": 8}
# tỷ trọng KH ERP 2027 cũ theo model (5.795 xe, đã thay): chỉ dùng chia nhóm duyệt có nhiều model nhỏ
oldm = [1330, 78, 1076, 441, 32, 576, 253, 232, 344, 545, 400, 163, 325]
assert len(oldm) == len(pl["models"])
newm = [0] * len(pl["models"])
for g, (_, _, kp) in enumerate(MODELS):
    idx = [i for i, m in enumerate(pl["models"]) if GM.get(m) == g]
    for i, v in zip(idx, split(kp, [oldm[i] for i in idx])): newm[i] = v
assert sum(newm) == LV["kpi"], sum(newm)
pl["kh27model"] = newm
kp = {d[0]: d[4] for d in dealers}
for d in pl.get("dealers", []):
    n = "Ô Tô Tây Nguyên" if d["name"] == "Tây Nguyên" else d["name"]
    if n in kp: d["kh27"] = kp[n]
W("sales.json", S, indent=1)
print("Mốc:", LV, "| tháng KPI", mon["kpi"], sum(mon["kpi"]), "| cam kết", mon["camKet"], sum(mon["camKet"]))
print("Đại lý:", [(d[0], d[3], d[4]) for d in dealers])
print("Cấp 1 mới:", [(x[10], x[1], x[5], x[6]) for x in newL1])
if C: print("Phủ 63:", C["count"], "mạng lưới 2027", C["target"], "v27", C["v27"], C["waves"])
print("Model:", list(zip(pl["models"], newm)))
