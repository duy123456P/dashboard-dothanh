---
name: ve-ban-ve-ket-cau
description: Vẽ bộ bản vẽ kết cấu BTCT (hố ga, bể, dầm, cột, móng, sàn) theo quy chuẩn vẽ của công ty, ưu tiên công cụ miễn phí mã nguồn mở (ezdxf, LibreCAD, FreeCAD, Blender/IfcOpenShell qua MCP), dùng AutoCAD/Revit chỉ khi công ty đã có bản quyền, rồi tự rà soát (chữ đè, layer, ký hiệu thép, khung tên, khối lượng thép) trước khi trình kỹ sư duyệt. Dùng khi Anh yêu cầu vẽ, dựng lại, bổ sung hoặc kiểm tra bản vẽ kết cấu, bảng thống kê thép, khai triển thép, mặt cắt, hình 3D lồng thép, dàn tờ A3/A1.
---

# Vẽ bản vẽ kết cấu theo quy chuẩn công ty

**Nguyên tắc:** AI vẽ nhanh và đúng chuẩn. **Kỹ sư kiểm tra và quyết định.**

## 0. Luật an toàn (bắt buộc, không ngoại lệ)

1. **Chỉ vẽ trên bản NHÁP.** Mọi file tạo ra có hậu tố `_NHAP`. Không bao giờ mở-sửa-lưu đè lên bản gốc. Không ghi đè file đã có (script `ve_dam_mau.py` tự từ chối).
2. **Lệnh lưu chính thức cần kỹ sư xác nhận.** Trước khi lưu ra bản chính thức, đổi tên, xóa, hay ghi vào thư mục dự án, phải dừng lại để Anh gõ xác nhận (cụm "ĐỒNG Ý LƯU" hoặc mật khẩu do Anh đặt trong buổi làm việc). Không tự suy diễn là đã được đồng ý. Không lưu mật khẩu vào file.
3. Với MCP: chỉ mở **bản sao** của mô hình hoặc bản vẽ. Khi rà soát, không gọi lệnh ghi. FreeCAD/Blender MCP chạy được mã Python tùy ý, nên phải báo trước cho Anh mỗi đoạn mã sẽ sửa mô hình.
4. **Không bịa số liệu thiết kế.** Kích thước, cốt thép, mác bê tông, lớp bảo vệ phải lấy từ thuyết minh tính toán hoặc bản vẽ gốc. Thiếu thì hỏi lại Anh. Script mẫu chỉ để minh họa.
5. **Khối lượng thép phải giữ nguyên** khi dựng lại hay chỉnh trình bày. Luôn chạy kiểm tra với `--khoi-luong-goc`.

## 1. Đọc quy chuẩn vẽ trước khi vẽ

- `scripts/quy_chuan.json`: layer (màu, nét, độ dày), kiểu chữ, chiều cao chữ khi in, tỷ lệ cho phép, khổ giấy, trường khung tên bắt buộc, danh mục đường kính thép, dung sai khối lượng. **Đây là nguồn sự thật**: script kiểm tra đọc file này.
- `references/quy-chuan-ve.md`: diễn giải quy chuẩn, cách ghi ký hiệu thép, bảng thống kê thép, dàn trang. Công ty sửa hai file này cho đúng tiêu chuẩn nội bộ. Khi file đổi, mọi bản vẽ sau tự theo chuẩn mới.

## 2. Chọn cách vẽ

**Mặc định chỉ dùng công cụ miễn phí, mã nguồn mở.** Chi tiết xem `references/cai-dat-mcp.md`.

| Tình huống | Cách làm (miễn phí) |
|---|---|
| Vẽ bộ bản vẽ 2D | Sinh DXF bằng **ezdxf** (`scripts/ve_dam_mau.py` là mẫu). Kỹ sư mở bằng **LibreCAD** để duyệt và in PDF |
| Mô hình 3D, hình 3D lồng thép | **FreeCAD** (có sẵn công cụ cốt thép) điều khiển qua **freecad-mcp** |
| Dựng lại công trình, đối chiếu vị trí với tệp gốc (IFC) | **Blender + Bonsai/IfcOpenShell** qua **mcp-for-blender**: đọc tệp gốc, dựng trên bản sao, đối chiếu số lượng và tọa độ từng đối tượng |
| Công ty đã có bản quyền AutoCAD, ZWCAD hoặc Revit | Dùng MCP miễn phí tương ứng (cuối file `cai-dat-mcp.md`). Không mua thêm gì |

## 3. Quy trình vẽ một bộ bản vẽ

1. **Nhận đầu vào:** danh mục cấu kiện, kích thước, cốt thép theo tính toán, mác vật liệu, tỷ lệ, khổ giấy, tên công trình, số hiệu bản vẽ. Lập **danh mục bản vẽ** (số tờ, tên tờ) để Anh duyệt trước.
2. **Thiết lập file nháp:** tạo layer, kiểu chữ, kiểu kích thước, block khung tên đúng `quy_chuan.json`. Không vẽ gì lên layer `0`.
3. **Vẽ từng cấu kiện** đủ bộ hình:
   - mặt bằng bố trí thép;
   - mặt cắt (đánh số 1-1, 2-2…);
   - khai triển thép (thành bể, vách: thép 2 lớp ghi rõ lớp trong và lớp ngoài);
   - chi tiết neo, nối;
   - hình 3D lồng thép (FreeCAD) nếu yêu cầu.

   Mỗi thanh thép có **số hiệu duy nhất**, ghi theo mẫu `SL Φd a s (số hiệu)`.
4. **Lập bảng thống kê thép** từ chính dữ liệu đã vẽ, không gõ tay: số hiệu, Φ, chiều dài 1 thanh, số lượng, khối lượng = 0,00617 × d² × L × n. Xuất kèm CSV.
5. **Dàn trang** lên tờ A3 (hoặc A1): viewport đúng tỷ lệ, khung tên điền đủ các trường, tên hình ghi kèm tỷ lệ.
6. **Tự rà soát** (mục 4). Sửa đến khi hết lỗi.
7. **Trình kỹ sư:** gửi danh sách file nháp, ảnh xem trước và báo cáo rà soát. Chỉ khi Anh xác nhận mới lưu bản chính thức (luật an toàn 2).

## 4. Tự rà soát: bắt buộc trước khi trình

```bash
pip install ezdxf
python3 scripts/kiem_tra_ban_ve.py <file>_NHAP.dxf --ty-le 25 \
    --bang-thep <file>_thong_ke_thep.csv --khoi-luong-goc <kg của bản gốc> -o bao_cao_ra_soat.md
```

Script kiểm tra những điểm sau, và trả mã thoát 1 nếu còn lỗi:
- layer ngoài chuẩn và đối tượng nằm trên layer 0;
- kiểu chữ, chiều cao chữ khi in;
- **chữ đè chữ**;
- đường kính thép ngoài danh mục, một số hiệu thanh mang hai đường kính;
- số hiệu có trên bản vẽ mà thiếu trong bảng (và ngược lại);
- khối lượng từng thanh, **tổng khối lượng so với bản gốc**;
- trường khung tên còn trống, tỷ lệ ghi trong khung tên.

Ngoài script, rà thêm bằng mắt (xuất PNG hoặc screenshot qua MCP):
- chữ không đè lên nét thép hoặc nét kích thước;
- mặt cắt có ký hiệu trên mặt bằng;
- thép 2 lớp ghi rõ lớp;
- chính tả tiếng Việt có dấu đúng quy định.

Với file DWG, đổi sang DXF bằng LibreCAD hoặc ODA File Converter (miễn phí) rồi mới chạy script.

## 5. Ví dụ có sẵn

`scripts/ve_ho_ga.py` vẽ hố ga hộp vuông có thép 2 lớp, gồm mặt bằng, mặt cắt 1-1, khai triển thép thành, bảng thép và hình 3D lồng thép. Tham số chỉnh qua dòng lệnh (`--B --H --t --td --d-dung …`). Mặc định là số liệu giả định. Kết quả mẫu nằm ở `ban-ve-nhap/HG1/`.

`scripts/dung_3d_hoat_hinh.py` dựng mô hình 3D từ cùng bộ tham số của bản vẽ 2D, đếm từng phần tử (khối bê tông, thanh thép) và kiểm tra 12 tiêu chí trên mô hình: lớp bảo vệ, bước thép, khe hở giữa 2 lớp, neo ≥ 30d, nối 40d, hàm lượng μ ≥ 0,1%, số thanh và khối lượng khớp bảng thép. Kết quả gồm video MP4 khoảng 16 giây (đọc bản vẽ 2D → dựng 3D → bảng kiểm tra ✔/✘) và file `<TEN>_kiem_tra_3D.md`. Cần `ffmpeg`. Chạy cùng tham số với `ve_ho_ga.py`, ví dụ `python dung_3d_hoat_hinh.py --ten HG1 --thu-muc ban-ve-nhap/HG1`. Tiêu chí nào ✘ thì báo kỹ sư, không tự sửa số liệu.


`scripts/ve_dam_mau.py` vẽ bản thép dầm D1 gồm:
- mặt cắt dọc và mặt cắt 1-1 ở tỷ lệ 1/25;
- tờ A3 có khung tên và bảng thống kê thép.

Chạy với `--loi` sẽ cố ý chèn lỗi để thử script kiểm tra: kết quả là bắt đủ 4 trên 4 lỗi (chữ đè, layer sai, khối lượng sai, khung tên trống). Ảnh xem trước nằm ở `vi-du/`.
