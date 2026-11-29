#!/usr/bin/env python3
"""Rà link địa chỉ khách hàng cho chiến dịch MKT offline (không gọi Google): chấm độ tin cậy vị trí từng doanh nghiệp.
Dùng: python3 tools_audit_customers.py   → ghi cột "geoq" vào mkt2027.json (prospects) và customers.json (prospects), in tóm tắt, ghi customers_audit.json
geoq: "ok" = tọa độ riêng, đúng tỉnh · "chung" = nhiều DN chung một chấm (vị trí gần đúng, tìm theo tên khi đi thị trường)
      "lech" = tọa độ nằm ngoài tỉnh ghi (quá 12 km, trừ đảo) · "thieu" = chưa có tọa độ · "gan" = nguồn ghi gần đúng (exact = 0)"""
import json, math, collections, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
geo = json.load(open("vn34.geojson")); polys = collections.defaultdict(list)
for f in geo["features"]:
    p = f["properties"]; g = f["geometry"]; ps = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    for nm in [p["name"]] + list(p.get("merged", [])): polys[nm] += ps
def pip(x, y, ring):
    c = False; j = len(ring) - 1
    for i in range(len(ring)):
        xi, yi = ring[i][:2]; xj, yj = ring[j][:2]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi: c = not c
        j = i
    return c
km = lambda a, b, c, d: 12742 * math.asin(math.sqrt(math.sin(math.radians(d - b) / 2) ** 2 + math.cos(math.radians(b)) * math.cos(math.radians(d)) * math.sin(math.radians(c - a) / 2) ** 2))
def dist(lng, lat, prov):
    best = 1e9
    for poly in polys.get(prov, []):
        if pip(lng, lat, poly[0]): return 0
        for x, y in poly[0][::2]: best = min(best, km(lng, lat, x, y))
    return best
ISL = ("Lý Sơn", "Hòn", "Côn Đảo", "Phú Quốc", "Cô Tô", "Bạch Long Vĩ", "Cồn Cỏ", "Phú Quý", "Cù Lao", "đảo")
def grade(rows):
    cnt = collections.Counter((round(r["lat"], 4), round(r["lng"], 4)) for r in rows if r.get("lat") is not None)
    st = collections.Counter(); bad = []
    for r in rows:
        if r.get("lat") is None: q = "thieu"
        elif r.get("exact") == 0: q = "gan"
        else:
            d = dist(r["lng"], r["lat"], r.get("province"))
            pv = (r.get("province") or "").replace("TP. ", "")
            if d > 12 and pv and pv.lower() in (r.get("addr") or "").lower(): q = "ok"   # địa chỉ ghi đúng tỉnh: ranh giới vn34 giản lược ở vùng giáp ranh
            elif d > 12 and not any(k in (r.get("name", "") + " " + r.get("addr", "")) for k in ISL): q = "lech"; r["_d"] = round(d)
            elif cnt[(round(r["lat"], 4), round(r["lng"], 4))] >= 3: q = "chung"
            else: q = "ok"
        r["geoq"] = q; st[q] += 1
        if q != "ok": bad.append({"name": r.get("name"), "province": r.get("province"), "q": q, "km": r.pop("_d", None), "addr": r.get("addr", "")})
    return st, bad
m = json.load(open("mkt2027.json")); C = m["prospectCols"]
if "geoq" not in C: C.append("geoq"); m["prospects"] = [r + [None] for r in m["prospects"]]
P = [dict(zip(C, r)) for r in m["prospects"]]; st1, bad1 = grade(P)
m["prospects"] = [[p.get(k) for k in C] for p in P]
json.dump(m, open("mkt2027.json", "w"), ensure_ascii=False, separators=(",", ":"))
c = json.load(open("customers.json")); st2, bad2 = grade(c["prospects"])
json.dump(c, open("customers.json", "w"), ensure_ascii=False, separators=(",", ":"))
json.dump({"mkt": dict(st1), "osm": dict(st2), "issues_mkt": bad1, "issues_osm": bad2}, open("customers_audit.json", "w"), ensure_ascii=False, indent=0)
print("DN chiến dịch MKT:", len(P), dict(st1)); print("DN tiềm năng OSM:", len(c["prospects"]), dict(st2))
for b in [x for x in bad1 if x["q"] == "lech"][:20]: print("  lệch:", b)
