import { chromium } from "playwright";
import path from "node:path";
const O = process.argv[2], D = "/root/serving_models/lectures/ch01-inference-basics/interactive/";
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1280, height: 860 } });
const errs = []; p.on("pageerror", e => errs.push(String(e)));
await p.goto("file://" + D + "kv-cache.html");
const log = [];
for (const mode of ["#mCache", "#mNo"]) {
  await p.click(mode); await p.click("#reset");
  for (let s = 0; s <= 8; s++) {
    log.push(`${mode} s${s}: shape=${await p.textContent("#shape")} work=${await p.textContent("#work")} mem=${await p.textContent("#mem")} out=${await p.textContent("#out")}`);
    if (mode === "#mCache" && (s === 1 || s === 3)) await p.screenshot({ path: `${O}/kv_s${s}.png`, fullPage: true });
    if (mode === "#mNo" && s === 4) await p.screenshot({ path: `${O}/kv_nc_s4.png`, fullPage: true });
    await p.click("#next");
  }
}
await p.goto("file://" + D + "vram-calculator.html");
for (const [preset, T, B] of [["Qwen2.5-0.5B-Instruct", 12, 1], ["Llama-3.1-8B (GQA)", 13, 20], ["Qwen2.5-1.5B-Instruct", 15, 4]]) {
  await p.selectOption("#preset", preset); await p.fill("#T", String(T)); await p.locator("#T").dispatchEvent("input");
  await p.fill("#B", String(B)); await p.locator("#B").dispatchEvent("input");
  log.push(`${preset} T=2^${T} B=${B}: W=${await p.textContent("#wv")} kv/tok=${await p.textContent("#kv1")} KV=${await p.textContent("#kvv")} total=${await p.textContent("#tv")}`);
}
await p.screenshot({ path: `${O}/vram.png`, fullPage: true });
console.log(log.join("\n")); console.log("JS errors:", errs.length ? errs : "none");
await b.close();
