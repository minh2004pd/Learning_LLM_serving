// Kiểm tra interactive/roofline.html của Ch3: node roofline_test.mjs <out_dir>
import { chromium } from "playwright";
const O = process.argv[2], F = "file:///root/serving_models/lectures/ch03-roofline-overhead/interactive/roofline.html";
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1280, height: 900 } });
const errs = []; p.on("pageerror", e => errs.push(String(e)));
await p.goto(F);
const set = async (id, v) => { await p.fill("#" + id, String(v)); await p.locator("#" + id).dispatchEvent("input"); };
for (const m of [0, 6, 12]) { await set("s_M", m); console.log("matmul M=2^" + m, "→", await p.textContent("#verdict"), "|", (await p.textContent("#tbl")).replace(/\s+/g, " ").slice(0, 200)); }
await p.locator("#op button", { hasText: "decode" }).click();
for (const [mode, bb] of [["eager", 0], ["eager", 6], ["static", 0], ["static", 6]]) {
  await p.locator("#mode button", { hasText: mode }).click(); await set("s_b", bb);
  console.log("decode", mode, "b=2^" + bb, "→", await p.textContent("#verdict"), "|", (await p.textContent("#tbl")).replace(/\s+/g, " ").slice(-120));
}
await p.locator("#mode button", { hasText: "eager" }).click(); await set("s_b", 0); await p.screenshot({ path: `${O}/roofline_sim.png`, fullPage: true });
console.log("JS errors:", errs.length ? errs : "none"); await b.close();
