#!/usr/bin/env python3
"""Đồng bộ hệ thống đại lý và xưởng dịch vụ Thaco Truck từ trang công khai thacotruck.com.vn/showrooms vào compnet.json.
Dùng: python3 tools_sync_thaco_web.py <r_thacosr.html>  (trang đã hiển thị trong trình duyệt, lưu bằng tests/grab2.js)
Trang chỉ công bố tên và tọa độ (nút "Dẫn đường" Google Maps) của từng điểm, không ghi địa chỉ:
- tọa độ: do hãng công bố; tỉnh: xác định bằng đa giác 34 tỉnh;
- địa chỉ, số điện thoại: lấy từ điểm Thaco cũ (oto360) nếu cách dưới 1,5 km, không thì để trống;
- tên bắt đầu "Xưởng" = xưởng dịch vụ, còn lại = đại lý (THACO AUTO tỉnh, có kinh doanh tải, bus)."""
import sys, os, re, json, html, math, importlib.util
F = os.path.abspath(sys.argv[1]); os.chdir(os.path.dirname(os.path.abspath(__file__)))
sp = importlib.util.spec_from_file_location("g", "tools_geocode_comp.py"); g = importlib.util.module_from_spec(sp); sp.loader.exec_module(g)
ROWS = {r["name"]: r for r in json.load(open("provinces.json"))}
def prov(lat, lng):
    for nm, ps in g.polys.items():
        if any(g.pip(lng, lat, p[0]) for p in ps):
            if nm in ROWS: return nm
            for r, x in ROWS.items():
                if nm in x.get("merged", []): return r
    return min(ROWS, key=lambda r: min((g.km(lng, lat, x, y) for p in g.polys.get(r, []) for x, y in p[0][::3]), default=1e9))
km = lambda a, b: math.hypot((a["lng"] - b["lng"]) * 111 * math.cos(a["lat"] * math.pi / 180), (a["lat"] - b["lat"]) * 111)
t = open(F, encoding="utf8").read()
pts = re.findall(r"<strong>([^<]+)</strong><br>\s*<a href=\"https://www\.google\.com/maps/dir/\?api=1&amp;destination=(-?[\d.]+),(-?[\d.]+)\"", t)
# Điểm anh Duy đã xác nhận là đại lý Đô Thành kinh doanh Thaco nhưng website Thaco Truck không liệt kê: giữ lại
KEEP = {"Thaco Tiền Giang - Cai Lậy": "Anh Duy xác nhận 29/11/2026 (ĐT Tiền Giang kinh doanh Thaco); website Thaco Truck không liệt kê điểm này"}
cn = json.load(open("compnet.json"))
for d in cn["dealers"]:  # dùng tọa độ gốc trước khi ghim
    if d["b"] == "thaco" and "orig" in d:
        for k, v in d.pop("orig").items():
            if v is None: d.pop(k, None)
            else: d[k] = v
    if d["b"] == "thaco":
        for k in ("sharedDT", "sharedKey", "sharedRel", "sharedName", "pinned", "sharedNote", "multi", "rivalNear", "rivalNote"): d.pop(k, None)
old = [d for d in cn["dealers"] if d["b"] == "thaco" and d.get("lat") is not None and d.get("src") == "oto360_thaco"]
keep = [dict(d, keepNote=KEEP[d["name"]]) for d in cn["dealers"] if d["b"] == "thaco" and d["name"] in KEEP]
out, seen = [], set()
for name, la, ln in pts:
    name = html.unescape(name).strip(); lat, lng = float(la), float(ln)
    if not (7 < lat < 24 and 101 < lng < 118): continue
    k = (name, round(lat, 4), round(lng, 4))
    if k in seen: continue
    seen.add(k); ws = name.startswith("Xưởng")
    o = {"b": "thaco", "name": ("Thaco Truck " + name) if ws else name.replace("THACO AUTO", "THACO AUTO").strip(), "addr": "", "province": prov(lat, lng),
         "type": "Xưởng dịch vụ tải, bus" if ws else "Đại lý THACO AUTO (tải, bus)", "svc": True if ws else None, "phone": "", "src": "thaco_web",
         "map": "https://www.google.com/maps/search/?api=1&query=%s,%s" % (lat, lng), "lat": round(lat, 6), "lng": round(lng, 6), "geo": "tọa độ trên website hãng"}
    near = sorted(old, key=lambda d: km(d, o))
    if near and km(near[0], o) < 1.5 and not ws: o["addr"] = near[0].get("addr", ""); o["phone"] = near[0].get("phone", ""); o["oldName"] = near[0]["name"]
    out.append(o)
nd = len([o for o in out if not o["svc"]]); ns = len(out) - nd
out += [d for d in keep if not any(km(d, o) < 1.5 for o in out)]
cn["dealers"] = [d for d in cn["dealers"] if d["b"] != "thaco"] + out
cn["points"] = [p for p in cn.get("points", []) if p.get("b") != "thaco"]
cn["brands"]["thaco"].update({"total": f"Thaco Truck: {nd} đại lý THACO AUTO kinh doanh tải, bus và {ns} xưởng dịch vụ (website chính thức 29/11/2026); toàn THACO AUTO hơn 450 showroom, xưởng đa thương hiệu", "totalN": nd,
    "svc": f"{ns} xưởng dịch vụ tải, bus trên website Thaco Truck; kho phụ tùng THACO Parts", "src": ["Thaco Truck: hệ thống đại lý và xưởng dịch vụ", "https://thacotruck.com.vn/showrooms"]})
cn["sources"]["thaco_web"] = ["Thaco Truck: hệ thống đại lý và xưởng dịch vụ (website chính thức)", "https://thacotruck.com.vn/showrooms"]
json.dump(cn, open("compnet.json", "w"), ensure_ascii=False, separators=(",", ":"))
import collections
print("giữ theo xác nhận:", [d["name"] for d in out if d.get("keepNote")]); print(len(pts), "ghim trên trang;", len(out), "điểm sau khử trùng:", nd, "đại lý,", ns, "xưởng; có địa chỉ cũ:", sum(1 for o in out if o["addr"]))
print(collections.Counter(o["province"] for o in out if not o["svc"]).most_common())
