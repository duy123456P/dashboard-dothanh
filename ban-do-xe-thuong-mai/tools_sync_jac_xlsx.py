#!/usr/bin/env python3
"""Đồng bộ hệ thống đại lý, trạm bảo hành JAC từ file Excel anh Duy gửi (Danh_sach_Dai_ly_JAC_Toan_Quoc.xlsx) vào compnet.json.
Dùng: python3 tools_sync_jac_xlsx.py <file.xlsx>
Cột: STT, Khu vực, Tỉnh/Thành phố, Tên đại lý/trạm, Địa chỉ, Điện thoại, Link Google Maps (siêu liên kết).
Tọa độ: dùng lại tọa độ điểm JAC cũ khi trùng địa chỉ (số nhà + tên đường), nếu không thì định vị OpenStreetMap theo địa chỉ,
rồi theo chuỗi tìm kiếm trong link Google Maps; chỉ nhận khi nằm đúng tỉnh. Bấm điểm mở đúng link Google Maps trong file."""
import sys, os, re, json, urllib.parse, importlib.util, unicodedata
import openpyxl
X = os.path.abspath(sys.argv[1])
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sp = importlib.util.spec_from_file_location("g", "tools_geocode_comp.py"); g = importlib.util.module_from_spec(sp); sp.loader.exec_module(g)
fo = lambda x: re.sub(r"[^a-z0-9/ ]", " ", unicodedata.normalize("NFD", (x or "").replace("đ", "d").replace("Đ", "D")).encode("ascii", "ignore").decode().lower())
def key(a):  # số nhà + 2 từ đầu tên đường
    t = fo(a).split(); n = next((w for w in t if re.match(r"^\d", w)), ""); i = t.index(n) if n else 0
    return (n, " ".join(t[i + 1:i + 3])) if n else None
PROV = {"TP.HCM": "TP. Hồ Chí Minh"}
cn = json.load(open("compnet.json")); old = [d for d in cn["dealers"] if d["b"] == "jac" and d.get("lat") is not None]
ws = openpyxl.load_workbook(X).active; out = []; st = {"cũ": 0, "osm": 0, "không": 0}
for r in ws.iter_rows(min_row=4):
    if not isinstance(r[0].value, (int, float)): continue
    area, prov, name, addr, phone = [str(c.value or "").strip() for c in r[1:6]]
    prov = PROV.get(prov, prov); link = r[6].hyperlink.target if r[6].hyperlink else ""
    svc = area.startswith("Trung tâm")
    o = {"b": "jac", "name": name, "addr": addr, "province": prov, "region": "" if svc else area, "type": "Trung tâm bảo hành, kho phụ tùng" if svc else "Đại lý JAC",
         "svc": True if svc else None, "phone": phone, "src": "jac_xlsx", "map": link or "https://www.google.com/maps/search/?api=1&query=" + urllib.parse.quote(name + ", " + addr)}
    k = key(addr); m = [d for d in old if d.get("province") == prov and k and key(d.get("addr", "")) == k] or [d for d in old if d.get("province") == prov and fo(d["name"]).strip() and fo(name).strip() in fo(d["name"])]
    if m: o.update({"lat": m[0]["lat"], "lng": m[0]["lng"], "geo": m[0].get("geo") or "địa chỉ"}); st["cũ"] += 1
    else:
        res = g.locate(addr, prov)
        if not res and link:
            q = urllib.parse.unquote_plus(urllib.parse.urlparse(link).query.split("query=", 1)[-1]); x = g.nom(q)
            if x and g.near(x[1], x[0], prov): res = (x[0], x[1], "tìm theo link Google Maps")
        if res: o.update({"lat": res[0], "lng": res[1], "geo": res[2]}); st["osm"] += 1
        else: st["không"] += 1
    out.append(o)
json.dump(g.cache, open(g.CACHE_F, "w"), ensure_ascii=False)
cn["dealers"] = [d for d in cn["dealers"] if d["b"] != "jac"] + out
nd = len([o for o in out if not o["svc"]]); ns = len(out) - nd
cn["brands"]["jac"].update({"total": f"JAC Việt Nam: {nd} đại lý, {ns} trung tâm bảo hành và kho phụ tùng; tổng đài 1800 1711 (danh sách anh Duy gửi 29/11/2026)", "totalN": nd,
    "svc": f"{ns} trung tâm bảo hành, kho phụ tùng: Bình Hòa (TP.HCM), Hòa Xuân (Đà Nẵng), Cần Thơ, Lạc Đạo (Hưng Yên)", "src": ["Danh sách đại lý và trạm bảo hành JAC toàn quốc (Nhà máy JAC Việt Nam, chuỗi JAC VTruck)", "https://otojac.com/pages/dai-ly"]})
cn["sources"]["jac_xlsx"] = ["Danh sách đại lý và trạm bảo hành JAC toàn quốc (Nhà máy JAC Việt Nam, chuỗi JAC VTruck; file anh Duy gửi 29/11/2026)", "https://otojac.com/pages/dai-ly"]
cn["points"] = [p for p in cn.get("points", []) if p.get("b") != "jac"]
json.dump(cn, open("compnet.json", "w"), ensure_ascii=False, separators=(",", ":"))
print(len(out), "điểm JAC:", nd, "đại lý,", ns, "trạm;", st)
for o in out:
    if o.get("lat") is None: print("  chưa định vị:", o["province"], "|", o["name"], "|", o["addr"])
