#!/usr/bin/env python3
"""Mở link Google Maps rút gọn (maps.app.goo.gl) mà hãng gắn cho từng đại lý: lấy trang địa điểm đích (tên, tọa độ, ftid).
Dùng: python3 tools_resolve_shortlinks.py [--online]
  --online: gọi maps.app.goo.gl (chỉ đọc chuyển hướng 302, 1 giây/link) cho link chưa có trong shortlinks_cache.json
Áp dụng vào compnet.json:
- tọa độ địa điểm Google mà hãng gắn nằm đúng tỉnh của đại lý → dùng làm vị trí (geo "tọa độ từ link Google Maps của hãng");
  trỏ sang tỉnh khác → giữ vị trí cũ, ghi linkNote để kiểm tra;
- link mở thẳng trang địa điểm (không qua chuyển hướng): /maps/place/<tên>/@lat,lng,17z/data=!4m2!3m1!1s<ftid>; giữ link rút gọn ở mapShort.
Chạy sau tools_sync_*, trước tools_gmaps_links.py và tools_shared_dealers.py."""
import json, re, os, sys, time, math, urllib.parse, urllib.request, importlib.util
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sp = importlib.util.spec_from_file_location("g", "tools_geocode_comp.py"); g = importlib.util.module_from_spec(sp); sp.loader.exec_module(g)
CF = "shortlinks_cache.json"; R = json.load(open(CF)) if os.path.exists(CF) else {}
ROWS = {r["name"]: r for r in json.load(open("provinces.json"))}
def owner(lat, lng):
    for nm, ps in g.polys.items():
        if any(g.pip(lng, lat, p[0]) for p in ps):
            if nm in ROWS: return nm
            for r, x in ROWS.items():
                if nm in x.get("merged", []): return r
    return None
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k): return None
def resolve(u):
    op = urllib.request.build_opener(NoRedirect)
    try: op.open(urllib.request.Request(u, method="GET"), timeout=20); return {"code": "200"}
    except urllib.error.HTTPError as e:
        dest = e.headers.get("Location", ""); m3 = re.search(r"!3d(-?[\d.]+)!4d(-?[\d.]+)", dest); ft = re.search(r"!1s(0x[0-9a-f]+:0x[0-9a-f]+)", dest); nm = re.search(r"/maps/place/([^/]+)/", dest); at = re.search(r"/@(-?[\d.]+),(-?[\d.]+)", dest)
        return {"code": str(e.code), "lat": float(m3.group(1)) if m3 else (float(at.group(1)) if at else None), "lng": float(m3.group(2)) if m3 else (float(at.group(2)) if at else None),
                "ftid": ft.group(1) if ft else None, "place": urllib.parse.unquote_plus(nm.group(1)) if nm else "", "kind": "place" if m3 else ("coords" if at else "other")}
cn = json.load(open("compnet.json")); st = {"link": 0, "hoạt động": 0, "dùng tọa độ hãng": 0, "trỏ sai tỉnh": 0, "lỗi": 0}
for d in cn["dealers"]:
    u = d.get("mapShort") or (d.get("map") if "maps.app.goo.gl" in d.get("map", "") else None)
    if not u: continue
    st["link"] += 1
    if u not in R and "--online" in sys.argv: R[u] = resolve(u); time.sleep(1)
    r = R.get(u)
    if not r or r.get("code") not in ("301", "302") or r.get("lat") is None: st["lỗi" if r else "link"] += 0 if not r else 1; continue
    st["hoạt động"] += 1; d["mapShort"] = u; d["gplace"] = r.get("place", "")
    o = owner(r["lat"], r["lng"])
    if o == d.get("province"):
        base = d["orig"] if "orig" in d else d
        base["lat"], base["lng"], base["geo"] = round(r["lat"], 6), round(r["lng"], 6), "tọa độ từ link Google Maps của hãng"; d.pop("linkNote", None); st["dùng tọa độ hãng"] += 1
    else:
        d["linkNote"] = "Link Google Maps của hãng trỏ tới %s (%s), khác tỉnh %s: cần kiểm tra" % (r.get("place") or "địa điểm khác", o or "ngoài ranh giới", d.get("province")); st["trỏ sai tỉnh"] += 1
    nm = urllib.parse.quote_plus(r.get("place") or d["name"])
    direct = "https://www.google.com/maps/place/%s/@%s,%s,17z" % (nm, r["lat"], r["lng"]) + ("/data=!4m2!3m1!1s" + r["ftid"] if r.get("ftid") else "")
    if "orig" in d: d["orig"]["map"] = direct
    d["map"] = direct
json.dump(R, open(CF, "w"), ensure_ascii=False, indent=0)
json.dump(cn, open("compnet.json", "w"), ensure_ascii=False, separators=(",", ":"))
print(st)
for d in cn["dealers"]:
    if d.get("linkNote"): print("  -", d["name"], "|", d["linkNote"])
