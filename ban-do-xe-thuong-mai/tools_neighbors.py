#!/usr/bin/env python3
"""Biên giới các nước láng giềng và nhãn địa danh cho vùng bản đồ mở rộng → neighbors.json.
Nguồn: Natural Earth 1:10m qua gói npm world-atlas@2.0.2 (countries-10m.json, phạm vi công cộng), giải mã bằng topojson-client.
Dùng: python3 tools_neighbors.py <sel.json (GeoJSON các nước đã giải mã)>
Cắt theo khung LNG0..LNG1, LAT0..LAT1, làm gọn 0,02 độ. Bỏ Việt Nam (đã có vn34.geojson) và các đối tượng tranh chấp trên Biển Đông
trong bộ dữ liệu (Spratly Is., Scarborough Reef); bản đồ giữ nhãn Hoàng Sa, Trường Sa của Việt Nam."""
import json, sys, os
from shapely.geometry import shape, box, mapping
os.chdir(os.path.dirname(os.path.abspath(__file__)))
B = (95.5, 4.5, 120.5, 27.5)
VI = {"China": "Trung Quốc", "Laos": "Lào", "Cambodia": "Campuchia", "Thailand": "Thái Lan", "Myanmar": "Myanmar", "Malaysia": "Malaysia", "Indonesia": "Indonesia",
      "India": "Ấn Độ", "Brunei": "Brunei", "Philippines": "Philippines", "Taiwan": "Đài Loan", "Hong Kong": "Hồng Kông", "Macao": "Ma Cao"}
fc = json.load(open(sys.argv[1])); out = []
for f in fc["features"]:
    n = f["properties"]["name"]
    if n not in VI: continue
    g = shape(f["geometry"]).buffer(0).intersection(box(*B)).simplify(0.02, preserve_topology=True)
    if g.is_empty: continue
    rings = []   # đường biên thật: bỏ các đoạn trùng mép khung cắt (không phải biên giới)
    polys = [p for p in (getattr(g, "geoms", None) or [g]) if p.geom_type == "Polygon" and p.area >= 0.002]
    if not polys: continue
    from shapely.geometry import MultiPolygon
    edge = MultiPolygon(polys).boundary.difference(box(*B).exterior.buffer(1e-4))
    for ln in (getattr(edge, "geoms", None) or [edge]):
        if ln.is_empty or ln.length < 0.02: continue
        rings.append([[round(x, 3), round(y, 3)] for x, y in ln.coords])
    if rings: out.append({"name": VI[n], "en": n, "rings": rings})
LABELS = [  # [tên, kinh độ, vĩ độ, loại]: c = nước, p = tỉnh/vùng, t = thành phố, s = biển
  ["Trung Quốc", 106.5, 25.6, "c"], ["Lào", 103.4, 19.2, "c"], ["Campuchia", 104.9, 12.7, "c"], ["Thái Lan", 100.9, 15.6, "c"], ["Myanmar (Miến Điện)", 97.3, 21.3, "c"],
  ["Malaysia", 101.9, 5.2, "c"], ["Philippines", 118.6, 10.3, "c"],
  ["Vân Nam", 101.6, 24.6, "p"], ["Quảng Tây", 108.6, 23.9, "p"], ["Quảng Đông", 113.4, 23.9, "p"], ["Hải Nam", 109.8, 19.2, "p"],
  ["Côn Minh", 102.71, 25.04, "t"], ["Nam Ninh", 108.32, 22.82, "t"], ["Quảng Châu", 113.26, 23.13, "t"], ["Thâm Quyến", 114.06, 22.55, "t"], ["Hồng Kông", 114.17, 22.32, "t"],
  ["Hải Khẩu", 110.33, 20.04, "t"], ["Viêng Chăn", 102.6, 17.97, "t"], ["Luông Pha Băng", 102.14, 19.89, "t"], ["Pắc Xế", 105.8, 15.12, "t"], ["Bangkok", 100.5, 13.75, "t"],
  ["Chiang Mai", 98.99, 18.79, "t"], ["Yangon", 96.16, 16.84, "t"], ["Nay Pyi Taw", 96.13, 19.75, "t"], ["Phnôm Pênh", 104.92, 11.56, "t"], ["Xiêm Riệp", 103.86, 13.36, "t"],
  ["Biển Đông", 113.6, 14.2, "s"], ["Vịnh Thái Lan", 101.8, 9.6, "s"], ["Vịnh Bắc Bộ", 107.9, 20.4, "s"], ["Biển Andaman", 96.6, 11.5, "s"]]
json.dump({"source": "Natural Earth 1:10m (world-atlas@2.0.2), phạm vi công cộng", "bbox": B, "countries": out, "labels": LABELS}, open("neighbors.json", "w"), ensure_ascii=False, separators=(",", ":"))
print(len(out), "nước", sum(len(c["rings"]) for c in out), "vòng", os.path.getsize("neighbors.json") // 1024, "KB")
