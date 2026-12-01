// Nạp trước mọi kịch bản (node -r ./tests/_slow.js): tăng thời gian chờ mặc định của Playwright (mở trang, bấm, chụp) lên 180 giây
// vì máy kiểm thử không có GPU (SwiftShader) và khi chạy song song có thể rất chậm. Không đổi logic kiểm tra.
const pw = require('playwright'); const T = +process.env.PW_TIMEOUT || 180000;
const L = pw.chromium.launch.bind(pw.chromium);
pw.chromium.launch = async (...a) => { const b = await L(...a);
  const NP = b.newPage.bind(b), NC = b.newContext.bind(b);
  const fix = p => { p.setDefaultTimeout(T); p.setDefaultNavigationTimeout(T); return p; };
  b.newPage = async (...x) => fix(await NP(...x));
  b.newContext = async (...x) => { const c = await NC(...x); c.setDefaultTimeout(T); c.setDefaultNavigationTimeout(T); const P = c.newPage.bind(c); c.newPage = async (...y) => fix(await P(...y)); return c; };
  return b; };
