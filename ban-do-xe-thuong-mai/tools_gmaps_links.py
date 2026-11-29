#!/usr/bin/env python3
"""Chuẩn hóa link Google Maps của điểm đối thủ để mở nhanh, đúng chỗ, mở thẳng ứng dụng Google Maps trên điện thoại.
Bỏ bản ghi trùng y hệt.
Dùng: python3 tools_gmaps_links.py   (chạy sau các tools_sync_*, trước tools_shared_dealers.py; chạy lại không đổi kết quả)
- Dạng chuẩn Maps URLs: https://www.google.com/maps/search/?api=1&query=...  (trình duyệt và ứng dụng đều hiểu)
- "maps?q=lat,lng" (cũ) → dạng chuẩn với tọa độ.
- Tọa độ chính xác (website hãng, ghim theo đại lý) mà link đang tìm theo chữ → link tọa độ: mở ngay đúng điểm, không qua tìm kiếm.
- Tọa độ chỉ đúng cấp phường/xã hoặc chưa có → giữ tìm theo "tên, địa chỉ" (Google tìm đúng cửa hàng), rút gọn, bỏ ký tự thừa.
- Link rút gọn maps.app.goo.gl của hãng: giữ nguyên (hãng tự gắn cho từng đại lý)."""
import json, re, os, urllib.parse, collections
os.chdir(os.path.dirname(os.path.abspath(__file__)))
B = "https://www.google.com/maps/search/?api=1&query="
PRECISE = ("tọa độ trên website hãng", "ghim theo đại lý Đô Thành cùng địa chỉ", "tọa độ từ link Google Maps của hãng")
cn = json.load(open("compnet.json")); st = collections.Counter()
def fix(d):
    u = d.get("map") or ""
    if "maps.app.goo.gl" in u: st["giữ link rút gọn của hãng"] += 1; return
    if d.get("mapShort") and "/maps/place/" in u: st["giữ link trang địa điểm của hãng (đã mở link rút gọn)"] += 1; return
    m = re.match(r"https://www\.google\.com/maps\?q=(-?[\d.]+),(-?[\d.]+)", u)
    if m: d["map"] = B + "%s,%s" % (m.group(1), m.group(2)); st["đổi maps?q= sang dạng chuẩn"] += 1; return
    if d.get("lat") is not None and (d.get("geo") in PRECISE or str(d.get("geo", "")).startswith("cùng địa chỉ với điểm")):
        new = B + "%s,%s" % (round(d["lat"], 6), round(d["lng"], 6))
        if u != new: d["map"] = new; st["chuyển sang link tọa độ (chính xác)"] += 1
        else: st["đã là link tọa độ"] += 1
        return
    if re.search(r"query=-?\d+\.\d+,-?\d+\.\d+", u): st["đã là link tọa độ"] += 1; return
    addr = re.split(r"\s+&\s+|;\s+", d.get("addr") or "")[0]
    q = re.sub(r"\s+", " ", ", ".join(x for x in [d.get("name", ""), addr, d.get("province", "")] if x)).strip(" ,")[:180]
    new = B + urllib.parse.quote(q)
    if u != new: d["map"] = new; st["chuẩn hóa link tìm theo tên, địa chỉ"] += 1
    else: st["link tìm theo tên, địa chỉ đã chuẩn"] += 1
# bản ghi trùng y hệt (website hãng đăng 2 lần, ví dụ FOTON Sài Gòn): giữ 1
_seen = set(); _out = []
for d in cn["dealers"]:
    k = (d["b"], d.get("name"), d.get("addr"), d.get("lat"), d.get("lng"))
    if k in _seen: st["bỏ bản ghi trùng y hệt"] += 1; continue
    _seen.add(k); _out.append(d)
cn["dealers"] = _out
for d in cn["dealers"] + cn.get("points", []): fix(d)
json.dump(cn, open("compnet.json", "w"), ensure_ascii=False, separators=(",", ":"))
print(dict(st))
