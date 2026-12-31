# Bản đồ thị trường xe thương mại DAC (3D)

Một file HTML duy nhất, chạy offline trên Google Chrome: bản đồ 3D 34 tỉnh/thành, hồ sơ tỉnh, Phòng chiến lược HĐQT, Radar kinh tế – tài chính, chính sách bán hàng, tồn kho, dự báo và trợ lý Ben.

> Hồ sơ thiết kế đầy đủ (kiến trúc, dữ liệu, thuật toán, từng module) để dựng lại bằng ngôn ngữ khác: [`../3DMapDAC.md`](../3DMapDAC.md).

## Dùng trên Chrome
- **Online:** https://duy123456p.github.io/dashboard-dothanh/ban-do/ → nhập mật khẩu.
- **Offline:** tải `ban-do/index.html` (hoặc gói `BanDo-DAC-3D.zip`), bấm đúp để mở bằng Chrome → nhập mật khẩu. Không cần Internet: thư viện 3D, phông chữ, ảnh địa hình, dữ liệu đều nằm trong file.
- Yêu cầu: Chrome/Edge 80 trở lên, máy có WebGL (hầu hết máy tính hiện nay). Ben phân tích AI chỉ chạy khi mở trong Claude; các báo cáo tức thì, tra cứu, công cụ khác chạy ở mọi nơi.
- Bảo mật: toàn bộ trang mã hóa AES-256-GCM (khóa PBKDF2-SHA256, 600.000 vòng), nén gzip trước khi mã hóa; giải mã tại máy, mật khẩu không gửi đi đâu. Bản chưa mã hóa (`index.html`, `artifact.html` trong thư mục này) không đưa lên repo.

## Kiến trúc
```
template.html          khung trang + bản đồ 3D (three.js) + hồ sơ tỉnh + Ben
ops.html, ops.css      khung các khối báo cáo
*.js (20 module)       mỗi module là một IIFE, giao tiếp qua window.__CV (công cụ Ben, hook, dữ liệu dùng chung)
  ops, lens, lyhoc, legal, comp, hud, sales, fc, glossary, model, inv, tx, audit, board, warplan, radar, policy, market, customers (+ chiến dịch MKT, phòng thủ khách hàng), layout
*.json                 dữ liệu (build.py ánh xạ placeholder → file trong DATA)
vendor/                three.js r147 + OrbitControls/Lines; phông Be Vietnam Pro, Chakra Petch (woff2, OFL)
logo-bbh.png           logo DAC dùng trong biên bản họp (Word/HTML)
relief.webp            ảnh nền địa hình 4096², height.webp: độ cao (R*256+G−12000 m, nén không mất dữ liệu; biển làm tròn 25 m)
build.py               ghép tất cả thành index.html tự chứa; thu gọn JS/CSS bằng esbuild
tools_lock.py, lock.html   nén + mã hóa → ../ban-do/index.html
tools_*.py             đồng bộ dữ liệu từ file Excel/ERP (xem bên dưới)
```
Thứ tự module quan trọng (MODULES trong build.py): `layout.js` chạy cuối để gom các khối vào 6 nhóm dưới bản đồ.

## Dựng và đóng gói
```bash
npm install                      # một lần: cài esbuild (thu gọn JS/CSS)
python3 build.py                 # → index.html (≈ 3,8 MB, tự chứa)
MAP_PASSWORD='…' python3 tools_lock.py   # → ../ban-do/index.html (≈ 2,6 MB, đã khóa)
```
Nhập đúng mật khẩu đang dùng = chỉ khóa lại nội dung; mật khẩu mới không được trùng mật khẩu cũ (lịch sử lưu dạng băm trong `ban-do/.mat-khau-da-dung.json`).

### Đổi mật khẩu (khuyến nghị 9:00 sáng mỗi ngày)
GitHub → Settings → Secrets and variables → Actions → sửa `MAP_PASSWORD` → tab Actions → "Đổi mật khẩu bản đồ 3D" → Run workflow. Mỗi lần cập nhật code trên `main`, workflow tự dựng và khóa lại.

## Đồng bộ dữ liệu
| Lệnh | Nguồn | Kết quả |
|---|---|---|
| `python3 tools_sync_erp.py` | ERP Netlify (TDBH, CSI, KH 2027) | `sales.json` |
| `python3 tools_sync_sales_xlsx.py <file.xlsx>` | giao dịch từng xe | `tx.json` (không số khung, hợp đồng) |
| `SRC_NAME='…' python3 tools_sync_inventory.py <file.xlsx>` | tồn đại lý (MoM Tồn SR) | `inventory.json` |
| `python3 tools_sync_bonus.py <file.xlsx>` | báo cáo thưởng 2026 | `bonus2026.json`, cập nhật `network.json`, `provinces.json`; rà số khung trùng (chỉ tính cho đại lý bán sau cùng); không tên TVBH, số khung |
| `python3 tools_sync_places.py <dt_places.json>` | bản đồ nhúng trên dothanhauto.com | địa chỉ, tọa độ đại lý, trạm |
| `python3 tools_nien_giam_34.py ng.txt out.json` | Niên giám Thống kê 2025 | GRDP, bán lẻ, dân số theo 34 tỉnh |
| `python3 tools_thu_nhap_34.py ng.txt out.json` | Niên giám (bảng 348) | thu nhập 2025 theo 34 tỉnh |
| `python3 tools_sync_market.py <DKM.xlsx> <IZ.pptx> <KAMA.pptx>` | file đăng ký mới từng xe + báo cáo thị trường DAC tháng | `market2026.json`, ĐK thực theo tỉnh trong `provinces.json` |
| `python3 tools_sync_compnet.py <thư mục html>` | daehan.vn (Teraco), danh bạ đại lý Oto360 | `compnet.json` mục `dealers`: đại lý đối thủ theo 34 tỉnh, link Google Maps |
| `python3 tools_sync_customers.py <KU_SALES.xlsx> <osm_coords.json> <geo_cache.json> <DATA_TVBH_*.xlsx…>` | danh sách khách tiềm năng (OpenStreetMap), file thưởng TVBH 2023–2026 | `customers.json`: khách tiềm năng có tọa độ; khách đã mua đếm theo năm, tỉnh, huyện (không tên, SĐT cá nhân, số khung, biển số) |
| `python3 tools_sync_factory.py <FILE XE TỔNG HỢP.xlsx> <BC NHẬP-XUẤT-TỒN.xlsx>` | kho thành phẩm DAC (Y:\TỒN KHO THÀNH PHẨM\2026) | `factory.json`: tồn theo model, thùng, màu, tuổi tồn; sản xuất dở dang; nhập – xuất kỳ; sell-in theo đại lý × tháng; đối chiếu TDBH. Tự chạy 8h30: `auto/CAI_DAT_8H30.md` |
| `python3 tools_sync_eol.py <năm>` | tra cứu xe hết niên hạn (app.vr.org.vn) | cơ cấu hãng, năm SX xe tải hết niên hạn theo tỉnh (chỉ số đếm) |
| `python3 tools_sync_mkt.py <ChienDich_MKT_CaNuoc_2027.xlsx> <geo_cache.json>` | file chiến dịch MKT offline 2027 | `mkt2027.json`: kế hoạch 34 tỉnh (tính lại theo Giả định), lịch sự kiện có định vị, DN tiềm năng có tọa độ |
| `python3 tools_sync_kimlong.py <showroom.html> <tram-dich-vu.html>` | kimlongmotor.vn (hệ thống showroom, trạm dịch vụ) | `compnet.json`: 26 showroom, 13 trạm Kim Long có tọa độ; đánh dấu trùng địa chỉ đại lý Đô Thành |
| `python3 tools_sync_dealers_web.py <thư mục tải trang>` | website chính thức Foton, VEAM, TMT, Isuzu, SRM (trang đại lý; tải bằng trình duyệt như người xem) | `compnet.json`: thay danh sách đại lý của hãng, tọa độ do hãng công bố hoặc định vị OSM, link Google Maps của hãng |
| `python3 tools_sync_jac_xlsx.py <Danh_sach_Dai_ly_JAC_Toan_Quoc.xlsx>` | Danh sách đại lý, trạm bảo hành JAC (anh Duy gửi) | `compnet.json`: 55 đại lý, 6 trung tâm bảo hành/kho phụ tùng JAC; tọa độ cũ khi trùng địa chỉ, còn lại định vị OpenStreetMap đúng tỉnh; bấm mở link Google Maps trong file |
| `python3 tools_sync_thaco_web.py <r_thacosr.html>` | thacotruck.com.vn/showrooms (trang đã hiển thị, lưu bằng tests/grab2.js) | `compnet.json`: 64 đại lý THACO AUTO (tải, bus), 69 xưởng dịch vụ, tọa độ hãng; địa chỉ cũ khi cách dưới 1,5 km; giữ điểm anh Duy đã xác nhận |
| `python3 tools_sync_8hang_xlsx.py <Danh_Sach_Dai_Ly_8_Hang_Xe_4_Vung_2026.xlsx>` | Danh sách 8 hãng, 4 vùng (anh Duy gửi) | `compnet.json`: bổ sung điểm chưa có (giữ tọa độ hãng với điểm đã có, chỉ điền địa chỉ thiếu); thêm hãng Dongfeng (Hoàng Huy), TQ Wuling |
| `python3 tools_sync_master_xlsx.py <DAC_Competitor_Nationwide_Master_UPDATED.xlsx>` | File Master đối thủ (anh Duy gửi) | `compnet.json`: bổ sung điện thoại, website, Facebook, email kinh doanh cho điểm đã có; thêm hãng VM Motors (28 điểm) |
| `python3 tools_resolve_shortlinks.py [--online]` | Link maps.app.goo.gl của hãng (SRM); `shortlinks_cache.json` | Mở link rút gọn (chỉ đọc chuyển hướng 302): lấy trang địa điểm Google mà hãng gắn; tọa độ đúng tỉnh → vị trí chuẩn ("tọa độ từ link Google Maps của hãng"); link mở thẳng trang địa điểm, giữ link rút gọn ở `mapShort` |
| `python3 tools_gmaps_links.py` | compnet.json | Chuẩn hóa link Google Maps (dạng Maps URLs `search/?api=1`, mở thẳng ứng dụng trên điện thoại): tọa độ chính xác → link tọa độ; tọa độ cấp phường → tìm theo tên, địa chỉ; giữ link rút gọn của hãng; bỏ bản ghi trùng y hệt. Chạy sau tools_sync_*, trước tools_shared_dealers.py |
| `python3 tools_neighbors.py <sel.json>` | Natural Earth 1:10m (npm world-atlas@2.0.2, topojson-client) | `neighbors.json`: biên giới 12 nước láng giềng cắt theo vùng bản đồ mở rộng (bỏ đoạn trùng mép khung), 30 nhãn địa danh tiếng Việt |
| `python3 tools_audit_customers.py` | mkt2027.json, customers.json | Rà link địa chỉ khách hàng: cột `geoq` (ok, chung, lech, thieu, gan) dùng cho nhãn vị trí, lọc "cần kiểm tra", CSV đi thị trường; ghi `customers_audit.json` |
| `python3 tools_sync_t11_retail.py <ban_le_t11.tsv>` | Danh sách xuất hóa đơn bán lẻ tháng (mỗi dòng một xe) | `sales.json` t11 (theo đại lý, model, nhóm, tuần, kết quả kiểm tra); `network.json`: leT11, leCum11 = lũy kế T1–T11 (leCum giữ T1–T10 để so KH, TDBH cùng kỳ). Số khung chỉ dùng kiểm tra trùng, model, đời xe; không lưu |
| `python3 tools_reconcile_sales.py` | sales.json (TDBH, t11, CSI), network.json, bonus2026.json, tx.json | `reconcile.json`: đối soát bán lẻ 2026 đại lý × tháng × dòng xe giữa TDBH, hóa đơn (báo cáo thưởng, T11), ERP (thanh toán 100%), CSI; danh sách chênh lệch ≥ 3 xe hoặc ≥ 10% kèm nguyên nhân đã biết. Chạy sau mỗi lần nạp số bán hàng |
| `python3 tools_cover_63.py <geoBoundaries-VNM-ADM1.geojson>` | Ranh giới 63 tỉnh cũ (geoBoundaries gbOpen VNM ADM1, CC BY 4.0), network.json, compnet.json, provinces.json, plan2027.json | `plan2027.json` cover63: kế hoạch 2027 mỗi tỉnh cũ có ít nhất một đại lý (đã có cấp 1/cấp 2, có trong 13 điểm cấp 1 mới, trống → mở 3 đợt 01/04, 01/07, 01/10/2027; vị trí đề xuất gần cụm đối thủ; năm đầu ≈ 3% thị trường tỉnh cũ) và dòng cầu nối "Phủ kín 63 tỉnh cũ"; `old63.json` ranh giới tỉnh cũ giản lược cho Chiến trường 2D. Chạy sau `tools_plan_2027.py`. Tỉnh mới trong dữ liệu là chuẩn; điểm sát ranh in ra để soát tay (BY_ADDR ghi đè theo địa chỉ) |
| `python3 tools_kh2027_duyet.py` (chạy sau `tools_plan_2027.py`, `tools_cover_63.py`, `tools_sync_erp.py`) | **Không chạy lại khi chưa sửa `LV`: tổng mới 01/01/2027 là 3.688 / 5.188 xe, ghi thẳng ở `plan2027.json` → `target`.** KHKD 2027 đã duyệt 12/12/2026 (mục 1.4, phụ lục đại lý cấp 1 mới) | `plan2027.json`: 3 mốc 3.168 / 3.638 / 5.678 xe, vùng, quý, nhóm model, cầu nối, chỉ tiêu tháng, 10 điểm cấp 1 mới theo thứ tự duyệt, trạng thái 63 tỉnh cũ; `sales.json`: KH 2027 = KPI 3.638 (thay KH ERP 5.795 cũ). Chỉ tiêu từng đại lý là phân bổ tham chiếu tổng vùng, chờ phòng KD chốt |
| `bash tools_pixelfx.sh <thư mục pixelfx>` | Repo [patch-gg/pixelfx](https://github.com/patch-gg/pixelfx) (MIT) đã clone | `vendor/pixelfx-dac.min.js` (~48 KB, biến `PixelFX`): lõi + collect-burst, firework-burst, pixel-dissolve cho `fx.js` (hiệu ứng mở màn, bấm chọn tỉnh, đại lý, pháo hoa mốc kế hoạch 2027; màu navy, cyan, vàng Đô Thành). Skill `.claude/skills/pixelfx` |
| `node tools_export_md.js index.html dump.json` rồi `python3 tools_export_md.py dump.json <ra.md>` | index.html đã build, các file JSON dữ liệu | File MD hiện trạng kinh doanh Đô Thành + đối thủ để nạp app kiểm thử: quy ước, độ tươi dữ liệu, mạng lưới, giá, báo cáo toàn quốc, kế hoạch 2027, đối thủ (khuyến mãi, tin mới, mạng lưới theo tỉnh), hồ sơ và mặt trận 50 đại lý, 34 tỉnh. Tự che SĐT, tên người trong địa chỉ, số khung; không xuất khách hàng, LEAD, tên TVBH |
| `python3 tools_demog_parse.py <thư mục txt> data_src/demog_raw.json` rồi `python3 tools_demog.py provinces.json demog.json data_src/demog_raw.json data_src/demog_lfs.json` | PDF Cục Thống kê chuyển bằng `pdftotext -layout`: [DSGK 2024](https://www.nso.gov.vn/wp-content/uploads/2024/12/Dieu-tra-Dan-so-giua-ky-2024-31.12-1.pdf) (Biểu 1, 5), Niên giám 2025, [Báo cáo LĐVL 2024](https://www.nso.gov.vn/wp-content/uploads/2026/05/01-Sach-Bao-cao-lao-dong-viec-lam-2024.pdf) (Table 5, 10 theo vùng) | `demog.json` cho lớp **Dân số – tuổi, giới tính, lao động** (lens.js): cơ cấu 0-14/15-64/65+, chỉ số già hóa, phụ thuộc, tỷ số giới tính, TFR, tuổi thọ, di cư, lao động theo tuổi, ngành, nghề. Tỉnh gộp: cộng dồn, tỷ lệ bình quân gia quyền |
| `python3 tools_dirp_master.py <ra.xlsx> [--users DATA_KD.xlsx]` | network.json, provinces.json, plan2027.json, bonus2026.json, products.json, competitors.json, compnet.json, old63.json; file mẫu Google Sheets của anh Duy; đặc tả DIRP v1.0 | **DAC DIRP Database** 73 sheet: danh mục thật (34 tỉnh, 63 tỉnh cũ, 50 đại lý, trạm, model, giá, đối thủ), CRM-lead-bán hàng, đại lý & trade, marketing, dịch vụ, tài chính, thị trường, AI Agent, ma trận phê duyệt, luồng trạng thái, KPI, kiểm tra liên kết mã. |
| `python3 tools_shared_dealers.py` | compnet.json + network.json | trường `sharedDT`, `multi`: điểm đối thủ trùng địa chỉ hoặc là chi nhánh (anh Duy xác nhận) của đại lý Đô Thành = đại lý đa thương hiệu, sao đỏ; `rivalNear`: đối thủ sát đại lý cấp 1 chỉ bán Đô Thành (ĐT Đà Nẵng); `orig` giữ tọa độ gốc trước khi ghim |
| `python3 tools_relief.py` | DEM AWS Terrain Tiles | `relief.webp`, `height.webp` |

Sau mỗi lần đồng bộ: `python3 build.py` rồi `tools_lock.py`.

## Nguồn dữ liệu
Mỗi chỉ số trên bản đồ có link nguồn (Cục Thống kê, Niên giám 2025, biểu KT-XH tháng, NHNN, Bộ Tài chính, VPA, Cục CSGT, VAMA, báo địa phương) hoặc ghi rõ "ước tính" / "file nội bộ DAC". `sources.json`, `provstats.json`, `radar.json` lưu nguồn và kỳ số liệu.
