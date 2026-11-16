#!/usr/bin/env python3
"""Tự rà soát bản vẽ kết cấu (DXF) theo quy chuẩn vẽ của công ty.

Kiểm tra:
  1. Layer: đối tượng nằm trên layer ngoài quy chuẩn hoặc layer cấm (layer 0).
  2. Chữ: kiểu chữ sai, chiều cao chữ khi in không đúng chuẩn, chữ đè lên chữ.
  3. Ký hiệu thép: đường kính không hợp lệ, một số hiệu thanh có hai đường kính khác nhau.
  4. Bảng thống kê thép (CSV, tùy chọn): tính lại khối lượng, số hiệu có trên bản vẽ mà thiếu trong bảng
     (và ngược lại), tổng khối lượng so với bản gốc (--khoi-luong-goc).
  5. Khung tên: các trường bắt buộc phải có giá trị.

Dùng:
  python3 kiem_tra_ban_ve.py ban_ve.dxf --ty-le 25 [--bang-thep thong_ke.csv] [--khoi-luong-goc 812.4] [-o bao_cao.md]
Trả mã thoát 1 nếu có lỗi (để dùng trong quy trình tự động). Cần: pip install ezdxf
"""
import argparse
import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import ezdxf
from ezdxf import bbox

HERE = Path(__file__).resolve().parent
RE_THEP = re.compile(r"(?:(\d+)\s*)?(?:Φ|Ø|ø|φ|%%[cC])\s*(\d{1,2})(?:\s*a\s*(\d+))?(?:\s*\((\d+)\))?")


def kg_m(d_mm):
    """Trọng lượng đơn vị thép tròn (kg/m) = 0,00617 x d²."""
    return 0.00617 * d_mm * d_mm


def noi_dung_chu(e):
    if e.dxftype() == "MTEXT":
        return e.plain_text()
    return e.dxf.text


def kiem_tra(path, qc, ty_le, bang_thep=None, khoi_luong_goc=None):
    doc = ezdxf.readfile(path)
    loi, canh_bao, thong_tin = [], [], []
    layers_ok = set(qc["layers"]) | {"0"}
    cam = set(qc["layer_cam_ve"])

    # 1. Layer -------------------------------------------------------------
    sai_layer = defaultdict(int)
    tren_layer_cam = defaultdict(int)
    for layout in doc.layouts:
        for e in layout:
            if e.dxftype() == "VIEWPORT":
                continue
            ly = e.dxf.layer
            if ly not in layers_ok:
                sai_layer[ly] += 1
            elif ly in cam:
                tren_layer_cam[ly] += 1
    for ly, n in sai_layer.items():
        loi.append(f"Layer `{ly}` không có trong quy chuẩn ({n} đối tượng)")
    for ly, n in tren_layer_cam.items():
        loi.append(f"{n} đối tượng vẽ trên layer cấm `{ly}`")

    # 2. Chữ ---------------------------------------------------------------
    cao_ok = qc["chieu_cao_chu_in_mm"]
    kieu_ok = set(qc["kieu_chu_hop_le"])
    ho = qc["khoang_ho_chu_toi_thieu_mm_in"]
    chu_theo_layout = defaultdict(list)
    for layout in doc.layouts:
        he_so = ty_le if layout.is_modelspace else 1
        for e in layout.query("TEXT MTEXT"):
            noi_dung = noi_dung_chu(e).strip()
            if not noi_dung:
                continue
            style = e.dxf.style
            if style not in kieu_ok:
                loi.append(f"Kiểu chữ `{style}` không hợp lệ: \"{noi_dung[:30]}\"")
            h = (e.dxf.char_height if e.dxftype() == "MTEXT" else e.dxf.height) / he_so
            if not any(abs(h - c) < 0.05 for c in cao_ok):
                loi.append(f"Chiều cao chữ khi in {h:.2f} mm không thuộc {cao_ok}: \"{noi_dung[:30]}\" ({layout.name})")
            ext = bbox.extents([e], fast=True)
            if ext.has_data:
                chu_theo_layout[layout.name].append((noi_dung, ext, he_so))

    so_cap_de = 0
    for ten, ds in chu_theo_layout.items():
        for i in range(len(ds)):
            a_txt, a, he_so = ds[i]
            for b_txt, b, _ in ds[i + 1:]:
                g = ho * he_so  # khoảng hở tối thiểu quy về đơn vị bản vẽ
                if (a.extmin.x < b.extmax.x + g and b.extmin.x < a.extmax.x + g
                        and a.extmin.y < b.extmax.y + g and b.extmin.y < a.extmax.y + g):
                    so_cap_de += 1
                    loi.append(f"Chữ đè nhau ({ten}): \"{a_txt[:25]}\" ↔ \"{b_txt[:25]}\"")
    thong_tin.append(f"Đã kiểm tra {sum(len(v) for v in chu_theo_layout.values())} dòng chữ, {so_cap_de} cặp đè nhau")

    # 3. Ký hiệu thép ------------------------------------------------------
    dk_ok = set(qc["thep"]["duong_kinh_hop_le"])
    so_hieu = defaultdict(set)
    so_ghi_chu = 0
    for layout in doc.layouts:
        for e in layout.query("TEXT MTEXT"):
            for m in RE_THEP.finditer(noi_dung_chu(e)):
                so_ghi_chu += 1
                d = int(m.group(2))
                if d not in dk_ok:
                    loi.append(f"Đường kính thép Φ{d} không có trong danh mục cho phép: \"{m.group(0)}\"")
                if m.group(4):
                    so_hieu[m.group(4)].add(d)
    for sh, ds in so_hieu.items():
        if len(ds) > 1:
            loi.append(f"Thanh số hiệu ({sh}) ghi nhiều đường kính khác nhau: {sorted(ds)}")
    thong_tin.append(f"Đọc được {so_ghi_chu} ghi chú thép, {len(so_hieu)} số hiệu thanh")

    # 4. Bảng thống kê thép ------------------------------------------------
    tong = None
    if bang_thep:
        with open(bang_thep, encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
        tong = 0.0
        dung_sai = qc["dung_sai_khoi_luong_thep_pct"]
        trong_bang = set()
        for r in rows:
            sh, d = r["so_hieu"].strip(), int(r["duong_kinh"])
            trong_bang.add(sh)
            kl_tinh = kg_m(d) * float(r["chieu_dai_mm"]) / 1000 * float(r["so_luong"])
            tong += kl_tinh
            kl_ghi = float(r.get("khoi_luong_kg") or 0)
            if kl_ghi and abs(kl_ghi - kl_tinh) / kl_tinh * 100 > dung_sai:
                loi.append(f"Bảng thép: thanh ({sh}) ghi {kl_ghi:.2f} kg, tính lại {kl_tinh:.2f} kg")
            if sh in so_hieu and d not in so_hieu[sh]:
                loi.append(f"Thanh ({sh}): bảng ghi Φ{d}, bản vẽ ghi {sorted(so_hieu[sh])}")
        for sh in sorted(set(so_hieu) - trong_bang, key=lambda s: int(s)):
            loi.append(f"Thanh ({sh}) có trên bản vẽ nhưng thiếu trong bảng thống kê")
        for sh in sorted(trong_bang - set(so_hieu), key=lambda s: int(s) if s.isdigit() else 0):
            canh_bao.append(f"Thanh ({sh}) có trong bảng nhưng không thấy ghi chú trên bản vẽ")
        thong_tin.append(f"Tổng khối lượng thép tính lại: {tong:,.2f} kg")
        if khoi_luong_goc is not None:
            lech = (tong - khoi_luong_goc) / khoi_luong_goc * 100
            (loi if abs(lech) > dung_sai else thong_tin).append(
                f"Khối lượng thép so với bản gốc ({khoi_luong_goc:,.2f} kg): {lech:+.2f}%")

    # 5. Khung tên ---------------------------------------------------------
    can = qc["khung_ten_truong_bat_buoc"]
    khung = [e for lo in doc.layouts for e in lo.query("INSERT") if e.dxf.name.upper().startswith("KHUNGTEN")]
    if not khung:
        loi.append("Không tìm thấy khung tên (block tên bắt đầu bằng KHUNGTEN)")
    for k in khung:
        gia_tri = {a.dxf.tag.upper(): a.dxf.text.strip() for a in k.attribs}
        thieu = [t for t in can if not gia_tri.get(t)]
        if thieu:
            loi.append(f"Khung tên thiếu thông tin: {', '.join(thieu)}")
        tl = gia_tri.get("TY_LE", "")
        if tl and tl.replace("1/", "").replace("1:", "").isdigit():
            if int(tl.replace("1/", "").replace("1:", "")) not in qc["ty_le_hop_le"]:
                loi.append(f"Tỷ lệ {tl} trong khung tên không thuộc danh mục cho phép")
    return loi, canh_bao, thong_tin


def bao_cao(path, loi, canh_bao, thong_tin):
    L = [f"# Rà soát bản vẽ: {Path(path).name}", "",
         f"**Kết quả:** {'❌ CÓ LỖI — chưa được trình kỹ sư duyệt' if loi else '✅ ĐẠT — trình kỹ sư kiểm tra, quyết định'}",
         f"({len(loi)} lỗi, {len(canh_bao)} cảnh báo)", "", "## Thông tin"]
    L += [f"- {t}" for t in thong_tin]
    if loi:
        L += ["", "## Lỗi"] + [f"- {t}" for t in loi]
    if canh_bao:
        L += ["", "## Cảnh báo"] + [f"- {t}" for t in canh_bao]
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dxf")
    ap.add_argument("--ty-le", type=float, required=True, help="Mẫu số tỷ lệ của Model space, ví dụ 25 cho 1/25")
    ap.add_argument("--quy-chuan", default=HERE / "quy_chuan.json")
    ap.add_argument("--bang-thep", help="CSV: so_hieu,duong_kinh,chieu_dai_mm,so_luong,khoi_luong_kg")
    ap.add_argument("--khoi-luong-goc", type=float, help="Tổng khối lượng thép (kg) của bản gốc để đối chiếu")
    ap.add_argument("-o", "--output")
    a = ap.parse_args()
    qc = json.loads(Path(a.quy_chuan).read_text(encoding="utf-8"))
    loi, cb, tt = kiem_tra(a.dxf, qc, a.ty_le, a.bang_thep, a.khoi_luong_goc)
    md = bao_cao(a.dxf, loi, cb, tt)
    if a.output:
        Path(a.output).write_text(md, encoding="utf-8")
    print(md)
    sys.exit(1 if loi else 0)


if __name__ == "__main__":
    main()
