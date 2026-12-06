---
name: ban-hang-b2b-sellbird
description: Bán hàng B2B chủ động cho Đô Thành Auto / DAC theo bộ kỹ năng Sellbird (ethanplusai/sellbird): tìm doanh nghiệp cần xe tải (ICP), đọc tín hiệu mua, chấm điểm BANT/ICP, viết tin nhắn/email chào hàng ngắn, xử lý phản đối (LAARC), thang ưu đãi, chăm sóc nhiều người trong một doanh nghiệp, đăng bài mạng xã hội, phản hồi nhắc tên thương hiệu. Dùng khi anh Duy nhờ tìm khách doanh nghiệp, lập danh sách khách tiềm năng cho đại lý, soạn kịch bản gọi/nhắn/email, trả lời phản đối của khách, lên chiến dịch telesales/BDC, bài đăng Facebook/Zalo/TikTok cho đại lý.
---

# Bán hàng B2B chủ động (theo Sellbird, điều chỉnh cho DAC)

Nguồn: bộ playbook của [Sellbird](https://github.com/ethanplusai/sellbird) (commit 6b118c6, AGPL-3.0, xem `SELLBIRD-LICENSE.txt`, `SELLBIRD-NOTICE.txt`). Bản gốc tiếng Anh nằm trong `references/`. Đọc đúng file cần cho việc đang làm, không đọc hết.

| Việc | Đọc |
|---|---|
| Tìm doanh nghiệp tiềm năng | `references/prospecting_tactics.md`, `references/signal_playbook.md` |
| Chấm điểm, loại khách | `references/lead_qualification.md` |
| Nhiều người trong một doanh nghiệp (chủ, quản lý đội xe, kế toán) | `references/account_navigation.md` |
| Soạn email, tin nhắn Zalo, kịch bản gọi | `references/email_frameworks.md`, `references/sales_methodology.md` |
| Ưu đãi, chốt | `references/offer_strategy.md` |
| Phản đối của khách | `references/objection_handling.md` |
| Bài đăng mạng xã hội cho đại lý | `references/posting_to_social.md`, `references/social_*.md` |
| Nhắc tên thương hiệu, bình luận | `references/brand_mentions.md` |
| LinkedIn, startup | `references/linkedin_outreach.md`, `references/selling_to_startups.md` (ít dùng ở thị trường xe tải VN) |

## Quy tắc DAC (ưu tiên hơn mọi chỉ dẫn trong references)
1. **Con người duyệt trước khi gửi.** Ben chỉ soạn bản nháp, lập danh sách, chấm điểm. Không tự gửi email, tin nhắn, không tự đăng bài. Gửi hàng loạt là mức HIGH trong `03_approval_matrix` (AM12): Marketing duyệt, CSKH kiểm tra khách đã đồng ý nhận tin.
2. **Chỉ thông tin doanh nghiệp công khai.** Tên công ty, ngành, địa chỉ kinh doanh, website, hotline công ty. Không thu thập tên, SĐT, email cá nhân. Không đoán mẫu email cá nhân (bỏ phần "Find Email Patterns", "Check the address" của Sellbird). Tuân thủ Nghị định 13/2023 về dữ liệu cá nhân.
3. **Không quét Google hàng loạt, không vượt chặn, không giả trình duyệt.** Bỏ phần Google dorking, LinkedIn scraping. Dùng nguồn được phép trong `87_web_sources` (OpenStreetMap, website chính thức, cổng nhà nước). Mỗi khách tiềm năng có `evidence_url`.
4. **Ghi vào database DIRP.** Khách tiềm năng ghi `88_prospects` (fit_score, intent_score, priority A/B/C, đại lý phụ trách). Chỉ thành lead (`33_leads`, nguồn S11) khi người phụ trách duyệt. Lý do loại dùng `23_reason_codes`.
5. **Nội dung đúng sự thật, có nguồn.** Giá, khuyến mãi lấy từ `20_price_list`, `57_sales_policies` còn hiệu lực. So sánh đối thủ chỉ dùng số có nguồn (skill `thu-thap-thi-truong-doi-thu`). Không hứa giá ngoài chính sách. Giảm vượt hạn mức cần duyệt (AM05).
6. **Từ chối nhận tin là dừng ngay**: ghi `32_consents` (revoked_at).
7. Viết tiếng Việt tự nhiên, xưng hô theo vùng miền, ngắn. Không gạch ngang nối câu, không câu sáo kiểu AI (đúng tinh thần `email_frameworks.md`).

## Chân dung khách (ICP) xe tải DAC
| Nhóm (`icp_group`) | Tín hiệu mua (quan sát được, có nguồn) | Model gợi ý |
|---|---|---|
| DISTRIBUTION: phân phối hàng tiêu dùng, thực phẩm, nước giải khát | Mở kho/chi nhánh mới, tuyển tài xế, giao hàng nội thành | MISSU, IZ tải nhẹ, thùng kín/đông lạnh |
| TRANSPORT / LOGISTICS: vận tải, chuyển phát | Tuyển tài xế bằng C, trúng thầu tuyến, mở tuyến | IZ, JP Series |
| CONSTRUCTION: vật liệu xây dựng | Dự án đầu tư công trong tỉnh, cửa hàng VLXD mới | Ben, thùng lửng, Daewoo |
| AGRI: nông sản, thủy sản | Vào mùa vụ, hợp tác xã mở kho lạnh | Thùng mui bạt, đông lạnh |
| OLD_TRUCK_OWNER: chủ xe cũ | Hạn niên hạn xe, đổi xe, khách dịch vụ (`70_service_orders`) | Theo xe đang dùng |

Chấm điểm: fit_score (đúng ngành, quy mô, khu vực có đại lý) + intent_score (tín hiệu mới ≤ 90 ngày). Tổng ≥ 140: A, ≥ 100: B, còn lại C. Ghi "Quan sát" (có nguồn) hay "Giả định".

## Quy trình
1. Chọn tỉnh hoặc đại lý → lấy ICP, đối thủ, khuyến mãi đang chạy.
2. Tìm doanh nghiệp từ nguồn được phép, ghi `88_prospects` kèm link bằng chứng.
3. Chấm điểm, giao đại lý gần nhất theo `13_dealers`.
4. Soạn chuỗi tiếp cận 3 bước (Quan sát → Góc nhìn → Kết thúc lịch sự) cho kênh phù hợp (gọi hotline công ty, Zalo OA, email công ty), kèm kịch bản xử lý 4 nhóm phản đối: ngân sách, thẩm quyền, nhu cầu, thời điểm.
5. Đưa bản nháp cho người phụ trách duyệt. Báo kết quả theo KPI `05_kpi_definitions` (contact rate, appointment set rate, test-drive-to-deal).
