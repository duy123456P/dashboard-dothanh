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
               "regions": [[r, c, k] for r, (c, k) in REG.items()], "quarters": QTR, "models": MODELS, "l1": L1MS,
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
