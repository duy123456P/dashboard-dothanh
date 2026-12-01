#!/usr/bin/env python3
"""Nạp danh sách xuất hóa đơn bán lẻ tháng 11/2026 (mỗi dòng một xe) → sales.json["t11"] và cộng dồn lũy kế vào network.json.
Dùng: python3 tools_sync_t11_retail.py <file.tsv>   (cột: STT, Miền, ID_DEALER, Đại lý, ĐVTT(ĐNHS), ĐVTT(BKS), Ngày HĐ bán lẻ (tháng/ngày/năm), Loại xe, Nhóm xe, Đời xe, Số khung, Số lượng)
Bán lẻ = ngày xuất hóa đơn bán lẻ (cùng căn cứ "Báo cáo thưởng 2026 (hóa đơn bán lẻ T1–T10)" của leCum).
Chỉ lưu số đếm tổng hợp (đại lý, model, nhóm, tuần); KHÔNG lưu số khung. Số khung chỉ dùng trong lúc chạy để kiểm tra:
trùng xe, model khớp tiền tố số khung (8 ký tự đầu, theo đa số cùng model), đời xe khớp ký tự năm (ký tự thứ 10: R 2024, S 2025, T 2026).
network.json: leCum giữ T1–T10 (so với khCum, TDBH cùng kỳ; leCumT10 lưu bản gốc), leT11 = bán lẻ T11, leCum11 = lũy kế T1–T11 (số mới nhất để hiển thị)."""
import sys, os, json, collections, datetime
F = os.path.abspath(sys.argv[1]); os.chdir(os.path.dirname(os.path.abspath(__file__)))
NAME = {"Ô tô Tây Nguyên": "Ô Tô Tây Nguyên"}
YC = {"R": 2024, "S": 2025, "T": 2026, "P": 2023}
rows = []
for ln in open(F, encoding="utf8"):
    c = [x.strip() for x in ln.rstrip("\n").split("\t")]
    if len(c) < 12 or not c[0].isdigit(): continue
    m, d, y = map(int, c[6].split("/"))
    rows.append({"stt": int(c[0]), "mien": c[1], "id": c[2], "dl": NAME.get(c[3], c[3]), "date": datetime.date(y, m, d), "model": c[7], "grp": c[8], "doi": int(c[9]), "vin": c[10].replace(" ", "").upper(), "n": int(float(c[11] or 1))})
assert rows, "không đọc được dòng nào"
checks = []
# 1) trùng số khung
dup = [v for v, k in collections.Counter(r["vin"] for r in rows).items() if k > 1]
checks.append(f"{len(rows)} dòng, {len(set(r['vin'] for r in rows))} số khung khác nhau" + (f"; TRÙNG {len(dup)} số khung" if dup else ", không trùng."))
# 2) model khớp tiền tố số khung (theo đa số)
pre = collections.defaultdict(collections.Counter)
for r in rows: pre[r["model"]][r["vin"][:8]] += 1
major = {m: c.most_common(1)[0][0] for m, c in pre.items() if c.most_common(1)[0][1] >= 2}
owner = {}
for m, p in major.items(): owner.setdefault(p, m)
mis = []
for r in rows:
    p = r["vin"][:8]
    if r["model"] in major and p != major[r["model"]]:
        mis.append((r, owner.get(p)))
for r, guess in mis:
    checks.append(f"STT {r['stt']} {r['dl']} ngày {r['date']:%d/%m}: ghi {r['model']} nhưng tiền tố số khung khác các xe {r['model']} còn lại" + (f" (giống {guess})" if guess else "") + ": kiểm tra lại model trên hóa đơn.")
# 3) đời xe khớp ký tự năm trong số khung
for r in rows:
    yc = YC.get(r["vin"][9:10])
    if yc and yc != r["doi"]: checks.append(f"STT {r['stt']} {r['dl']}: đời xe ghi {r['doi']} nhưng ký tự năm trong số khung là {yc}.")
tot = sum(r["n"] for r in rows)
wk = lambda d: "01–07/11" if d.day <= 7 else "08–14/11" if d.day <= 14 else "15–21/11" if d.day <= 21 else "22–30/11"
byG = collections.Counter(); byM = collections.Counter(); byW = collections.Counter(); byD = {}
for r in rows:
    g = "JP" if r["model"].startswith("JP") else r["grp"]; byG[g] += r["n"]; byM[r["model"]] += r["n"]; byW[wk(r["date"])] += r["n"]
    x = byD.setdefault(r["dl"], {"n": 0, "region": r["mien"], "models": collections.Counter(), "weeks": collections.Counter()}); x["n"] += r["n"]; x["models"][r["model"]] += r["n"]; x["weeks"][wk(r["date"])] += r["n"]
S = json.load(open("sales.json")); old = S.get("t11") or {}
# so với số tạm tính đến 21/11
if old.get("byDealer") and old.get("asOf") == "2026-11-21":
    diff = []
    for dl, x in byD.items():
        upto = sum(n for w, n in x["weeks"].items() if w != "22–30/11"); prev = (old["byDealer"].get(dl) or {}).get("n", 0)
        if upto != prev: diff.append(f"{dl} {prev}→{upto}")
    checks.append(f"So với số tạm tính đến 21/11 ({old.get('total')} xe): đến 21/11 danh sách mới có {sum(n for w, n in byW.items() if w != '22–30/11')} xe" + (f"; khác theo đại lý: {', '.join(diff)} (hóa đơn bổ sung hoặc điều chỉnh sau ngày chốt)." if diff else ", khớp từng đại lý."))
S["t11"] = {"asOf": max(r["date"] for r in rows).isoformat(), "full": True, "received": os.environ.get("RECEIVED", "2026-12-01T09:00:00+07:00"), "source": f"Danh sách xuất hóa đơn bán lẻ T11/2026 đủ tháng (anh Duy gửi 01/12/2026), {tot} xe; kiểm tra từng số khung (không lưu số khung)",
    "total": tot, "byGroup": dict(byG.most_common()), "byModel": dict(byM.most_common()),
    "byDealer": {k: {"n": v["n"], "region": v["region"], "models": dict(v["models"].most_common()), "weeks": dict(v["weeks"])} for k, v in sorted(byD.items(), key=lambda kv: -kv[1]["n"])},
    "byWeek": {w: byW.get(w, 0) for w in ["01–07/11", "08–14/11", "15–21/11", "22–30/11"]}, "checks": checks, "prevPartial": {"asOf": old.get("asOf"), "total": old.get("total")} if old.get("asOf") != "2026-11-30" else old.get("prevPartial")}
# tháng 11 vào số liệu từng đại lý theo tháng (chỉ bán lẻ theo hóa đơn; KH, bán sỉ, tồn T11 chưa có nên không ghi)
for d in S["dealers"]:
    x = byD.get(d["name"])
    if x is None: d["m"].pop("2026-11", None); continue
    mo = dict(x["models"]); g = collections.Counter("JP" if k.startswith("JP") else ("MISSU" if k in set(S.get("missu", [])) else "IZ") for k in mo for _ in range(mo[k]))
    d["m"]["2026-11"] = {"le": x["n"], "izLe": g.get("IZ", 0) + g.get("JP", 0), "msLe": g.get("MISSU", 0), "jpLe": g.get("JP", 0), "models": mo, "src": "hóa đơn bán lẻ T11 (đủ tháng)"}
missD = [k for k in byD if k not in {d["name"] for d in S["dealers"]}]
if missD: checks.append("Đại lý có bán T11 nhưng chưa có trong bảng doanh số theo tháng: " + ", ".join(missD) + ".")
_ind = 1 if open("sales.json", encoding="utf8").read(3).startswith("{\n") else None   # giữ định dạng tệp gốc
json.dump(S, open("sales.json", "w"), ensure_ascii=False, indent=_ind, separators=None if _ind else (",", ":"))
N = json.load(open("network.json")); seen = set(); cum = {"t10": 0, "t11": 0}
for d in N["dealers"]:
    k = d.get("salesKey")
    if d.get("leCum") is None and k not in byD: continue
    if "leCumT10" not in d: d["leCumT10"] = d.get("leCum") or 0
    d["leT11"] = byD.get(k, {}).get("n", 0); d["leCum"] = d["leCumT10"]; d["leCum11"] = d["leCumT10"] + d["leT11"]; seen.add(k)   # leCum giữ T1–T10 (so KH, TDBH cùng kỳ)
    d["leSrc"] = "Báo cáo thưởng 2026 (hóa đơn bán lẻ T1–T10) + danh sách hóa đơn bán lẻ T11/2026 (đủ tháng)"
    cum["t10"] += d["leCumT10"]; cum["t11"] += d["leT11"]
_ind = 1 if open("network.json", encoding="utf8").read(3).startswith("{\n") else None
json.dump(N, open("network.json", "w"), ensure_ascii=False, indent=_ind, separators=None if _ind else (",", ":"))
# T11 theo tỉnh (tỉnh của đại lý xuất hóa đơn) → provinces.json "leT11", để ô tổng và lọc theo vùng cộng đúng
byP = collections.Counter()
for d in N["dealers"]:
    if d.get("leT11"): byP[d["province"]] += d["leT11"]
P = json.load(open("provinces.json"))
for r in P: r["leT11"] = byP.get(r["name"], 0)
_ind = 1 if open("provinces.json", encoding="utf8").read(3).startswith("[\n") else None
json.dump(P, open("provinces.json", "w"), ensure_ascii=False, indent=_ind, separators=None if _ind else (",", ":"))
print("T11 theo tỉnh:", sum(byP.values()), dict(byP.most_common(6)))
miss = [k for k in byD if k not in seen]
print(f"T11: {tot} xe; nhóm {dict(byG)}; tuần {dict(byW)}"); print("lũy kế T1–T10", cum["t10"], "+ T11", cum["t11"], "= T1–T11", cum["t10"] + cum["t11"])
print("đại lý trong danh sách nhưng không có trên bản đồ:", miss or "không"); print("\n".join("  - " + c for c in checks))
