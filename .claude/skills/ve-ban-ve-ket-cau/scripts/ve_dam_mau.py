#!/usr/bin/env python3
"""Vẽ mẫu bản vẽ thép dầm BTCT (headless, không cần AutoCAD) theo quy_chuan.json.

Sinh ra:
  - <ten>_NHAP.dxf: mặt cắt dọc + mặt cắt ngang 1-1 ở Model space (tỷ lệ 1/25), tờ A3 có khung tên
    và bảng thống kê thép ở Paper space.
  - <ten>_thong_ke_thep.csv: bảng thống kê để kiem_tra_ban_ve.py đối chiếu.

Nguyên tắc an toàn: chỉ ghi file NHÁP, không bao giờ ghi đè file đã có.
Mục đích: minh họa cách skill sinh bản vẽ đúng chuẩn; cấu kiện thật cần kỹ sư cung cấp số liệu thiết kế.

Dùng: python3 ve_dam_mau.py --ten D1 --b 220 --h 400 --nhip 4200 [--loi] [--thu-muc out/]
  --loi: cố ý chèn lỗi (chữ đè, layer sai, khối lượng sai) để thử kiem_tra_ban_ve.py
"""
import argparse
import csv
import json
import math
from pathlib import Path

import ezdxf
from ezdxf.enums import TextEntityAlignment

HERE = Path(__file__).resolve().parent
TL = 25  # tỷ lệ 1/25


def kg_m(d):
    return 0.00617 * d * d


def tao_layer(doc, qc):
    for ten, p in qc["layers"].items():
        if ten in doc.layers:
            continue
        if p["net"] not in doc.linetypes:
            doc.linetypes.add(p["net"], pattern=[0.0]) if p["net"] == "CONTINUOUS" else None
        doc.layers.add(ten, color=p["mau"], linetype=p["net"] if p["net"] in doc.linetypes else "CONTINUOUS",
                       lineweight=int(p["day_net"] * 100))


def chu(msp, text, x, y, h_in, layer="KC-CHU", he_so=TL, can="LEFT"):
    t = msp.add_text(text, height=h_in * he_so, dxfattribs={"layer": layer, "style": "KC-VN"})
    t.set_placement((x, y), align=TextEntityAlignment[can])
    return t


def khung_ten_block(doc):
    blk = doc.blocks.new("KHUNGTEN_A3")
    W, H = 420, 297
    blk.add_lwpolyline([(0, 0), (W, 0), (W, H), (0, H)], close=True, dxfattribs={"layer": "KHUNGTEN"})
    blk.add_lwpolyline([(20, 5), (W - 5, 5), (W - 5, H - 5), (20, H - 5)], close=True, dxfattribs={"layer": "KHUNGTEN"})
    x0, y0 = W - 5 - 180, 5
    blk.add_lwpolyline([(x0, y0), (x0 + 180, y0), (x0 + 180, y0 + 40), (x0, y0 + 40)], close=True,
                       dxfattribs={"layer": "KHUNGTEN"})
    o = [("TEN_CONG_TRINH", 4, 33, 3.5), ("TEN_BAN_VE", 4, 25, 3.5), ("SO_HIEU", 130, 25, 3.5),
         ("TY_LE", 130, 17, 2.5), ("NGAY", 130, 9, 2.5), ("THIET_KE", 4, 17, 2.5),
         ("KIEM_TRA", 4, 9, 2.5), ("CHU_TRI", 65, 9, 2.5)]
    for tag, dx, dy, h in o:
        blk.add_attdef(tag, (x0 + dx, y0 + dy), dxfattribs={"height": h, "layer": "KHUNGTEN", "style": "KC-VN"})
    return blk


def ve(ten, b, h, nhip, loi=False, thu_muc="."):
    qc = json.loads((HERE / "quy_chuan.json").read_text(encoding="utf-8"))
    out = Path(thu_muc) / f"{ten}_NHAP.dxf"
    if out.exists():
        raise SystemExit(f"Từ chối: {out} đã tồn tại. Skill không ghi đè — đổi tên hoặc để kỹ sư xử lý.")
    out.parent.mkdir(parents=True, exist_ok=True)

    doc = ezdxf.new("R2018", setup=True)
    doc.styles.add("KC-VN", font="arial.ttf")
    tao_layer(doc, qc)
    msp = doc.modelspace()
    a_bv, dd, dt, d_dai, s_dai, neo = 25, 18, 16, 8, 150, 200

    # --- Mặt cắt dọc --------------------------------------------------------
    gt = 220  # bề rộng gối
    msp.add_lwpolyline([(-gt, 0), (nhip + gt, 0), (nhip + gt, h), (-gt, h)], close=True, dxfattribs={"layer": "KC-BETONG"})
    for x in (-gt / 2, nhip + gt / 2):
        msp.add_line((x, -300), (x, h + 300), dxfattribs={"layer": "KC-TRUC", "linetype": "CENTER"})
    L1 = nhip + 2 * gt - 2 * a_bv
    msp.add_line((-gt + a_bv, a_bv + dd / 2), (nhip + gt - a_bv, a_bv + dd / 2), dxfattribs={"layer": "KC-THEP-CHU"})
    msp.add_line((-gt + a_bv, h - a_bv - dt / 2), (nhip + gt - a_bv, h - a_bv - dt / 2), dxfattribs={"layer": "KC-THEP-CHU"})
    n_dai = math.floor(nhip / s_dai) + 1
    for i in range(n_dai):
        x = i * s_dai
        msp.add_line((x, a_bv), (x, h - a_bv), dxfattribs={"layer": "KC-THEP-DAI"})
    chu(msp, f"2Φ{dd} (1)", nhip * 0.30, -260, 2.5, "KC-THEP-KYHIEU")
    chu(msp, f"2Φ{dt} (2)", nhip * 0.30, h + 120, 2.5, "KC-THEP-KYHIEU")
    chu(msp, f"Φ{d_dai}a{s_dai} (3)", nhip * 0.62, -260, 2.5, "KC-THEP-KYHIEU")
    if loi:
        chu(msp, "THÉP GIA CƯỜNG", nhip * 0.30 + 20, -250, 2.5, "KC-THEP-KYHIEU")  # chữ đè
        msp.add_line((0, -500), (nhip, -500), dxfattribs={"layer": "TAM"})  # layer ngoài chuẩn
    msp.add_aligned_dim(p1=(-gt / 2, -420), p2=(nhip + gt / 2, -420), distance=0,
                        override={"dimtxt": 2.5 * TL, "dimasz": 2.0 * TL, "dimtxsty": "KC-VN", "dimgap": 0.8 * TL, "dimdec": 0, "dimlfac": 1},
                        dxfattribs={"layer": "KC-KICHTHUOC"}).render()
    chu(msp, f"MẶT CẮT DỌC DẦM {ten}  TL 1/{TL}", nhip / 2, -800, 5.0, can="MIDDLE_CENTER")

    # --- Mặt cắt ngang 1-1 --------------------------------------------------
    ox = nhip + 1200
    msp.add_lwpolyline([(ox, 0), (ox + b, 0), (ox + b, h), (ox, h)], close=True, dxfattribs={"layer": "KC-BETONG"})
    c = a_bv + d_dai / 2
    msp.add_lwpolyline([(ox + c, c), (ox + b - c, c), (ox + b - c, h - c), (ox + c, h - c)], close=True,
                       dxfattribs={"layer": "KC-THEP-DAI"})
    for x in (ox + a_bv + d_dai + dd / 2, ox + b - a_bv - d_dai - dd / 2):
        msp.add_circle((x, a_bv + d_dai + dd / 2), dd / 2, dxfattribs={"layer": "KC-THEP-CHU"})
        msp.add_circle((x, h - a_bv - d_dai - dt / 2), dt / 2, dxfattribs={"layer": "KC-THEP-CHU"})
    chu(msp, "(1)", ox + b + 80, 40, 2.5, "KC-THEP-KYHIEU")
    chu(msp, "(2)", ox + b + 80, h - 80, 2.5, "KC-THEP-KYHIEU")
    chu(msp, "(3)", ox - 200, h / 2, 2.5, "KC-THEP-KYHIEU")
    chu(msp, "MẶT CẮT 1-1", ox + b / 2, -800, 5.0, can="MIDDLE_CENTER")

    # --- Thống kê thép ------------------------------------------------------
    L3 = 2 * ((b - 2 * a_bv) + (h - 2 * a_bv)) + 2 * 75
    thanh = [("1", dd, L1 + 2 * neo, 2), ("2", dt, L1 + 2 * neo, 2), ("3", d_dai, L3, n_dai)]
    rows = []
    for sh, d, L, n in thanh:
        kl = kg_m(d) * L / 1000 * n
        rows.append({"so_hieu": sh, "duong_kinh": d, "chieu_dai_mm": round(L), "so_luong": n,
                     "khoi_luong_kg": round(kl * (1.1 if loi and sh == "1" else 1), 2)})
    csv_out = Path(thu_muc) / f"{ten}_thong_ke_thep.csv"
    with open(csv_out, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    # --- Tờ A3 (Paper space) ------------------------------------------------
    doc.layouts.rename("Layout1", "A3-01")
    psp = doc.layout("A3-01")
    psp.page_setup(size=(420, 297), margins=(0, 0, 0, 0), units="mm")
    khung_ten_block(doc)
    kt = psp.add_blockref("KHUNGTEN_A3", (0, 0), dxfattribs={"layer": "KHUNGTEN"})
    kt.add_auto_attribs({"TEN_CONG_TRINH": "CÔNG TRÌNH MẪU", "TEN_BAN_VE": f"BỐ TRÍ THÉP DẦM {ten}",
                         "SO_HIEU": f"KC-{ten}-01", "TY_LE": f"1/{TL}", "NGAY": "16/11/2026",
                         "THIET_KE": "KuBen_QC (nháp)", "KIEM_TRA": "" if loi else "Chờ kỹ sư",
                         "CHU_TRI": "Chờ kỹ sư"})
    rong_mh = ox + b + 400 - (-gt - 200)
    psp.add_viewport(center=(160, 200), size=(270, 150),
                     view_center_point=((ox + b + 400 + (-gt - 200)) / 2, (h - 900) / 2 + 100),
                     view_height=150 * TL).dxf.layer = "DEFPOINTS"
    # bảng thống kê thép
    x0, y0, hh = 290, 220, 7
    cot = [("SH", 0), ("Φ (mm)", 14), ("Dài (mm)", 34), ("SL", 60), ("KL (kg)", 74)]
    for nhan, dx in cot:
        chu(psp, nhan, x0 + dx + 1, y0 + 2, 2.5, "KC-BANGTK", he_so=1)
    for i, r in enumerate(rows, 1):
        y = y0 - i * hh + 2
        for (k, dx) in zip(("so_hieu", "duong_kinh", "chieu_dai_mm", "so_luong", "khoi_luong_kg"), [c[1] for c in cot]):
            chu(psp, str(r[k]), x0 + dx + 1, y, 2.5, "KC-BANGTK", he_so=1)
    tong = sum(r["khoi_luong_kg"] for r in rows)
    chu(psp, f"TỔNG: {tong:.2f} kg", x0 + 1, y0 - (len(rows) + 1) * hh + 2, 2.5, "KC-BANGTK", he_so=1)
    chu(psp, "BẢNG THỐNG KÊ THÉP", x0 + 1, y0 + 12, 3.5, "KC-BANGTK", he_so=1)
    for i in range(len(rows) + 3):
        psp.add_line((x0, y0 + 7 - i * hh), (x0 + 95, y0 + 7 - i * hh), dxfattribs={"layer": "KC-BANGTK"})

    doc.saveas(out)
    return out, csv_out, tong


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ten", default="D1")
    ap.add_argument("--b", type=float, default=220)
    ap.add_argument("--h", type=float, default=400)
    ap.add_argument("--nhip", type=float, default=4200)
    ap.add_argument("--loi", action="store_true")
    ap.add_argument("--thu-muc", default=".")
    a = ap.parse_args()
    out, csv_out, tong = ve(a.ten, a.b, a.h, a.nhip, a.loi, a.thu_muc)
    print(f"Đã vẽ nháp: {out}\nThống kê thép: {csv_out} (tổng {tong:.2f} kg)")


if __name__ == "__main__":
    main()
