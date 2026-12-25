import { chromium } from "playwright";
const B = "https://minh2004pd.github.io/Learning_LLM_serving/lectures/ch01-inference-basics/";
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1280, height: 760 } });
const errs = []; p.on("pageerror", e => errs.push(String(e))); p.on("response", r => { if (r.status() >= 400) errs.push(r.status() + " " + r.url()); });
await p.goto(B + "slides.html#12", { waitUntil: "networkidle" }); await p.screenshot({ path: process.argv[2] + "/live_slide12.png" });
await p.keyboard.press("n"); await p.waitForTimeout(200); await p.screenshot({ path: process.argv[2] + "/live_slide12_notes.png" });
await p.goto(B + "interactive/kv-cache.html", { waitUntil: "networkidle" }); for (let i = 0; i < 3; i++) await p.click("#next");
await p.screenshot({ path: process.argv[2] + "/live_kv.png" });
console.log("live errors:", errs.length ? errs : "none"); await b.close();
