#!/usr/bin/env python3
"""Bổ sung từ file DAC_Competitor_Nationwide_Master_UPDATED.xlsx (sheet MASTER_NETWORK) anh Duy gửi.
Dùng: python3 tools_sync_master_xlsx.py <file.xlsx>
Cột: Thương hiệu, Đại lý, Địa chỉ, Tỉnh, Vùng, Loại điểm, Dòng sản phẩm, Điện thoại, Website, Facebook, Google Maps, Nguồn, Trạng thái, Email.
- Điểm đã có (cùng hãng, cùng tỉnh, trùng số nhà hoặc tên, hoặc cách dưới 0,3 km): giữ tọa độ, bổ sung điện thoại, website, Facebook, email kinh doanh, dòng sản phẩm.
- Điểm chưa có: định vị OpenStreetMap theo địa chỉ (đúng tỉnh) rồi thêm; thêm hãng VM Motors.
- Bỏ dòng ghi chú "không tìm thấy danh sách" (TMT/Karry EV)."""
import sys, os, re, json, math, urllib.parse, importlib.util, unicodedata, collections
import openpyxl
X = os.path.abspath(sys.argv[1]); os.chdir(os.path.dirname(os.path.abspath(__file__)))
sp = importlib.util.spec_from_file_location("g", "tools_geocode_comp.py"); g = importlib.util.module_from_spec(sp); sp.loader.exec_module(g)
fo = lambda x: re.sub(r"\s+", " ", re.sub(r"[^a-z0-9/ ]", " ", unicodedata.normalize("NFD", (x or "").replace("đ", "d").replace("Đ", "D")).encode("ascii", "ignore").decode().lower())).strip()
BR = {"JAC": "jac", "TERACO": "teraco", "SRM": "srm", "KIM LONG MOTOR": "kimlong", "VM MOTORS": "vm"}
P = json.load(open("provinces.json")); PN = {fo(x["name"].replace("TP. ", "")): x["name"] for x in P}
for x in P:
    for m in x.get("merged", []): PN.setdefault(fo(m), x["name"])
PN.update({"tp hcm": "TP. Hồ Chí Minh", "tphcm": "TP. Hồ Chí Minh", "ba ria vung tau": "TP. Hồ Chí Minh", "binh phuoc": "Đồng Nai", "hue": "Huế", "tp hue": "Huế", "binh dinh": "Gia Lai", "quang binh": "Quảng Trị", "binh duong": "TP. Hồ Chí Minh", "bac giang": "Bắc Ninh", "vinh phuc": "Phú Thọ", "kon tum": "Quảng Ngãi"})
prov_txt = lambda s: PN.get(fo(re.split(r"/|&|\(", s or "")[0]))
def owner(lat, lng):
    for nm, ps in g.polys.items():
        if any(g.pip(lng, lat, p[0]) for p in ps): return nm if nm in {x["name"] for x in P} else PN.get(fo(nm))
km = lambda a, b: math.hypot((a["lng"] - b["lng"]) * 111 * math.cos(a["lat"] * math.pi / 180), (a["lat"] - b["lat"]) * 111)
def house(a):
    t = fo(a).split(); n = next((w for w in t if re.match(r"^\d", w)), None)
    return (n, " ".join(t[t.index(n) + 1:t.index(n) + 3])) if n else None
GEN = r"\b(cong ty|cty|tnhh|mtv|ctcp|co phan|dntn|dai ly|o to|oto|auto|motor|motors|cn|chi nhanh|tm|dv|tmdv|xnk|thuong mai|dich vu|va|tai|xe|ev|srm|teraco|jac|vtruck|kim long|vm|tphcm|tp|ha noi|viet nam)\b"
nk = lambda n: re.sub(r"\s+", " ", re.sub(GEN, " ", fo(re.split(r" - ", n)[0] if n.startswith(("SRM", "Teraco", "Kim Long")) and " - " in n else n))).strip()
url = lambda u: u if not u or u.startswith("http") else "https://" + u
cn = json.load(open("compnet.json"))
# dòng gộp nhiều cơ sở của file 8 hãng bị định vị sai tỉnh: bỏ (JAC đã có từng điểm trong danh sách chính thức)
cn["dealers"] = [d for d in cn["dealers"] if not (d.get("src") == "x8_xlsx" and d["b"] in ("jac", "thaco", "tmt", "foton", "srm", "teraco") and re.search(r"\(.*/.*\)", d["name"]))]
cn["brands"].setdefault("vm", {"name": "VM Motors", "color": "#cddc39"})
ws = openpyxl.load_workbook(X)["MASTER_NETWORK"]; st = collections.Counter(); added = []
for r in ws.iter_rows(min_row=2):
    v = [c.value for c in r]; b = BR.get(v[0])
    if not b: st["bỏ dòng (" + str(v[0]) + ")"] += 1; continue
    name, addr, prov = str(v[1]).strip(), str(v[2] or "").strip(), prov_txt(str(v[3] or ""))
    info = {"phone": str(v[7] or "").strip(), "web": url(str(v[8] or "").strip()), "fb": str(v[9] or "").strip(), "email": str(v[13] or "").strip() if len(v) > 13 else "", "lineup": str(v[6] or "").strip()}
    same = [d for d in cn["dealers"] if d["b"] == b and (not prov or d.get("province") == prov)]
    h = house(addr); k = nk(name)
    m = next((d for d in cn["dealers"] if d["b"] == b and fo(d["name"]) == fo(name)), None) or next((d for d in same if h and d.get("addr") and house(d["addr"]) == h), None) or next((d for d in same if len(k) >= 4 and (re.search(r"\b" + re.escape(k) + r"\b", fo(d["name"])) or nk(d["name"]) == k)), None)
    geo = None
    if not m:
        # cùng số nhà, tên đường với điểm đã định vị (hãng khác) trong tỉnh: đáng tin hơn định vị theo chữ
        o2 = next((d for d in cn["dealers"] if h and prov and d.get("lat") is not None and d.get("province") == prov and d.get("addr") and house(d["addr"]) == h and d.get("geo") in ("địa chỉ", "tọa độ trên website hãng")), None)
        res = (o2["lat"], o2["lng"], "cùng địa chỉ với điểm " + o2["name"]) if o2 else (g.locate(addr, prov) if prov else None)
        if res:
            geo = {"lat": res[0], "lng": res[1], "geo": res[2]}; prov = owner(res[0], res[1]) or prov
            m = next((d for d in cn["dealers"] if d["b"] == b and d.get("lat") is not None and km(d, geo) < 0.3 and geo["geo"] == "địa chỉ" and not (h and house(d.get("addr", "")) and house(d.get("addr", ""))[0] != h[0]) and d.get("geo") in ("địa chỉ", "tọa độ trên website hãng")), None)
    if m:
        st["đã có"] += 1; ch = False
        for kf, val in info.items():
            if val and not m.get(kf): m[kf] = val; ch = True
        st["bổ sung liên hệ"] += ch; continue
    if b == "kimlong": st["không thêm (Kim Long đã có danh sách website chính thức; file ghi master cũ cần rà soát)"] += 1; continue
    o = {"b": b, "name": name, "addr": addr, "province": prov or "", "type": str(v[5] or ""), "svc": None, "src": "master_xlsx", "srcUrl": str(v[11] or "") if str(v[11] or "").startswith("http") else "",
         "map": (r[10].hyperlink.target if r[10].hyperlink else str(v[10] or "")) or "https://www.google.com/maps/search/?api=1&query=" + urllib.parse.quote(name + ", " + addr)}
    o.update({kf: val for kf, val in info.items() if val})
    if geo: o.update({"lat": round(geo["lat"], 6), "lng": round(geo["lng"], 6), "geo": geo["geo"]}); st["thêm, có tọa độ"] += 1
    else: st["thêm, chưa định vị"] += 1
    cn["dealers"].append(o); added.append(o)
json.dump(g.cache, open(g.CACHE_F, "w"), ensure_ascii=False)
n = len([d for d in cn["dealers"] if d["b"] == "vm"])
cn["brands"]["vm"].update({"total": f"VM Motors: {n} đại lý (file Master đối thủ anh Duy gửi; nguồn vmmotors.vn/tim-dai-ly)", "totalN": n, "svc": "", "src": ["VM Motors: tìm đại lý", "https://vmmotors.vn/tim-dai-ly/"]})
cn["sources"]["master_xlsx"] = ["DAC Competitor Nationwide Master (file anh Duy gửi 29/11/2026; nguồn từng dòng theo cột Nguồn)", "https://vmmotors.vn/tim-dai-ly/"]
json.dump(cn, open("compnet.json", "w"), ensure_ascii=False, separators=(",", ":"))
print("XONG", dict(st)); print(collections.Counter(o["b"] for o in added))
for o in added: print("  thêm:", o["b"], "|", o["province"], "|", o["name"], "|", "có tọa độ" if o.get("lat") is not None else "CHƯA ĐỊNH VỊ")
