// Kiểm tra mô phỏng vram-planner.html: node planner_test.mjs <out_dir>
import { chromium } from "playwright";
const O = process.argv[2], F = "file:///root/serving_models/lectures/ch02-gpu-memory/interactive/vram-planner.html";
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1280, height: 900 } });
const errs = []; p.on("pageerror", e => errs.push(String(e)));
await p.goto(F);
const set = async (id, v) => { await p.fill("#" + id, String(v)); await p.locator("#" + id).dispatchEvent("input"); };
for (const [model, pr, bt, lg] of [["Qwen2.5-1.5B-Instruct", 15, 1, "cuối"], ["Qwen2.5-1.5B-Instruct", 14, 1, "cuối"], ["Qwen2.5-0.5B-Instruct", 13, 1, "mọi vị trí"], ["Qwen2.5-0.5B-Instruct", 13, 8, "cuối"]]) {
  await p.selectOption("#model", model); await set("prompt", pr); await set("batch", bt);
  await p.locator("#logits button", { hasText: lg }).click();
  console.log(model, "prompt 2^" + pr, "batch", bt, lg, "→", await p.textContent("#verdict"), "|", (await p.textContent("#tbl")).replace(/\s+/g, " ").slice(0, 160));
}
await p.screenshot({ path: `${O}/planner.png`, fullPage: true });
console.log("JS errors:", errs.length ? errs : "none");
await b.close();
