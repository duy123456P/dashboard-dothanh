#!/usr/bin/env python3
"""Đồng bộ hệ thống đại lý đối thủ từ website chính thức của hãng vào compnet.json (thay danh sách cũ của hãng đó).
Dùng: python3 tools_sync_dealers_web.py <thư mục tải trang>
  r_foton.json (seed-dealer.js của foton-dcc.vn), r_veam.json, r_tmt.json (admin-ajax của trang đại lý),
  isuzu-vietnam_com_dai-ly-xe_.html (localstores), r_srmdl.html (srmmotors.vn/dai-ly.html).
Tọa độ: lấy từ website hãng khi có; không có thì định vị OpenStreetMap theo địa chỉ. Tỉnh xác định bằng đa giác 34 tỉnh."""
import sys, os, re, json, html, urllib.parse, importlib.util
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sp = importlib.util.spec_from_file_location("g", "tools_geocode_comp.py"); g = importlib.util.module_from_spec(sp); sp.loader.exec_module(g)
D = sys.argv[1]
def owner(lng, lat):
    for nm, ps in g.polys.items():
        if any(g.pip(lng, lat, p[0]) for p in ps): return nm
    return None
ROWS = [r["name"] for r in json.load(open("provinces.json"))]
def prov_of(lat, lng, addr):
    if lat is not None:
        o = owner(lng, lat)
        if o in ROWS: return o
        if o: 
            for r in ROWS:
                if o in json.dumps([x for x in json.load(open("provinces.json")) if x["name"] == r][0].get("merged", []), ensure_ascii=False): return r
    import unicodedata
    fo = lambda x: unicodedata.normalize("NFD", x.replace("đ", "d").replace("Đ", "D")).encode("ascii", "ignore").decode().lower().replace("-", " ").replace("  ", " ").replace("  ", " ")
    A = fo(addr)
    cand = []
    for x in json.load(open("provinces.json")):
        for nm in [x["name"].replace("TP. ", "")] + list(x.get("merged", [])):
            k = fo(nm.replace("TP. ", "").replace("Thành phố ", ""))
            if len(k) >= 3 and re.search(r"\b" + re.escape(k) + r"\b", A): cand.append((A.rfind(k), x["name"]))
    return max(cand)[1] if cand else ""
def rec(b, name, addr, phone, lat, lng, src, mapurl=None, typ=""):
    lat = float(lat) if lat not in (None, "", "null") else None; lng = float(lng) if lng not in (None, "", "null") else None
    if lat is not None and not (7 < lat < 24 and 101 < lng < 118): lat = lng = None
    prov = prov_of(lat, lng, addr + " " + name if lat is None else addr); geo = "tọa độ trên website hãng" if lat is not None else None
    if lat is None and prov:
        r = g.locate(re.sub(r"\s+-\s+|\.\s+", ", ", addr), prov)
        if r: lat, lng, geo = r[0], r[1], r[2]
    url = mapurl or ("https://www.google.com/maps/search/?api=1&query=%s,%s" % (lat, lng) if lat is not None else "https://www.google.com/maps/search/?api=1&query=" + urllib.parse.quote(name + ", " + addr))
    o = {"b": b, "name": name.strip(), "addr": addr.strip(), "province": prov, "type": typ, "svc": None, "phone": phone.strip(), "src": src, "map": url}
    if lat is not None: o.update({"lat": round(lat, 6), "lng": round(lng, 6), "geo": geo})
    return o
out = {}
# Foton
t = [r for r in json.load(open(D + "/r_foton.json")) if "seed-dealer" in r["u"]][0]["t"]; t = re.sub(r"/\*.*?\*/", "", t, flags=re.S)
F = []
for m in re.finditer(r"\{([^{}]*?)\}", t):
    blk = m.group(1); f = lambda k: (re.search(k + r'\s*:\s*"([^"]*)"', blk) or [None, ""])[1]
    if not f("name"): continue
    e = f("embed_src"); lat = (re.search(r"!3d(-?[\d.]+)", e) or [None, None])[1]; lng = (re.search(r"!2d(-?[\d.]+)", e) or [None, None])[1]
    lat = f("lat") or lat; lng = f("lng") or lng
    F.append(rec("foton", f("name"), f("address"), f("hotline"), lat, lng, "foton_web", typ="Đại lý Foton"))
out["foton"] = F
# VEAM, TMT
for b, fn in (("veam", "r_veam.json"), ("tmt", "r_tmt.json")):
    j = json.loads([r for r in json.load(open(D + "/" + fn)) if "admin-ajax" in r["u"]][0]["t"])
    out[b] = [rec(b, x["title"], x["address"], x.get("hotline1") or x.get("phone1") or "", x.get("maps_lat"), x.get("maps_lng"), b + "_web", typ="Đại lý " + b.upper()) for x in j["data"]]
# Isuzu
t = open(D + "/isuzu-vietnam_com_dai-ly-xe_.html", encoding="utf8", errors="ignore").read(); i = t.find('"localstores":[') + len('"localstores":'); d = 0
for k in range(i, len(t)):
    if t[k] == "[": d += 1
    elif t[k] == "]":
        d -= 1
        if d == 0: j = k + 1; break
I = []
for ft in json.loads(t[i:j]):
    h = re.sub(r"<script.*?</script>", "", ft["properties"]["html"], flags=re.S); parts = [html.unescape(s).strip() for s in re.sub(r"<[^>]+>", "\n", h).split("\n") if s.strip() and s.strip() not in ("-->",)]
    name = next((p for p in parts if p.isupper() and len(p) > 5), parts[1] if len(parts) > 1 else "Isuzu")
    addr = next((p for p in parts if re.search(r"\d", p) and ("," in p) and not p.startswith(("Dịch vụ", "Bán hàng"))), "")
    ph = next((p.split(":", 1)[1] for p in parts if p.startswith("Bán hàng:") and re.search(r"\d{3}", p)), "")
    typ = " · ".join(p for p in parts if p in ("Đại lý", "Chi nhánh", "Workshop", "Xe tải", "Pickup/SUV"))
    lng, lat = ft["geometry"]["coordinates"]
    I.append(rec("isuzu", name, addr, ph, lat, lng, "isuzu_web", typ=typ))
out["isuzu"] = I
# SRM
t = open(D + "/r_srmdl.html", encoding="utf8").read(); S = []
for m in re.finditer(r'daily-name">\s*(.*?)\s*</li>(.*?)(?:Xem Bản Đồ|</ul>\s*</div>\s*</div>\s*</div>)', t, flags=re.S):
    name = html.unescape(re.sub(r"\s+", " ", m.group(1))).strip(); body = m.group(2)
    lis = [html.unescape(re.sub(r"<[^>]+>|\s+", " ", x)).strip() for x in re.findall(r"<li>(.*?)</li>", body, flags=re.S)]
    addr = lis[0] if lis else ""; phone = lis[1] if len(lis) > 1 and re.search(r"\d{4}", lis[1]) else ""
    mu = (re.search(r'href="(https://maps\.app\.goo\.gl/[^"]+)"', body) or [None, None])[1]
    S.append(rec("srm", name, addr, phone, None, None, "srm_web", mapurl=mu, typ="Đại lý SRM"))
out["srm"] = S
json.dump(g.cache, open(g.CACHE_F, "w"), ensure_ascii=False)
C = json.load(open("compnet.json"))
SRC = {"foton": ["Foton Việt Nam: hệ thống đại lý (foton-dcc.vn)", "https://foton-dcc.vn/he-thong-dai-ly"], "veam": ["VEAM Motor: đại lý (veam-motor.com)", "https://veam-motor.com/dai-ly"], "tmt": ["TMT Motors: danh sách đại lý (tmt-vietnam.com)", "https://tmt-vietnam.com/danh-sach-dai-ly/"], "isuzu": ["Isuzu Việt Nam: đại lý xe (isuzu-vietnam.com)", "https://isuzu-vietnam.com/dai-ly-xe/"], "srm": ["SRM Motors (Shineray Việt Nam): đại lý (srmmotors.vn)", "https://srmmotors.vn/dai-ly.html"]}
for b, lst in out.items():
    if not lst: continue
    C["dealers"] = [d for d in C["dealers"] if d["b"] != b] + lst
    C["sources"][b + "_web"] = SRC[b]
    br = C["brands"].setdefault(b, {"name": "SRM", "color": "#1abc9c", "svc": "", "totalN": None})
    br.update({"total": f"{SRC[b][0].split(':')[0]}: {len(lst)} điểm (website chính thức 29/11/2026)", "totalN": len(lst), "src": [SRC[b][0], SRC[b][1]]})
    print(b, len(lst), "có tọa độ", sum(1 for x in lst if x.get("lat") is not None), "tọa độ hãng", sum(1 for x in lst if x.get("geo") == "tọa độ trên website hãng"), "không rõ tỉnh", [x["name"] for x in lst if not x["province"]][:4])
C["points"] = [p for p in C["points"] if p["b"] not in out]
json.dump(C, open("compnet.json", "w"), ensure_ascii=False, separators=(",", ":"))
