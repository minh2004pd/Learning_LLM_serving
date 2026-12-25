// Chụp một trang HTML (cả trang): node page.mjs <file.html> <out.png> [dark|light] [width]
import { chromium } from "playwright";
import path from "node:path";
const [file, out, theme = "light", width = "1280"] = process.argv.slice(2);
const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: +width, height: 800 }, colorScheme: theme });
const errs = [];
p.on("pageerror", e => errs.push(String(e)));
p.on("requestfailed", r => errs.push("failed: " + r.url()));
await p.goto("file://" + path.resolve(file));
await p.waitForTimeout(300);
await p.screenshot({ path: out, fullPage: true });
const broken = await p.evaluate(async () => [...document.querySelectorAll("a[href]")].map(a => a.getAttribute("href")).filter(h => !h.startsWith("http") && !h.startsWith("#")));
console.log("errors:", errs.length ? errs : "none", "| local links:", broken.length);
await b.close();
