#!/usr/bin/env python3
"""Vẽ hố ga BTCT dạng hộp vuông (thành 2 lớp thép, đáy 2 lớp thép) theo quy_chuan.json.

Sinh ra trong --thu-muc:
  - <TEN>_NHAP.dxf: mặt bằng, mặt cắt 1-1, khai triển thép thành (Model 1/25)
    và tờ A3 có khung tên, bảng thống kê thép, ghi chú (Paper space)
  - <TEN>_thong_ke_thep.csv
  - <TEN>_long_thep_3D.png: hình 3D lồng thép dựng từ cùng dữ liệu thanh

Mọi tham số có giá trị mặc định là GIẢ ĐỊNH MINH HỌA. Bản thi công phải thay bằng số liệu tính toán
của kỹ sư. Chỉ ghi file nháp, không ghi đè file đã có.

Ví dụ: python3 ve_ho_ga.py --ten HG1 --B 1200 --H 1500 --thu-muc ban-ve-nhap/HG1
"""
import argparse
import csv
import math
from pathlib import Path

import ezdxf
from ezdxf import bbox

from ve_dam_mau import TL, chu, kg_m, khung_ten_block, tao_layer

import json

HERE = Path(__file__).resolve().parent


def so_thanh(dai, buoc):
    return math.floor(dai / buoc) + 1


def kt(msp, p1, p2, dist):
    msp.add_aligned_dim(p1=p1, p2=p2, distance=dist,
                        override={"dimtxt": 2.5 * TL, "dimasz": 2.0 * TL, "dimtxsty": "KC-VN",
                                  "dimgap": 0.8 * TL, "dimdec": 0, "dimlfac": 1, "dimexo": 1.0 * TL,
                                  "dimexe": 1.0 * TL},
                        dxfattribs={"layer": "KC-KICHTHUOC"}).render()


def tinh_thep(p):
    B, H, t, td, a, ad, s = p["B"], p["H"], p["t"], p["td"], p["a"], p["ad"], p["s"]
    dd, dn, dday = p["d_dung"], p["d_ngang"], p["d_day"]
    W, Ht, neo, moc = B + 2 * t, H + td, p["neo"], p["moc"]
    L_dung = Ht - a - ad - dday + neo
    canh_ngoai = W - 2 * (a + dd)
    canh_trong = B + 2 * (a + dd)
    L_day = W - 2 * ad + 2 * moc
    return W, Ht, [
        # (số hiệu, Φ, chiều dài 1 thanh mm, số lượng, mô tả)
        ("1", dd, L_dung, 4 * (so_thanh(W - 2 * a, s) - 1), "Thép đứng thành - lớp ngoài"),
        ("2", dd, L_dung, 4 * (so_thanh(B - 2 * a, s) - 1), "Thép đứng thành - lớp trong"),
        ("3", dn, 4 * canh_ngoai + 40 * dn, so_thanh(Ht - 2 * a, s), "Thép ngang thành - lớp ngoài"),
        ("4", dn, 4 * canh_trong + 40 * dn, so_thanh(H - a, s), "Thép ngang thành - lớp trong"),
        ("5", dday, L_day, 2 * so_thanh(W - 2 * ad, s), "Thép đáy - lớp dưới, 2 phương"),
        ("6", dday, L_day, 2 * so_thanh(W - 2 * ad, s), "Thép đáy - lớp trên, 2 phương"),
    ]


def ve(p, thu_muc):
    qc = json.loads((HERE / "quy_chuan.json").read_text(encoding="utf-8"))
    ten = p["ten"]
    out = Path(thu_muc) / f"{ten}_NHAP.dxf"
    if out.exists():
        raise SystemExit(f"Từ chối: {out} đã tồn tại. Không ghi đè — đổi tên hoặc để kỹ sư xử lý.")
    out.parent.mkdir(parents=True, exist_ok=True)
    B, H, t, td, a, ad, s = p["B"], p["H"], p["t"], p["td"], p["a"], p["ad"], p["s"]
    dd, dn, dday, neo, moc = p["d_dung"], p["d_ngang"], p["d_day"], p["neo"], p["moc"]
    W, Ht, thanh = tinh_thep(p)

    doc = ezdxf.new("R2018", setup=True)
    doc.styles.add("KC-VN", font="arial.ttf")
    tao_layer(doc, qc)
    msp = doc.modelspace()
    L = lambda ly: {"layer": ly}

    # ===== 1. MẶT BẰNG =====================================================
    msp.add_lwpolyline([(0, 0), (W, 0), (W, W), (0, W)], close=True, dxfattribs=L("KC-BETONG"))
    msp.add_lwpolyline([(t, t), (W - t, t), (W - t, W - t), (t, W - t)], close=True, dxfattribs=L("KC-BETONG"))
    msp.add_lwpolyline([(-100, -100), (W + 100, -100), (W + 100, W + 100), (-100, W + 100)], close=True,
                       dxfattribs={"layer": "KC-BETONG-KHUAT", "linetype": "HIDDEN", "ltscale": 10})
    for x1, x2, xt in ((-350, -120, -330), (W + 120, W + 350, W + 200)):  # ký hiệu mặt cắt 1-1
        msp.add_line((x1, W / 2), (x2, W / 2), dxfattribs=L("KC-MATCAT"))
        xm = (x1 + x2) / 2
        msp.add_line((xm, W / 2), (xm, W / 2 - 150), dxfattribs=L("KC-MATCAT"))
        chu(msp, "1", xt, W / 2 + 60, 3.5, "KC-MATCAT")
    kt(msp, (0, 0), (t, 0), -250)
    kt(msp, (t, 0), (W - t, 0), -250)
    kt(msp, (W - t, 0), (W, 0), -250)
    kt(msp, (0, 0), (W, 0), -450)
    kt(msp, (0, W), (0, 0), -650)
    chu(msp, "MẶT BẰNG HỐ GA  TL 1/25", W / 2, -850, 5.0, can="MIDDLE_CENTER")

    # ===== 2. MẶT CẮT 1-1 ===================================================
    ox = W + 1500
    msp.add_lwpolyline([(ox, 0), (ox + W, 0), (ox + W, Ht), (ox + W - t, Ht), (ox + W - t, td),
                        (ox + t, td), (ox + t, Ht), (ox, Ht)], close=True, dxfattribs=L("KC-BETONG"))
    msp.add_lwpolyline([(ox - 100, -100), (ox + W + 100, -100), (ox + W + 100, 0), (ox - 100, 0)], close=True,
                       dxfattribs=L("KC-BETONG"))
    hatch = msp.add_hatch(dxfattribs=L("KC-HATCH"))
    hatch.set_pattern_fill("AR-CONC", scale=1.0)
    hatch.paths.add_polyline_path([(ox - 100, -100), (ox + W + 100, -100), (ox + W + 100, 0), (ox - 100, 0)])
    y_day_duoi, y_day_tren = ad + dday / 2, td - ad - dday / 2
    for mat, huong in ((0, 1), (W, -1)):  # thành trái (huong=1 vào trong), thành phải
        x_ng = ox + mat + huong * (a + dd / 2)
        x_tr = ox + mat + huong * (t - a - dd / 2)
        for x, ma in ((x_ng, "1"), (x_tr, "2")):
            msp.add_lwpolyline([(x, Ht - a), (x, y_day_duoi + dday), (x + huong * neo, y_day_duoi + dday)],
                               dxfattribs=L("KC-THEP-CHU"))
        for y in [a + i * s for i in range(so_thanh(Ht - 2 * a, s))]:  # thép ngang lớp ngoài (chấm)
            msp.add_circle((x_ng + huong * (dd / 2 + dn / 2), y), dn / 2, dxfattribs=L("KC-THEP-DAI"))
        for y in [td + i * s for i in range(so_thanh(H - a, s))]:  # lớp trong
            msp.add_circle((x_tr - huong * (dd / 2 + dn / 2), y), dn / 2, dxfattribs=L("KC-THEP-DAI"))
    for y, h in ((y_day_duoi, 1), (y_day_tren, -1)):  # thép đáy 2 lớp, có móc
        msp.add_lwpolyline([(ox + ad, y + h * moc), (ox + ad, y), (ox + W - ad, y), (ox + W - ad, y + h * moc)],
                           dxfattribs=L("KC-THEP-CHU"))
        for i in range(so_thanh(W - 2 * ad, s)):
            msp.add_circle((ox + ad + i * s, y + h * dday), dday / 2, dxfattribs=L("KC-THEP-CHU"))
    # ghi chú thép + đường dẫn
    xl = ox + W + 250
    ghi = [("1", dd, Ht - 150, (ox + W - a - dd / 2, Ht - 150)),
           ("2", dd, Ht - 450, (ox + W - t + a + dd / 2, Ht - 450)),
           ("3", dn, Ht - 750, (ox + W - a - dd - dn / 2, a + 4 * s)),
           ("4", dn, Ht - 1050, (ox + W - t + a + dd + dn / 2, td + 2 * s)),
           ("6", dday, 420, (ox + W - ad - 200, y_day_tren)),
           ("5", dday, 120, (ox + W - ad - 200, y_day_duoi))]
    for ma, d, yt, (xb, yb) in ghi:
        chu(msp, f"Φ{d}a{s} ({ma})", xl + 50, yt - 30, 2.5, "KC-THEP-KYHIEU")
        msp.add_lwpolyline([(xl + 40, yt), (xl, yt), (xb, yb)], dxfattribs=L("KC-THEP-KYHIEU"))
    kt(msp, (ox, 0), (ox + W, 0), -400)
    kt(msp, (ox, Ht), (ox, td), -300)
    kt(msp, (ox, td), (ox, 0), -300)
    kt(msp, (ox, 0), (ox, -100), -300)
    kt(msp, (ox, Ht), (ox, -100), -600)
    chu(msp, "MẶT CẮT 1-1  TL 1/25", ox + W / 2, -850, 5.0, can="MIDDLE_CENTER")

    # ===== 3. KHAI TRIỂN THÉP THÀNH (1 mặt điển hình) =========================
    oy = -Ht - 1500
    msp.add_lwpolyline([(0, oy), (W, oy), (W, oy + Ht), (0, oy + Ht)], close=True, dxfattribs=L("KC-BETONG"))
    msp.add_line((0, oy + td), (W, oy + td), dxfattribs={"layer": "KC-BETONG-KHUAT", "linetype": "HIDDEN",
                                                        "ltscale": 10})
    for i in range(so_thanh(W - 2 * a, s)):
        x = a + i * s
        msp.add_line((x, oy + a), (x, oy + Ht - a), dxfattribs=L("KC-THEP-CHU"))
    for i in range(so_thanh(Ht - 2 * a, s)):
        y = oy + a + i * s
        msp.add_line((a, y), (W - a, y), dxfattribs=L("KC-THEP-DAI"))
    kt(msp, (0, oy), (W, oy), -250)
    kt(msp, (0, oy + Ht), (0, oy), -300)
    chu(msp, f"LỚP NGOÀI: Φ{dd}a{s} (1) + Φ{dn}a{s} (3)", W + 150, oy + Ht - 250, 2.5, "KC-THEP-KYHIEU")
    chu(msp, f"LỚP TRONG: Φ{dd}a{s} (2) + Φ{dn}a{s} (4)", W + 150, oy + Ht - 500, 2.5, "KC-THEP-KYHIEU")
    chu(msp, "Bố trí 4 mặt thành giống nhau", W + 150, oy + Ht - 750, 2.5)
    chu(msp, "KHAI TRIỂN THÉP THÀNH  TL 1/25", W / 2 + 900, oy - 650, 5.0, can="MIDDLE_CENTER")

    # ===== Thống kê thép =====================================================
    rows = [{"so_hieu": sh, "duong_kinh": d, "chieu_dai_mm": round(Lt), "so_luong": n,
             "khoi_luong_kg": round(kg_m(d) * round(Lt) / 1000 * n, 2), "mo_ta": mt} for sh, d, Lt, n, mt in thanh]
    csv_out = Path(thu_muc) / f"{ten}_thong_ke_thep.csv"
    with open(csv_out, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    tong = sum(r["khoi_luong_kg"] for r in rows)

    # ===== Tờ A3 ============================================================
    doc.layouts.rename("Layout1", "A3-01")
    psp = doc.layout("A3-01")
    psp.page_setup(size=(420, 297), margins=(0, 0, 0, 0), units="mm")
    khung_ten_block(doc)
    kt_ = psp.add_blockref("KHUNGTEN_A3", (0, 0), dxfattribs={"layer": "KHUNGTEN"})
    kt_.add_auto_attribs({"TEN_CONG_TRINH": "MINH HỌA - KHÔNG DÙNG THI CÔNG",
                          "TEN_BAN_VE": f"HỐ GA {ten} {B:.0f}x{B:.0f}x{H:.0f} - BỐ TRÍ THÉP",
                          "SO_HIEU": f"KC-{ten}-01", "TY_LE": f"1/{TL}", "NGAY": "16/11/2026",
                          "THIET_KE": "KuBen_QC (nháp)", "KIEM_TRA": "Chờ kỹ sư", "CHU_TRI": "Chờ kỹ sư"})
    ext = bbox.extents(msp, fast=True)
    rong, cao = (ext.size.x + 300) / TL, (ext.size.y + 300) / TL
    psp.add_viewport(center=(25 + rong / 2, 50 + cao / 2), size=(rong, cao),
                     view_center_point=(ext.center.x, ext.center.y), view_height=cao * TL).dxf.layer = "DEFPOINTS"
    # bảng thép
    x0, y0, hh = 300, 272, 6
    cot = [("SH", 0), ("Φ", 9), ("Dài (mm)", 19), ("SL", 41), ("KL (kg)", 53)]
    chu(psp, "BẢNG THỐNG KÊ THÉP", x0 + 1, y0 + 10, 3.5, "KC-BANGTK", he_so=1)
    for nhan, dx in cot:
        chu(psp, nhan, x0 + dx + 1, y0 + 1.5, 2.5, "KC-BANGTK", he_so=1)
    for i, r in enumerate(rows, 1):
        y = y0 - i * hh + 1.5
        for k, (_, dx) in zip(("so_hieu", "duong_kinh", "chieu_dai_mm", "so_luong", "khoi_luong_kg"), cot):
            chu(psp, str(r[k]), x0 + dx + 1, y, 2.5, "KC-BANGTK", he_so=1)
    chu(psp, f"TỔNG: {tong:.2f} kg", x0 + 1, y0 - (len(rows) + 1) * hh + 1.5, 2.5, "KC-BANGTK", he_so=1)
    for i in range(len(rows) + 3):
        psp.add_line((x0, y0 + 6 - i * hh), (x0 + 70, y0 + 6 - i * hh), dxfattribs={"layer": "KC-BANGTK"})
    # ghi chú
    gc = ["GHI CHÚ:",
          "1. BẢN MINH HỌA - SỐ LIỆU GIẢ ĐỊNH, KHÔNG DÙNG THI CÔNG.",
          f"2. Bê tông hố ga {p['mac_bt']}; bê tông lót đá 4x6 M100 dày 100.",
          "3. Thép Φ≤10: CB240-T; Φ>10: CB400-V.",
          f"4. Lớp bảo vệ: thành {a:.0f}, đáy {ad:.0f}. Nối thép ngang 40d, so le.",
          "5. Kích thước tính bằng mm. Nắp hố ga xem bản vẽ riêng."]
    for i, dong in enumerate(gc):
        chu(psp, dong, 300, 190 - i * 6, 2.5, "KC-CHU", he_so=1)
    doc.saveas(out)

    png = ve_3d(p, W, Ht, Path(thu_muc) / f"{ten}_long_thep_3D.png")
    return out, csv_out, png, tong


def ve_3d(p, W, Ht, path):
    """Hình 3D lồng thép (xem trước) dựng từ cùng thông số; bản chính thức dựng bằng FreeCAD."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    B, H, t, td, a, ad, s = p["B"], p["H"], p["t"], p["td"], p["a"], p["ad"], p["s"]
    fig = plt.figure(figsize=(8, 8))
    ax = fig.add_subplot(projection="3d")
    for off, mau, n_canh in ((a, "#c0392b", W - 2 * a), (t - a, "#e67e22", B + 2 * a)):  # 2 lớp
        lo, hi = off, W - off
        z0 = ad + 2 * p["d_day"] if off == a else td
        for i in range(so_thanh(n_canh, s)):  # thép đứng 4 mặt
            v = lo + min(i * s, hi - lo)
            for x, y in ((v, lo), (v, hi), (lo, v), (hi, v)):
                ax.plot([x, x], [y, y], [z0, Ht - a], color=mau, lw=0.6)
        zs = [a + i * s for i in range(so_thanh(Ht - 2 * a, s))] if off == a else \
             [td + i * s for i in range(so_thanh(H - a, s))]
        for z in zs:  # thép ngang dạng vòng kín
            ax.plot([lo, hi, hi, lo, lo], [lo, lo, hi, hi, lo], [z] * 5, color="#2e86c1", lw=0.6)
    for z in (ad, td - ad):  # lưới đáy 2 lớp
        for i in range(so_thanh(W - 2 * ad, s)):
            v = ad + i * s
            ax.plot([v, v], [ad, W - ad], [z, z], color="#7f8c8d", lw=0.6)
            ax.plot([ad, W - ad], [v, v], [z, z], color="#7f8c8d", lw=0.6)
    ax.set_box_aspect((W, W, Ht))
    ax.view_init(elev=22, azim=-58)
    ax.set_axis_off()
    ax.set_title(f"LỒNG THÉP 3D HỐ GA {p['ten']} (minh họa)\nđỏ: lớp ngoài · cam: lớp trong · xanh: thép ngang · xám: đáy")
    fig.savefig(path, dpi=130, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ten", default="HG1")
    ap.add_argument("--B", type=float, default=1200, help="Kích thước lòng (mm)")
    ap.add_argument("--H", type=float, default=1500, help="Chiều sâu lòng từ mặt đáy (mm)")
    ap.add_argument("--t", type=float, default=200, help="Chiều dày thành (giả định)")
    ap.add_argument("--td", type=float, default=200, help="Chiều dày đáy (giả định)")
    ap.add_argument("--a", type=float, default=30, help="Lớp bảo vệ thành")
    ap.add_argument("--ad", type=float, default=40, help="Lớp bảo vệ đáy")
    ap.add_argument("--s", type=int, default=200, help="Bước thép")
    ap.add_argument("--d-dung", type=int, default=12)
    ap.add_argument("--d-ngang", type=int, default=10)
    ap.add_argument("--d-day", type=int, default=12)
    ap.add_argument("--neo", type=float, default=300, help="Đoạn neo chân thép đứng vào đáy")
    ap.add_argument("--moc", type=float, default=100, help="Móc thép đáy")
    ap.add_argument("--mac-bt", default="B22,5 (M300)")
    ap.add_argument("--thu-muc", default=".")
    a = ap.parse_args()
    p = {"ten": a.ten, "B": a.B, "H": a.H, "t": a.t, "td": a.td, "a": a.a, "ad": a.ad, "s": a.s,
         "d_dung": a.d_dung, "d_ngang": a.d_ngang, "d_day": a.d_day, "neo": a.neo, "moc": a.moc,
         "mac_bt": a.mac_bt}
    out, csv_out, png, tong = ve(p, a.thu_muc)
    print(f"Đã vẽ nháp: {out}\nThống kê thép: {csv_out} (tổng {tong:.2f} kg)\nLồng thép 3D: {png}")


if __name__ == "__main__":
    main()
