// Dựng deck KuBen_QC (Executive Cinematic 3D). Chạy: node build.js -> KuBen_QC_gioi_thieu.pptx + plan.json
const pptxgen = require("pptxgenjs");
const fs = require("fs");
const fx = require("./fx3d");

const HG1 = __dirname + "/../ban-ve-nhap/HG1/";
const OUT = "KuBen_QC_gioi_thieu_tho.pptx";
const NAVY = "0A1324", CARD = "14233D", CYAN = "35C2D6", GOLD = "D4A94F", GOLD2 = "E8C878", SUB = "A9B7CC", LINE = "2A3D60";
const P = (b) => "image/png;base64," + b.toString("base64");
const shadow = () => ({ type: "outer", blur: 4, offset: 2, angle: 45, color: "000000", opacity: 0.55 });

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";
pres.author = "KuBen_QC";
pres.title = "KuBen_QC – Trợ lý AI QS/QC kết cấu";
pres.theme = { headFontFace: "Cambria", bodyFontFace: "Calibri" };

const plan = {};
const N_SLIDES = 12;
let IDX = 0;

function newSlide(master, cfg) {
  IDX += 1;
  fx.setSalt(IDX);
  const s = pres.addSlide({ masterName: master });
  plan[IDX] = Object.assign({ trans: "morph", dur: 1200, adv: null, groups: [] }, cfg);
  return s;
}
const G = (t, ...items) => plan[IDX].groups.push({ t, items });

function img(s, name, buf, x, y, w, h, extra = {}) {
  s.addImage(Object.assign({ data: P(buf), x, y, w, h, objectName: name }, extra));
}
function txt(s, name, text, x, y, w, h, o = {}) {
  s.addText(text, Object.assign({ x, y, w, h, objectName: name, isTextBox: true, fontFace: "Calibri", fontSize: 14, color: "FFFFFF", margin: 0, valign: "top" }, o));
}
async function cardAt(s, name, x, y, w, h, style = "navy") {
  const c = await fx.card(w, h, style);
  img(s, name, c.buf, x - c.pad, y - c.pad, w + 2 * c.pad, h + 2 * c.pad + c.ext);
}
async function chevAt(s, name, x, y, w, h, style, first) {
  const c = await fx.chevron(w, h, style, first);
  img(s, name, c.buf, x - c.pad, y - c.pad, w + 2 * c.pad, h + 2 * c.pad + c.ext);
}
async function roundAt(s, name, maker, cx, cy, r) {
  const g = await maker;
  const R = r + g.pad;
  img(s, name, g.buf, cx - R, cy - R, 2 * R, 2 * R);
}
function head(s, title, sub) {
  txt(s, "title__t", title, 0.6, 0.42, 12.1, 0.75, { fontFace: "Cambria", fontSize: 34, bold: true, shadow: shadow(), valign: "middle" });
  if (sub) txt(s, "sub__t", sub, 0.6, 1.18, 12.1, 0.45, { fontSize: 16, color: SUB, valign: "middle" });
  G("auto", ["title", "wipe|down", 700, 0], ...(sub ? [["sub", "fade", 500, 300]] : []));
}
let LOGO, RING;
function logoAt(s, x, y, w) { img(s, "!!logo", LOGO.buf, x, y, w, w); }
function ringAt(s, cx, cy, d, t = 0) { img(s, "!!ring", RING.buf, cx - d / 2, cy - d / 2, d, d, { transparency: t }); }
const footerLogo = (s) => logoAt(s, 0.5, 6.88, 0.45);
const RING_POS = [[12.2, 0.6], [1.0, 6.6], [12.4, 6.8], [0.6, 0.9]];
const contentRing = (s, k) => ringAt(s, RING_POS[k % 4][0], RING_POS[k % 4][1], 4.6, 55);

function notes(s, head, body) { s.addNotes(head + "\n" + body); }

(async () => {
  LOGO = await fx.logo();
  RING = await fx.haloRing(3, 0.05, CYAN, 0.45);
  const bg = await fx.background(false), bgDark = await fx.background(true);
  pres.defineSlideMaster({
    title: "CONTENT", background: { data: P(bg) },
    objects: [{ text: { text: "KuBen_QC · PON PHÚ THÁI HOLDINGS  |  2026", options: { x: 1.08, y: 6.98, w: 7, h: 0.3, fontFace: "Calibri", fontSize: 10, color: SUB, charSpacing: 2, margin: 0 } } }],
    slideNumber: { x: 12.25, y: 6.95, w: 0.6, h: 0.32, fontFace: "Cambria", fontSize: 13, bold: true, color: GOLD, align: "right" },
  });
  pres.defineSlideMaster({ title: "DARK", background: { data: P(bgDark) } });

  // ===== 1. MỞ MÀN: logo nhỏ trên nền tối =====
  let s = newSlide("DARK", { trans: "fadeBlk", dur: 1000, adv: 2200 });
  img(s, "glow__1", await fx.glow(2.2, "D4A94F", 0.45), 6.67 - 2.2, 3.75 - 2.2, 4.4, 4.4);
  ringAt(s, 6.67, 3.75, 2.2, 70);
  logoAt(s, 6.67 - 0.5, 3.75 - 0.5, 1.0);
  G("auto", ["glow", "fade", 1200, 0], ["!!logo", "pulse", 600, 600]);
  notes(s, `SLIDE 1/${N_SLIDES} | Mở màn | 2 giây | 0 lần bấm (tự chạy)`,
    "■ Ý NGHĨA: Ổn định khán phòng, logo KuBen_QC xuất hiện trên nền tối.\n■ HIỆU ỨNG & NHỊP BẤM: Quầng vàng sáng dần, logo nhịp nhẹ, tự chuyển sau 2,2 giây.\n→ CHUYỂN Ý: Đường hầm vòng sáng đưa vào chủ đề.");

  // ===== 2. ĐƯỜNG HẦM VÒNG TRÒN =====
  s = newSlide("DARK", { dur: 1800, adv: 3800 });
  const tun = [[0.9, "35C2D6"], [1.4, "1D8FA3"], [1.95, "35C2D6"], [2.55, "21406B"], [3.2, "35C2D6"], [3.9, "1D8FA3"]];
  for (let i = 0; i < tun.length; i++) {
    const h = await fx.haloRing(tun[i][0], 0.035, tun[i][1], 0.6 - i * 0.06);
    const R = tun[i][0] + h.pad;
    img(s, `t${i}__r`, h.buf, 6.67 - R, 3.75 - R, 2 * R, 2 * R);
  }
  await roundAt(s, "dash__r", fx.ring(1.6, 0.06, "gold", true), 6.67, 3.75, 1.6);
  ringAt(s, 6.67, 3.75, 6.0, 40);
  logoAt(s, 6.67 - 1.0, 3.75 - 1.0, 2.0);
  G("auto", ...tun.map((_, i) => [`t${i}`, "zoomBig", 600, i * 180]), ["dash", "zoomBig", 700, 600]);
  G("auto", ["dash", "spin", 1600, 0], ["!!logo", "pulse", 600, 300]);
  notes(s, `SLIDE 2/${N_SLIDES} | Mở màn | 4 giây | 0 lần bấm (tự chạy)`,
    "■ Ý NGHĨA: Đường hầm vòng sáng tỏa ra, logo phóng lớn ở giữa: tín hiệu bắt đầu.\n■ HIỆU ỨNG & NHỊP BẤM: 6 vòng hiện lần lượt từ trong ra, vòng gạch vàng xoay 1 vòng, logo nhịp; tự Morph sang slide chào.\n→ CHUYỂN Ý: Các khối lục giác bung ra, lộ lời chào.");

  // ===== 3. KÍNH CHÀO: lục giác bung ra =====
  s = newSlide("DARK", { dur: 1800 });
  ringAt(s, 6.67, 3.75, 6.4, 45);
  logoAt(s, 6.67 - 0.35, 0.45, 0.7);
  txt(s, "kc__t", "KÍNH CHÀO", 1.5, 2.65, 10.33, 1.25, { fontFace: "Cambria", fontSize: 66, bold: true, color: GOLD2, align: "center", valign: "middle", charSpacing: 6, shadow: shadow() });
  txt(s, "kcsub__t", "Quý Anh/Chị đến với phần giới thiệu trợ lý KuBen_QC", 1.5, 4.0, 10.33, 0.5, { fontSize: 20, color: SUB, align: "center", valign: "middle" });
  const styles = ["gold", "cyan", "navy", "teal"];
  const chips = [];
  for (let i = 0; i < 24; i++) {
    const a = i * 2.39996, rr = 0.25 + 0.2 * Math.sqrt(i) * 1.45;
    const cx = 6.67 + rr * Math.cos(a) * 1.9, cy = 3.4 + rr * Math.sin(a) * 0.95, r = 0.55 - i * 0.008;
    await roundAt(s, `hx${i}__c`, fx.hexChip(r, styles[i % 4]), cx, cy, r);
    const dx = (cx - 6.67), dy = (cy - 3.4);
    const L = Math.hypot(dx, dy) || 1;
    chips.push([`hx${i}`, `flyOut|${((dx / L) * 70).toFixed(1)}|${((dy / L) * 70).toFixed(1)}`, 1100, 400 + i * 45]);
  }
  G("auto", ...chips);
  G("auto", ["kc", "popLt", 400, 0]);
  G("auto", ["kcsub", "fade", 600, 200]);
  notes(s, `SLIDE 3/${N_SLIDES} | Chào mừng | 30 giây | 0 lần bấm (tự chạy)`,
    "■ Ý NGHĨA: Lời chào trang trọng trước khi vào nội dung.\n■ LỜI DẪN GỢI Ý: \"Kính chào anh chị. Hôm nay em giới thiệu KuBen_QC, trợ lý AI giúp đội QS/QC vẽ nhanh, kiểm chặt, và kỹ sư vẫn là người quyết định.\"\n■ HIỆU ỨNG & NHỊP BẤM: 24 khối lục giác tự bung ra bốn phía, chữ KÍNH CHÀO hiện từng chữ cái, dòng phụ mờ dần. Bấm 1 lần để sang bìa.\n→ CHUYỂN Ý: Giới thiệu tên và vai trò của trợ lý.");

  // ===== 4. BÌA =====
  s = newSlide("DARK", { dur: 1800 });
  logoAt(s, 0.6, 0.55, 0.85);
  txt(s, "kick__t", "TRỢ LÝ AI CHO QS/QC KẾT CẤU · 2026", 0.6, 1.85, 6.6, 0.4, { fontSize: 14, bold: true, color: CYAN, charSpacing: 4 });
  txt(s, "title__t", "KuBen_QC", 0.6, 2.3, 6.6, 1.2, { fontFace: "Cambria", fontSize: 60, bold: true, shadow: shadow(), valign: "middle" });
  txt(s, "sub__t", "Vẽ bản vẽ kết cấu theo quy chuẩn công ty, tự rà soát, dựng 3D kiểm tra quy chuẩn và phân tích gói thầu. Chỉ dùng công cụ miễn phí. Kỹ sư nắm quyền quyết định.", 0.6, 3.6, 6.4, 1.35, { fontSize: 18, color: SUB });
  txt(s, "who__t", [{ text: "Phạm Văn Duy", options: { bold: true, color: "FFFFFF" } }, { text: " _ Pon Phú Thái Holdings", options: { color: CYAN } }], 0.6, 5.55, 6.6, 0.45, { fontSize: 18, valign: "middle" });
  ringAt(s, 10.05, 3.75, 5.6, 15);
  img(s, "gl__c", await fx.glow(2.6, "D4A94F", 0.3), 10.05 - 2.6, 3.75 - 2.6, 5.2, 5.2);
  await cardAt(s, "hero__c", 8.15, 1.7, 3.8, 4.1, "deep");
  img(s, "hero__i", fs.readFileSync(HG1 + "HG1_long_thep_3D.png"), 8.28, 1.82, 3.54, 3.8);
  txt(s, "cap__t", "Lồng thép 3D hố ga HG1 do KuBen_QC dựng", 7.9, 6.0, 4.3, 0.35, { fontSize: 12, color: SUB, align: "center", italic: true });
  G("auto", ["kick", "fade", 500, 0], ["title", "wipe|down", 700, 200], ["sub", "fade", 600, 600]);
  G("click", ["gl", "fade", 800, 0], ["hero", "zoomBig", 800, 0], ["cap", "fade", 500, 500]);
  G("click", ["who", "fade", 500, 0], ["!!logo", "pulse", 600, 300]);
  notes(s, `SLIDE 4/${N_SLIDES} | ★ SLIDE TRỌNG TÂM (mở đề) | 1 phút | 2 lần bấm`,
    "HƯỚNG DẪN TỔNG: Thời lượng khoảng 15–20 phút trình bày + 15 phút thảo luận. Điểm dừng thảo luận ở slide 5, 6, 8, 10, 11 (5 điểm). Quy ước: Ngắn hạn = 90 ngày đến 12 tháng; Dài hạn = 3–5 năm. Cử 1 người ghi biên bản, ghi người phụ trách và thời hạn cho mỗi chốt. Bật Presenter View (Alt+F5) để xem ghi chú.\n" +
    "■ Ý NGHĨA: Giới thiệu KuBen_QC: trợ lý AI chạy trong Claude Code, chuyên cho mảng QS/QC kết cấu.\n■ ĐIỂM MẠNH CẦN NHẤN: Không tốn tiền bản quyền (ezdxf, LibreCAD, FreeCAD đều miễn phí); mọi thứ AI làm là bản nháp, kỹ sư duyệt mới lưu.\n■ LỜI DẪN GỢI Ý: \"Đây là lồng thép hố ga em giao cho KuBen_QC dựng từ bản vẽ: 97 thanh thép, 198 kg, khớp đúng bảng thống kê.\"\n■ HIỆU ỨNG & NHỊP BẤM: Tiêu đề tự chạy. Bấm 1: hình 3D phóng ra. Bấm 2: dòng tên người trình bày, logo nhịp.\n→ CHUYỂN Ý: KuBen_QC gồm 4 kỹ năng ăn khớp nhau.");

  // ===== 5. BÁNH RĂNG ĂN KHỚP: 4 kỹ năng =====
  s = newSlide("CONTENT");
  contentRing(s, 0); footerLogo(s);
  head(s, "4 kỹ năng ăn khớp, kỹ sư là trục chính", "Mỗi kỹ năng chạy độc lập nhưng dùng chung một bộ số liệu đầu vào");
  const C5 = [6.67, 4.2], rc = 1.15, rs = 0.82, off = (rc + rs - 0.14) / Math.SQRT2;
  const gpos = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => [C5[0] + a * off, C5[1] + b * off]);
  await roundAt(s, "gc__g", fx.gear(rc, 16, "gold", 0), C5[0], C5[1], rc);
  const gst = ["navy", "cyan", "navyG", "teal"];
  for (let i = 0; i < 4; i++) {
    await roundAt(s, `g${i}__g`, fx.gear(rs, 11, gst[i]), gpos[i][0], gpos[i][1], rs);
    txt(s, `g${i}__n`, String(i + 1), gpos[i][0] - 0.3, gpos[i][1] - 0.3, 0.6, 0.6, { fontFace: "Cambria", fontSize: 24, bold: true, color: "FFFFFF", align: "center", valign: "middle", shadow: shadow() });
  }
  txt(s, "gc__t", "KỸ SƯ\nQUYẾT ĐỊNH", C5[0] - 0.6, C5[1] - 0.36, 1.2, 0.72, { fontSize: 13, bold: true, color: NAVY, align: "center", valign: "middle" });
  const sk = [
    ["1  Vẽ bản vẽ kết cấu", "Mặt bằng, mặt cắt, khai triển thép, bảng thép, khung tên A3 đúng quy chuẩn công ty."],
    ["2  Tự rà soát 2D", "Bắt chữ đè, layer sai, ký hiệu thép, khung tên trống, khối lượng thép bị đổi."],
    ["3  Dựng 3D kiểm tra", "103 phần tử, 12 tiêu chí: lớp bảo vệ, bước thép, neo 30d, nối 40d, hàm lượng μ."],
    ["4  Phân tích gói thầu", "So dự toán với giá vật liệu thị trường 11/2026, gắn cờ rủi ro từng hạng mục."],
  ];
  const cpos = [[0.6, 2.0], [9.0, 2.0], [9.0, 4.75], [0.6, 4.75]];
  for (let i = 0; i < 4; i++) {
    const [x, y] = cpos[i];
    await cardAt(s, `k${i}__c`, x, y, 3.75, 1.55, i % 2 ? "navyG" : "navy");
    txt(s, `k${i}__h`, sk[i][0], x + 0.2, y + 0.14, 3.35, 0.4, { fontFace: "Cambria", fontSize: 17, bold: true, color: i === 1 || i === 2 ? GOLD2 : CYAN });
    txt(s, `k${i}__b`, sk[i][1], x + 0.2, y + 0.56, 3.35, 0.9, { fontSize: 13.5, color: "E6ECF5" });
  }
  G("click", ["gc", "spinIn|360", 900, 0]);
  G("click", ...[0, 1, 2, 3].flatMap((i) => [[`g${i}`, "spinIn|-360", 800, i * 250], [`k${i}`, "rise", 600, 300 + i * 250]]),
    ["gc", "spinLoop|3|1", 9000, 1600], ...[0, 1, 2, 3].map((i) => [`g${i}__g`, "spinLoop|4|-1", 6500, 1600]));
  notes(s, `SLIDE 5/${N_SLIDES} | ★ SLIDE TRỌNG TÂM | 2 phút | 2 lần bấm`,
    "■ Ý NGHĨA: KuBen_QC không phải 4 công cụ rời rạc: cùng một bộ số liệu (kích thước, thép, quy chuẩn) chạy qua vẽ → rà soát → 3D → giá.\n■ ĐIỂM MẠNH CẦN NHẤN: Bánh răng giữa là kỹ sư: AI quay nhanh, nhưng trục quyết định vẫn là con người.\n■ LỜI DẪN GỢI Ý: \"Sửa một con số đầu vào, bản vẽ, bảng thép, mô hình 3D và bảng giá cùng đổi theo; không còn chuyện bản vẽ một đằng, bảng thép một nẻo.\"\n" +
    "⏸ ĐIỂM DỪNG THẢO LUẬN 1/5: Trong 4 kỹ năng, kỹ năng nào gỡ được nút thắt lớn nhất của phòng mình hiện nay? • Ngắn hạn: chọn 1 kỹ năng áp dụng trước trong 90 ngày. • Dài hạn: chuẩn hóa toàn bộ quy trình QS/QC trên một bộ số liệu chung. • Chốt lại: ghi kỹ năng ưu tiên, người phụ trách, hạn chạy thử.\n" +
    "■ HIỆU ỨNG & NHỊP BẤM: Bấm 1: bánh răng vàng xoay vào. Bấm 2: 4 bánh răng ăn khớp lần lượt kèm thẻ mô tả, sau đó cả cụm quay chậm (bánh kề nhau ngược chiều).\n→ CHUYỂN Ý: Các kỹ năng này chạy theo quy trình 6 bước.");

  // ===== 6. CHEVRON TRÊN ỐNG: quy trình 6 bước =====
  s = newSlide("CONTENT");
  contentRing(s, 1); footerLogo(s);
  head(s, "Quy trình 6 bước: AI vẽ nhanh, kỹ sư quyết định", "Không bước nào được bỏ qua; bước 6 chỉ kỹ sư mới mở được");
  img(s, "pipe__p", (await fx.pipe(12.3, 0.34)).buf, 0.52, 2.62, 12.3, 0.44);
  const steps = [
    ["Kỹ sư ra lệnh", "Kích thước, thép, tiêu chuẩn áp dụng"],
    ["Đọc quy chuẩn", "Layer KC-*, chữ 2,5–7 mm, tỷ lệ 1/25, khung tên"],
    ["Vẽ bản nháp", "Chỉ ghi file _NHAP, không ghi đè bản gốc"],
    ["Tự rà soát 2D", "Chữ đè, layer, ký hiệu, khối lượng thép"],
    ["Dựng 3D kiểm tra", "12 tiêu chí trên mô hình, đếm từng thanh"],
    ["ĐỒNG Ý LƯU", "Kỹ sư duyệt hoặc nhập mật khẩu mới lưu"],
  ];
  const cw = 2.12, x0 = 0.55;
  for (let i = 0; i < 6; i++) {
    const x = x0 + i * (cw - 0.05), last = i === 5;
    await chevAt(s, `c${i}__s`, x, 2.32, cw, 1.0, last ? "gold" : i % 2 ? "cyan" : "navy", i === 0);
    txt(s, `c${i}__n`, `${i + 1}`, x + (i ? 0.4 : 0.15), 2.36, 0.4, 0.4, { fontFace: "Cambria", fontSize: 15, bold: true, color: last || i % 2 ? NAVY : GOLD2 });
    txt(s, `c${i}__t`, steps[i][0], x + (i ? 0.38 : 0.13), 2.72, cw - 0.75, 0.5, { fontSize: 13.5, bold: true, color: last || i % 2 ? NAVY : "FFFFFF", valign: "middle", fit: "shrink" });
    await cardAt(s, `d${i}__c`, x + 0.12, 3.95, cw - 0.3, 1.95, last ? "navyG" : "navy");
    txt(s, `d${i}__t`, steps[i][1], x + 0.26, 4.1, cw - 0.58, 1.65, { fontSize: 14, color: last ? GOLD2 : "E6ECF5", valign: "middle", align: "center" });
  }
  G("auto", ["pipe", "wipe|left", 800, 200]);
  G("click", ...[0, 1, 2, 3, 4, 5].map((i) => [`c${i}`, "slide|30", 550, i * 220]));
  G("click", ...[0, 1, 2, 3, 4, 5].map((i) => [`d${i}`, "rise", 500, i * 180]), ["c5__s", "pulse", 600, 1300]);
  notes(s, `SLIDE 6/${N_SLIDES} | ★ SLIDE TRỌNG TÂM | 2 phút | 2 lần bấm`,
    "■ Ý NGHĨA: Quy trình khóa cứng: AI chỉ được ghi bản nháp, phải tự rà soát 2D và 3D trước khi trình; lưu chính thức cần lệnh của kỹ sư.\n■ ĐIỂM MẠNH CẦN NHẤN: Bước 4 và 5 là 2 lớp kiểm tra độc lập (bản vẽ và mô hình); lỗi lọt lớp này bị lớp kia bắt.\n■ LỜI DẪN GỢI Ý: \"AI làm phần nặng ở bước 2 đến 5. Bước 1 và bước 6 là của kỹ sư; trách nhiệm ký vẫn là của mình.\"\n" +
    "⏸ ĐIỂM DỪNG THẢO LUẬN 2/5: Ở công ty mình, ai được quyền 'ĐỒNG Ý LƯU' cho từng loại bản vẽ? • Ngắn hạn: lập danh sách người duyệt theo cấp. • Dài hạn: gắn quyền duyệt vào hệ thống quản lý hồ sơ. • Chốt lại: ghi danh sách, người lập, hạn.\n" +
    "■ HIỆU ỨNG & NHỊP BẤM: Ống thép tự chạy ngang. Bấm 1: 6 mũi tên chạy trên ống. Bấm 2: thẻ mô tả nổi lên, mũi tên vàng nhịp.\n→ CHUYỂN Ý: Ví dụ thật: hố ga HG1.");

  // ===== 7. BÁNH RĂNG LĂN TRÊN SÓNG: HG1 =====
  s = newSlide("CONTENT");
  contentRing(s, 2); footerLogo(s);
  head(s, "Hố ga HG1 1,2×1,2×1,5 m: từ bản vẽ 2D đến kiểm tra 3D", "Thành 200, thép Φ12a200 hai lớp; số liệu do script tính, không nhập tay");
  const wv = await fx.wave(12.1, 1.3, 0.28, 1.5);
  const WX = 0.6, WY = 2.3;
  img(s, "wave__w", wv.buf, WX, WY, 12.1, 1.3);
  const phases = [["Đọc bản vẽ 2D", "Mặt bằng, mặt cắt, khai triển thép"], ["Dựng mô hình 3D", "6 khối bê tông + 97 thanh thép"], ["Kiểm tra quy chuẩn", "12 tiêu chí, so khớp bảng thép"]];
  const gx = [2.5, 6.67, 10.85], gr = 0.42;
  for (let i = 0; i < 3; i++) {
    const cy = WY + wv.y(gx[i] - WX) - gr - 0.02;
    await roundAt(s, `w${i}__g`, fx.gear(gr, 10, i === 2 ? "gold" : "cyan"), gx[i], cy, gr);
    txt(s, `w${i}__h`, `${i + 1}  ${phases[i][0]}`, gx[i] - 1.8, 3.62, 3.6, 0.36, { fontFace: "Cambria", fontSize: 16, bold: true, color: i === 2 ? GOLD2 : CYAN, align: "center" });
    txt(s, `w${i}__b`, phases[i][1], gx[i] - 1.8, 3.98, 3.6, 0.34, { fontSize: 14, color: "E6ECF5", align: "center" });
  }
  const kpi = [["103", "phần tử 3D được đếm"], ["97", "thanh thép = bảng thống kê"], ["198,18 kg", "thép mô hình = bảng thép"], ["12/12", "tiêu chí quy chuẩn đạt"]];
  for (let i = 0; i < 4; i++) {
    const x = 0.6 + i * 3.08, last = i === 3;
    await cardAt(s, `p${i}__c`, x, 4.6, 2.85, 1.65, last ? "gold" : "navy");
    txt(s, `p${i}__v`, kpi[i][0], x + 0.1, 4.7, 2.65, 0.85, { fontFace: "Cambria", fontSize: 36, bold: true, color: last ? NAVY : GOLD2, align: "center", valign: "middle" });
    txt(s, `p${i}__l`, kpi[i][1], x + 0.15, 5.55, 2.55, 0.55, { fontSize: 14, color: last ? NAVY : "E6ECF5", align: "center", valign: "middle" });
  }
  G("auto", ["wave", "wipe|left", 900, 200]);
  G("click", ...[0, 1, 2].flatMap((i) => [[`w${i}__g`, `roll|${-(gx[i] + 1) / 13.333 * 100}`, 1000, i * 350], [`w${i}__h`, "fade", 500, 700 + i * 350], [`w${i}__b`, "fade", 500, 800 + i * 350]]));
  G("click", ...[0, 1, 2, 3].map((i) => [`p${i}`, "pop", 600, i * 200]), ["p3__c", "pulse", 600, 1100]);
  notes(s, `SLIDE 7/${N_SLIDES} | Ví dụ | 1,5 phút | 2 lần bấm`,
    "■ Ý NGHĨA: Chứng minh bằng ví dụ thật: hố ga 1,2×1,2×1,5 m đi trọn 3 giai đoạn.\n■ ĐIỂM MẠNH CẦN NHẤN: Số thanh và khối lượng thép trên mô hình 3D khớp tuyệt đối với bảng thống kê (198,18 kg), vì cùng một nguồn số liệu.\n■ LỜI DẪN GỢI Ý: \"Video dựng 3D dài 16 giây, em mở cho anh chị xem sau phần này.\"\n■ HIỆU ỨNG & NHỊP BẤM: Sóng tự chạy. Bấm 1: 3 bánh răng lăn trên sóng vào vị trí, chú thích hiện. Bấm 2: 4 ô số liệu bật lên, ô 12/12 nhịp.\n→ CHUYỂN Ý: Kiểm tra 3D không chỉ để đẹp, nó đã bắt được lỗi thật.");

  // ===== 8. BẮT LỖI THẬT =====
  s = newSlide("CONTENT");
  contentRing(s, 3); footerLogo(s);
  head(s, "Kiểm tra 3D bắt được lỗi thật trước khi trình", "Bản vẽ 2D đã qua rà soát, nhưng mô hình 3D vẫn tìm ra chiều dài neo thiếu");
  await cardAt(s, "a3__c", 0.6, 1.95, 6.55, 4.62, "deep");
  img(s, "a3__i", fs.readFileSync(HG1 + "HG1_A3_xem_truoc.png"), 0.7, 2.05, 6.35, 4.42);
  const bug = [
    ["Phát hiện", "Neo chân thép đứng 300 mm < 30d = 360 mm (Φ12). Bản vẽ 2D không báo vì đây là lỗi kỹ thuật, không phải lỗi trình bày.", "red"],
    ["Xử lý", "Đổi chiều dài neo mặc định thành 400 mm, vẽ lại, rà soát 2D và 3D lại: 12/12 tiêu chí đạt.", "gold"],
    ["Kỹ sư chốt", "Tiêu chí trong script là giá trị mẫu; kỹ sư chốt theo tiêu chuẩn và yêu cầu riêng của dự án.", "navy"],
  ];
  for (let i = 0; i < 3; i++) {
    const y = 1.95 + i * 1.58, st = bug[i][2];
    await cardAt(s, `b${i}__c`, 7.6, y, 5.13, 1.36, st);
    txt(s, `b${i}__h`, bug[i][0], 7.8, y + 0.1, 4.7, 0.38, { fontFace: "Cambria", fontSize: 17, bold: true, color: st === "navy" ? CYAN : NAVY });
    txt(s, `b${i}__b`, bug[i][1], 7.8, y + 0.48, 4.75, 0.82, { fontSize: 13.5, color: st === "navy" ? "E6ECF5" : NAVY, fit: "shrink" });
  }
  G("click", ["a3", "zoomBig", 800, 0]);
  G("click", ["b0", "pop", 600, 0]);
  G("click", ["b1", "rise", 600, 0], ["b2", "rise", 600, 400], ["b1__c", "pulse", 600, 1100]);
  notes(s, `SLIDE 8/${N_SLIDES} | ★ SLIDE TRỌNG TÂM | 2 phút | 3 lần bấm`,
    "■ Ý NGHĨA: Lớp kiểm tra 3D bắt được lỗi mà rà soát bản vẽ 2D không thấy: neo thiếu 60 mm.\n■ ĐIỂM MẠNH CẦN NHẤN: Lỗi được sửa ở gốc (giá trị mặc định), không vá tay trên bản vẽ, nên lần sau không lặp lại.\n■ LỜI DẪN GỢI Ý: \"Nếu bản vẽ này ra công trường, thép chân hố ga sẽ neo thiếu. KuBen_QC báo trước khi em trình.\"\n" +
    "⏸ ĐIỂM DỪNG THẢO LUẬN 3/5: Lỗi kỹ thuật nào hay lọt qua khâu kiểm tra của mình nhất (neo, nối, lớp bảo vệ, va chạm thép)? • Ngắn hạn: đưa 5 lỗi hay gặp nhất vào danh sách tiêu chí 3D. • Dài hạn: thư viện tiêu chí theo từng loại cấu kiện, cập nhật theo tiêu chuẩn mới. • Chốt lại: người tổng hợp danh sách lỗi, hạn.\n" +
    "■ HIỆU ỨNG & NHỊP BẤM: Bấm 1: tờ A3 phóng ra. Bấm 2: thẻ đỏ 'Phát hiện' bật lên. Bấm 3: 'Xử lý' và 'Kỹ sư chốt' nổi lên, thẻ vàng nhịp.\n→ CHUYỂN Ý: Vì sao AI không thể tự ý làm sai: 4 luật an toàn.");

  // ===== 9. 4 VÒNG ĐAN XEN: luật an toàn =====
  s = newSlide("CONTENT");
  contentRing(s, 0); footerLogo(s);
  head(s, "Kỹ sư nắm quyền: 4 luật an toàn không ngoại lệ", "Viết cứng trong kỹ năng; AI không tự bỏ qua được");
  const RC = [3.6, 4.2], rr9 = 1.18, d9 = 0.95;
  const rings = [[0, -1, "cyan"], [1, 0, "gold"], [0, 1, "teal"], [-1, 0, "cyanGlass"]];
  for (let i = 0; i < 4; i++) await roundAt(s, `r${i}__r`, fx.ring(rr9, 0.16, rings[i][2]), RC[0] + rings[i][0] * d9, RC[1] + rings[i][1] * d9, rr9);
  await roundAt(s, "core__s", fx.sphere(0.55), RC[0], RC[1], 0.55);
  txt(s, "core__t", "KỸ SƯ", RC[0] - 0.55, RC[1] - 0.2, 1.1, 0.4, { fontSize: 15, bold: true, color: NAVY, align: "center", valign: "middle" });
  const lab9 = [[0, -1, "1"], [1, 0, "2"], [0, 1, "3"], [-1, 0, "4"]];
  for (let i = 0; i < 4; i++) txt(s, `r${i}__n`, lab9[i][2], RC[0] + lab9[i][0] * 1.75 - 0.25, RC[1] + lab9[i][1] * 1.75 - 0.25, 0.5, 0.5, { fontFace: "Cambria", fontSize: 22, bold: true, color: i === 1 ? GOLD2 : CYAN, align: "center", valign: "middle" });
  const rules = [
    ["Chỉ ghi file _NHAP", "Mọi bản vẽ AI sinh ra đều là bản nháp, đặt tên có hậu tố _NHAP."],
    ["Không ghi đè bản gốc", "Bản cũ được sao lưu sang thư mục riêng, không bao giờ bị xóa."],
    ["Lưu cần lệnh \"ĐỒNG Ý LƯU\"", "Hoặc mật khẩu do kỹ sư đặt. Không có lệnh thì không lưu."],
    ["Không bịa số liệu", "Thiếu số liệu thì hỏi lại; khối lượng thép phải giữ nguyên."],
  ];
  for (let i = 0; i < 4; i++) {
    const y = 1.95 + i * 1.18, gold = i === 2;
    await cardAt(s, `q${i}__c`, 7.0, y, 5.73, 1.0, gold ? "navyG" : "navy");
    txt(s, `q${i}__h`, `${i + 1}  ${rules[i][0]}`, 7.2, y + 0.08, 5.35, 0.38, { fontFace: "Cambria", fontSize: 16, bold: true, color: gold ? GOLD2 : CYAN });
    txt(s, `q${i}__b`, rules[i][1], 7.2, y + 0.48, 5.4, 0.45, { fontSize: 13.5, color: "E6ECF5" });
  }
  G("click", ...[0, 1, 2, 3].flatMap((i) => [[`r${i}__r`, "wheel", 700, i * 250], [`r${i}__n`, "fade", 400, 300 + i * 250]]), ["core", "zoomBig", 700, 1100]);
  G("click", ...[0, 1, 2, 3].map((i) => [`q${i}`, "slide|-30", 550, i * 230]), ["q2__c", "pulse", 600, 1300],
    ...[0, 1, 2, 3].map((i) => [`r${i}__r`, `spinLoop|3|${i % 2 ? -1 : 1}`, 8000, 1500]));
  notes(s, `SLIDE 9/${N_SLIDES} | Nguyên tắc | 1,5 phút | 2 lần bấm`,
    "■ Ý NGHĨA: 4 vòng đan vào nhau quanh lõi 'kỹ sư': AI chỉ hoạt động bên trong các giới hạn này.\n■ ĐIỂM MẠNH CẦN NHẤN: Luật số 3: không có lệnh 'ĐỒNG Ý LƯU' hoặc mật khẩu thì không có file chính thức nào được ghi.\n■ LỜI DẪN GỢI Ý: \"AI nhanh nhưng không được tự quyết. Trách nhiệm ký bản vẽ vẫn ở kỹ sư, nên quyền lưu cũng phải ở kỹ sư.\"\n■ HIỆU ỨNG & NHỊP BẤM: Bấm 1: 4 vòng hiện kiểu bánh xe, lõi vàng phóng ra. Bấm 2: 4 thẻ luật trượt vào, thẻ số 3 nhịp, các vòng quay chậm ngược chiều nhau.\n→ CHUYỂN Ý: Kỹ năng thứ 4: phân tích gói thầu.");

  // ===== 10. HUB + BONG BÓNG: gói thầu =====
  s = newSlide("CONTENT");
  contentRing(s, 1); footerLogo(s);
  head(s, "Phân tích gói thầu: dự toán vật liệu so với giá thị trường", "Ví dụ minh họa nhà 3 tầng · giá vật liệu tháng 11/2026");
  const H10 = [3.7, 4.2];
  const hb = await fx.haloRing(1.4, 0.04, GOLD, 0.7);
  img(s, "halo__r", hb.buf, H10[0] - 1.4 - hb.pad, H10[1] - 1.4 - hb.pad, 2 * (1.4 + hb.pad), 2 * (1.4 + hb.pad));
  await roundAt(s, "hub__s", fx.sphere(1.0), H10[0], H10[1], 1.0);
  txt(s, "hub__t", [{ text: "Dự toán VL", options: { fontSize: 14, breakLine: true } }, { text: "1,34 tỷ đ", options: { fontSize: 22, bold: true, fontFace: "Cambria" } }], H10[0] - 0.95, H10[1] - 0.45, 1.9, 0.9, { color: NAVY, align: "center", valign: "middle" });
  const bub = [["−5,3%", "Giá thấp", -135, "teal"], ["+5,3%", "Giá TB", -45, "cyan"], ["+17,5%", "Giá cao", 45, "red"], ["+8,5%", "TB + dự báo", 135, "gold"]];
  for (let i = 0; i < 4; i++) {
    const a = (bub[i][2] * Math.PI) / 180, R = 2.15, cx = H10[0] + R * Math.cos(a), cy = H10[1] + R * Math.sin(a) * 0.95;
    s.addShape(pres.shapes.LINE, { x: Math.min(cx, H10[0]), y: Math.min(cy, H10[1]), w: Math.abs(cx - H10[0]), h: Math.abs(cy - H10[1]), flipH: (cx - H10[0]) * (cy - H10[1]) < 0, line: { color: CYAN, width: 1.25, dashType: "dash", transparency: 30 }, objectName: `ln${i}__l` });
    await roundAt(s, `u${i}__s`, fx.sphere(0.68, bub[i][3]), cx, cy, 0.68);
    txt(s, `u${i}__t`, [{ text: bub[i][0], options: { fontSize: 19, bold: true, fontFace: "Cambria", breakLine: true } }, { text: bub[i][1], options: { fontSize: 12 } }], cx - 0.68, cy - 0.38, 1.36, 0.76, { color: bub[i][3] === "gold" || bub[i][3] === "cyan" ? NAVY : "FFFFFF", align: "center", valign: "middle" });
  }
  const gt = [
    ["Thiếu hụt 114,7 triệu đ", "nếu thi công theo giá TB + dự báo tăng cuối năm (+8,5% so với dự toán).", "gold", null],
    ["Xây tường gạch 220: +12,1%", "Đơn giá dự toán thấp hơn cả giá thị trường thấp nhất.", "navy", "E0533F"],
    ["Bê tông M250, M300, trát: +7,7% đến +12%", "Đưa vào kiến nghị làm rõ HSMT hoặc tính bù trong giá dự thầu.", "navy", "F0A030"],
  ];
  for (let i = 0; i < 3; i++) {
    const y = 1.95 + i * 1.55, g = gt[i][2] === "gold";
    await cardAt(s, `v${i}__c`, 7.4, y, 5.33, 1.33, gt[i][2]);
    if (gt[i][3]) s.addShape(pres.shapes.OVAL, { x: 7.6, y: y + 0.17, w: 0.26, h: 0.26, fill: { color: gt[i][3] }, line: { color: "FFFFFF", width: 1 }, objectName: `v${i}__d` });
    txt(s, `v${i}__h`, gt[i][0], gt[i][3] ? 7.98 : 7.6, y + 0.1, 4.6, 0.4, { fontFace: "Cambria", fontSize: 17, bold: true, color: g ? NAVY : "FFFFFF", fit: "shrink" });
    txt(s, `v${i}__b`, gt[i][1], 7.6, y + 0.55, 4.95, 0.7, { fontSize: 13.5, color: g ? NAVY : "E6ECF5" });
  }
  G("click", ["hub", "zoomBig", 800, 0], ["halo", "circleIn", 800, 300]);
  G("click", ...[0, 1, 2, 3].flatMap((i) => [[`ln${i}`, "fade", 400, i * 220], [`u${i}`, "pop", 600, 100 + i * 220]]));
  G("click", ...[0, 1, 2].map((i) => [`v${i}`, "rise", 600, i * 300]), ["v0__c", "pulse", 600, 1200]);
  notes(s, `SLIDE 10/${N_SLIDES} | ★ SLIDE TRỌNG TÂM | 2 phút | 3 lần bấm`,
    "■ Ý NGHĨA: Trước khi bỏ thầu, biết ngay phần vật liệu lời hay lỗ theo 4 kịch bản giá.\n■ ĐIỂM MẠNH CẦN NHẤN: Không chỉ ra tổng, mà chỉ rõ hạng mục nào hụt (gắn cờ đỏ, cam) để kiến nghị làm rõ HSMT hoặc tính bù.\n■ LỜI DẪN GỢI Ý: \"Ví dụ này: theo giá trung bình cộng dự báo cuối năm, phần vật liệu hụt gần 115 triệu đồng. Biết trước để đàm phán, không phải gánh sau.\"\n" +
    "⏸ ĐIỂM DỪNG THẢO LUẬN 4/5: Nguồn giá vật liệu nào mình tin dùng (công bố giá tỉnh, báo giá nhà cung cấp, hóa đơn gần nhất)? • Ngắn hạn: chuẩn hóa bảng giá tham chiếu cập nhật hằng tháng. • Dài hạn: kho dữ liệu giá theo vùng để dự báo trượt giá. • Chốt lại: người cập nhật bảng giá, tần suất.\n" +
    "■ HIỆU ỨNG & NHỊP BẤM: Bấm 1: lõi vàng phóng ra, vòng sáng khép quanh lõi. Bấm 2: 4 bong bóng kịch bản bật lên theo đường nét đứt. Bấm 3: 3 thẻ kết luận nổi lên, thẻ vàng nhịp.\n→ CHUYỂN Ý: Áp dụng thế nào trong 90 ngày.");

  // ===== 11. QUẠT XÒE: lộ trình 90 ngày =====
  s = newSlide("CONTENT");
  contentRing(s, 2); footerLogo(s);
  head(s, "Lộ trình áp dụng 90 ngày", "Đi từ chạy thử đến gói thầu thật; đo bằng thời gian và số lỗi");
  const FC = [1.0, 6.45], r1 = 0.7, r2 = 4.2;
  const fan = [[-90, -60, "navy", "30"], [-60, -30, "cyan", "60"], [-30, 0, "gold", "90"]];
  for (let i = 0; i < 3; i++) {
    const w = await fx.wedge(r1, r2, fan[i][0], fan[i][1], fan[i][2], fan[i][3]);
    const R = r2 + w.pad;
    img(s, `f${i}__w`, w.buf, FC[0] - R, FC[1] - R, 2 * R, 2 * R);
  }
  const road = [
    ["Ngày 1–30: Cài đặt và chạy thử", "Bấm đúp cai_dat.bat; vẽ thử 3 cấu kiện mẫu (hố ga, dầm, móng); đối chiếu với bản vẽ hiện có."],
    ["Ngày 31–60: Đưa quy chuẩn công ty vào kỹ năng", "Layer, khung tên, kiểu chữ, danh mục thép của công ty vào quy_chuan.json; chốt tiêu chí kiểm tra 3D."],
    ["Ngày 61–90: Áp dụng cho gói thầu thật", "Bóc khối lượng, phân tích giá cho 1 gói thầu; đo thời gian và số lỗi so với cách làm cũ."],
  ];
  for (let i = 0; i < 3; i++) {
    const y = 1.95 + i * 1.55, g = i === 2;
    await cardAt(s, `m${i}__c`, 6.3, y, 6.43, 1.33, g ? "gold" : "navy");
    txt(s, `m${i}__h`, road[i][0], 6.5, y + 0.1, 6.05, 0.4, { fontFace: "Cambria", fontSize: 17, bold: true, color: g ? NAVY : i ? CYAN : GOLD2 });
    txt(s, `m${i}__b`, road[i][1], 6.5, y + 0.52, 6.05, 0.75, { fontSize: 13.5, color: g ? NAVY : "E6ECF5" });
  }
  G("click", ...[0, 1, 2].map((i) => [`f${i}`, "sweep|35", 700, i * 300]));
  G("click", ...[0, 1, 2].map((i) => [`m${i}`, "slide|-30", 600, i * 300]), ["m2__c", "pulse", 600, 1200]);
  notes(s, `SLIDE 11/${N_SLIDES} | ★ SLIDE TRỌNG TÂM | 2 phút | 2 lần bấm`,
    "■ Ý NGHĨA: Kế hoạch 3 chặng 30 ngày, mỗi chặng có đầu ra kiểm chứng được.\n■ ĐIỂM MẠNH CẦN NHẤN: Chi phí công cụ bằng 0; chi phí thật là thời gian của kỹ sư để đưa quy chuẩn công ty vào kỹ năng ở chặng 2.\n■ LỜI DẪN GỢI Ý: \"Em đề xuất đo 2 con số: thời gian ra một bộ bản vẽ và số lỗi bị trả về. Sau 90 ngày, số liệu sẽ trả lời có nên mở rộng hay không.\"\n" +
    "⏸ ĐIỂM DỪNG THẢO LUẬN 5/5: Gói thầu hoặc hạng mục nào phù hợp để thí điểm ở chặng 3? • Ngắn hạn: chọn 1 gói thầu, 1 kỹ sư phụ trách, mốc đánh giá ngày 90. • Dài hạn: nhân rộng cho các dự án, đào tạo nội bộ. • Chốt lại: gói thí điểm, người phụ trách, ngày đánh giá.\n" +
    "■ HIỆU ỨNG & NHỊP BẤM: Bấm 1: 3 cánh quạt 30–60–90 xòe ra. Bấm 2: 3 thẻ kế hoạch trượt vào, thẻ vàng nhịp.\n→ CHUYỂN Ý: Cảm ơn và hỏi đáp.");

  // ===== 12. CẢM ƠN: lục giác tụ lại =====
  s = newSlide("DARK", { dur: 1800 });
  ringAt(s, 6.67, 3.6, 6.0, 40);
  logoAt(s, 6.67 - 0.4, 0.45, 0.8);
  const gat = [];
  for (let i = 0; i < 22; i++) {
    const a = (i / 22) * 2 * Math.PI, cx = 6.67 + 4.6 * Math.cos(a), cy = 3.6 + 2.45 * Math.sin(a), r = 0.32;
    await roundAt(s, `hz${i}__c`, fx.hexChip(r, styles[i % 4]), cx, cy, r);
    gat.push([`hz${i}`, `gather|${(Math.cos(a) * 60).toFixed(1)}|${(Math.sin(a) * 60).toFixed(1)}`, 1000, i * 60]);
  }
  txt(s, "ty__t", "TRÂN TRỌNG CẢM ƠN", 1.8, 2.6, 9.73, 1.05, { fontFace: "Cambria", fontSize: 50, bold: true, color: GOLD2, align: "center", valign: "middle", charSpacing: 4, shadow: shadow() });
  txt(s, "tysub__t", "Hỏi đáp và thảo luận", 1.8, 3.7, 9.73, 0.5, { fontSize: 22, color: "FFFFFF", align: "center", valign: "middle" });
  txt(s, "tywho__t", [{ text: "Phạm Văn Duy", options: { bold: true, color: "FFFFFF" } }, { text: " _ Pon Phú Thái Holdings", options: { color: CYAN } }], 1.8, 4.3, 9.73, 0.45, { fontSize: 16, align: "center", valign: "middle" });
  G("auto", ...gat);
  G("auto", ["ty", "popLt", 400, 0]);
  G("auto", ["tysub", "fade", 600, 0], ["tywho", "fade", 600, 300], ["!!logo", "pulse", 600, 600]);
  notes(s, `SLIDE 12/${N_SLIDES} | Kết | 10–15 phút hỏi đáp | 0 lần bấm (tự chạy)`,
    "■ Ý NGHĨA: Khép lại, mở phần hỏi đáp.\n■ LỜI DẪN GỢI Ý: \"Em cảm ơn anh chị đã lắng nghe. Em mời anh chị đặt câu hỏi; nếu cần, em mở video dựng 3D hố ga HG1 để xem trực tiếp.\"\n■ PHẦN HỎI ĐÁP CUỐI: Đọc lại 5 chốt đã ghi ở các điểm dừng (kỹ năng ưu tiên, người duyệt lưu, danh sách lỗi, bảng giá tham chiếu, gói thí điểm), xác nhận người phụ trách và thời hạn từng chốt.\n■ HIỆU ỨNG & NHỊP BẤM: 22 khối lục giác bay vào tụ thành vòng, chữ cảm ơn hiện từng chữ cái, dòng phụ mờ dần. Slide giữ nguyên, không tự chuyển.");

  await pres.writeFile({ fileName: OUT });
  fs.writeFileSync("plan.json", JSON.stringify(plan, null, 1));
  console.log("OK", OUT, IDX, "slides");
})().catch((e) => { console.error(e); process.exit(1); });
