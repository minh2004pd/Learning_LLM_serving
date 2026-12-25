// Kiểm tra mô phỏng attention-heads.html: node heads_test.mjs <out_dir>
import { chromium } from "playwright";
const O = process.argv[2], F = "file:///root/serving_models/lectures/ch01-inference-basics/interactive/attention-heads.html";
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1280, height: 900 } });
const errs = []; p.on("pageerror", e => errs.push(String(e)));
await p.goto(F); await p.waitForTimeout(300);
const st = async tag => console.log(tag, "|", await p.textContent("#hmlbl"), "|", await p.textContent("#arclbl"),
  "| top", await p.textContent("#top"), "prev", await p.textContent("#sprev"), "sink", await p.textContent("#ssink"), "self", await p.textContent("#sself"));
const btn = p.locator("#presets button");
for (let i = 0; i < 3; i++) { await btn.nth(i).click(); await st("preset" + i); await p.screenshot({ path: `${O}/ah_${i}.png`, fullPage: true }); }
await p.selectOption("#ex", "2"); await p.locator("#heads button").nth(3).click(); await st("vi L16H3");
await p.locator("#arc text.tk").nth(10).click(); await st("vi click tok10");
await p.screenshot({ path: `${O}/ah_vi.png`, fullPage: true });
const ov = await p.evaluate(() => document.documentElement.scrollWidth > innerWidth);
console.log("horizontal overflow:", ov, "| JS errors:", errs.length ? errs : "none");
await b.close();
