#!/usr/bin/env python3
"""Điểm bán đối thủ cùng địa chỉ với đại lý, trạm Đô Thành = đại lý Đô Thành kinh doanh nhiều thương hiệu.
- "cùng địa chỉ": ghim điểm đối thủ đúng tọa độ đại lý Đô Thành (trạm trong 3 km quy về đại lý), ghi sharedKey để gom nhóm.
- "cùng phường, cùng QL1A": chỉ ghi chú, giữ tọa độ, cần xác minh.
Chạy sau tools_sync_kimlong.py. Ghi compnet.json."""
import json, re, os, math
os.chdir(os.path.dirname(os.path.abspath(__file__)))
src = open("tools_sync_kimlong.py", encoding="utf8").read(); src = src[src.index("fold = lambda"):src.index("NET = json.load")]
ns = {"re": re}; exec(src, ns); relation = ns["relation"]
km = lambda a, b: math.hypot((a["lng"] - b["lng"]) * 111 * math.cos(a["lat"] * math.pi / 180), (a["lat"] - b["lat"]) * 111)
# Anh Duy xác nhận 29/11/2026: các điểm "cùng phường, cùng QL1A" sau đây đúng là cùng một đại lý Đô Thành kinh doanh nhiều hãng
CONFIRMED = {k: "Anh Duy xác nhận 29/11/2026" for k in ["ĐT Đà Nẵng", "XNK TM Ô Tô Vũ Hùng", "XKN Ô Tô Ninh Bình", "ĐT Tiền Giang", "Ô Tô Tây Nguyên - CN Khánh Hòa"]}
NET = json.load(open("network.json")); C = json.load(open("compnet.json")); hits = []
for d in C["dealers"]:
    for k in ("sharedDT", "sharedKey", "sharedRel", "sharedName", "pinned", "sharedNote"): d.pop(k, None)
    if not d.get("addr"): continue
    for o in NET["dealers"] + NET["stations"]:
        da = o.get("addr") or o.get("address") or ""
        rel = relation(da, d["addr"]) if o.get("province") == d.get("province") and da else None
        if not rel: continue
        t = o
        if o in NET["stations"]:
            near = [x for x in NET["dealers"] if km(x, o) < 3]
            if near: t = min(near, key=lambda x: km(x, o))
        d["sharedKey"] = t.get("salesKey") or t["name"]; d["sharedName"] = t["name"]
        if rel != "cùng địa chỉ" and d["sharedKey"] in CONFIRMED: rel = "cùng địa chỉ"; d["sharedNote"] = CONFIRMED[d["sharedKey"]]
        d["sharedRel"] = rel; d["sharedDT"] = d["sharedKey"] + " (" + rel + (", " + d["sharedNote"] if d.get("sharedNote") else "") + ")"
        if rel == "cùng địa chỉ":
            g = t.get("gm") or [t["lat"], t["lng"]]; d["lat"], d["lng"] = round(g[0], 6), round(g[1], 6); d["geo"] = "ghim theo đại lý Đô Thành cùng địa chỉ"; d["pinned"] = True
        hits.append((rel, d["sharedKey"], d["b"], d["name"])); break
json.dump(C, open("compnet.json", "w"), ensure_ascii=False, separators=(",", ":"))
from collections import defaultdict
g = defaultdict(list)
for rel, k, b, n in hits: g[(rel, k)].append(b + ": " + n)
for (rel, k), v in sorted(g.items()): print(rel, "|", k, "|", v)
print(len([h for h in hits if h[0] == "cùng địa chỉ"]), "điểm cùng địa chỉ,", len({h[1] for h in hits if h[0] == "cùng địa chỉ"}), "đại lý Đô Thành đa thương hiệu")
