#!/usr/bin/env python3
"""Đối soát bán lẻ 2026 theo đại lý × tháng × model giữa các nguồn trong bản đồ → reconcile.json (chỉ số đếm tổng hợp).
Nguồn:
  TDBH  = Tổng hợp TDBH theo tháng (sales.json dealers[].m[].le), T1–T10
  HĐ    = Báo cáo thưởng 2026 theo hóa đơn bán lẻ (network.json leCumT10 = tổng năm; bonus2026.json points[].m = theo tháng, gom về đại lý cấp 1)
          T11 = danh sách hóa đơn bán lẻ đủ tháng (sales.json t11)
  ERP   = file giao dịch từng xe (tx.json, bán lẻ = ngày thanh toán 100%), theo tháng và model; T11 chỉ đến ngày chốt file
  CSI   = danh sách khách hàng theo số khung (sales.json csiDealerModel, năm 2026 đến ngày cập nhật)
Quy tắc báo lệch: |chênh| ≥ 3 xe hoặc ≥ 10% (khi tổng ≥ 10). Nguyên nhân đã biết lấy từ nhật ký báo cáo thưởng (bonus2026.json log)."""
import json, os, collections
os.chdir(os.path.dirname(os.path.abspath(__file__)))
S = json.load(open("sales.json")); N = json.load(open("network.json")); B = json.load(open("bonus2026.json")); T = json.load(open("tx.json"))
M10 = ["2026-%02d" % i for i in range(1, 11)]; M11 = M10 + ["2026-11"]
ALIAS = {"PHÚ MỸ HG": "ĐT Hậu Giang", "PHÚ MỸ HG-KG": "ĐT Kiên Giang", "Ô TÔ 19/5": "Ô Tô 19/5"}
up = lambda s: str(s).upper().strip()
names = [d["name"] for d in S["dealers"] if d["name"] != "ĐL Khác"]
names += [n for n in T["dealers"] if n not in names]   # đại lý có trong ERP nhưng ngoài bảng TDBH (TDBH gom vào "ĐL Khác")
csiName = lambda n: ALIAS.get(up(n)) or next((x for x in names if up(x) == up(n)), n)
MISSU = set(S.get("missu", []))
line = lambda m: "MISSU" if m in MISSU else "JP" if m.startswith("JP") else "IZ"
# TDBH
tdbh = {d["name"]: {m: (d["m"].get(m) or {}).get("le") for m in M10} for d in S["dealers"]}
# HĐ theo tháng (bonus points gom về c1), tổng năm theo network leCumT10
hdM = collections.defaultdict(lambda: [0] * 10); hdHas = set()
for p in B["points"]:
    c = p.get("c1")
    if c and p.get("m") and sum(x or 0 for x in p["m"]): hdHas.add(c); hdM[c] = [a + (b or 0) for a, b in zip(hdM[c], p["m"])]   # Miền Tây: chưa tách tháng (m toàn 0) → không có số tháng
hdTot = {d["salesKey"]: d.get("leCumT10", d.get("leCum")) for d in N["dealers"] if d.get("leCum") is not None}
# ERP theo tháng, model
erp = collections.defaultdict(lambda: collections.defaultdict(float)); erpM = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
C = T["cols"]
for r in T["tx"]:
    x = dict(zip(C, r))
    if not x["ym"].startswith("2026") or not x["le"]: continue
    dn = T["dealers"][x["dealer"]]; mo = T["models"][x["model"]]
    erp[dn][x["ym"]] += x["le"]; erpM[dn][x["ym"]][mo] += x["le"]
# CSI 2026 theo model
csi = collections.defaultdict(collections.Counter)
for y, d, m, n in S["csiDealerModel"]:
    if y == "2026": csi[csiName(d)][m] += n
t11 = S.get("t11", {}).get("byDealer", {})
LOG = B.get("log", [])
def known(dn):
    k = dn.replace("ĐT ", "").replace("Ô Tô ", "Ô tô ").lower()
    return [f"{a}: {c}" for a, b, c in LOG if k.split()[-1] in a.lower() or dn.lower() in a.lower()][:3]
def off(a, b, tot):
    if a is None or b is None: return False
    d = abs(a - b); return d >= 3 or (tot >= 10 and d / max(tot, 1) >= 0.10)
dealers = []; issues = []
for dn in names:
    rowM = []
    for i, m in enumerate(M11):
        t_ = tdbh.get(dn, {}).get(m) if m != "2026-11" else None
        h_ = (hdM[dn][i] if dn in hdHas and i < 10 else None) if m != "2026-11" else (t11.get(dn, {}).get("n", 0) if t11 else None)
        e_ = erp[dn].get(m, 0)
        rowM.append({"m": m, "tdbh": t_, "hd": h_, "erp": e_})
    tT = sum(x["tdbh"] or 0 for x in rowM[:10]); hT = hdTot.get(dn); eT = sum(x["erp"] for x in rowM[:10])
    hMsum = sum(x["hd"] or 0 for x in rowM[:10]) if dn in hdHas else None
    # model T1–T10: ERP vs CSI; T11: HĐ vs ERP (ERP T11 chỉ đến ngày chốt)
    em = collections.Counter(); [em.update(erpM[dn][m]) for m in M10]
    mods = sorted(set(em) | set(csi[dn]), key=lambda k: (line(k), -(em[k] + csi[dn][k])))
    mrows = [{"model": k, "line": line(k), "erp": em[k], "csi": csi[dn][k]} for k in mods]
    n11 = t11.get(dn, {}).get("models", {}); e11 = erpM[dn]["2026-11"]
    m11 = [{"model": k, "hd": n11.get(k, 0), "erp": e11.get(k, 0)} for k in sorted(set(n11) | set(e11))]
    d = {"name": dn, "region": next((x["region"] for x in S["dealers"] if x["name"] == dn), "ngoài TDBH (ĐL Khác)"), "months": rowM, "tot": {"tdbh": tT, "hd": hT, "hdMonths": hMsum, "erp": eT, "csi": sum(csi[dn].values())}, "models": mrows, "t11": m11, "known": known(dn)}
    dealers.append(d)
    # lệch tổng
    if hT is not None and off(tT, hT, tT): issues.append({"dl": dn, "kind": "Tổng T1–T10: TDBH ≠ hóa đơn", "a": tT, "b": hT, "d": hT - tT, "known": d["known"]})
    if off(tT, eT, tT): issues.append({"dl": dn, "kind": "Tổng T1–T10: TDBH ≠ ERP (TT 100%)", "a": tT, "b": eT, "d": eT - tT, "known": []})
    if hMsum is not None and hT is not None and hMsum != hT: issues.append({"dl": dn, "kind": "Hóa đơn: cộng các tháng ≠ tổng năm (xe chưa tách tháng)", "a": hMsum, "b": hT, "d": hT - hMsum, "known": d["known"]})
    for x in rowM[:10]:
        if x["hd"] is not None and off(x["tdbh"], x["hd"], x["tdbh"] or 0): issues.append({"dl": dn, "kind": f"Tháng {int(x['m'][5:])}: TDBH ≠ hóa đơn", "a": x["tdbh"], "b": x["hd"], "d": (x["hd"] or 0) - (x["tdbh"] or 0), "known": []})
    for r in mrows:
        if r["erp"] and r["csi"] and off(r["erp"], r["csi"], max(r["erp"], r["csi"])): issues.append({"dl": dn, "kind": f"Model {r['model']} T1–T10: ERP ≠ CSI", "a": r["erp"], "b": r["csi"], "d": r["csi"] - r["erp"], "known": []})
monthsTot = [{"m": m, "tdbh": sum((tdbh[n].get(m) or 0) for n in tdbh) if m != "2026-11" else None, "hd": (sum(hdM[c][i] for c in hdHas) if m != "2026-11" else S.get("t11", {}).get("total")), "erp": sum(erp[n].get(m, 0) for n in erp)} for i, m in enumerate(M11)]
modelTot = collections.defaultdict(lambda: {"erp10": 0, "csi": 0, "hd11": 0, "erp11": 0})
for d in dealers:
    for r in d["models"]: modelTot[r["model"]]["erp10"] += r["erp"]; modelTot[r["model"]]["csi"] += r["csi"]
    for r in d["t11"]: modelTot[r["model"]]["hd11"] += r["hd"]; modelTot[r["model"]]["erp11"] += r["erp"]
out = {"asOf": S.get("t11", {}).get("asOf"), "sources": {"tdbh": "Tổng hợp TDBH theo tháng (" + str(S.get("sourceUpdated", "")) + ")", "hd": B.get("source", "") + "; T11: " + S.get("t11", {}).get("source", ""),
       "erp": "File giao dịch từng xe " + T.get("source", "") + " chốt " + T.get("asOf", "") + " (bán lẻ = thanh toán 100%)", "csi": "Danh sách CSI theo số khung, 2026 đến ngày cập nhật"},
       "erpCut": T.get("asOf"), "hdNote": "Hóa đơn theo tháng chỉ có cho các đại lý Miền Bắc, Miền Nam trong chương trình thưởng (Miền Tây chưa tách tháng); tổng năm hóa đơn của đại lý ngoài chương trình = TDBH.", "hdMonthDealers": None,
       "monthsTot": monthsTot, "modelTot": [dict(model=k, line=line(k), **v) for k, v in sorted(modelTot.items(), key=lambda kv: (line(kv[0]), -kv[1]["erp10"]))],
       "dealers": dealers, "issues": sorted(issues, key=lambda x: -abs(x["d"] or 0)), "totals": {"tdbh": sum(m["tdbh"] or 0 for m in monthsTot[:10]), "hd": sum(v for v in hdTot.values() if v), "erp": sum(m["erp"] for m in monthsTot[:10]), "t11hd": S.get("t11", {}).get("total"), "t11erp": monthsTot[10]["erp"]}}
out["hdMonthDealers"] = sorted(hdHas)
json.dump(out, open("reconcile.json", "w"), ensure_ascii=False, separators=(",", ":"))
print("Tổng T1–T10: TDBH", out["totals"]["tdbh"], "| hóa đơn", out["totals"]["hd"], "| ERP", out["totals"]["erp"], "| T11 HĐ", out["totals"]["t11hd"], "ERP T11 (đến", T.get("asOf"), ")", out["totals"]["t11erp"])
print("Theo tháng:", [(m["m"][5:], m["tdbh"], m["hd"], m["erp"]) for m in monthsTot])
print(len(issues), "chênh lệch cần xử lý; lớn nhất:"); [print("  ", i["dl"], "|", i["kind"], "|", i["a"], "→", i["b"], "(", i["d"], ")") for i in out["issues"][:25]]
