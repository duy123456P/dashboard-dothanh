// Hàm vẽ khối 3D (SVG -> PNG bằng sharp). Đơn vị đầu vào: inch. Mỗi ảnh có pixel "salt" theo số slide.
const sharp = require("sharp");
const DPI = 160;
const px = (v) => Math.round(v * DPI);
let SALT = 1;
const setSalt = (n) => { SALT = n; };
const salt = () => `<rect x="${SALT * 3}" y="1" width="1" height="1" fill="#ffffff" opacity="0.004"/>`;

async function render(svg) {
  return sharp(Buffer.from(svg), { density: 72 }).png().toBuffer();
}
const wrap = (W, H, defs, body) =>
  `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}"><defs>${defs}` +
  `<filter id="sh" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="${px(0.06)}"/></filter>` +
  `<filter id="gl" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="${px(0.18)}"/></filter>` +
  `</defs>${body}${salt()}</svg>`;

const STY = {
  navy: { a: "21406B", b: "0F1D36", ext: "07101F", st: "35C2D6", op: 1 },
  navyG: { a: "21406B", b: "0F1D36", ext: "07101F", st: "D4A94F", op: 1 },
  gold: { a: "F2D98F", b: "B8862E", ext: "6E4E15", st: "FFF3C8", op: 1 },
  cyan: { a: "6FE0EE", b: "1D8FA3", ext: "0C4C58", st: "C9F6FC", op: 1 },
  teal: { a: "4FC9A8", b: "16806A", ext: "0B4A3D", st: "BFF5E6", op: 1 },
  cyanGlass: { a: "35C2D6", b: "123A5A", ext: "0A2236", st: "7FE4F0", op: 0.55 },
  deep: { a: "182B4A", b: "0A1324", ext: "050B17", st: "2A3D60", op: 1 },
  red: { a: "F08A7A", b: "B03A2E", ext: "5E1A14", st: "FFD0C8", op: 1 },
};
const grad = (id, s, x2 = 0, y2 = 1) =>
  `<linearGradient id="${id}" x1="0" y1="0" x2="${x2}" y2="${y2}"><stop offset="0" stop-color="#${s.a}" stop-opacity="${s.op}"/><stop offset="1" stop-color="#${s.b}" stop-opacity="${Math.min(1, s.op + 0.2)}"/></linearGradient>`;
const sheen = `<linearGradient id="sn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0.28"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>`;

// Thẻ 3D bo góc. Trả {buf,pad,ext}: đặt ảnh tại (x-pad, y-pad), kích thước (w+2pad, h+2pad+ext)
async function card(w, h, style = "navy", r = 0.14) {
  const s = STY[style], pad = 0.16, ext = 0.08;
  const W = px(w + 2 * pad), H = px(h + 2 * pad + ext);
  const X = px(pad), Y = px(pad), cw = px(w), ch = px(h), R = px(r), E = px(ext);
  const body =
    `<rect x="${X + px(0.03)}" y="${Y + E + px(0.05)}" width="${cw}" height="${ch}" rx="${R}" fill="#000" opacity="0.55" filter="url(#sh)"/>` +
    `<rect x="${X}" y="${Y + E}" width="${cw}" height="${ch}" rx="${R}" fill="#${s.ext}"/>` +
    `<rect x="${X}" y="${Y}" width="${cw}" height="${ch}" rx="${R}" fill="url(#g)" stroke="#${s.st}" stroke-opacity="0.85" stroke-width="${px(0.018)}"/>` +
    `<rect x="${X + px(0.03)}" y="${Y + px(0.03)}" width="${cw - px(0.06)}" height="${ch * 0.45}" rx="${R}" fill="url(#sn)"/>` +
    `<line x1="${X + R}" y1="${Y + 2}" x2="${X + cw - R}" y2="${Y + 2}" stroke="#fff" stroke-opacity="0.5" stroke-width="2"/>`;
  return { buf: await render(wrap(W, H, grad("g", s) + sheen, body)), pad, ext };
}

// Chevron (mũi tên) 3D; first=true thì đuôi phẳng
async function chevron(w, h, style = "navy", first = false) {
  const s = STY[style], pad = 0.16, ext = 0.08, n = h * 0.32;
  const W = px(w + 2 * pad), H = px(h + 2 * pad + ext);
  const pts = (dy) => {
    const P = [[0, 0], [w - n, 0], [w, h / 2], [w - n, h], [0, h]];
    if (!first) P.push([n, h / 2]);
    return P.map(([x, y]) => `${px(x + pad)},${px(y + pad) + dy}`).join(" ");
  };
  const body =
    `<polygon points="${pts(px(ext + 0.05))}" fill="#000" opacity="0.55" filter="url(#sh)"/>` +
    `<polygon points="${pts(px(ext))}" fill="#${s.ext}"/>` +
    `<polygon points="${pts(0)}" fill="url(#g)" stroke="#${s.st}" stroke-width="${px(0.018)}" stroke-linejoin="round"/>` +
    `<polygon points="${pts(0)}" fill="url(#sn)" clip-path="url(#c)"/>`;
  const clip = `<clipPath id="c"><rect x="0" y="0" width="${W}" height="${px(pad + h * 0.45)}"/></clipPath>`;
  return { buf: await render(wrap(W, H, grad("g", s) + sheen + clip, body)), pad, ext };
}

// Bánh răng: canvas vuông cạnh 2*(r+pad); tâm = tâm ảnh
async function gear(r, teeth = 12, style = "navy", holeK = 0.26) {
  const s = STY[style], pad = 0.12, C = px(r + pad), W = 2 * C;
  const ro = px(r), ri = px(r * 0.82), hole = px(r * holeK);
  let d = "";
  const N = teeth * 4;
  for (let i = 0; i < N; i++) {
    const a = (i / N) * 2 * Math.PI - Math.PI / 2;
    const rr = i % 4 === 0 || i % 4 === 1 ? ro : ri;
    d += (i ? "L" : "M") + (C + rr * Math.cos(a)).toFixed(1) + "," + (C + rr * Math.sin(a)).toFixed(1);
  }
  d += "Z" + (hole ? `M${C + hole},${C}A${hole},${hole} 0 1 0 ${C - hole},${C}A${hole},${hole} 0 1 0 ${C + hole},${C}Z` : "");
  const body =
    `<path d="${d}" fill="#000" opacity="0.5" fill-rule="evenodd" filter="url(#sh)" transform="translate(${px(0.03)},${px(0.07)})"/>` +
    `<path d="${d}" fill="#${s.ext}" fill-rule="evenodd" transform="translate(0,${px(0.05)})"/>` +
    `<path d="${d}" fill="url(#g)" fill-rule="evenodd" stroke="#${s.st}" stroke-width="${px(0.016)}"/>` +
    `<circle cx="${C}" cy="${C}" r="${px(r * 0.62)}" fill="none" stroke="#${s.st}" stroke-opacity="0.45" stroke-width="${px(0.02)}"/>` +
    `<path d="${d}" fill="url(#sn)" fill-rule="evenodd" opacity="0.6"/>`;
  return { buf: await render(wrap(W, W, grad("g", s, 1, 1) + sheen, body)), pad };
}

// Vòng tròn 3D (gradient chéo để thấy khi xoay). Canvas vuông 2*(r+pad)
async function ring(r, thick, style = "cyan", dash = false) {
  const s = STY[style], pad = 0.12, C = px(r + pad), W = 2 * C, R = px(r - thick / 2);
  const da = dash ? `stroke-dasharray="${px(0.22)} ${px(0.12)}"` : "";
  const g = `<linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#${s.a}" stop-opacity="${s.op}"/><stop offset="0.5" stop-color="#${s.b}" stop-opacity="${s.op * 0.6}"/><stop offset="1" stop-color="#${s.a}" stop-opacity="${s.op}"/></linearGradient>`;
  const body =
    `<circle cx="${C}" cy="${C + px(0.05)}" r="${R}" fill="none" stroke="#${s.ext}" stroke-width="${px(thick)}" ${da}/>` +
    `<circle cx="${C}" cy="${C}" r="${R}" fill="none" stroke="url(#g)" stroke-width="${px(thick)}" ${da}/>` +
    `<circle cx="${C}" cy="${C}" r="${R + px(thick / 2)}" fill="none" stroke="#${s.st}" stroke-opacity="0.7" stroke-width="2"/>`;
  return { buf: await render(wrap(W, W, g, body)), pad };
}

// Vòng sáng mờ (dùng cho !!ring và đường hầm)
async function haloRing(r, thick, color = "35C2D6", op = 0.35) {
  const pad = 0.3, C = px(r + pad), W = 2 * C;
  const body =
    `<circle cx="${C}" cy="${C}" r="${px(r)}" fill="none" stroke="#${color}" stroke-opacity="${op * 0.7}" stroke-width="${px(thick * 3)}" filter="url(#gl)"/>` +
    `<circle cx="${C}" cy="${C}" r="${px(r)}" fill="none" stroke="#${color}" stroke-opacity="${op}" stroke-width="${px(thick)}"/>`;
  return { buf: await render(wrap(W, W, "", body)), pad };
}

// Khối cầu vàng có quầng sáng. Canvas vuông 2*(r+pad)
async function sphere(r, style = "gold") {
  const s = STY[style], pad = 0.35, C = px(r + pad), W = 2 * C;
  const g = `<radialGradient id="g" cx="0.38" cy="0.32" r="0.75"><stop offset="0" stop-color="#FFF6D6"/><stop offset="0.35" stop-color="#${s.a}"/><stop offset="1" stop-color="#${s.ext}"/></radialGradient>`;
  const body =
    `<circle cx="${C}" cy="${C}" r="${px(r + 0.12)}" fill="#${s.a}" opacity="0.45" filter="url(#gl)"/>` +
    `<circle cx="${C}" cy="${C}" r="${px(r)}" fill="url(#g)" stroke="#${s.st}" stroke-width="2"/>` +
    `<ellipse cx="${C - px(r * 0.25)}" cy="${C - px(r * 0.42)}" rx="${px(r * 0.45)}" ry="${px(r * 0.22)}" fill="#fff" opacity="0.35"/>`;
  return { buf: await render(wrap(W, W, g, body)), pad };
}

// Lục giác 3D (chip). Canvas vuông 2*(r+pad)
async function hexChip(r, style = "gold") {
  const s = STY[style], pad = 0.1, C = px(r + pad), W = 2 * C;
  const pts = (dy) => Array.from({ length: 6 }, (_, i) => {
    const a = (Math.PI / 3) * i - Math.PI / 2;
    return `${(C + px(r) * Math.cos(a)).toFixed(1)},${(C + px(r) * Math.sin(a) + dy).toFixed(1)}`;
  }).join(" ");
  const body =
    `<polygon points="${pts(px(0.06))}" fill="#${s.ext}"/>` +
    `<polygon points="${pts(0)}" fill="url(#g)" stroke="#${s.st}" stroke-width="${px(0.014)}"/>` +
    `<polygon points="${pts(0)}" fill="url(#sn)" opacity="0.7"/>`;
  return { buf: await render(wrap(W, W, grad("g", s, 1, 1) + sheen, body)), pad };
}

// Ống thép 3D nằm ngang
async function pipe(w, h) {
  const W = px(w), H = px(h + 0.1);
  const g = `<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5D7290"/><stop offset="0.25" stop-color="#C8D6E8"/><stop offset="0.55" stop-color="#3A5072"/><stop offset="1" stop-color="#16233B"/></linearGradient>`;
  const body =
    `<rect x="0" y="${px(0.07)}" width="${W}" height="${px(h)}" rx="${px(h / 2)}" fill="#000" opacity="0.5" filter="url(#sh)"/>` +
    `<rect x="0" y="0" width="${W}" height="${px(h)}" rx="${px(h / 2)}" fill="url(#g)"/>` +
    `<rect x="0" y="${px(h * 0.42)}" width="${W}" height="${px(h * 0.08)}" fill="#35C2D6" opacity="0.55"/>`;
  return { buf: await render(wrap(W, H, g, body)), pad: 0 };
}

// Đường sóng 3D; waveY(x) trả tọa độ y (inch, tính từ mép trên ảnh) của tâm sóng
function waveSpec(w, h, amp, periods) {
  return (x) => h / 2 - amp * Math.sin((x / w) * periods * 2 * Math.PI);
}
async function wave(w, h, amp, periods, thick = 0.12) {
  const y = waveSpec(w, h, amp, periods);
  let d = "";
  for (let i = 0; i <= 200; i++) {
    const x = (w * i) / 200;
    d += (i ? "L" : "M") + px(x) + "," + px(y(x));
  }
  const g = `<linearGradient id="g" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#35C2D6"/><stop offset="1" stop-color="#E8C878"/></linearGradient>`;
  const body =
    `<path d="${d}" fill="none" stroke="#000" stroke-opacity="0.5" stroke-width="${px(thick)}" filter="url(#sh)" transform="translate(0,${px(0.08)})"/>` +
    `<path d="${d}" fill="none" stroke="#0C2E45" stroke-width="${px(thick)}" transform="translate(0,${px(0.04)})"/>` +
    `<path d="${d}" fill="none" stroke="url(#g)" stroke-width="${px(thick)}" stroke-linecap="round"/>` +
    `<path d="${d}" fill="none" stroke="#fff" stroke-opacity="0.45" stroke-width="${px(thick * 0.22)}" transform="translate(0,-${px(thick * 0.22)})"/>`;
  return { buf: await render(wrap(px(w), px(h), g, body)), y };
}

// Cánh quạt hình vành khuyên: canvas vuông 2*(r2+pad), tâm = tâm quạt. Góc độ SVG (0 = phải, -90 = lên)
async function wedge(r1, r2, a0, a1, style = "navy", label = "") {
  const s = STY[style], pad = 0.15, C = px(r2 + pad), W = 2 * C;
  const P = (r, a) => [C + px(r) * Math.cos((a * Math.PI) / 180), C + px(r) * Math.sin((a * Math.PI) / 180)];
  const gap = 1.2;
  const [x1, y1] = P(r2, a0 + gap), [x2, y2] = P(r2, a1 - gap), [x3, y3] = P(r1, a1 - gap), [x4, y4] = P(r1, a0 + gap);
  const d = `M${x1},${y1}A${px(r2)},${px(r2)} 0 0 1 ${x2},${y2}L${x3},${y3}A${px(r1)},${px(r1)} 0 0 0 ${x4},${y4}Z`;
  const am = (a0 + a1) / 2, [lx, ly] = P((r1 + r2) / 2 + 0.25, am);
  const body =
    `<path d="${d}" fill="#000" opacity="0.5" filter="url(#sh)" transform="translate(${px(0.03)},${px(0.08)})"/>` +
    `<path d="${d}" fill="#${s.ext}" transform="translate(0,${px(0.06)})"/>` +
    `<path d="${d}" fill="url(#g)" stroke="#${s.st}" stroke-width="${px(0.016)}"/>` +
    (label ? `<text x="${lx}" y="${ly}" font-family="DejaVu Sans" font-weight="bold" font-size="${px(0.42)}" fill="#${style === "gold" ? "0A1324" : "FFFFFF"}" text-anchor="middle" dominant-baseline="middle">${label}</text>` : "");
  return { buf: await render(wrap(W, W, grad("g", s, 1, 1), body)), pad };
}

// Nền slide: navy gradient, quầng cyan góc phải trên, quầng vàng góc trái dưới
async function background(dark = false) {
  const W = 1600, H = 900;
  const base = dark ? "050B17" : "0A1324";
  const body =
    `<rect width="${W}" height="${H}" fill="#${base}"/>` +
    `<rect width="${W}" height="${H}" fill="url(#lg)"/>` +
    `<circle cx="${W * 0.92}" cy="${H * 0.05}" r="${W * 0.38}" fill="url(#c1)"/>` +
    `<circle cx="${W * 0.05}" cy="${H * 1.02}" r="${W * 0.32}" fill="url(#c2)"/>`;
  const defs =
    `<linearGradient id="lg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#14233D" stop-opacity="${dark ? 0 : 0.6}"/><stop offset="1" stop-color="#050B17" stop-opacity="0.8"/></linearGradient>` +
    `<radialGradient id="c1"><stop offset="0" stop-color="#35C2D6" stop-opacity="${dark ? 0.12 : 0.22}"/><stop offset="1" stop-color="#35C2D6" stop-opacity="0"/></radialGradient>` +
    `<radialGradient id="c2"><stop offset="0" stop-color="#D4A94F" stop-opacity="${dark ? 0.1 : 0.18}"/><stop offset="1" stop-color="#D4A94F" stop-opacity="0"/></radialGradient>`;
  return render(`<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}"><defs>${defs}</defs>${body}</svg>`);
}

// Quầng sáng tròn
async function glow(r, color = "D4A94F", op = 0.5) {
  const W = px(2 * r);
  const g = `<radialGradient id="g"><stop offset="0" stop-color="#${color}" stop-opacity="${op}"/><stop offset="1" stop-color="#${color}" stop-opacity="0"/></radialGradient>`;
  return render(wrap(W, W, g, `<circle cx="${W / 2}" cy="${W / 2}" r="${W / 2}" fill="url(#g)"/>`));
}

// Logo KuBen_QC: lục giác vàng 3D với chữ QC (không dùng logo thương hiệu bên ngoài)
async function logo() {
  const r = 0.5, pad = 0.12, C = px(r + pad), W = 2 * C;
  const pts = (rr, dy) => Array.from({ length: 6 }, (_, i) => {
    const a = (Math.PI / 3) * i - Math.PI / 2;
    return `${(C + px(rr) * Math.cos(a)).toFixed(1)},${(C + px(rr) * Math.sin(a) + dy).toFixed(1)}`;
  }).join(" ");
  const g = `<linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset="0.45" stop-color="#C9D3E0"/><stop offset="0.55" stop-color="#F4F7FB"/><stop offset="1" stop-color="#8FA0B8"/></linearGradient>` +
    `<linearGradient id="g2" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#F2D98F"/><stop offset="1" stop-color="#B8862E"/></linearGradient>`;
  const body =
    `<polygon points="${pts(r, px(0.07))}" fill="#22324D"/>` +
    `<polygon points="${pts(r, 0)}" fill="url(#g)" stroke="#fff" stroke-width="2"/>` +
    `<polygon points="${pts(r * 0.78, 0)}" fill="#0A1324"/>` +
    `<polygon points="${pts(r * 0.7, 0)}" fill="none" stroke="url(#g2)" stroke-width="${px(0.03)}"/>` +
    `<text x="${C}" y="${C + px(0.02)}" font-family="DejaVu Serif" font-weight="bold" font-size="${px(0.36)}" fill="url(#g2)" text-anchor="middle" dominant-baseline="middle">QC</text>`;
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${W}"><defs>${g}</defs>${body}</svg>`;
  return { buf: await render(svg), pad };
}

module.exports = { setSalt, card, chevron, gear, ring, haloRing, sphere, hexChip, pipe, wave, waveSpec, wedge, background, glow, logo, DPI };
