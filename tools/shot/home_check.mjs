// Mọi trang phải có link về trang chủ (index.html gốc) NHÌN THẤY được, cả trên máy tính và điện thoại.
// node home_check.mjs <file.html> [...]
import { chromium } from "playwright";
import path from "node:path";
const ROOT = path.resolve("/root/serving_models/index.html");
const b = await chromium.launch();
const sizes = [["desktop", { viewport: { width: 1280, height: 800 } }], ["mobile", { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true }]];
let bad = 0;
for (const f of process.argv.slice(2)) {
  const res = [];
  for (const [name, opt] of sizes) {
    const ctx = await b.newContext(opt); const p = await ctx.newPage();
    await p.goto("file://" + path.resolve(f)); await p.waitForTimeout(400);
    const ok = await p.evaluate(root => [...document.querySelectorAll("a[href]")].some(a => {
      const u = new URL(a.getAttribute("href"), location.href);
      if (decodeURIComponent(u.pathname) !== root) return false;
      const r = a.getBoundingClientRect(), cs = getComputedStyle(a);
      return r.width > 0 && r.height > 0 && cs.visibility !== "hidden" && cs.display !== "none";
    }), ROOT);
    res.push(`${name}: ${ok ? "ok" : "THIẾU"}`); if (!ok) bad++;
    await ctx.close();
  }
  console.log(f.replace(/^.*serving_models\//, ""), "|", res.join(" · "));
}
console.log(bad ? `⚠ ${bad} chỗ thiếu link trang chủ` : "tất cả có link trang chủ");
await b.close();
