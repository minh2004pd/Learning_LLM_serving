// Slidedoc: node overlap.mjs <slides.html> — dò: nội dung .doc đè lên tiêu đề/lead; tiêu đề có dòng cuối chỉ 1 từ
import { chromium } from "playwright";
import path from "node:path";
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1280, height: 760 } });
await p.goto("file://" + path.resolve(process.argv[2])); await p.waitForTimeout(500);
const n = await p.evaluate(() => document.querySelectorAll(".slide").length); const bad = [];
for (let i = 0; i < n; i++) {
  const r = await p.evaluate(i => {
    go(i); const s = document.querySelectorAll(".slide")[i], out = [];
    const h = s.querySelector("h2, h1"); const lead = s.querySelector(".lead"); const doc = s.querySelector(".doc");
    const top = Math.max(h ? h.getBoundingClientRect().bottom : 0, lead ? lead.getBoundingClientRect().bottom : 0);
    if (doc) for (const e of doc.querySelectorAll(".ev > *, .ex > *")) { const rb = e.getBoundingClientRect(); if (rb.height && rb.top < top - 1) out.push(`${e.tagName}.${e.className} đè tiêu đề ${Math.round(top - rb.top)}px`); }
    if (h) { const rg = document.createRange(); rg.selectNodeContents(h); const rects = [...rg.getClientRects()]; const lastTop = Math.max(...rects.map(x => x.top));
      const lastLine = rects.filter(x => Math.abs(x.top - lastTop) < 4); const w = lastLine.reduce((a, x) => a + x.width, 0);
      if (rects.length > 1 && new Set(rects.map(x=>Math.round(x.top))).size > 1 && w < 90) out.push(`tiêu đề dòng cuối ngắn ${Math.round(w)}px`); }
    return out;
  }, i);
  if (r.length) bad.push(`slide ${i + 1}: ${r.join("; ")}`);
}
console.log(bad.length ? bad.join("\n") : "overlap: ok"); await b.close();
