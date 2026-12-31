// Slidedoc: node qa_open.mjs <slides.html> — mở mọi đáp án "Tự kiểm tra" rồi kiểm tra không đè dòng "Nhớ" / mép slide.
import { chromium } from "playwright";
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1280, height: 760 } });
await p.goto("file://" + (await import("node:path")).resolve(process.argv[2])); await p.waitForTimeout(500);
const n = await p.evaluate(() => document.querySelectorAll(".slide").length);
for (let i = 0; i < n; i++) {
  const r = await p.evaluate(i => { go(i); const s = document.querySelectorAll(".slide")[i]; const qs = s.querySelectorAll(".qa"); if (!qs.length) return null;
    qs.forEach(q => q.classList.add("open")); const t = s.querySelector(".take"); const lim = t ? t.getBoundingClientRect().top : s.getBoundingClientRect().bottom - 8;
    let m = 0; qs.forEach(q => m = Math.max(m, q.getBoundingClientRect().bottom)); qs.forEach(q => q.classList.remove("open")); return Math.round(m - lim); }, i);
  if (r !== null) console.log(`slide ${i + 1}: ${r > 0 ? "ĐÈ " + r + "px" : "ok (" + r + ")"}`);
}
await b.close();
