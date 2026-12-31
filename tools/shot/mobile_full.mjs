// Chụp cả trang ở cỡ iPhone (390 px): node mobile_full.mjs <file.html> <out.png>
import { chromium } from "playwright";
import path from "node:path";
const [f, out] = process.argv.slice(2);
const b = await chromium.launch();
const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 1, isMobile: true, hasTouch: true });
const p = await ctx.newPage(); const errs = []; p.on("pageerror", e => errs.push(String(e)));
await p.goto("file://" + path.resolve(f)); await p.waitForTimeout(500);
await p.screenshot({ path: out, fullPage: true });
console.log("height", await p.evaluate(() => document.documentElement.scrollHeight), "| JS:", errs.length ? errs : "ok");
await b.close();
