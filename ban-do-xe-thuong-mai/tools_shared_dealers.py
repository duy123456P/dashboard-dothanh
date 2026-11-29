#!/usr/bin/env python3
"""Đánh dấu điểm bán đối thủ trùng địa chỉ (hoặc cùng phường, cùng QL1A) với đại lý, trạm Đô Thành: dấu hiệu đại lý đa thương hiệu.
Dùng chung hàm so khớp của tools_sync_kimlong.py. Ghi trường sharedDT vào compnet.json."""
import json, re, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
src = open("tools_sync_kimlong.py", encoding="utf8").read(); src = src[src.index("fold = lambda"):src.index("NET = json.load")]
ns = {"re": re}; exec(src, ns); relation = ns["relation"]
NET = json.load(open("network.json")); C = json.load(open("compnet.json")); hits = []
for d in C["dealers"]:
    if d["b"] == "kimlong": continue
    d.pop("sharedDT", None)
    for o in NET["dealers"] + NET["stations"]:
        da = o.get("addr") or o.get("address") or ""
        rel = relation(da, d.get("addr", "")) if o.get("province") == d.get("province") and da and d.get("addr") else None
        if rel: d["sharedDT"] = (o.get("salesKey") or o["name"]) + " (" + rel + ")"; hits.append((d["b"], d["name"], d["sharedDT"])); break
json.dump(C, open("compnet.json", "w"), ensure_ascii=False, separators=(",", ":"))
for h in hits: print(h)
print(len(hits))
