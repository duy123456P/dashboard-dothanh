#!/usr/bin/env python3
"""Phân tích phần vật liệu của gói thầu xây lắp.

Đầu vào (CSV, UTF-8):
  - BOQ gói thầu: stt, ma_cong_viec, hang_muc, don_vi, khoi_luong, don_gia_vl_du_toan
  - Định mức hao phí vật liệu: ma_cong_viec, ma_vl, hao_phi
  - Bảng giá vật liệu thị trường: ma_vl, ten_vat_lieu, don_vi, gia_thap, gia_tb, gia_cao,
    du_bao_tang_cuoi_nam_pct

Đầu ra: báo cáo Markdown gồm
  1. Tổng hợp nhu cầu vật liệu (bóc tách từ BOQ x định mức)
  2. So sánh đơn giá vật liệu trong dự toán gói thầu với giá thị trường (thấp/TB/cao)
  3. Kịch bản trượt giá theo dự báo + độ nhạy theo từng vật liệu
  4. Cờ rủi ro theo từng hạng mục

Chỉ dùng thư viện chuẩn.
Ví dụ: python3 phan_tich_goi_thau.py vi_du_boq.csv -o bao_cao_vi_du.md
"""
import argparse
import csv
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent


def doc_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def vnd(x):
    return f"{x:,.0f}".replace(",", ".")


def pct(x):
    return f"{x:+.1f}%"


def phan_tich(boq, dinh_muc, gia, nguong_rui_ro=5.0):
    dm = defaultdict(list)
    for r in dinh_muc:
        dm[r["ma_cong_viec"]].append((r["ma_vl"], float(r["hao_phi"])))
    bg = {r["ma_vl"]: r for r in gia}
    for r in bg.values():
        for k in ("gia_thap", "gia_tb", "gia_cao", "du_bao_tang_cuoi_nam_pct"):
            r[k] = float(r[k] or 0)

    hang_muc, nhu_cau, thieu = [], defaultdict(float), []
    for r in boq:
        kl = float(r["khoi_luong"])
        dg_dt = float(r["don_gia_vl_du_toan"] or 0)
        if r["ma_cong_viec"] not in dm:
            thieu.append(f"Thiếu định mức cho công việc `{r['ma_cong_viec']}` ({r['hang_muc']})")
            continue
        dg = {"thap": 0.0, "tb": 0.0, "cao": 0.0, "du_bao": 0.0}
        for ma_vl, hp in dm[r["ma_cong_viec"]]:
            if ma_vl not in bg:
                thieu.append(f"Thiếu giá vật liệu `{ma_vl}`")
                continue
            g = bg[ma_vl]
            nhu_cau[ma_vl] += hp * kl
            dg["thap"] += hp * g["gia_thap"]
            dg["tb"] += hp * g["gia_tb"]
            dg["cao"] += hp * g["gia_cao"]
            dg["du_bao"] += hp * g["gia_tb"] * (1 + g["du_bao_tang_cuoi_nam_pct"] / 100)
        lech = (dg["tb"] - dg_dt) / dg_dt * 100 if dg_dt else 0.0
        if dg_dt and dg_dt < dg["thap"]:
            co = "🔴 Dự toán thấp hơn cả giá thị trường thấp nhất"
        elif lech > nguong_rui_ro:
            co = "🟠 Dự toán thấp hơn giá TB thị trường"
        elif lech < -nguong_rui_ro:
            co = "🟢 Dự toán cao hơn giá TB (có dư địa)"
        else:
            co = "⚪ Sát giá thị trường"
        hang_muc.append({**r, "kl": kl, "dg_dt": dg_dt, "dg": dg, "lech": lech, "co": co})
    return hang_muc, nhu_cau, bg, thieu


def bao_cao(hang_muc, nhu_cau, bg, thieu, ten_goi_thau):
    L = [f"# Phân tích vật liệu gói thầu: {ten_goi_thau}", ""]
    tong = {k: sum(h["kl"] * h["dg"][k] for h in hang_muc) for k in ("thap", "tb", "cao", "du_bao")}
    tong_dt = sum(h["kl"] * h["dg_dt"] for h in hang_muc)

    L += ["## 1. Tổng quan chi phí vật liệu", "",
          "| Chỉ tiêu | Giá trị (đ) | So với dự toán |", "|---|---:|---:|",
          f"| Chi phí VL trong dự toán gói thầu | {vnd(tong_dt)} | — |"]
    for k, nhan in (("thap", "Theo giá thị trường thấp"), ("tb", "Theo giá thị trường TB"),
                    ("cao", "Theo giá thị trường cao"), ("du_bao", "Theo giá TB + dự báo tăng cuối năm")):
        L.append(f"| {nhan} | {vnd(tong[k])} | {pct((tong[k] - tong_dt) / tong_dt * 100) if tong_dt else '—'} |")
    thieu_hut = tong["du_bao"] - tong_dt
    L += ["", f"**Kết luận nhanh:** Nếu thi công theo giá TB + dự báo, phần vật liệu "
          + (f"**thiếu hụt {vnd(thieu_hut)} đ** so với dự toán." if thieu_hut > 0
             else f"còn dư {vnd(-thieu_hut)} đ so với dự toán."), ""]

    L += ["## 2. Nhu cầu vật liệu bóc tách từ BOQ", "",
          "| Vật liệu | Đơn vị | Khối lượng | Thành tiền giá TB (đ) | Tỷ trọng | +10% giá làm tăng (đ) |",
          "|---|---|---:|---:|---:|---:|"]
    tt = {m: q * bg[m]["gia_tb"] for m, q in nhu_cau.items()}
    tong_tt = sum(tt.values()) or 1
    for m in sorted(tt, key=tt.get, reverse=True):
        g = bg[m]
        L.append(f"| {g['ten_vat_lieu']} | {g['don_vi']} | {nhu_cau[m]:,.2f} | {vnd(tt[m])} | "
                 f"{tt[m] / tong_tt * 100:.1f}% | {vnd(tt[m] * 0.1)} |")
    L.append("")

    L += ["## 3. So sánh đơn giá vật liệu từng hạng mục", "",
          "| STT | Hạng mục | ĐV | KL | ĐG VL dự toán | ĐG VL thị trường (thấp / TB / cao) | Lệch TB | Đánh giá |",
          "|---|---|---|---:|---:|---|---:|---|"]
    for h in hang_muc:
        d = h["dg"]
        L.append(f"| {h['stt']} | {h['hang_muc']} | {h['don_vi']} | {h['kl']:,.0f} | {vnd(h['dg_dt'])} | "
                 f"{vnd(d['thap'])} / {vnd(d['tb'])} / {vnd(d['cao'])} | {pct(h['lech'])} | {h['co']} |")
    L.append("")

    L += ["## 4. Khuyến nghị", ""]
    do = [h for h in hang_muc if h["co"].startswith(("🔴", "🟠"))]
    if do:
        L.append("- Các hạng mục có đơn giá VL dự toán thấp hơn thị trường — cần đưa vào kiến nghị làm rõ HSMT "
                 "hoặc tính bù trong giá dự thầu: " + ", ".join(f"**{h['hang_muc']}**" for h in do) + ".")
    top = sorted(tt, key=tt.get, reverse=True)[:3]
    L.append("- Vật liệu chi phối chi phí (ưu tiên chốt giá/hợp đồng nguyên tắc với NCC): "
             + ", ".join(bg[m]["ten_vat_lieu"] for m in top) + ".")
    L.append("- Nếu hợp đồng **trọn gói**: cộng dự phòng trượt giá ít nhất bằng mức chênh kịch bản dự báo; "
             "nếu **điều chỉnh giá**: kiểm tra công thức và chỉ số giá áp dụng trong dự thảo hợp đồng.")
    L.append("- Đối chiếu lại toàn bộ đơn giá với Công bố giá VLXD của Sở Xây dựng tỉnh nơi xây dựng công trình.")
    if thieu:
        L += ["", "### Cảnh báo dữ liệu", ""] + [f"- {t}" for t in thieu]
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("boq", help="CSV BOQ gói thầu")
    ap.add_argument("--dinh-muc", default=HERE / "dinh_muc_vat_lieu.csv")
    ap.add_argument("--gia", default=HERE / "gia_vat_lieu_11_2026.csv")
    ap.add_argument("--ten", default="(ví dụ minh họa)")
    ap.add_argument("--nguong", type=float, default=5.0, help="Ngưỡng lệch %% để gắn cờ (mặc định 5)")
    ap.add_argument("-o", "--output", help="File Markdown đầu ra (mặc định in ra màn hình)")
    a = ap.parse_args()
    kq = phan_tich(doc_csv(a.boq), doc_csv(a.dinh_muc), doc_csv(a.gia), a.nguong)
    md = bao_cao(*kq, a.ten)
    if a.output:
        Path(a.output).write_text(md, encoding="utf-8")
        print(f"Đã ghi {a.output}")
    else:
        print(md)


if __name__ == "__main__":
    main()
