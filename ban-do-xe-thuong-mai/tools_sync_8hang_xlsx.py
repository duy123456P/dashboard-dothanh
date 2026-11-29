#!/usr/bin/env python3
"""Bổ sung đại lý 8 hãng xe thương mại theo 4 vùng từ file Excel anh Duy gửi (Danh_Sach_Dai_Ly_8_Hang_Xe_4_Vung_2026.xlsx).
Dùng: python3 tools_sync_8hang_xlsx.py <file.xlsx>
Sheet Vung_Bac, Vung_Trung, Vung_Nam_DNB, Vung_Tay_DBSCL; cột: STT, Hãng, Tỉnh, Tên, Phân loại, Địa chỉ, Nguồn (siêu liên kết).
- Điểm đã có trên bản đồ (cùng hãng, cùng tỉnh, trùng số nhà hoặc tên, hoặc cách dưới 0,3 km; Thaco dưới 1,5 km): giữ tọa độ, điền địa chỉ còn thiếu.
- Điểm chưa có: định vị OpenStreetMap theo địa chỉ (đúng tỉnh), thêm mới, nguồn = link trong file.
- Thêm hãng mới: Dongfeng (Hoàng Huy), TQ Wuling (TQ Motor). Bỏ các dòng tổng hợp nhiều tỉnh."""
import sys, os, re, json, math, urllib.parse, importlib.util, unicodedata, collections
import openpyxl
X = os.path.abspath(sys.argv[1]); os.chdir(os.path.dirname(os.path.abspath(__file__)))
sp = importlib.util.spec_from_file_location("g", "tools_geocode_comp.py"); g = importlib.util.module_from_spec(sp); sp.loader.exec_module(g)
fo = lambda x: re.sub(r"\s+", " ", re.sub(r"[^a-z0-9/ ]", " ", unicodedata.normalize("NFD", (x or "").replace("đ", "d").replace("Đ", "D")).encode("ascii", "ignore").decode().lower())).strip()
BR = {"Foton VN": "foton", "JAC VN": "jac", "TMT Motors": "tmt", "SRM (Shineray)": "srm", "Teraco (Daehan)": "teraco", "THACO AUTO": "thaco", "TQ Motor VN": "tq", "Dongfeng (HHS)": "dongfeng"}
P = json.load(open("provinces.json")); PN = {fo(x["name"].replace("TP. ", "")): x["name"] for x in P}
for x in P:
    for m in x.get("merged", []): PN.setdefault(fo(m), x["name"])
PN.update({"tp hcm": "TP. Hồ Chí Minh", "tphcm": "TP. Hồ Chí Minh", "br vt": "TP. Hồ Chí Minh", "ba ria vung tau": "TP. Hồ Chí Minh", "binh phuoc": "Đồng Nai", "tp hue": "Huế", "hue": "Huế"})
def prov_txt(s):
    s = re.sub(r"\(.*?\)", "", s); s = re.split(r"/|&", s)[0]; return PN.get(fo(s))
def owner(lat, lng):
    for nm, ps in g.polys.items():
        if any(g.pip(lng, lat, p[0]) for p in ps): return nm if nm in {x["name"] for x in P} else PN.get(fo(nm))
km = lambda a, b: math.hypot((a["lng"] - b["lng"]) * 111 * math.cos(a["lat"] * math.pi / 180), (a["lat"] - b["lat"]) * 111)
def house(a):
    t = fo(a).split(); n = next((w for w in t if re.match(r"^\d", w)), None)
    if not n: return None
    i = t.index(n); return (n, " ".join(t[i + 1:i + 3]))
GEN = r"\b(cong ty|cty|tnhh|mtv|ctcp|co phan|dntn|dai ly|o to|oto|auto|motor|motors|cn|chi nhanh|tm|dv|tmdv|xnk|thuong mai|dich vu|va|tai|bus|xe|showroom|tram|3s|1s|cs\d|foton|jac|vtruck|tmt|srm|teraco|thaco|tq|wuling|fortune|dongfeng|hoang huy|viet nam|vn|mien|bac|nam|trung|tay)\b"
nk = lambda n: re.sub(r"\s+", " ", re.sub(GEN, " ", fo(re.sub(r"\(.*?\)", "", n)))).strip()
rows = []
wb = openpyxl.load_workbook(X)
for ws in wb.worksheets[1:]:
    for r in ws.iter_rows(min_row=5):
        if not isinstance(r[0].value, (int, float)): continue
        v = [str(c.value or "").strip() for c in r[:7]]; link = r[6].hyperlink.target if r[6].hyperlink else ""
        if re.search(r"\d+\+ tỉnh|khác$", v[2]) or "Hệ thống Công ty tỉnh" in v[3]: continue
        rows.append(dict(b=BR[v[1]], prov=prov_txt(v[2]), ptxt=v[2], name=v[3], typ=v[4], addr=v[5], srcname=v[6], link=link, sheet=ws.title))
cn = json.load(open("compnet.json"))
cn["brands"].setdefault("dongfeng", {"name": "Dongfeng (Hoàng Huy)", "color": "#2e86de"}); cn["brands"].setdefault("tq", {"name": "TQ Wuling", "color": "#e84393"})
st = collections.Counter(); added = []
for r in rows:
    a1 = re.split(r"\s+&\s+|;\s+|\s+/\s+(?=\S)", r["addr"])[0].strip()
    same = [d for d in cn["dealers"] if d["b"] == r["b"] and (not r["prov"] or d.get("province") == r["prov"])]
    h = house(a1); k = nk(r["name"])
    m = next((d for d in same if h and d.get("addr") and house(d["addr"]) == h), None) or next((d for d in same if len(k) >= 4 and (re.search(r"\b" + re.escape(k) + r"\b", fo(d["name"])) or (len(nk(d["name"])) >= 4 and nk(d["name"]) == k))), None)
    geo = None
    if not m:
        pr = r["prov"] or ""
        res = g.locate(a1, pr) if pr else None
        if not res:  # thử các tỉnh theo tên cũ trong ngoặc / tỉnh sau dấu /
            for alt in re.split(r"/|&|\(|\)", r["ptxt"]):
                p2 = PN.get(fo(alt.replace("cũ", "").replace("mới", "").replace("cụm", "")))
                if p2 and p2 != pr: res = g.locate(a1, p2); pr = p2 if res else pr
                if res: break
        parts = [p.strip() for p in re.split(r"\s+&\s+|;\s+|\s+/\s+", r["addr"]) if p.strip()]
        for p in parts[1:]:  # dòng gộp nhiều cơ sở: thử từng địa chỉ
            if res: break
            res = g.locate(p, pr) if pr else None
        if not res:  # cùng số nhà, tên đường với điểm đã định vị (bất kỳ hãng) trong tỉnh: dùng chung vị trí
            for p in parts:
                hp = house(p); o2 = next((d for d in cn["dealers"] if hp and d.get("lat") is not None and d.get("province") == r["prov"] and d.get("addr") and house(d["addr"]) == hp), None)
                if o2: res = (o2["lat"], o2["lng"], "cùng địa chỉ với điểm " + o2["name"]); break
        if not res and r["b"] in ("jac", "thaco", "tmt", "foton", "srm", "teraco") and (" & " in r["name"] or r["name"].startswith("Hệ thống") or re.search(r"\(.*/.*\)", r["name"])):
            st["bỏ dòng gộp đã có trong danh sách hãng"] += 1; continue
        if res:
            geo = {"lat": res[0], "lng": res[1], "geo": res[2]}; o = owner(res[0], res[1]); r["prov"] = o or pr
            tol = 1.5 if r["b"] == "thaco" else 0.3
            m = next((d for d in cn["dealers"] if d["b"] == r["b"] and d.get("lat") is not None and km(d, geo) < tol and (r["b"] == "thaco" or geo["geo"] == "địa chỉ")), None)
    if m:
        st["đã có"] += 1
        if not m.get("addr"): m["addr"] = a1; st["điền địa chỉ"] += 1
        m.setdefault("alsoSrc", r["link"])
        continue
    o = {"b": r["b"], "name": r["name"], "addr": r["addr"], "province": r["prov"] or "", "type": r["typ"], "svc": True if re.search(r"Trạm|Xưởng", r["typ"]) else None, "phone": "", "src": "x8_xlsx",
         "srcUrl": r["link"], "map": "https://www.google.com/maps/search/?api=1&query=" + urllib.parse.quote(r["name"] + ", " + a1)}
    if geo: o.update({"lat": round(geo["lat"], 6), "lng": round(geo["lng"], 6), "geo": geo["geo"]}); st["thêm, có tọa độ"] += 1
    else: st["thêm, chưa định vị"] += 1
    cn["dealers"].append(o); added.append(o)
    if len(added) % 15 == 0: json.dump(g.cache, open(g.CACHE_F, "w"), ensure_ascii=False); print(len(added), dict(st), flush=True)
json.dump(g.cache, open(g.CACHE_F, "w"), ensure_ascii=False)
n = lambda b: len([d for d in cn["dealers"] if d["b"] == b])
cn["brands"]["dongfeng"].update({"total": f"Dongfeng Hoàng Huy: {n('dongfeng')} đại lý, trạm dịch vụ 3S (danh sách 8 hãng anh Duy gửi; nguồn hoanghuydongfeng.vn)", "totalN": n("dongfeng"), "svc": "Trạm dịch vụ 3S tại các vùng; nhà máy, trạm 3S Hải Phòng", "src": ["Hoàng Huy Dongfeng: hệ thống đại lý", "https://hoanghuydongfeng.vn/he-thong-dai-ly/"]})
cn["brands"]["tq"].update({"total": f"TQ Motor (TQ Wuling): {n('tq')} đại lý (danh sách 8 hãng anh Duy gửi; nguồn tq-motor.vn)", "totalN": n("tq"), "svc": "Nhà máy KCN Hòa Khánh, Đà Nẵng", "src": ["TQ Motor: hệ thống đại lý", "https://tq-motor.vn/he-thong-dai-ly/"]})
cn["sources"]["x8_xlsx"] = ["Danh sách đại lý 8 hãng xe thương mại theo 4 vùng 2026 (file anh Duy gửi 29/11/2026; nguồn từng dòng theo link hãng)", "https://tq-motor.vn/he-thong-dai-ly/"]
json.dump(cn, open("compnet.json", "w"), ensure_ascii=False, separators=(",", ":"))
print("XONG", len(rows), "dòng;", dict(st)); print(collections.Counter(o["b"] for o in added))
for o in added:
    if o.get("lat") is None: print("  chưa định vị:", o["b"], "|", o["province"], "|", o["name"], "|", o["addr"])
