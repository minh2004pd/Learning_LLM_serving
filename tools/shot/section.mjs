import { chromium } from "playwright";
const [file, sel, out] = process.argv.slice(2);
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1280, height: 900 } });
await p.goto("file://" + file); const el = await p.$(sel);
const box = await el.boundingBox();
await p.screenshot({ path: out, clip: { x: 230, y: box.y, width: 1000, height: 2600 }, fullPage: true });
await b.close(); console.log("y=", Math.round(box.y));
