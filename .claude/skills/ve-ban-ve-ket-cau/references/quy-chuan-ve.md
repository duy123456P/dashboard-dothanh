# Quy chuẩn vẽ kết cấu (mẫu, công ty cần rà soát và chốt)

> Đây là **bản mẫu** dựa trên thói quen thể hiện phổ biến ở Việt Nam. Cần đối chiếu và sửa theo tiêu chuẩn nội bộ của công ty và các tiêu chuẩn hiện hành:
> - TCVN 5572 (bản vẽ thi công kết cấu bê tông, BTCT);
> - TCVN 6084 (ký hiệu cốt thép);
> - TCVN 7285 (khổ giấy);
> - TCVN 8–20 (nét vẽ);
> - TCVN 5574 (thiết kế kết cấu BTCT).
>
> Phiên bản tiêu chuẩn phải kiểm tra lại trước khi chốt. Mọi thay đổi ở đây phải cập nhật đồng thời vào `scripts/quy_chuan.json`.

## 1. Layer

| Layer | Màu | Nét | Độ dày in (mm) | Nội dung |
|---|---|---|---|---|
| KC-TRUC | 1 đỏ | CENTER | 0,13 | Lưới trục |
| KC-BETONG | 7 trắng | Liền | 0,35 | Đường bao bê tông |
| KC-BETONG-KHUAT | 8 | HIDDEN | 0,18 | Nét khuất |
| KC-THEP-CHU | 1 đỏ | Liền | 0,50 | Thép chủ |
| KC-THEP-DAI | 3 xanh lá | Liền | 0,25 | Thép đai, thép cấu tạo |
| KC-THEP-KYHIEU | 2 vàng | Liền | 0,18 | Ghi chú thép, đường dẫn |
| KC-KICHTHUOC | 4 | Liền | 0,13 | Kích thước |
| KC-CHU | 7 | Liền | 0,18 | Ghi chú, tên hình |
| KC-MATCAT | 6 | Liền | 0,35 | Ký hiệu mặt cắt |
| KC-HATCH | 9 | Liền | 0,09 | Ký hiệu vật liệu |
| KC-BANGTK | 7 | Liền | 0,18 | Bảng thống kê thép |
| KHUNGTEN | 7 | Liền | 0,50 | Khung bản vẽ, khung tên |

Không vẽ gì lên layer `0`, trừ thành phần bên trong block.

## 2. Chữ

- Kiểu chữ: `KC-VN` (font Unicode có dấu tiếng Việt, ví dụ Arial).
- Chiều cao chữ **khi in**:
  - 2,5 mm: ghi chú, ký hiệu thép, số trong bảng;
  - 3,5 mm: tiêu đề bảng, trường khung tên;
  - 5 mm: tên hình vẽ;
  - 7 mm: tên tờ.
- Trong Model space, chiều cao chữ = chiều cao in × mẫu số tỷ lệ (ví dụ tỷ lệ 1/25: 2,5 mm × 25 = 62,5).
- Khoảng hở tối thiểu giữa hai dòng chữ khi in là 0,5 mm.

## 3. Ký hiệu cốt thép

- Mẫu ghi: `SL Φd a s (SH)`, ví dụ `4Φ18 (1)`, `Φ8a150 (3)`. SH là số hiệu thanh, ghi trong ngoặc hoặc trong vòng tròn.
- Mỗi số hiệu ứng với **một** đường kính và **một** hình dạng trên toàn bộ tờ hoặc bộ.
- Đường kính cho phép: 6, 8, 10, 12, 14, 16, 18, 20, 22, 25, 28, 32.
- Mác thép:
  - Φ ≤ 10: CB240-T;
  - Φ > 10: CB400-V.

  Ghi mác thép trong ghi chú chung của tờ.
- Thép 2 lớp (thành bể, vách, đáy): ghi rõ **lớp ngoài / lớp trong** hoặc **lớp trên / lớp dưới**. Khai triển riêng từng lớp.

## 4. Bảng thống kê thép

| SH | Hình dạng | Φ (mm) | Dài 1 thanh (mm) | SL / 1 CK | Số CK | Tổng SL | Tổng dài (m) | KL (kg) |
|---|---|---|---|---|---|---|---|---|

- Khối lượng: KL = 0,00617 × d² × L(m) × n.
- Tổng khối lượng làm tròn 2 chữ số. Có thêm dòng tổng theo từng đường kính nếu dự án yêu cầu.
- Bảng phải **sinh từ dữ liệu đã vẽ**, xuất kèm CSV gồm các cột `so_hieu, duong_kinh, chieu_dai_mm, so_luong, khoi_luong_kg`.

## 5. Tỷ lệ và dàn trang

- Tỷ lệ:
  - mặt bằng: 1/50 hoặc 1/100;
  - mặt cắt, khai triển: 1/20 hoặc 1/25;
  - chi tiết: 1/10.
- Khổ giấy mặc định là **A3 (420 × 297)**. Dự án lớn dùng A1.
- Lề trái 20 mm (để đóng gáy), ba lề còn lại 5 mm.
- Khung tên đặt góc dưới phải. Block tên `KHUNGTEN_*`, các thuộc tính bắt buộc:
  - TEN_CONG_TRINH, TEN_BAN_VE, SO_HIEU, TY_LE, NGAY;
  - THIET_KE, KIEM_TRA, CHU_TRI.

  Ô KIEM_TRA và CHU_TRI để kỹ sư điền hoặc ký. AI chỉ ghi "Chờ kỹ sư".
- Mỗi tờ có ghi chú chung gồm: mác bê tông, mác thép, lớp bảo vệ, quy định neo và nối.

## 6. Bộ hình tối thiểu theo loại cấu kiện

| Cấu kiện | Hình bắt buộc |
|---|---|
| Hố ga lắp ghép | Mặt bằng, mặt cắt dọc, mặt cắt ngang, bố trí thép thành và đáy, chi tiết móc cẩu và mối nối, bảng thép, 3D lồng thép (nếu yêu cầu) |
| Bể (bể nước, bể SBR, bể xử lý…) | Mặt bằng đáy và nắp, các mặt cắt thành bể, khai triển thép thành 2 lớp, chi tiết góc, chi tiết chống thấm (waterstop), bảng thép |
| Dầm | Mặt cắt dọc, các mặt cắt ngang, bảng thép |
| Cột | Mặt đứng, mặt cắt, chi tiết nối thép, bảng thép |
| Móng | Mặt bằng, mặt cắt, bảng thép |
