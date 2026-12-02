"""Kế hoạch 2027: mỗi tỉnh cũ (63 tỉnh trước sáp nhập, NQ 202/2025/QH15) có ít nhất một đại lý Đô Thành.

Chạy sau tools_plan_2027.py:  python3 tools_cover_63.py <geoBoundaries-VNM-ADM1_simplified.geojson>
Nguồn ranh giới tỉnh cũ: geoBoundaries gbOpen VNM ADM1 (CC BY 4.0, wmgeolab), bản 63 tỉnh (Côn Đảo tách riêng → gộp vào Bà Rịa – Vũng Tàu).

Ghi vào plan2027.json:
- cover63: từng tỉnh cũ (tỉnh mới, đại lý hiện có, điểm cấp 1 đã có trong kế hoạch, trạng thái, vị trí đề xuất, thị trường ước, sản lượng năm đầu)
- bridge: thêm dòng "Phủ kín 63 tỉnh cũ" (sản lượng 2027 của các điểm mới ngoài 13 điểm cấp 1 đã có)
Ghi old63.json: ranh giới tỉnh cũ đã giản lược (vẽ trên Chiến trường 2D).
Không dùng dữ liệu cá nhân. Vị trí đề xuất là khu vực, chưa phải địa chỉ thật.
"""
import json, os, sys, collections, statistics
from shapely.geometry import shape, Point, mapping
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
J = lambda f: json.load(open(os.path.join(HERE, f), encoding="utf-8"))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "old63_src.geojson")
FIX = {"Ho Chi Minh": "TP.HCM", "Bà Rịa–Vũng Tàu": "Bà Rịa – Vũng Tàu", "Côn Đảo": "Bà Rịa – Vũng Tàu", "Thừa Thiên Huế": "Thừa Thiên – Huế"}

PV, NET, PLAN, CN, INFRA = J("provinces.json"), J("network.json"), J("plan2027.json"), J("compnet.json"), J("infra.json")
OLD2NEW = {o: r["name"] for r in PV for o in r["merged"]}
assert len(OLD2NEW) == 63, len(OLD2NEW)

geo = collections.defaultdict(list)
for f in json.load(open(SRC, encoding="utf-8"))["features"]:
    n = f["properties"]["shapeName"].strip(); n = FIX.get(n, n)
    assert n in OLD2NEW, n
    geo[n].append(shape(f["geometry"]).buffer(0))
geo = {k: unary_union(v) for k, v in geo.items()}
assert len(geo) == 63, len(geo)

NEWN = {r["name"] for r in PV}
def old_of(lng, lat, new=None):
    """Tỉnh cũ chứa điểm. Tỉnh mới ghi trong dữ liệu là chuẩn: chỉ xét các tỉnh cũ thuộc tỉnh mới đó (ranh giới giản lược có thể lệch vài trăm mét ở vùng giáp ranh)."""
    p = Point(lng, lat); ks = [k for k in geo if new not in NEWN or OLD2NEW[k] == new]
    for k in ks:
        if geo[k].contains(p): return k
    return min(ks, key=lambda k: geo[k].distance(p))

# 1. đại lý hiện có theo tỉnh cũ
# ghi đè theo địa chỉ khi ranh giới geoBoundaries lệch (đã soát tay các điểm cách ranh < 2 km)
BY_ADDR = {"Ô Tô TM Tân Vạn": "Bình Dương"}   # ĐT 743A, khu phố Ngãi Thắng: TX Dĩ An cũ (geoBoundaries đặt lệch sang TP.HCM 1,2 km)
own = collections.defaultdict(list)
for d in NET["dealers"]:
    o = BY_ADDR.get(d["name"]) or old_of(d["lng"], d["lat"], d["province"])
    pt = Point(d["lng"], d["lat"]); near = [k for k in geo if k != o and OLD2NEW[k] == d["province"] and geo[k].distance(pt) * 111 < 2]
    if near: print(f"  ? sát ranh: {d['name']} → {o} (cách {near} < 2 km) · {d.get('addr', '')}")
    if d["province"] not in NEWN: print("  ! tỉnh mới không khớp danh mục:", d["name"], d["province"])
    own[o].append([d.get("salesKey") or d["name"], d["tier"], d["name"]])

# 2. điểm cấp 1 đã có trong kế hoạch 2027 (newL1): vị trí như battle.js
nodes = {n["name"]: n for n in INFRA["nodes"]}
planned = collections.defaultdict(list)
for n in PLAN["dealerPlan"]["newL1"]:
    name, prov, mode, frm, anchor, open_, sh0, sh1 = n; ll = None
    if frm:
        d = next((x for x in NET["dealers"] if x["name"] == frm), None)
        if d: ll = (d["lng"], d["lat"])
    if ll is None and anchor:
        ll = tuple(anchor) if isinstance(anchor, list) else ((nodes[anchor]["lng"], nodes[anchor]["lat"]) if anchor in nodes else None)
    if ll: planned[old_of(*ll, prov)].append([name, mode, open_])

# 3. thị trường tỉnh cũ: ĐK mới T10/2026 (phân khúc có sản phẩm, theo địa chỉ) × 12, tách theo GRDP^0,65 × dân số^0,35 (như split_province)
mk = {}
for r in PV:
    a = (r.get("regT10addr") or 0) * 12
    ps = r.get("parts") or [{"name": r["merged"][0], "pop": r.get("pop", 1), "grdp": r.get("grdp", 1)}]
    w = {p["name"]: (p["grdp"] or 1) ** .65 * (p["pop"] or 1) ** .35 for p in ps}; sw = sum(w.values())
    for o in r["merged"]:
        k = o if o in w else next((x for x in w if x.replace(" ", "") == o.replace(" ", "")), None)
        mk[o] = round(a * (w[k] / sw if k else 1 / len(r["merged"])))

# 4. vị trí đề xuất cho tỉnh trống: tâm cụm đại lý đối thủ trong tỉnh cũ (nơi người mua xe tải đã quen tìm đến)
comp = collections.defaultdict(list)
for p in CN["dealers"] + CN["points"]:
    if p.get("lat") and p.get("lng"): comp[old_of(p["lng"], p["lat"], p.get("province"))].append(p)

def site(o):
    ps = comp.get(o) or []
    if ps:
        mlng, mlat = statistics.median(p["lng"] for p in ps), statistics.median(p["lat"] for p in ps)
        best = min(ps, key=lambda p: (p["lng"] - mlng) ** 2 + (p["lat"] - mlat) ** 2)   # điểm thật gần trung vị nhất
        brands = sorted({p["b"] for p in ps})
        return round(best["lng"], 4), round(best["lat"], 4), f"khu vực tập trung {len(ps)} điểm đối thủ ({', '.join(brands[:5])}{'…' if len(brands) > 5 else ''})", len(ps)
    rp = geo[o].representative_point()
    return round(rp.x, 4), round(rp.y, 4), "giữa tỉnh (chưa có đối thủ để định vị, cần khảo sát)", 0

# lịch mở: xếp theo thị trường, 3 đợt; năm đầu đạt 3% thị trường tỉnh cũ (thị phần DAC toàn quốc 2026 ≈ 4,1%), tối thiểu 12 xe/năm đủ 12 tháng
WAVES = [("01/04/2027", 9), ("01/07/2027", 6), ("01/10/2027", 3)]
SH1 = 0.03
rows = []
for o in OLD2NEW:
    d, pl = own.get(o, []), planned.get(o, [])
    st = "c1" if any(x[1] == "C1" for x in d) else "c2" if d else "plan" if pl else "trong"
    rows.append({"old": o, "new": OLD2NEW[o], "st": st, "dealers": d, "planned": pl, "mkt": mk.get(o, 0), "comp": len(comp.get(o, []))})
blank = sorted([r for r in rows if r["st"] == "trong"], key=lambda r: -r["mkt"])
n3 = len(blank); cut = [round(n3 / 3), round(2 * n3 / 3)]
for i, r in enumerate(blank):
    lng, lat, why, nc = site(r["old"]); w = 0 if i < cut[0] else 1 if i < cut[1] else 2
    r.update({"lng": lng, "lat": lat, "why": why, "open": WAVES[w][0], "months": WAVES[w][1],
              "y1": max(round(r["mkt"] * SH1), 12), "v27": round(max(r["mkt"] * SH1, 12) * WAVES[w][1] / 12)})
for r in rows:
    if r["st"] == "c2": r["act"] = "Giữ đại lý cấp 2; xét nâng cấp 1 khi bán lẻ ≥ 5 xe/tháng"
    elif r["st"] == "c1": r["act"] = "Giữ, nâng năng suất"
    elif r["st"] == "plan": r["act"] = "Đã có trong 13 điểm cấp 1 mới 2027"
    else: r["act"] = "Mở mới (tuyển đại lý cấp 2 hoặc chi nhánh của đại lý gần nhất)"
order = {"trong": 0, "plan": 1, "c2": 2, "c1": 3}
rows.sort(key=lambda r: (order[r["st"]], -r["mkt"]))
cnt = collections.Counter(r["st"] for r in rows)
# tránh tính trùng với dòng cầu nối "Mở đại lý / điểm bán mới tỉnh trắng" (450 xe, 8–10 điểm đã nêu tên)
import re
old450 = next((b for b in PLAN["bridge"] if b["src"].startswith("Mở đại lý")), {"how": ""})["how"]
named = set(re.findall(r"[A-ZĐ][^,()×]*", (re.search(r"\((.*?)\)", old450) or [None, ""])[1]))
named = {x.strip() for x in named}
for r in rows:
    if r["st"] == "trong" and r["old"] in named: r["inBase"] = True; r["act"] = "Mở mới (đã tính trong 450 xe điểm bán tỉnh trắng)"
add = sum(r.get("v27", 0) for r in rows if not r.get("inBase"))
print("Đã có trong dòng 450 xe:", [r["old"] for r in rows if r.get("inBase")])
PLAN["cover63"] = {"asOf": "2026-12-02", "goal": "Năm 2027: 63/63 tỉnh cũ có đại lý Đô Thành", "count": dict(cnt), "dealers": len(NET["dealers"]),
                   "target": len(NET["dealers"]) + len(PLAN["dealerPlan"]["newL1"]) + cnt["trong"], "v27": add, "sh1": SH1 * 100,
                   "waves": [[w, sum(1 for r in blank if r["open"] == w)] for w, _ in WAVES], "rows": rows,
                   "src": "Ranh giới tỉnh cũ: geoBoundaries VNM ADM1 (CC BY 4.0). Thị trường tỉnh cũ: ĐK mới T10/2026 phân khúc có sản phẩm × 12, tách theo GRDP và dân số tỉnh cũ (ước tính). Vị trí đề xuất: điểm đại lý đối thủ gần trung vị cụm đối thủ trong tỉnh cũ, chưa phải địa chỉ thật.",
                   "note": "Năm đầu ước 3% thị trường tỉnh cũ (tối thiểu 12 xe/năm), tính theo số tháng hoạt động trong 2027. Mở 3 đợt theo quy mô thị trường: 01/04, 01/07, 01/10/2027."}
BR = [b for b in PLAN["bridge"] if b.get("k") != "cover63"]
BR.insert(3, {"k": "cover63", "src": "Phủ kín 63 tỉnh cũ (điểm mới ngoài 13 điểm cấp 1)", "n": add,
              "how": f"{cnt['trong']} tỉnh cũ chưa có đại lý ({sum(1 for r in rows if r.get('inBase'))} tỉnh đã tính ở dòng trên): mở 3 đợt (01/04, 01/07, 01/10/2027); năm đầu ≈ 3% thị trường tỉnh cũ, tối thiểu 12 xe/năm, tính theo tháng hoạt động"})
PLAN["bridge"] = BR; PLAN["bridgeTotal"] = sum(b["n"] for b in BR)
json.dump(PLAN, open(os.path.join(HERE, "plan2027.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))

# ranh giới giản lược cho 2D
feats = []
for o, g in geo.items():
    s = g.simplify(0.012, preserve_topology=True)
    polys = [s] if s.geom_type == "Polygon" else list(s.geoms)
    polys = [p for p in polys if p.area > 0.002 or len(polys) == 1]
    feats.append({"n": o, "p": [[[round(x, 3), round(y, 3)] for x, y in p.exterior.coords] for p in polys]})
json.dump({"src": "geoBoundaries VNM ADM1 (CC BY 4.0), giản lược", "f": feats}, open(os.path.join(HERE, "old63.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))

for r in rows:
    if r["new"] in ("TP. Hồ Chí Minh", "Hà Nội", "Hải Phòng", "Hưng Yên"): print("   ", r["old"], r["st"], [x[0] for x in r["dealers"]])
print("Trạng thái:", dict(cnt), "| đại lý hiện có", len(NET["dealers"]), "→ mạng lưới 2027", PLAN["cover63"]["target"], "| sản lượng thêm 2027", add, "| cầu nối", PLAN["bridgeTotal"])
for r in rows:
    if r["st"] in ("trong", "plan"): print(f"  {r['st']:5} {r['old']:22} {r['new']:16} TT {r['mkt']:5} ĐT {r['comp']:3} {r.get('open','')} {r.get('v27','')} {r.get('why', r['planned'])}")
print("old63.json", os.path.getsize(os.path.join(HERE, "old63.json")) // 1024, "KB")
