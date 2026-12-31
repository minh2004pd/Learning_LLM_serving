// Slidedoc: nội dung không được đè lên dòng "Nhớ" (.take), nguồn (.src) hay mép slide; số lớn không được xuống dòng.
// node slide_fit.mjs <slides.html>
import { chromium } from "playwright";
import path from "node:path";
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1280, height: 760 } });
await p.goto("file://" + path.resolve(process.argv[2])); await p.waitForTimeout(500);
const n = await p.evaluate(() => document.querySelectorAll(".slide").length); const bad = [];
for (let i = 0; i < n; i++) {
  const r = await p.evaluate(i => {
    go(i); const s = document.querySelectorAll(".slide")[i], sb = s.getBoundingClientRect(), out = [];
    const stop = [s.querySelector(".take"), s.querySelector(".src")].filter(Boolean).map(e => e.getBoundingClientRect().top);
    const limit = Math.min(sb.bottom - 8, ...stop);
    for (const e of s.querySelectorAll(".ev > *, .ex > *, .ex li, .calc .r, .card, .kw > div, .qa, table, .ck label")) {
      const rb = e.getBoundingClientRect(); if (rb.height && rb.bottom > limit + 1) out.push(`${e.className || e.tagName} đè xuống ${Math.round(rb.bottom - limit)}px`);
      if (rb.right > sb.right - 20) out.push(`${e.className || e.tagName} tràn phải`);
    }
    for (const e of s.querySelectorAll(".bignum b")) if (e.getBoundingClientRect().height > parseFloat(getComputedStyle(e).fontSize) * 1.6) out.push("số lớn xuống dòng: " + e.textContent);
    for (const e of s.querySelectorAll("pre")) if (e.scrollWidth > e.clientWidth + 2) out.push("pre bị cắt ngang");
    return [...new Set(out)];
  }, i);
  if (r.length) bad.push(`slide ${i + 1}: ${r.join("; ")}`);
}
console.log(bad.length ? bad.join("\n") : "fit: ok"); await b.close();
