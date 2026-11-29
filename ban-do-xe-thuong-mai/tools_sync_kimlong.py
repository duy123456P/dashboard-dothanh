#!/usr/bin/env python3
"""Đồng bộ hệ thống showroom và trạm dịch vụ Kim Long Motor từ website chính thức kimlongmotor.vn vào compnet.json.
Dùng:  python3 tools_sync_kimlong.py <he-thong-showroom.html> <he-thong-tram-dich-vu.html>
Định vị tọa độ bằng OpenStreetMap Nominatim (bộ nhớ đệm geocode_cache.json), nhận khi nằm đúng tỉnh. Đánh dấu điểm trùng địa chỉ với đại lý Đô Thành (đại lý đa thương hiệu)."""
import sys, re, html, json, math, importlib.util, os, urllib.parse
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sp = importlib.util.spec_from_file_location("g", "tools_geocode_comp.py"); g = importlib.util.module_from_spec(sp); sp.loader.exec_module(g)
def lines(f):
    t = open(f, encoding="utf8", errors="ignore").read(); t = re.sub(r"<script.*?</script>|<style.*?</style>", "", t, flags=re.S)
    return [html.unescape(s).strip() for s in re.sub(r"<[^>]+>", "\n", t).split("\n") if s.strip()]
SR = lines(sys.argv[1]); SV = lines(sys.argv[2])
# trạm dịch vụ: "Kim Long X: địa chỉ. Hotline: số"
svc = []
for s in SV:
    m = re.match(r"(Kim Long[^:]{0,40}):\s*(.+?)[.\s-]*Hotline(?: Dịch vụ)?:\s*([\d .]+)", s)
    if m: svc.append((m.group(1).strip(), m.group(2).strip(" .-"), re.sub(r"\D", "", m.group(3))))
# showroom: dòng địa chỉ (có thể kết thúc " -") + dòng "Hotline Dịch vụ: số"
rooms, region, i = [], "", SR.index(next(s for s in SR if s.startswith("KHU VỰC MIỀN BẮC")))
while i < len(SR):
    s = SR[i]
    if s.startswith("TIN TỨC"): break
    if s.startswith("KHU VỰC"): region = s.replace("KHU VỰC", "").strip(" :").title(); i += 1; continue
    if s.startswith("- Hotline") or s.startswith("Hotline"): i += 1; continue
    a = s.rstrip(" -"); ph = ""
    if i + 1 < len(SR) and "Hotline" in SR[i + 1]: ph = re.sub(r"\D", "", SR[i + 1])
    rooms.append({"addr": a, "region": region, "phone": ph}); i += 1
PROV = [("Hà Nội", r"Hà Nội"), ("Hải Phòng", r"Hải Phòng"), ("Huế", r"Huế"), ("Đà Nẵng", r"Đà Nẵng"), ("Nghệ An", r"Nghệ An"), ("Quảng Ngãi", r"Quảng Ngãi"), ("Gia Lai", r"Gia Lai"), ("Đắk Lắk", r"Đắk Lắk"), ("Khánh Hòa", r"Khánh Hòa"), ("Lâm Đồng", r"Lâm Đồng"), ("TP. Hồ Chí Minh", r"Hồ Chí Minh"), ("Vĩnh Long", r"Vĩnh Long"), ("Cần Thơ", r"Cần Thơ")]
fold = lambda s: re.sub(r"[^a-z0-9, ]", " ", __import__("unicodedata").normalize("NFD", s.replace("đ", "d").replace("Đ", "D")).encode("ascii", "ignore").decode().lower())
def norm(a):
    f = re.sub(r"\s+", " ", fold(a)); f = re.sub(r"quoc lo\s*", "ql", f); f = re.sub(r"\bql\s+", "ql", f); f = re.sub(r"\bkm so\s*|\bkm\s+", "km", f); f = re.sub(r"\bt1 a\b", "t1a", f); return f
def house(a):
    for seg in [x for x in norm(a).split(",") if x.strip()][:3]:
        for t in seg.split():
            if re.search(r"\d", t) and not re.match(r"^(ql|dt|tl|to|ap|khu)\d", t) and t not in ("1a", "13", "91b"): return t
    return None
def ward(a):
    m = re.search(r"(?:phuong|xa|p\.?)\s+([a-z]+ [a-z]+)", norm(a)); return m.group(1) if m else None
def same(a, b):
    x, y = seg0n(a), seg0n(b); return len(x) >= 4 and len(y) >= 4 and (x in norm(b) or y in norm(a))
def seg0n(a): f = norm(a).split(",")[0].strip(); return re.sub(r"^(so|duong|lo) ", "", f)
def relation(dt, kl):
    h1, h2 = house(dt), house(kl)
    if h1 and h1 == h2:
        W = lambda a: set(w for w in re.sub(r"\b(so|duong|pho|phuong|xa|thanh|tinh|ap|khu|thon|lo|to)\b", " ", norm(a)).replace(",", " ").split() if len(w) >= 3 and not re.search(r"\d", w))
        if len(W(dt) & W(kl)) >= 2: return "cùng địa chỉ"
    w1 = [x for x in re.findall(r"[a-z]+ [a-z]+", norm(dt).split(",")[-2] if norm(dt).count(",") >= 1 else "")]
    nd, nk = norm(dt), norm(kl)
    wards = [w for w in re.findall(r"(?:phuong|xa)\s+([a-z]+ [a-z]+)", nd)]
    if any(w in nk for w in wards) and ("ql1a" in nd and "ql1a" in nk): return "cùng phường, cùng QL1A (cần xác minh)"
    return None
NET = json.load(open("network.json"))
out, used = [], []
for r in rooms:
    prov = next((p for p, re_ in PROV if re.search(re_, r["addr"])), "")
    if not prov or not re.search(r"\d|Đường|QL|Quốc lộ|Lô|Plaza", r["addr"]) or len(r["addr"]) > 160: continue
    def smatch(x):
        pv = next((p for p, re_ in PROV if re.search(re_, x[1])), "")
        if pv != prov or x in used: return False
        h1, h2 = house(x[1]), house(r["addr"])
        return (h1 and h1 == h2) or (not h1 and not h2 and same(x[1], r["addr"]))
    sv = next((x for x in svc if smatch(x)), None)
    if sv: used.append(sv)
    parts = [x.strip() for x in r["addr"].split(",")]; name = sv[0] if sv else "Kim Long " + (parts[-2] if len(parts) >= 2 else prov)
    shared = None
    for d in NET["dealers"] + NET["stations"]:
        da = d.get("addr") or d.get("address") or ""
        rel = relation(da, r["addr"]) if d.get("province") == prov and da else None
        if rel: shared = (d.get("salesKey") or d["name"]) + " (" + rel + ")"; break
    rec = {"b": "kimlong", "name": name, "addr": r["addr"], "province": prov, "region": r["region"], "type": "Showroom + trạm dịch vụ" if sv else "Showroom", "svc": bool(sv),
           "phone": (sv[2] if sv else r["phone"]) or "", "src": "kimlong_web", "map": "https://www.google.com/maps/search/?api=1&query=" + urllib.parse.quote(name + ", " + r["addr"])}
    if shared: rec["sharedDT"] = shared
    loc = g.locate(r["addr"], prov) if prov else None
    if loc: rec["lat"], rec["lng"], rec["geo"] = loc
    out.append(rec)
json.dump(g.cache, open(g.CACHE_F, "w"), ensure_ascii=False)
cn = json.load(open("compnet.json"))
cn["dealers"] = [d for d in cn["dealers"] if d["b"] != "kimlong"] + out
cn["brands"]["kimlong"].update({"name": "Kim Long", "total": f"Kim Long Motor: {len(out)} showroom, {len(svc)} trạm dịch vụ ủy quyền (website chính thức 29/11/2026)", "totalN": len(out), "svc": f"{len(svc)} trạm dịch vụ; nhà máy và trạm tại Chân Mây, Huế", "src": ["Kim Long Motor: hệ thống showroom", "https://kimlongmotor.vn/danh-muc/he-thong-showroom"]})
cn["sources"]["kimlong_web"] = ["Kim Long Motor: hệ thống showroom, trạm dịch vụ (website chính thức)", "https://kimlongmotor.vn/danh-muc/he-thong-showroom"]
json.dump(cn, open("compnet.json", "w"), ensure_ascii=False, separators=(",", ":"))
print("showroom", len(out), "trạm DV", len(svc), "định vị", sum(1 for o in out if o.get("lat")), "trùng đại lý Đô Thành", [(o["name"], o["sharedDT"]) for o in out if o.get("sharedDT")])
for o in out[:0]: print(" -", o["province"], "|", o["name"], "|", o["type"], "|", o.get("geo", "chưa định vị"))
