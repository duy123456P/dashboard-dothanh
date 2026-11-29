---
name: kiem-thu-toi-uu-ban-do
description: Kiểm thử theo lô và tinh gọn bản đồ 3D thị trường DAC (ban-do-xe-thuong-mai/) để chạy mượt, nhẹ mà vẫn đủ tính năng và đúng số liệu báo cáo thị trường. Dùng khi sửa code bản đồ, thêm module, nạp dữ liệu mới, hoặc khi anh Duy yêu cầu kiểm tra, tối ưu, đo hiệu năng.
---

# Kiểm thử và tối ưu bản đồ 3D

Áp dụng ý tưởng của agy-fast (INK-Q, MIT) cho repo này: gom việc theo lô để ít vòng lặp, sửa nhiều tệp một lần có kiểm chứng ngay, chạy nhiều kiểm tra song song trong một báo cáo. Không cài agy-fast: nó là plugin cho Google Antigravity, tự cập nhật mã ngầm và khuyên bỏ qua bước xin phép.

## 1. Tìm và đọc theo lô (thay cho batch_search, quick_outline, read_slices)
- Gom mọi truy vấn vào một lệnh: `grep -n -E "mẫu1|mẫu2|mẫu3" template.html *.js`. Không mở cả tệp 270 KB.
- Xem khung tệp trước khi đọc: `grep -n "^function \|^const [A-Z_]* = \|CV.tools.push" <tệp>`.
- Đọc đúng đoạn: `sed -n "<từ>,<đến>p" <tệp> | cut -c1-260`.
- Bản đồ module: `build.py` (`MODULES`, `DATA`, `INLINE`); hợp đồng chung `window.__CV` (tools, ctx, store, openX); README.md trong thư mục và `3DMapDAC.md` ở gốc repo.

## 2. Sửa theo lô có kiểm chứng (thay cho apply_edits + verify)
- Sửa nhiều chỗ bằng một đoạn Python: danh sách (cũ, mới), `assert s.count(cũ) == 1` trước khi thay. Sai một chỗ thì dừng, không sửa nửa vời.
- Ngay sau khi sửa: `python3 build.py` (esbuild báo lỗi cú pháp), rồi chạy kiểm thử liên quan bằng `--only`.
- Dữ liệu (`compnet.json`, …) chỉ sửa qua công cụ `tools_*.py`, để chạy lại được. Không sửa tay. Khi chạy lại công cụ nạp, khôi phục `git checkout HEAD -- compnet.json` trước nếu công cụ chỉ thêm, không thay thế.

## 3. Chạy kiểm thử song song (thay cho run_checks)
```bash
cd ban-do-xe-thuong-mai
node tests/run_all.js --build -j 3              # build + 9 kịch bản chức năng, chạy 3 kịch bản cùng lúc
MAP_PASSWORD='***' node tests/run_all.js --lock  # khóa mật khẩu + kiểm thử offline (không mạng, đủ công cụ Ben)
node tests/run_all.js --only battle,multi        # chỉ chạy kịch bản liên quan
node tests/perf.js [index.html]                  # đo hiệu năng
```
Kết quả nằm ở `tests/last_report.md`: ĐẠT/LỖI, thời gian, dòng lỗi đầu tiên. Lệnh thoát với mã 1 nếu có lỗi. Chỉ báo "xong" khi mọi dòng ĐẠT. Nếu có kịch bản LỖI, báo đúng dòng lỗi đó cho anh Duy.

Danh sách kịch bản: battle (Chiến trường 2D), multi (đại lý đa thương hiệu), competitiveness, growth, finance, meeting, seal (niêm phong biên bản, DC-05), router (Ben offline 57 câu), skills (61 kỹ năng Ben), offline (bản khóa, không mạng), perf.

## 4. Đo trước, tối ưu sau
`tests/perf.js` đo các chỉ số sau. Chạy trên Chromium SwiftShader (không GPU), nên số tuyệt đối chậm hơn máy thật; chỉ dùng để so sánh trước và sau.
- `openMs`: thời gian mở.
- `idle`: CPU mỗi giây và số khung hình vẽ mỗi giây khi để yên.
- `drag`: CPU khi kéo xoay bản đồ.
- `settle3s`: 3 giây sau khi thả chuột.
- `jsHeapMB`: bộ nhớ JS. `nodes`: số phần tử DOM.

Mục tiêu khi để yên: số khung hình gần 1/giây, CPU thấp. Khi thao tác: vẫn vẽ đủ khung.

Nguyên tắc tối ưu đã áp dụng (giữ khi sửa tiếp):
1. **Vẽ theo nhu cầu**: `loop()` chỉ vẽ khi cần. Các tình huống phải vẽ: có thao tác (`kick3d`), camera đang bay, đang tự xoay, đang có intro, hoặc đang chờ cập nhật lớp phủ. Đã để yên 1,5 giây thì chỉ vẽ dự phòng 10 giây một lần. Code đổi cảnh 3D mà không qua thao tác chuột hay bàn phím (ví dụ Ben tự bay tới tỉnh) phải đặt `needOverlay = true`, hoặc gọi `__CV.kick3d()`.
2. Dữ liệu lớn nhúng dạng cột (`prospectCols`), không lặp tên khóa. Thêm dữ liệu mới thì cân nhắc định dạng cột.
3. Chọn điểm khi rê chuột (`pick`) đã giới hạn 25 lần mỗi giây. Không gọi raycast trong vòng vẽ.
4. Không thêm thư viện ngoài. Mọi thứ nhúng vào file để chạy offline. Ảnh dùng webp, mã thu gọn bằng esbuild.

## 5. Không được làm hỏng báo cáo thị trường
Sau mỗi lần tối ưu, các số liệu sau phải giữ nguyên: số điểm đối thủ theo hãng, số đại lý đa thương hiệu, KPI tỉnh, công cụ Ben. So `node tests/run_all.js` với lần trước. Với dữ liệu: chạy `python3 tools_shared_dealers.py | tail -1`, so dòng tổng (điểm cùng địa chỉ, chi nhánh, đối thủ đã xác nhận). Nếu có số thay đổi, nêu rõ lý do cho anh Duy, kèm skill `chong-sai-lam-so-lieu`.

## 6. Bàn giao
Build → kiểm thử đủ → khóa mật khẩu và chạy offline → artifact → gửi file → commit, PR, merge (quy trình chuẩn trong `ban-do-xe-thuong-mai/README.md`). Báo cáo cho anh Duy bằng tiếng Việt. Báo số đo trước và sau, ghi rõ máy đo không có GPU.
