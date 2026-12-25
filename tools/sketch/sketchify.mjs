// Biến SVG chính xác (tự vẽ bằng Python) thành bản "vẽ tay" bằng Rough.js — giữ nguyên vị trí, nhãn, số liệu.
//   node sketchify.mjs <in_dir> <out_dir> <file1.svg> [file2.svg ...]
// - <rect>: vẽ lại bằng rough.rectangle (nét run nhẹ, tô màu đặc để chữ dễ đọc). Rect nền toàn khung giữ nguyên.
// - <path> (ngoài <defs>): vẽ lại bằng rough.path; path gốc giữ lại nhưng trong suốt để vẫn hiện đầu mũi tên (marker).
// - <text>: đổi sang font viết tay Patrick Hand (OFL, có tiếng Việt), nhúng base64 vào SVG để hiển thị cả khi dùng <img>.
// Không áp dụng cho biểu đồ số liệu (nét run làm lệch độ dài cột) — xem skill technical-diagram-designer.
import fs from "node:fs";
import path from "node:path";
import rough from "roughjs";

const [inDir, outDir, ...files] = process.argv.slice(2);
const FONT_DIR = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../../design-system/fonts");
const faces = JSON.parse(fs.readFileSync(path.join(FONT_DIR, "patrick-hand.json"), "utf8"))
  .map(f => `@font-face{font-family:"Patrick Hand";src:url(data:font/woff2;base64,${fs.readFileSync(path.join(FONT_DIR, f.file)).toString("base64")}) format("woff2");unicode-range:${f.range};}`)
  .join("");
const gen = rough.generator();

const attrs = s => Object.fromEntries([...s.matchAll(/([\w:-]+)="([^"]*)"/g)].map(m => [m[1], m[2]]));
const attrStr = o => Object.entries(o).map(([k, v]) => `${k}="${v}"`).join(" ");
const drawPaths = (drawable, extra = {}) =>
  gen.toPaths(drawable).map(p => {
    const a = { d: p.d, stroke: p.stroke, "stroke-width": p.strokeWidth, fill: p.fill || "none" };
    if (p.fill && p.fill !== "none" && extra["fill-opacity"]) a["fill-opacity"] = extra["fill-opacity"];
    if (p.stroke !== "none" && extra["stroke-dasharray"]) a["stroke-dasharray"] = extra["stroke-dasharray"];
    return `<path ${attrStr(a)}/>`;
  }).join("");

function sketch(svg) {
  let seed = 1;
  const vb = (svg.match(/viewBox="0 0 ([\d.]+) ([\d.]+)"/) || []).slice(1).map(Number);
  // tách <defs>…</defs> để không đụng tới marker
  const defs = [];
  svg = svg.replace(/<defs>[\s\S]*?<\/defs>/g, m => { defs.push(m); return `\u0000DEFS${defs.length - 1}\u0000`; });
  svg = svg.replace(/<rect\b([^>]*?)\/>/g, (m, a) => {
    const o = attrs(a);
    const x = +o.x || 0, y = +o.y || 0, w = +o.width, h = +o.height;
    if (!w || !h || (w >= vb[0] - 1 && h >= vb[1] - 1) || w < 6 || h < 6) return m;   // nền / quá nhỏ: giữ nguyên
    const stroke = o.stroke || "none", sw = +(o["stroke-width"] || 1);
    const fill = o.fill && o.fill !== "none" ? o.fill : undefined;
    const d = gen.rectangle(x, y, w, h, { seed: seed++, roughness: 1.1, bowing: 0.8, stroke: stroke === "none" ? "none" : stroke,
      strokeWidth: stroke === "none" ? 0 : sw * 1.15, fill, fillStyle: "solid", disableMultiStroke: false });
    return `<g>${drawPaths(d, o)}</g>`;
  });
  svg = svg.replace(/<path\b([^>]*?)\/>/g, (m, a) => {
    const o = attrs(a);
    if (!o.d || !o.stroke || o.stroke === "none") return m;
    const d = gen.path(o.d, { seed: seed++, roughness: 0.9, bowing: 1.2, stroke: o.stroke, strokeWidth: +(o["stroke-width"] || 1) * 1.1, fill: undefined });
    const keep = o["marker-end"] ? `<path ${attrStr({ ...o, "stroke-opacity": "0" })}/>` : "";
    return drawPaths(d, o) + keep;
  });
  svg = svg.replace(/font-family="[^"]*"/, 'font-family="Patrick Hand, Segoe Print, cursive"');
  svg = svg.replace(/<text\b([^>]*)>/g, (m, a) => {
    const o = attrs(a);
    if (o["font-size"]) o["font-size"] = (+o["font-size"] * 1.12).toFixed(1);   // Patrick Hand nhỏ hơn Inter ở cùng cỡ
    if (o["font-family"]) delete o["font-family"];
    return `<text ${attrStr(o)}>`;
  });
  svg = svg.replace(/(<svg\b[^>]*>)/, (m) => {
    // cỡ chữ mặc định trên thẻ <svg> cũng phóng theo
    const fs0 = m.match(/font-size="([\d.]+)"/);
    const head = fs0 ? m.replace(fs0[0], `font-size="${(+fs0[1] * 1.12).toFixed(1)}"`) : m;
    return `${head}<style>${faces}</style>`;
  });
  return svg.replace(/\u0000DEFS(\d+)\u0000/g, (_, i) => defs[+i]);
}

fs.mkdirSync(outDir, { recursive: true });
for (const f of files) {
  const src = fs.readFileSync(path.join(inDir, f), "utf8");
  fs.writeFileSync(path.join(outDir, f), sketch(src));
  console.log("sketch:", path.join(outDir, f));
}
