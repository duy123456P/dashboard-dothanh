# Cài kỹ năng vẽ bản vẽ kết cấu cho Claude Code

## Windows: 3 bước
1. Giải nén file zip ra một thư mục, ví dụ `D:\KuBen_QC`.
2. Mở thư mục `cai-dat`, **bấm đúp `cai_dat.bat`**.
   - Nếu máy báo chưa có Python: tải miễn phí ở https://www.python.org/downloads/. Lúc cài **nhớ tick "Add python.exe to PATH"**, rồi bấm đúp lại `cai_dat.bat`.
   - Nếu Windows hỏi "Windows protected your PC", bấm **More info → Run anyway**.
3. Thấy dòng **"XONG"** là cài xong. Mở Claude Code, gõ **`/ve-ban-ve-ket-cau`**.

## macOS
Mở Terminal tại thư mục đã giải nén, gõ: `bash cai-dat/cai_dat.sh`

## Trình cài đặt làm gì
- Chép skill vào `%USERPROFILE%\.claude\skills\ve-ban-ve-ket-cau`. Mọi dự án đều dùng được. Nếu đã có bản cũ, trình cài đặt chuyển bản cũ sang `.claude\skills-sao-luu`, không xóa.
- Cài 3 thư viện Python miễn phí: `ezdxf`, `matplotlib` và `imageio-ffmpeg` (dùng để xuất video 3D).
- Vẽ thử một hố ga rồi tự rà soát, để chắc chắn mọi thứ chạy được.

## Dùng thử
> Vẽ hố ga 1,2x1,2x1,5m, thành 200, thép Φ12a200 hai lớp, đáy Φ12a200

Claude trả về:
- file `_NHAP.dxf`;
- bảng thép CSV;
- ảnh tờ A3;
- ảnh 3D lồng thép;
- nếu Anh gõ thêm "dựng 3D và kiểm tra": video dựng 3D kèm bảng kiểm tra 12 tiêu chí;
- báo cáo rà soát.

Mở file DXF bằng **LibreCAD** (miễn phí: https://librecad.org) hoặc AutoCAD. Bản vẽ đạt thì gõ **"ĐỒNG Ý LƯU"**.

## Gỡ cài đặt
Xóa thư mục `%USERPROFILE%\.claude\skills\ve-ban-ve-ket-cau`.
