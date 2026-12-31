---
name: van-ban-dac-a4
description: Soạn văn bản A4 có chữ ký theo chuẩn Đô Thành Auto / DAC (kế hoạch, tờ trình, báo cáo tóm tắt, thông báo, biên bản cam kết chỉ tiêu) và xuất PDF: logo DOTHANH, đầu trang chuẩn, câu chữ hành chính, bảng chỉ tiêu, số cam kết in đậm, khối ký xác nhận. Dùng khi anh Duy yêu cầu làm văn bản 1–2 trang để in, ký, trình Ban Tổng Giám đốc hoặc gửi phòng ban.
---

# Văn bản A4 chuẩn Đô Thành Auto

Mẫu gốc đã được anh Duy duyệt bố cục (KHKD 2027 tóm tắt, 12/2026): `mau_khkd2027.html`. Dựng PDF bằng `build.py`.

## Quy trình
1. Đọc kỹ tài liệu nguồn anh gửi; lấy số mới nhất. Mỗi số có nguồn, ngày. Không có số thì ghi "chưa có số liệu", không điền 0, không suy đoán. Số ước tính ghi "≈" hoặc "ước".
2. Chép `mau_khkd2027.html` vào scratchpad, giữ nguyên phần `<style>` và đầu trang, thay nội dung.
3. Dựng: `python3 .claude/skills/van-ban-dac-a4/build.py nguon.html dau_ra.pdf --trang 2 --xem-truoc <scratchpad>`
4. Mở từng ảnh `pg-*.png` kiểm tra: không tràn trang, khối ký nằm trọn trang cuối, ô bảng không xuống dòng thừa, tiếng Việt hiển thị đúng.
5. Gửi PDF bằng SendUserFile (display attach). Trả lời ngắn: đã sửa gì, điểm cần anh quyết.
6. PDF đầu ra chỉ gửi cho anh, không commit vào repo.

## Đầu trang (anh Duy chốt)
- KHÔNG dùng Quốc hiệu, tiêu ngữ.
- Logo DOTHANH (xanh navy, `ke-hoach-2027/logo.png`) sát lề trái; tên "CÔNG TY CỔ PHẦN Ô TÔ ĐÔ THÀNH / KHỐI KINH DOANH" in đậm, canh lề phải.
- Đường kẻ xanh navy (#1f2a7a) ngang hết khổ dưới đầu trang.
- Dòng dưới: "Số: ........./2026/KH-KKD" lề trái (đổi ký hiệu theo loại: KH, TTr, BC, TB); "Đồng Nai, ngày ...... tháng ... năm ...." in nghiêng, lề phải.
- Tên văn bản in hoa, đậm, giữa; dòng phụ đề nghiêng trong ngoặc.

## Trình bày
- Font Times New Roman (Liberation Serif), thân 10,5–11pt, bảng 9–9,5pt; lề A4 11/14/10/18 mm (trên/phải/dưới/trái).
- Mục lớn đánh số La Mã I, II, III... in hoa đậm; mục con 1, 2...; cùng cỡ chữ, cùng khoảng cách trên dưới.
- Mở đầu bằng "Căn cứ:" (liệt kê nguồn, ngày) và "Nguyên tắc:" (cách đặt chỉ tiêu).
- Bảng chỉ tiêu có các cột mốc: Thực hiện năm trước | Khả thi (cam kết) | KPI 100% | (Kỳ vọng nếu có). **Cột cam kết luôn in đậm** (class `k`); dòng tổng in đậm; dòng nhóm nền xám nhạt (class `g`).
- Cột số canh phải, cột cụm số canh giữa, nhãn/tên model không xuống dòng (class `m`).
- Ghi chú cách tính dưới bảng bằng chữ nghiêng nhỏ (class `note`).
- Khối ký: hai cột "NGƯỜI LẬP KẾ HOẠCH – Phó Giám đốc phụ trách Khối Kinh doanh – Phạm Văn Duy" và "PHÊ DUYỆT – Phó Tổng Giám đốc Thường trực – Huỳnh Cao Minh", dòng ngày ký; cuối cùng "Nơi nhận:".
- Muốn vừa số trang: rút gọn chữ trong ô, chỉnh độ rộng cột, giảm cỡ chữ bảng (không dưới 9pt), không cắt nội dung chính.

## Câu chữ
- Văn phong hành chính, câu ngắn, rõ chủ ngữ và thời hạn. Viết đầy đủ, không tắt trong thân văn bản (ĐL, TP, th, BC...); thuật ngữ tiếng Anh giải thích một lần, ví dụ "S&OP (cân đối bán hàng – sản xuất – nhập hàng)".
- Số kiểu Việt Nam: 3.688 xe; 4,8%; ngày dd/mm/yyyy. Đơn vị ghi rõ (xe, tỷ đồng, triệu đồng).
- Soát chính tả tiếng Việt toàn bộ trước khi gửi.

## Bảo mật
- Không ghi năm sinh, ngày sinh, giới tính của bất kỳ ai (kể cả anh Duy); không tên, số điện thoại khách hàng; không số khung, biển số.

## Bộ chỉ tiêu KHKD 2027
- Bộ mới anh Duy chốt: cam kết **3.688 xe** (31/12/2026), KPI 100% **5.188 xe**, thị phần 6,8% (01/01/2027), thay 3.168 / 3.638. Bảng chi tiết theo vùng, tháng, đại lý là tài liệu nội bộ, không ghi ở kho công khai này.

Bộ cũ 12/2026 (chỉ để tra cứu, không dùng cho văn bản mới; phần đại lý cấp 1 mới vẫn dùng):
- Bán lẻ: khả thi (cam kết) 3.168 xe, KPI 100% 3.638 xe, kỳ vọng theo thị trường 5.678 xe; nền 2026 ước 2.700 xe (4,1% thị phần).
- Theo vùng (cam kết): Bắc 1.018 · Trung – Tây Nguyên 386 · Nam 673 · Tây 1.091. Theo quý: 697 · 937 · 790 · 744.
- Nhập mới 2027 ≈ 2.020 xe (mốc khả thi, tồn cuối năm ≈ 3 tháng).
- Phát triển đại lý: cấp 1 mới cam kết 5 / KPI 10 (mốc 31/03 · 30/06 · 30/09); tham vọng 63/63 tỉnh cũ, 34/34 tỉnh, thành; danh sách ưu tiên 10 đại lý ở phụ lục của mẫu, anh Duy đã duyệt thứ tự ngày 12/12/2026 (cam kết: 1 Bắc Ninh, 2 Hà Nội – Chương Mỹ, 3 Phú Thọ – Hiền Nhung, 4 Cà Mau, 5 Hải Phòng; KPI: 6 Nam Định, 7 An Giang, 8 Hưng Yên, 9 Cái Mép – Thị Vải, 10 Khánh Hòa).
- Văn bản chính giữ 2 trang; nội dung chi tiết dài (danh sách, lộ trình) đưa vào trang "PHỤ LỤC" sau khối ký.
- Marketing có thêm nhóm KPI sản phẩm và chất lượng sản phẩm (bộ công cụ bán hàng, xe trưng bày JP mới, báo cáo đối thủ, phản ánh chất lượng, lỗi PDI, hài lòng sản phẩm, đề xuất cải tiến).
