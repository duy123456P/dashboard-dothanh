# Kiểm thử trình duyệt (Playwright, Chromium + SwiftShader)

Các tệp là kịch bản đã dùng để kiểm thử từng module. Chạy trong thư mục có `playwright` (npm i playwright), sau khi `python3 build.py`.
Kịch bản tự tìm `../index.html` theo thư mục tests. Chạy tất cả song song: `node tests/run_all.js [--build] [--lock] [--perf] [--only a,b] [-j 3]` → `tests/last_report.md`. SwiftShader vẽ rất chậm nên kịch bản dùng `page.evaluate` để bấm thay vì `page.click`.

| Tệp | Kiểm tra |
|---|---|
| offline.js | Mở bản đã khóa (`../ban-do/index.html`) khi mất mạng: sai mật khẩu, đúng mật khẩu, không có yêu cầu mạng, không lỗi console, chạy thử mọi công cụ Ben. Dùng: `node offline.js <thư mục lưu ảnh> <đường dẫn index.html đã khóa>` |
| battle.js | Chiến trường 2D: hình dạng dữ liệu, mở theo tỉnh, chiến lược từng đại lý |
| meeting.js | Thư ký họp: ghi giọng giả lập (SpeechRecognition), tự lập biên bản nháp, cảnh báo chưa chốt |
| competitiveness.js | Tab Năng lực cạnh tranh: chuyển tab, đối chiếu hình và bản đồ |
| growth.js | Mục DAC AI Growth: chấm điểm LEAD, báo cáo rà soát tuần |
| finance.js | Dòng tiền, cổng nhập dữ liệu, kiểm soát dữ liệu (mẫu công nợ, bán lẻ) |
| skills.js | Chạy cả 61 kỹ năng của Ben khi mất mạng: thời gian lần 1 và 2, lỗi, kết quả rỗng hoặc chứa NaN/undefined, yêu cầu mạng |
| router.js | Bộ định tuyến Ben offline: 57 câu hỏi tiếng Việt → kỹ năng mong đợi, đo thời gian, kiểm tra không có yêu cầu mạng |
| seal.js | DC-05: khối đối soát và giao việc; họp: ghi giọng giả lập, biên bản, chốt, niêm phong SHA-256, kiểm tra toàn vẹn, phát hiện sửa lời thoại sau khi tải lại, chất lượng họp |
| interact.js | Thao tác kiểu Google Maps. 3D: cuộn phóng tại con trỏ, nút + − ⌂, phím mũi tên, nghỉ vẽ khi để yên. 2D: cuộn, kéo, chụm 2 ngón, về toàn cảnh, kéo xong không mở nhầm link, ký hiệu giữ cỡ |
| pick.js | So cách dò địa hình mới (bản đồ độ cao) với raycast lưới tam giác cũ: cùng tỉnh, độ lệch, thời gian |
| perf.js | Đo hiệu năng: thời gian mở, CPU, số khung hình/giây khi để yên, kéo, sau khi thả; bộ nhớ JS. Dùng: `node tests/perf.js [index.html]` |
| run_all.js | Chạy các kịch bản trên song song, ghi báo cáo ĐẠT/LỖI |
| update.js | Trung tâm cập nhật: kiểm tra link Google Maps trong máy (không lỗi), báo offline khi mất mạng, kênh tìm tin mới, công cụ Ben kiem_tra_cap_nhat |
| mktlinks.js | Link địa chỉ khách hàng chiến dịch MKT: Bản đồ, Chỉ đường, Tìm tên; lọc vị trí cần kiểm tra; tải CSV đi thị trường |
| storage.js | Bản lưu kiểu cũ trên máy bị bỏ (không che số liệu mới); ô sửa tay giữ khi số gốc chưa đổi |
| recon.js | Đối soát doanh số: tab tháng, dòng xe, chênh lệch; lọc đại lý; CSV; công cụ Ben doi_soat_doanh_so |
