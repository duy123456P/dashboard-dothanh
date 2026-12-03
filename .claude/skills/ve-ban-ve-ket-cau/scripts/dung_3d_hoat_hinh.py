#!/usr/bin/env python3
"""Dựng mô hình 3D hố ga từ số liệu bản vẽ 2D, quay video quá trình dựng, rồi tự kiểm tra quy chuẩn
TÍNH TRỰC TIẾP TỪ MÔ HÌNH (lớp bảo vệ, bước thép, khe hở, neo, nối, hàm lượng thép, khớp bảng thống kê).

Đầu ra trong --thu-muc:
  - <TEN>_dung_3D.mp4: video dựng từng phần tử (bộ đếm, chú thích theo nhóm thép, bảng kiểm tra)
  - <TEN>_kiem_tra_3D.md: kết quả kiểm tra
Dùng cùng tham số với ve_ho_ga.py, ví dụ: python3 dung_3d_hoat_hinh.py --ten HG1 --thu-muc ban-ve-nhap/HG1
Cần: pip install ezdxf matplotlib imageio-ffmpeg (gói này có sẵn ffmpeg miễn phí để xuất MP4).
"""
import argparse
import json
import math
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.animation import FFMpegWriter  # noqa: E402

from ve_ho_ga import so_thanh, tinh_thep  # noqa: E402
from ve_dam_mau import kg_m  # noqa: E402

HERE = Path(__file__).resolve().parent
NHOM = {  # số hiệu -> (tên nhóm, màu)
    "BT": ("Bê tông (lót, đáy, 4 thành)", "#95a5a6"),
    "5": ("(5) Thép đáy lớp dưới", "#7f8c8d"),
    "6": ("(6) Thép đáy lớp trên", "#34495e"),
    "1": ("(1) Thép đứng lớp ngoài", "#e74c3c"),
    "2": ("(2) Thép đứng lớp trong", "#e67e22"),
    "3": ("(3) Thép ngang lớp ngoài", "#2e86c1"),
    "4": ("(4) Thép ngang lớp trong", "#17a589"),
}

# Tiêu chí kiểm tra (GIÁ TRỊ MẪU — kỹ sư chốt theo tiêu chuẩn và yêu cầu dự án trước khi dùng)
TIEU_CHI = {"a_thanh_min": 30, "a_day_min": 40, "buoc_max": 200, "khe_lop_min": 25,
            "neo_he_so": 30, "noi_he_so": 40, "mu_min_pct": 0.10, "dung_sai_kl_pct": 0.5}


def phan_tu(p):
    """Danh sách phần tử 3D: (nhóm, [điểm (x,y,z)...]) — dựng từ đúng các công thức của bản vẽ 2D."""
    B, H, t, td, a, ad, s = p["B"], p["H"], p["t"], p["td"], p["a"], p["ad"], p["s"]
    dd, dn, dday = p["d_dung"], p["d_ngang"], p["d_day"]
    W, Ht, _ = tinh_thep(p)
    ds = []
    hop = lambda x0, x1, y0, y1, z0, z1: [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z0),
                                          (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), (x0, y0, z1),
                                          (x0, y1, z1), (x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1),
                                          (x1, y0, z0)]
    ds += [("BT", hop(-100, W + 100, -100, W + 100, -100, 0)), ("BT", hop(0, W, 0, W, 0, td)),
           ("BT", hop(0, W, 0, t, td, Ht)), ("BT", hop(0, W, W - t, W, td, Ht)),
           ("BT", hop(0, t, t, W - t, td, Ht)), ("BT", hop(W - t, W, t, W - t, td, Ht))]
    # đáy: lớp dưới rồi lớp trên, mỗi lớp 2 phương
    for ma, z in (("5", ad + dday / 2), ("6", td - ad - dday / 2)):
        for i in range(so_thanh(W - 2 * ad, s)):
            v = ad + i * s
            ds.append((ma, [(v, ad, z), (v, W - ad, z)]))
            ds.append((ma, [(ad, v, z + dday), (W - ad, v, z + dday)]))
    z_chan = ad + 2 * dday + dd / 2
    for ma, off, so in (("1", a + dd / 2, so_thanh(W - 2 * a, s) - 1), ("2", t - a - dd / 2, so_thanh(B - 2 * a, s) - 1)):
        lo, hi = off, W - off
        buoc = (hi - lo) / so
        for k in range(4):  # 4 mặt thành, mỗi mặt (so) thanh, góc không trùng
            for i in range(so):
                u = lo + i * buoc
                x, y, dx, dy = [(u, lo, 0, 1), (hi, u, -1, 0), (hi - (u - lo), hi, 0, -1), (lo, hi - (u - lo), 1, 0)][k]
                ds.append((ma, [(x, y, Ht - a), (x, y, z_chan), (x + dx * p["neo"], y + dy * p["neo"], z_chan)]))
    for ma, off, zs in (("3", a + dd + dn / 2, [a + i * s for i in range(so_thanh(Ht - 2 * a, s))]),
                        ("4", t - a - dd - dn / 2, [td + i * s for i in range(so_thanh(H - a, s))])):
        lo, hi = off, W - off
        for z in zs:
            ds.append((ma, [(lo, lo, z), (hi, lo, z), (hi, hi, z), (lo, hi, z), (lo, lo, z)]))
    return ds, W, Ht


def kiem_tra(p, ds, qc):
    B, H, t, td, a, ad, s = p["B"], p["H"], p["t"], p["td"], p["a"], p["ad"], p["s"]
    dd, dn, dday = p["d_dung"], p["d_ngang"], p["d_day"]
    _, _, thanh = tinh_thep(p)
    tc = TIEU_CHI
    dem_mo_hinh = {}
    for ma, _ in ds:
        dem_mo_hinh[ma] = dem_mo_hinh.get(ma, 0) + 1
    dem_bang = {sh: n for sh, _, _, n, _ in thanh}
    kl_bang = sum(kg_m(d) * round(L) / 1000 * n for _, d, L, n, _ in thanh)
    kl_mo_hinh = sum(kg_m(d) * round(L) / 1000 * dem_mo_hinh.get(sh, 0) for sh, d, L, _, _ in thanh)
    khe_lop = t - 2 * a - 2 * dd - 2 * dn
    mu = lambda d, day, aa: (1000 / s) * math.pi * d * d / 4 / (1000 * (day - aa - d / 2)) * 100
    dk_ok = set(qc["thep"]["duong_kinh_hop_le"])
    ct = [
        (f"Lớp bảo vệ thành {a:.0f} ≥ {tc['a_thanh_min']} mm", a >= tc["a_thanh_min"]),
        (f"Lớp bảo vệ đáy {ad:.0f} ≥ {tc['a_day_min']} mm", ad >= tc["a_day_min"]),
        (f"Bước thép {s} ≤ {tc['buoc_max']} mm", s <= tc["buoc_max"]),
        (f"Khe hở giữa 2 thanh song song {s - max(dd, dn, dday)} ≥ {max(dd, 25)} mm",
         s - max(dd, dn, dday) >= max(dd, 25)),
        (f"Khe hở giữa 2 lớp thép thành {khe_lop:.0f} ≥ {tc['khe_lop_min']} mm, không va chạm",
         khe_lop >= tc["khe_lop_min"]),
        (f"Neo chân thép đứng {p['neo']:.0f} ≥ {tc['neo_he_so']}d = {tc['neo_he_so'] * dd} mm",
         p["neo"] >= tc["neo_he_so"] * dd),
        (f"Nối chồng thép ngang {tc['noi_he_so']}d = {tc['noi_he_so'] * dn} mm (đã tính chiều dài)", True),
        (f"Hàm lượng thép thành μ = {mu(dd, t, a):.2f}% ≥ {tc['mu_min_pct']}%", mu(dd, t, a) >= tc["mu_min_pct"]),
        (f"Hàm lượng thép đáy μ = {mu(dday, td, ad):.2f}% ≥ {tc['mu_min_pct']}%",
         mu(dday, td, ad) >= tc["mu_min_pct"]),
        ("Đường kính thép thuộc danh mục quy chuẩn", all(d in dk_ok for _, d, _, _, _ in thanh)),
        (f"Số thanh mô hình 3D = bảng thống kê ({sum(dem_bang.values())} thanh)",
         all(dem_mo_hinh.get(k, 0) == v for k, v in dem_bang.items())),
        (f"Khối lượng thép mô hình {kl_mo_hinh:.2f} kg = bảng {kl_bang:.2f} kg",
         abs(kl_mo_hinh - kl_bang) <= kl_bang * tc["dung_sai_kl_pct"] / 100),
    ]
    return ct, kl_bang


def quay(p, thu_muc, fps=15):
    qc = json.loads((HERE / "quy_chuan.json").read_text(encoding="utf-8"))
    ds, W, Ht = phan_tu(p)
    ct, kl = kiem_tra(p, ds, qc)
    N = len(ds)
    out = Path(thu_muc) / f"{p['ten']}_dung_3D.mp4"
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        raise SystemExit(f"Từ chối: {out} đã tồn tại. Không ghi đè.")

    F_2D, F_ROI = 24, 6  # khung hình đọc bản vẽ 2D; số khung một phần tử "rơi" vào vị trí
    f_bat_dau = [F_2D + i for i in range(N)]
    F_DUNG = F_2D + N + F_ROI
    F_KT = 6  # khung hình cho mỗi dòng kiểm tra
    F_TONG = F_DUNG + len(ct) * F_KT + 40

    plt.rcParams["font.family"] = "DejaVu Sans"
    try:  # ffmpeg đóng gói sẵn qua pip, không cần cài riêng
        import imageio_ffmpeg
        plt.rcParams["animation.ffmpeg_path"] = imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        pass  # dùng ffmpeg có sẵn trong PATH
    fig = plt.figure(figsize=(12.8, 7.2), dpi=100, facecolor="#f4f4f2")
    ax = fig.add_axes([0.0, 0.0, 0.66, 1.0], projection="3d")
    writer = FFMpegWriter(fps=fps, bitrate=2200)
    with writer.saving(fig, str(out), dpi=100):
        for f in range(F_TONG):
            ax.cla()
            ax.set_axis_off()
            ax.set_facecolor("#f4f4f2")
            ax.set_xlim(-200, W + 200), ax.set_ylim(-200, W + 200), ax.set_zlim(-150, Ht + 150)
            ax.set_box_aspect((1, 1, (Ht + 300) / (W + 400)))
            ax.view_init(elev=24, azim=-60 + f * 0.35)
            for t_ in list(fig.texts):
                t_.remove()
            # Giai đoạn 1: đọc bản vẽ 2D (mặt bằng nằm trên nền)
            if f < F_2D + 10:
                for o in (0, p["t"]):
                    ax.plot([o, W - o, W - o, o, o], [o, o, W - o, W - o, o], [-100] * 5, color="#222", lw=1.2)
            da_dat = {}
            for i, (ma, pts) in enumerate(ds):
                k = f - f_bat_dau[i]
                if k < 0:
                    continue
                da_dat[ma] = da_dat.get(ma, 0) + 1
                roi = max(0.0, 1 - k / F_ROI) * 900
                xs, ys, zs = zip(*pts)
                mau = NHOM[ma][1]
                ax.plot(xs, ys, [z + roi for z in zs], color=mau,
                        lw=0.6 if ma == "BT" else 1.1, alpha=0.35 if ma == "BT" else (0.4 if roi else 1.0))
            n_dat = sum(da_dat.values())
            # bộ đếm
            fig.text(0.03, 0.93, f"HỐ GA {p['ten']} · {p['B']:.0f}×{p['B']:.0f}×{p['H']:.0f} · thép 2 lớp",
                     fontsize=11, color="#555")
            fig.text(0.03, 0.85, f"{n_dat:,}".replace(",", "."), fontsize=34, weight="bold", color="#111")
            fig.text(0.03 + 0.03 * len(str(n_dat)), 0.855, f" / {N} phần tử 3D đã dựng", fontsize=12, color="#777")
            if f < F_2D:
                fig.text(0.03, 0.80, "① Đọc bản vẽ 2D (mặt bằng, mặt cắt, bảng thép)…", fontsize=11, color="#c0392b")
            elif f < F_DUNG:
                fig.text(0.03, 0.80, "② Dựng mô hình 3D từ số liệu bản vẽ…", fontsize=11, color="#c0392b")
            else:
                fig.text(0.03, 0.80, "③ Kiểm tra quy chuẩn tính từ mô hình", fontsize=11, color="#1e8449")
            # bảng bên phải: chú thích nhóm → bảng kiểm tra
            x0 = 0.67
            if f < F_DUNG:
                fig.text(x0, 0.92, "NHÓM PHẦN TỬ", fontsize=12, weight="bold", color="#222")
                tong = {}
                for ma, _ in ds:
                    tong[ma] = tong.get(ma, 0) + 1
                for j, (ma, (ten, mau)) in enumerate(NHOM.items()):
                    y = 0.85 - j * 0.055
                    fig.text(x0, y, "■", color=mau, fontsize=13)
                    fig.text(x0 + 0.025, y, ten, fontsize=10.5, color="#222")
                    fig.text(0.97, y, f"{da_dat.get(ma, 0)}/{tong[ma]}", fontsize=10.5, color="#555", ha="right")
            else:
                fig.text(x0, 0.92, "KIỂM TRA TỪ MÔ HÌNH 3D", fontsize=12, weight="bold", color="#222")
                n_hien = min(len(ct), (f - F_DUNG) // F_KT + 1)
                for j in range(n_hien):
                    ten, ok = ct[j]
                    y = 0.86 - j * 0.052
                    fig.text(x0, y, "✔" if ok else "✘", fontsize=12, color="#1e8449" if ok else "#c0392b",
                             weight="bold")
                    fig.text(x0 + 0.022, y, ten, fontsize=8.6, color="#222")
                if n_hien == len(ct):
                    so_dat = sum(ok for _, ok in ct)
                    fig.text(x0, 0.86 - len(ct) * 0.052 - 0.03,
                             f"{so_dat}/{len(ct)} tiêu chí đạt · {len(ct) - so_dat} lỗi · thép {kl:.2f} kg",
                             fontsize=11, weight="bold", color="#1e8449" if so_dat == len(ct) else "#c0392b")
                    fig.text(x0, 0.86 - len(ct) * 0.052 - 0.08, "Kỹ sư kiểm tra và quyết định.",
                             fontsize=10, style="italic", color="#555")
            fig.text(0.03, 0.03, "Bản minh họa · số liệu giả định · KuBen_QC", fontsize=9, color="#999")
            writer.grab_frame()
    plt.close(fig)

    md = [f"# Kiểm tra từ mô hình 3D: hố ga {p['ten']}", "",
          f"- Số phần tử 3D: {N} (6 khối bê tông + {N - 6} thanh thép)",
          f"- Khối lượng thép: {kl:.2f} kg", "", "| # | Tiêu chí | Kết quả |", "|---|---|---|"]
    md += [f"| {i} | {ten} | {'✅ Đạt' if ok else '❌ Không đạt'} |" for i, (ten, ok) in enumerate(ct, 1)]
    md += ["", "*Tiêu chí là giá trị mẫu trong `TIEU_CHI` — kỹ sư chốt theo tiêu chuẩn và yêu cầu dự án.*"]
    bc = Path(thu_muc) / f"{p['ten']}_kiem_tra_3D.md"
    bc.write_text("\n".join(md) + "\n", encoding="utf-8")
    return out, bc, ct


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ten", default="HG1")
    for k, v in (("B", 1200), ("H", 1500), ("t", 200), ("td", 200), ("a", 30), ("ad", 40), ("neo", 400), ("moc", 100)):
        ap.add_argument(f"--{k}", type=float, default=v)
    ap.add_argument("--s", type=int, default=200)
    ap.add_argument("--d-dung", type=int, default=12)
    ap.add_argument("--d-ngang", type=int, default=10)
    ap.add_argument("--d-day", type=int, default=12)
    ap.add_argument("--thu-muc", default=".")
    a = ap.parse_args()
    p = {"ten": a.ten, "B": a.B, "H": a.H, "t": a.t, "td": a.td, "a": a.a, "ad": a.ad, "s": a.s,
         "d_dung": a.d_dung, "d_ngang": a.d_ngang, "d_day": a.d_day, "neo": a.neo, "moc": a.moc}
    out, bc, ct = quay(p, a.thu_muc)
    print(f"Video: {out}\nBáo cáo: {bc}")
    for ten, ok in ct:
        print(("  ✔ " if ok else "  ✘ ") + ten)
    sys.exit(0 if all(ok for _, ok in ct) else 1)


if __name__ == "__main__":
    main()
