# Bóc tách khối lượng – Giá vật liệu – Phân tích gói thầu

*Bộ công cụ của **KuBen_QC** (trợ lý QC/QS, Pon Phú Thái Holdings). Cập nhật 03/12/2026. Lập lần đầu 16/11/2026.*

> ⚠️ **Tài liệu tham khảo nội bộ.** Giá thị trường ở Phần 2 lấy từ báo chí và trang báo giá, chốt ngày **12/11/2026**, và **chưa được cập nhật sang tháng 12/2026**. Trước khi dùng cho hồ sơ chính thức, phải đối chiếu **Công bố giá VLXD của Sở Xây dựng tỉnh** nơi xây dựng công trình.

## Lịch sử cập nhật

| Ngày | Nội dung |
|---|---|
| 16/11/2026 | Lập lần đầu: tổng hợp các repo skill, bảng giá VLXD 11/2026, script so sánh dự toán với giá thị trường, ví dụ minh họa. |
| 03/12/2026 | Đưa lên nhánh riêng `kuben-qc/phan-tich-goi-thau`. Bổ sung mục đánh giá repo `scenario-labs/skills` (không phù hợp), danh sách việc cần làm và phần hướng dẫn sử dụng. Kiểm tra lại: các file dữ liệu và script trùng khớp mã sha256 với bản gốc, script chạy lại ra đúng báo cáo ví dụ. |

---

## Phần 1. Các repo "skills" trên GitHub nên dùng

Tìm theo các từ khóa: quantity takeoff, construction estimating, Claude skills construction, BOQ, bid/tender analysis, bóc tách khối lượng, định mức. *Số sao (★) ghi theo thời điểm tra cứu tháng 11/2026.*

### A. Đọc bản vẽ và bóc tách khối lượng

| Repo | ★ | Làm được gì | Đánh giá cho VN |
|---|---:|---|---|
| [hamzaabduljabbar/autoconst-claude-2d-pdf-to-priced-boq](https://github.com/hamzaabduljabbar/autoconst-claude-2d-pdf-to-priced-boq) | 13 | Từ PDF vector hoặc DXF tạo ra **BOQ có đơn giá trong Excel**: cửa, cột, dầm, móng, sàn, cốt thép (đọc ký hiệu kiểu `4N16`, `H12`). Mỗi dòng có mức tin cậy HIGH/MEDIUM. Đơn giá lấy từ thư viện riêng của mình. | ⭐ **Nên dùng nhất.** Xuất DXF từ AutoCAD là đo được chính xác. Cần tự nạp đơn giá VN vào file `rate-library.csv`. |
| [hamzaabduljabbar/construction-drawing-analyzer](https://github.com/hamzaabduljabbar/construction-drawing-analyzer) + [claude-construction-takeoff-skill](https://github.com/hamzaabduljabbar/claude-construction-takeoff-skill) | 52 / 18 | Bước 1: tách sheet và trích polygon. Bước 2: đếm cấu kiện, tính bê tông, ván khuôn, cốt thép; vẽ đánh dấu những gì đã đếm lên ảnh để kiểm tra. | Tốt cho bản vẽ kết cấu. |
| [Kentucky-ai/opentakeoff](https://github.com/Kentucky-ai/opentakeoff) | 840 | Đo bóc trên PDF ngay trong trình duyệt, kèm **MCP server 69 tool** cho Claude Code (`claude mcp add opentakeoff -- npx -y opentakeoff-mcp`). | ⭐ Đông người dùng nhất. Hợp với diện tích (sàn, trát, ốp lát). |
| [aec-platform/qto](https://github.com/aec-platform/qto) | 2 | Bóc khối lượng từ mô hình **IFC (BIM)**, có sẵn mapping **định mức Việt Nam** (`-c dinh-muc`). | ⭐ Repo duy nhất có định mức VN. Chỉ dùng được khi có mô hình BIM. |
| [datadrivenconstruction/QuantityTakeoff-Python](https://github.com/datadrivenconstruction/QuantityTakeoff-Python) | 37 | Bóc khối lượng từ Revit/IFC bằng Python. | Cho đội BIM. |
| [A-SHOJAEI/ConstructDrawingAI](https://github.com/A-SHOJAEI/ConstructDrawingAI) | 49 | Nhận diện ký hiệu trên bản vẽ 2D bằng thị giác máy tính. | Đang thử nghiệm. |

### B. Dự toán và cơ sở dữ liệu đơn giá

| Repo | ★ | Nội dung | Ghi chú |
|---|---:|---|---|
| [datadrivenconstruction/DDC_Skills_for_AI_Agents_in_Construction](https://github.com/datadrivenconstruction/DDC_Skills_for_AI_Agents_in_Construction) | 418 | **238 skill**: chuyển CAD/BIM (RVT, IFC, DWG) sang Excel, dự toán, tiến độ, hồ sơ, đấu thầu. | Bộ skill lớn nhất. Nên chọn lọc lấy từng skill cần dùng. |
| [datadrivenconstruction/OpenConstructionEstimate-DDC-CWICR](https://github.com/datadrivenconstruction/OpenConstructionEstimate-DDC-CWICR) | 286 | CSDL mở với 55.000 công việc và 27.000 tài nguyên. Có thư mục `Asia-Vietnam-Dinh-Muc` và vùng `ddc_vi_hanoi`. | ⚠️ Vùng Hà Nội là dữ liệu **suy ra** từ vùng khác, tiền tệ ghi GBP, nên **không dùng giá trực tiếp**. Chỉ tham khảo cấu trúc hao phí. |
| [constructelligence-lab/construction-agent-skills](https://github.com/constructelligence-lab/construction-agent-skills) | 14 | 28 skill: `bid-go-no-go`, `unit-rate-sanity-check`, `takeoff-review-checklist`, `productivity-assumption-stress-test`… | ⭐ Ngắn gọn, cài như plugin Claude Code. Rất hợp cho bước rà soát. |

### C. Phân tích gói thầu và hồ sơ mời thầu

| Repo | Nội dung | Ghi chú |
|---|---|---|
| [dleerdefi/claude-code-construction](https://github.com/dleerdefi/claude-code-construction) (★62) | Plugin `construction`: tách bộ bản vẽ, tách chỉ dẫn kỹ thuật, **lập bảng và đánh giá giá thầu**, soát submittal, soạn RFI, hợp đồng thầu phụ. | ⭐ Đầy đủ nhất cho quy trình của kỹ sư dự án. |
| [FightingThrones/bid-assistant-sme-skill](https://github.com/FightingThrones/bid-assistant-sme-skill) | Đọc hồ sơ mời thầu: tiêu chí năng lực, **rủi ro bị loại hồ sơ**, tách thang điểm, danh mục hồ sơ, quyết định có nên dự thầu. | Viết bằng tiếng Trung nhưng logic dùng được cho HSMT ở VN. |
| [moonlightman/construction-bid-price-analysis](https://github.com/moonlightman/construction-bid-price-analysis) | Phân tích giá dự thầu: phát hiện **chào giá lệch** (bộ đơn giá cao thấp bất thường dù tổng giá tương đương), thuật toán PCA/LOF. | Dùng phía chủ đầu tư hoặc tổ chuyên gia khi chấm thầu. |

### D. Repo đã xem nhưng không dùng

| Repo | Đánh giá ngày | Lý do |
|---|---|---|
| [scenario-labs/skills](https://github.com/scenario-labs/skills) | 22/11/2026 | Gồm 180 skill (khoảng 109 MB) của nền tảng **Scenario.com**, dùng để tạo hình ảnh, video, nhạc, mô hình 3D và quảng cáo cho **game**, cùng các skill điều khiển Blender, Maya, Unity, Unreal, Roblox. Phần lớn cần tài khoản Scenario và MCP server trả phí. **Không có skill nào về bản vẽ, khối lượng, dự toán hay đấu thầu.** Không cài. Chỉ xem lại nếu cần làm ảnh hoặc video quảng cáo. |

### Quy trình đề xuất

```
Bản vẽ (PDF/DXF/IFC)
   │  autoconst-2d-pdf-to-priced-boq  /  opentakeoff (MCP)  /  qto (IFC + định mức VN)
   ▼
BOQ khối lượng  ──►  takeoff-review-checklist (rà soát)
   │
   │  + định mức hao phí + bảng giá VL (gia_vat_lieu_11_2026.csv)
   ▼
phan_tich_goi_thau.py  ──►  so sánh dự toán và thị trường, kịch bản trượt giá
   │
   ▼
bid-go-no-go + bid-assistant (HSMT, rủi ro bị loại)  ──►  Quyết định & giá dự thầu
```

---

## Phần 2. Giá vật liệu thị trường (chốt ngày 12/11/2026)

| Vật liệu | ĐV | Thấp | TB dùng tính | Cao | Xu hướng |
|---|---|---:|---:|---:|---|
| Thép thanh vằn CB300 (D10+) | đ/kg | 13.840 | 14.210 | 15.150 | Ổn định. Quặng sắt và thép thế giới đang giảm. |
| Thép cuộn CB240 | đ/kg | 13.840 | 14.920 | 15.150 | Ổn định |
| Xi măng PCB40 | đ/tấn | 1.350.000 | 1.450.000 | 2.222.000* | Dự báo +1–3% cuối năm |
| Cát vàng | đ/m³ | 550.000 | 700.000 | 850.000 | Quý 3 tăng 2,9–5,6%. Dự báo +3–8% |
| Đá 1x2 | đ/m³ | 527.273 | 610.000 | 700.000 | Quý 3 tăng 3,9–5,8%. Dự báo +3–8% |
| Bê tông thương phẩm M250 | đ/m³ | 1.200.000 | 1.450.000 | 1.685.000 | Chênh lệch giữa các vùng lớn. Chưa gồm bơm. |
| Bê tông thương phẩm M300 | đ/m³ | 1.250.000 | 1.500.000 | 1.735.000 | |
| Gạch tuynel 2 lỗ | đ/viên | 1.435 | 1.550 | 1.650 | ⚠️ Chưa có số liệu tháng 11/2026 |

\*Giá bình quân cả nước tháng 10/2026 theo Bộ Xây dựng là 2.222 đ/kg. Con số này cao hơn hẳn giá bán buôn tại Hà Nội, có thể do khác phạm vi thống kê (chưa xác minh được).

**Nhận định:**
- **Thép** là vật liệu chiếm tỷ trọng lớn nhất trong phần kết cấu nhưng giá đang ổn định và có xu hướng giảm. Không cần chốt giá sớm.
- **Cát, đá, gạch** là nhóm rủi ro chính: Bộ Xây dựng dự báo tăng 3–8% vào những tháng cuối năm, và cát đen ở Hà Nội đã tăng mạnh trong quý 3. Nên ký hợp đồng nguyên tắc với nhà cung cấp hoặc tính dự phòng.
- Giá từ các trang bán hàng chênh nhau tới ±20%. Hồ sơ chính thức phải dùng **Công bố giá VLXD của Sở Xây dựng** tỉnh nơi xây dựng công trình.

**Căn cứ pháp lý cần kiểm tra khi lập giá gói thầu:** Luật Đấu thầu 22/2023/QH15; NĐ 214/2025/NĐ-CP, được sửa bởi **NĐ 349/2026/NĐ-CP (hiệu lực từ 9/9/2026)**. NĐ 349 sửa căn cứ xác định giá gói thầu (điểm d khoản 2 Điều 18) và **loại báo giá lệch quá 30% so với giá trung bình**. Ngoài ra cần kiểm tra **TT 36/2026/TT-BXD** hướng dẫn NĐ 206/2026/NĐ-CP về quản lý chi phí đầu tư xây dựng. Các nội dung này em tổng hợp từ nguồn thứ cấp, cần đọc lại văn bản gốc.

---

## Phần 3. Công cụ phân tích gói thầu (trong thư mục này)

| File | Vai trò |
|---|---|
| `phan_tich_goi_thau.py` | Bóc tách nhu cầu vật liệu từ BOQ theo định mức, so sánh đơn giá vật liệu trong dự toán với giá thị trường, chạy kịch bản trượt giá, gắn cờ rủi ro. Chỉ dùng Python chuẩn. |
| `gia_vat_lieu_11_2026.csv` | Bảng giá ở Phần 2, có ghi nguồn. Chỉ cần sửa file này khi giá thay đổi. |
| `dinh_muc_vat_lieu.csv` | Hao phí vật liệu cho từng công việc (bê tông, cốt thép, xây, trát). Số **tham khảo**: cần đối chiếu định mức hiện hành và bổ sung các công việc khác. |
| `vi_du_boq.csv` → `bao_cao_vi_du.md` | Ví dụ minh họa (số liệu giả định), không phải gói thầu thật. |

### Cách dùng

1. Chuẩn bị file BOQ dạng CSV (UTF-8) có các cột: `stt, ma_cong_viec, hang_muc, don_vi, khoi_luong, don_gia_vl_du_toan`. Cột `ma_cong_viec` phải trùng với mã trong `dinh_muc_vat_lieu.csv`.
2. Chạy:

```bash
python3 phan_tich_goi_thau.py boq_goi_thau.csv --ten "Tên gói thầu" -o bao_cao.md
```

3. Các tùy chọn khác:
   - `--gia <file>`: dùng bảng giá khác, ví dụ bảng lập theo Công bố giá của tỉnh.
   - `--dinh-muc <file>`: dùng bảng định mức khác.
   - `--nguong 5`: ngưỡng % lệch để gắn cờ, mặc định 5%.
4. Hạng mục nào chưa có định mức hoặc vật liệu nào chưa có giá, script sẽ liệt kê ở mục **Cảnh báo dữ liệu** cuối báo cáo, không tự đoán số.

**Kết quả ví dụ:** dự toán phần vật liệu 1,34 tỷ. Tính theo giá TB cộng dự báo tăng thì cần 1,46 tỷ, **thiếu khoảng 115 triệu (+8,5%)**. Hạng mục xây gạch có đơn giá vật liệu trong dự toán thấp hơn cả giá thị trường thấp nhất (🔴). Xem chi tiết trong `bao_cao_vi_du.md`.

---

## Phần 4. Cần gì để phân tích một gói thầu thật

1. **Hồ sơ mời thầu** (E-HSMT), gồm chương tiêu chuẩn đánh giá và dự thảo hợp đồng (trọn gói hay điều chỉnh giá).
2. **Bản vẽ** dạng PDF, tốt nhất có kèm **DWG/DXF**, hoặc **BOQ/bảng khối lượng mời thầu** dạng Excel.
3. **Địa điểm công trình**, để lấy đúng Công bố giá VLXD của tỉnh.
4. (Nếu có) **Dự toán gói thầu** hoặc giá gói thầu được duyệt.

Khi có các tài liệu trên, có thể chạy hết quy trình: bóc tách, kiểm tra khối lượng mời thầu, so giá, đánh giá rủi ro bị loại hồ sơ, rồi khuyến nghị có nên dự thầu và mức giá.

---

## Phần 5. Việc cần làm tiếp

- [ ] Cập nhật bảng giá sang **tháng 12/2026** và lập thêm bảng giá theo Công bố giá của tỉnh nơi có gói thầu đầu tiên.
- [ ] Bổ sung giá gạch tuynel tháng 11–12/2026 (hiện đang dùng số liệu Công bố giá Hải Phòng tháng 2/2026 và An Giang tháng 7/2025).
- [ ] Xác minh con số xi măng 2.222 đ/kg (bình quân cả nước tháng 10/2026, Bộ Xây dựng).
- [ ] Đối chiếu `dinh_muc_vat_lieu.csv` với định mức hiện hành và bổ sung các công việc khác: ván khuôn, đổ bê tông tại chỗ, ốp lát, sơn, chống thấm.
- [ ] Đọc văn bản gốc NĐ 349/2026/NĐ-CP và TT 36/2026/TT-BXD để thay phần tóm tắt từ nguồn thứ cấp.
- [ ] Cài thử các skill xây dựng ở Phần 1 (ưu tiên `construction-agent-skills`, `claude-code-construction`, `autoconst-claude-2d-pdf-to-priced-boq`) sau khi Anh đồng ý.

---

### Nguồn giá và văn bản
- [index.vn – Giá thép 12/11/2026](https://index.vn/tin-tuc/gia-thep-hom-nay-ngay-12-11-2026-quang-sat-bien-dong-nhe-truoc-ap-luc-ton-kho)
- [doanhnghiephoinhap.vn – Giá thép 11/11/2026](https://doanhnghiephoinhap.vn/gia-thep-hom-nay-11112026-giang-co-nhe-quang-sat-nhap-khau-cham-day-153904.html)
- [baoxaydung.vn – Hà Nội công bố giá VLXD quý III/2026](https://baoxaydung.vn/ha-noi-cong-bo-gia-vat-lieu-xay-dung-quy-iii-2026-cat-den-tang-manh-19226101910133244.htm)
- [baohaiphong.vn – Cát, đá, nhựa đường tiếp tục tăng cuối năm](https://baohaiphong.vn/gia-cat-da-nhua-duong-tiep-tuc-tang-trong-nhung-thang-cuoi-nam-558116.html)
- [mekongthuongtin.com – Bê tông tươi TP.HCM 2026](https://mekongthuongtin.com/gia-be-tong-tuoi/)
- [dufago.com.vn – Bê tông tươi Đà Nẵng 2026](https://dufago.com.vn/en/bao-gia-be-tong-tuoi-be-tong-dufago-da-nang/)
- [CBG Hải Phòng (PDF)](https://cdn.haiphong.gov.vn/gov-hpg/6216/tintuc/2026/7/pl-thang-2-639204003679571318.pdf)
- [hatinh.gov.vn – Quy định mới về lựa chọn nhà thầu từ 9/9/2026](https://hatinh.gov.vn/vi/bai-viet/nhieu-quy-dinh-moi-ve-lua-chon-nha-thau-co-hieu-luc-tu-992026)
- [Thông tư 36/2026/TT-BXD (PDF)](https://datafiles.chinhphu.vn/cpp/files/vbpq/2026/7/36-bxd.signed.pdf)
