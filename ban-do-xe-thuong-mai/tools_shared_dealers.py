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
CONFIRMED = {(k, b): "Anh Duy xác nhận 29/11/2026" for k, bs in {"XNK TM Ô Tô Vũ Hùng": ["jac", "foton", "isuzu", "kimlong"], "XKN Ô Tô Ninh Bình": ["tmt"], "ĐT Tiền Giang": ["thaco"], "Ô Tô Tây Nguyên - CN Khánh Hòa": ["thaco"]}.items() for b in bs}
# Đại lý cấp 1 của DAC chỉ kinh doanh sản phẩm Đô Thành: điểm hãng khác gần đó là đối thủ (chủ đầu tư khác), không gộp, không ghim
ONLY_DT = {"ĐT Đà Nẵng": "Anh Duy xác nhận 29/11/2026: ĐT Đà Nẵng là đại lý cấp 1 của DAC, chỉ kinh doanh sản phẩm Đô Thành; điểm này là đối thủ của chủ đầu tư khác"}
# Anh Duy xác nhận 29/11/2026: cùng tên doanh nghiệp, khác địa chỉ = chi nhánh của chính đại lý Đô Thành, kinh doanh cả thương hiệu đối thủ
BRANCH = {"TM Quốc Tú",  # anh Duy xác nhận: CĐT Quốc Tú kinh doanh cùng lúc nhiều thương hiệu
          "Ô Tô Hiền Nhung", "Dũng Lạc", "Hưng Vượng", "Ô Tô Quang Phát", "Ô Tô Hải Thành", "Hồng Vinh", "Hùng Tuyến", "Ô Tô Nhật Dương", "TM An Mạnh", "Ô Tô Khánh Chi", "Phước Lộc"}
# điểm mới xuất hiện sau ngày xác nhận, chưa được anh Duy xác nhận dù cùng hãng đã xác nhận: giữ "cần xác minh"
NOT_YET = set()
# Anh Duy xác nhận 29/11/2026: Ô tô Miền Nam (68 QL1A, An Phú Đông) thuộc đại lý Vũ Hùng = chi nhánh khác địa chỉ, giữ tọa độ chi nhánh
BRANCH_AT = {"68 ql1a an phu dong": "XNK TM Ô Tô Vũ Hùng"}
# Anh Duy xác nhận 29/11/2026: là đối thủ, không phải đại lý Đô Thành
RIVAL = {"Công ty TNHH Cơ khí Ô tô Phú Cường (Đồng Tháp)": "ĐT Tiền Giang",
         # anh Duy xác nhận 29/11/2026 (lần 2): là đối thủ của Đô Thành
         "CTCP Ô tô Đô Thành Long An (CS1)": "ĐT Long An", "CTCP Ô tô Đô Thành Long An (CS2 – Cai Lậy)": "ĐT Tiền Giang",
         "CTCP Nhân Lực – TP.HCM": "XNK TM Ô Tô Vũ Hùng", "Phú Mẫn Auto (Bình Dương & Q.12)": "XNK TM Ô Tô Vũ Hùng", "TQ Wuling Miền Nam": "XNK TM Ô Tô Vũ Hùng",
         "Phú Mẫn": "XNK TM Ô Tô Vũ Hùng",  # VM Motors Phú Mẫn, cùng doanh nghiệp Phú Mẫn 632 QL1A với Dongfeng
         "THACO AUTO Tải Bus - Hà Nội": "Auto Đông Nam - CN Chương Mỹ", "Thaco Truck Xưởng Giải Phóng": "Auto Đông Nam - CN Chương Mỹ", "Thaco Truck Xưởng Hà Đông": "Auto Đông Nam - CN Chương Mỹ",
         "Thaco Truck Xưởng Bắc Ninh": "Ô Tô Nhật Dương",
         "Đệ Nhất Sài Gòn": "XNK TM Ô Tô Vũ Hùng", "XNK Phân phối Ô tô Sài Gòn": "Vũ Hùng"}
# Danh sách hãng ghi rõ cơ sở là của chính Đô Thành (trạm dịch vụ Dongfeng tại Đô Thành Long An): gộp đúng đại lý, ghim vị trí
NAME_DT = {}  # anh Duy xác nhận: hai trạm Dongfeng mang tên Đô Thành Long An là đối thủ (xem RIVAL)
NAME_DT_NOTE = "Danh sách 8 hãng anh Duy gửi 29/11/2026: trạm dịch vụ 3S Dongfeng tại đại lý Đô Thành"
# so khớp nhầm (khác phường thực tế): không gộp
NO_MATCH = {"Hoàng Hiệp – TP.HCM"}  # 239 QL1A An Phú Tây, Bình Chánh ≠ An Phú Đông
BRANCH_REL = "chi nhánh đại lý Đô Thành, khác địa chỉ"
import unicodedata as _u
_fo = lambda x: _u.normalize("NFD", x.replace("đ", "d").replace("Đ", "D")).encode("ascii", "ignore").decode().lower()
PLACES = {_fo(n) for x in json.load(open("provinces.json")) for n in [x["name"].replace("TP. ", "")] + list(x.get("merged", []))} | {"phu my", "mien nam", "mien bac", "mien trung", "dong nam", "tay nguyen"}
NET = json.load(open("network.json")); C = json.load(open("compnet.json")); hits = []
for d in C["dealers"]:
    for k in ("sharedDT", "sharedKey", "sharedRel", "sharedName", "pinned", "sharedNote", "multi", "rivalNear", "rivalNote"): d.pop(k, None)
    if "orig" in d:  # tọa độ gốc trước khi ghim: khôi phục để chạy lại không lệch
        for k, v in d.pop("orig").items():
            if v is None: d.pop(k, None)
            else: d[k] = v
    if d["name"] in NO_MATCH: continue
    _t = next((x for x in NET["dealers"] if (x.get("salesKey") or x["name"]) == RIVAL.get(d["name"])), None)
    _g = (_t.get("gm") or [_t["lat"], _t["lng"]]) if _t else None
    if d["name"] in RIVAL and (d.get("lat") is None or km(d, {"lat": _g[0], "lng": _g[1]}) < 10):  # cùng tên ở nơi khác (xa trên 10 km) thì không áp
        d["rivalNear"] = RIVAL[d["name"]]; d["rivalNote"] = "Anh Duy xác nhận 29/11/2026: đối thủ, không thuộc đại lý Đô Thành"; hits.append(("đối thủ (anh Duy xác nhận)", d["rivalNear"], d["b"], d["name"])); continue
    if d["name"] in NAME_DT:
        o = next(x for x in NET["dealers"] if (x.get("salesKey") or x["name"]) == NAME_DT[d["name"]]); tk = NAME_DT[d["name"]]
        d.update({"sharedKey": tk, "sharedName": o["name"], "sharedRel": "cùng địa chỉ", "sharedNote": NAME_DT_NOTE, "multi": True, "orig": {k: d.get(k) for k in ("lat", "lng", "map", "geo")}})
        d["sharedDT"] = tk + " (cùng địa chỉ, " + NAME_DT_NOTE + ")"
        gg = o.get("gm") or [o["lat"], o["lng"]]; d["lat"], d["lng"] = round(gg[0], 6), round(gg[1], 6); d["geo"] = "ghim theo đại lý Đô Thành cùng địa chỉ"; d["pinned"] = True
        d["map"] = "https://www.google.com/maps/search/?api=1&query=%s,%s" % (d["lat"], d["lng"]); hits.append(("cùng địa chỉ", tk, d["b"], d["name"])); continue
    if not d.get("addr"):  # website hãng chỉ công bố tọa độ (Thaco Truck): so khoảng cách với đại lý Đô Thành
        if d.get("lat") is None: continue
        best = min(((km(d, {"lat": (o.get("gm") or [o["lat"]])[0], "lng": (o.get("gm") or [0, o["lng"]])[1]}), o) for o in NET["dealers"]), key=lambda x: x[0])
        dist, o = best; tk = o.get("salesKey") or o["name"]
        if tk in ONLY_DT and dist < 1.5:
            d["rivalNear"] = tk; d["rivalNote"] = ONLY_DT[tk]; hits.append(("đối thủ sát đại lý cấp 1", tk, d["b"], d["name"])); continue
        if (tk, d["b"]) in CONFIRMED and dist < 3:
            rel = "cùng địa chỉ"; d["sharedNote"] = CONFIRMED[(tk, d["b"])] + "; website hãng chỉ ghi tọa độ, cách %.1f km" % dist
        elif dist < 1: rel = "cách %.2f km, website hãng không ghi địa chỉ (cần xác minh)" % dist
        else: continue
        d["sharedKey"] = tk; d["sharedName"] = o["name"]; d["sharedRel"] = rel; d["sharedDT"] = tk + " (" + rel + (", " + d["sharedNote"] if d.get("sharedNote") else "") + ")"
        if rel == "cùng địa chỉ":
            d["multi"] = True; d["orig"] = {k: d.get(k) for k in ("lat", "lng", "map", "geo")}
            g = o.get("gm") or [o["lat"], o["lng"]]; d["lat"], d["lng"] = round(g[0], 6), round(g[1], 6); d["geo"] = "ghim theo đại lý Đô Thành cùng địa chỉ"; d["pinned"] = True
            d["map"] = "https://www.google.com/maps/search/?api=1&query=%s,%s" % (d["lat"], d["lng"])
        hits.append((rel, tk, d["b"], d["name"])); continue
    for o in NET["dealers"] + NET["stations"]:
        da = o.get("addr") or o.get("address") or ""
        rel = relation(da, d["addr"]) if o.get("province") == d.get("province") and da else None
        if not rel: continue
        t = o
        if o in NET["stations"]:
            near = [x for x in NET["dealers"] if km(x, o) < 3]
            if near: t = min(near, key=lambda x: km(x, o))
        tk = t.get("salesKey") or t["name"]
        if tk in ONLY_DT:
            d["rivalNear"] = tk; d["rivalNote"] = ONLY_DT[tk]; hits.append(("đối thủ sát đại lý cấp 1", tk, d["b"], d["name"])); break
        d["sharedKey"] = tk; d["sharedName"] = t["name"]
        ba = next((k for k in BRANCH_AT if k in _fo(d["addr"]).replace("quoc lo 1a", "ql1a").replace("ql 1a", "ql1a").replace(",", " ").replace("phuong ", "").replace("p. ", "").replace("  ", " ")), None)
        if ba and BRANCH_AT[ba] == d["sharedKey"]:
            d["sharedRel"] = BRANCH_REL; d["multi"] = True; d["sharedNote"] = "Anh Duy xác nhận 29/11/2026: Ô tô Miền Nam (68 QL1A) thuộc Vũ Hùng"
            d["sharedDT"] = d["sharedKey"] + " (" + BRANCH_REL + ", " + d["sharedNote"] + ")"; hits.append((BRANCH_REL, d["sharedKey"], d["b"], d["name"])); break
        if rel != "cùng địa chỉ" and (d["sharedKey"], d["b"]) in CONFIRMED and d["name"] not in NOT_YET: rel = "cùng địa chỉ"; d["sharedNote"] = CONFIRMED[(d["sharedKey"], d["b"])]
        d["sharedRel"] = rel; d["sharedDT"] = d["sharedKey"] + " (" + rel + (", " + d["sharedNote"] if d.get("sharedNote") else "") + ")"
        if rel == "cùng địa chỉ":
            d["multi"] = True; d["orig"] = {k: d.get(k) for k in ("lat", "lng", "map", "geo")}
            g = t.get("gm") or [t["lat"], t["lng"]]; d["lat"], d["lng"] = round(g[0], 6), round(g[1], 6); d["geo"] = "ghim theo đại lý Đô Thành cùng địa chỉ"; d["pinned"] = True
            if "maps.app.goo.gl" not in d.get("map", ""): d["map"] = "https://www.google.com/maps/search/?api=1&query=%s,%s" % (d["lat"], d["lng"])
        hits.append((rel, d["sharedKey"], d["b"], d["name"])); break
    if d.get("sharedKey") or d.get("rivalNear"): continue
    import unicodedata
    fo = lambda x: unicodedata.normalize("NFD", x.replace("đ", "d").replace("Đ", "D")).encode("ascii", "ignore").decode().lower()
    for o in NET["dealers"]:
        k = re.sub(r"^(dt|o to|tm|xnk tm o to|xnk tm|cty tnhh|cong ty)\s+", "", fo(o.get("salesKey") or o["name"])).strip()
        if (o.get("salesKey") or "").startswith("ĐT ") or k in PLACES: continue
        if len(k) >= 6 and re.search(r"\b" + re.escape(k) + r"\b", fo(d["name"])) and k not in ("mien nam", "mien bac", "mien trung", "dong nam", "tay nguyen"):
            d["sharedKey"] = o.get("salesKey") or o["name"]; d["sharedName"] = o["name"]; d["sharedRel"] = "cùng tên doanh nghiệp, khác địa chỉ (cần xác minh)"
            if d["sharedKey"] in BRANCH: d["sharedRel"] = BRANCH_REL; d["multi"] = True; d["sharedNote"] = "Anh Duy xác nhận 29/11/2026"
            d["sharedDT"] = d["sharedKey"] + " (" + d["sharedRel"] + (", " + d["sharedNote"] if d.get("sharedNote") else "") + ")"
            hits.append((d["sharedRel"], d["sharedKey"], d["b"], d["name"])); break
json.dump(C, open("compnet.json", "w"), ensure_ascii=False, separators=(",", ":"))
from collections import defaultdict
g = defaultdict(list)
for rel, k, b, n in hits: g[(rel, k)].append(b + ": " + n)
for (rel, k), v in sorted(g.items()): print(rel, "|", k, "|", v)
M = [d for d in C["dealers"] if d.get("multi")]
print(len([d for d in M if d["sharedRel"] == "cùng địa chỉ"]), "điểm cùng địa chỉ,", len([d for d in M if d["sharedRel"] == BRANCH_REL]), "điểm chi nhánh khác địa chỉ,", len({d["sharedKey"] for d in M}), "đại lý Đô Thành đa thương hiệu;", len([d for d in C["dealers"] if d.get("rivalNear")]), "điểm đối thủ đã xác nhận sát đại lý Đô Thành")
