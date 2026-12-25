// Chụp từng slide của slides.html: node shot.mjs <slides.html> <outdir> [slide numbers...]
import { chromium } from "playwright";
import path from "node:path";
const [file, out, ...nums] = process.argv.slice(2);
const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: 1280, height: 720 } });
const errors = [], overflow = [];
p.on("pageerror", e => errors.push(String(e)));
p.on("requestfailed", r => errors.push("failed: " + r.url()));
await p.goto("file://" + path.resolve(file));
const total = await p.evaluate(() => document.querySelectorAll(".slide").length);
const list = nums.length ? nums.map(Number) : [...Array(total).keys()].map(i => i + 1);
for (const n of list) {
  await p.evaluate(k => go(k - 1), n);
  await p.waitForTimeout(150);
  await p.screenshot({ path: `${out}/slide${String(n).padStart(2, "0")}.png` });
  // QA tự động: nội dung tràn khung slide (canvas 1280x720) hoặc phần tử vượt mép
  const ov = await p.evaluate(() => {
    const vis = [...document.querySelectorAll(".slide")].filter(x => getComputedStyle(x).display !== "none");
    if (vis.length !== 1) return [`${vis.length} slide cùng hiển thị (phải là 1)`];
    const s = document.querySelector(".slide.on"); if (!s) return [];
    const r = s.getBoundingClientRect(), bad = [];
    if (s.scrollHeight > s.clientHeight + 2) bad.push(`slide cao ${s.scrollHeight} > ${s.clientHeight}`);
    s.querySelectorAll("*").forEach(e => { if (e.closest("aside.notes")) return; const b = e.getBoundingClientRect();
      if (b.width && (b.right > r.right + 1 || b.bottom > r.bottom + 1)) bad.push(e.tagName + "." + e.className + " vượt mép"); });
    s.querySelectorAll("pre").forEach(e => { if (e.scrollHeight > e.clientHeight + 2) bad.push("pre tràn " + e.scrollHeight + ">" + e.clientHeight); });
    return [...new Set(bad)].slice(0, 4);
  });
  if (ov.length) overflow.push(`slide ${n}: ${ov.join("; ")}`);
}
console.log("slides:", total, "| errors:", errors.length ? errors : "none");
console.log("overflow:", overflow.length ? "\n  " + overflow.join("\n  ") : "none");
await b.close();
