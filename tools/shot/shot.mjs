// Chụp từng slide của slides.html: node shot.mjs <slides.html> <outdir> [slide numbers...]
import { chromium } from "playwright";
import path from "node:path";
const [file, out, ...nums] = process.argv.slice(2);
const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: 1280, height: 720 } });
const errors = [];
p.on("pageerror", e => errors.push(String(e)));
p.on("requestfailed", r => errors.push("failed: " + r.url()));
await p.goto("file://" + path.resolve(file));
const total = await p.evaluate(() => document.querySelectorAll(".slide").length);
const list = nums.length ? nums.map(Number) : [...Array(total).keys()].map(i => i + 1);
for (const n of list) {
  await p.evaluate(k => go(k - 1), n);
  await p.waitForTimeout(150);
  await p.screenshot({ path: `${out}/slide${String(n).padStart(2, "0")}.png` });
}
console.log("slides:", total, "| errors:", errors.length ? errors : "none");
await b.close();
