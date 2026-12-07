#!/usr/bin/env python3
"""Dựng văn bản A4 chuẩn Đô Thành Auto: HTML (có @@LOGO@@) -> PDF + ảnh xem trước.

Cách dùng:
  python3 build.py nguon.html dau_ra.pdf [--trang 2] [--xem-truoc thu_muc]

- Thay @@LOGO@@ bằng logo DOTHANH (ke-hoach-2027/logo.png, cắt viền trắng, nhúng base64).
- In PDF bằng Playwright Chromium (A4, theo @page trong CSS).
- Báo số trang; nếu khác --trang thì thoát mã 1 để biết phải canh lại.
- Xuất ảnh pg-1.png, pg-2.png... (60 dpi) để tự kiểm tra bố cục trước khi gửi.
"""
import argparse, base64, io, os, subprocess, sys, tempfile
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
LOGO = os.path.join(ROOT, "ke-hoach-2027", "logo.png")

JS = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
const p=await b.newPage();await p.goto('file://'+process.argv[2]);
await p.pdf({path:process.argv[3],format:'A4',preferCSSPageSize:true,printBackground:true});
await b.close();})();"""


def logo_b64():
    im = Image.open(LOGO).convert("RGBA")
    im = im.crop(im.getbbox())
    w = 360
    im = im.resize((w, round(im.size[1] * w / im.size[0])), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    return base64.b64encode(buf.getvalue()).decode()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("--trang", type=int, default=0, help="số trang bắt buộc (0 = không kiểm)")
    ap.add_argument("--xem-truoc", default="", help="thư mục ghi ảnh xem trước")
    a = ap.parse_args()

    html = open(a.src, encoding="utf-8").read().replace("@@LOGO@@", logo_b64())
    tmp = tempfile.mkdtemp()
    page = os.path.join(tmp, "page.html")
    js = os.path.join(tmp, "pdf.js")
    open(page, "w", encoding="utf-8").write(html)
    open(js, "w").write(JS)
    subprocess.run(["node", js, page, os.path.abspath(a.out)], check=True)

    info = subprocess.run(["pdfinfo", a.out], capture_output=True, text=True).stdout
    pages = int([l for l in info.splitlines() if l.startswith("Pages:")][0].split()[1])
    print(f"Số trang: {pages}")
    if a.xem_truoc:
        os.makedirs(a.xem_truoc, exist_ok=True)
        subprocess.run(["pdftoppm", "-r", "60", "-png", a.out, os.path.join(a.xem_truoc, "pg")], check=True)
        print(f"Ảnh xem trước: {a.xem_truoc}/pg-*.png")
    if a.trang and pages != a.trang:
        print(f"LỖI: cần {a.trang} trang, đang {pages} trang -> canh lại", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
