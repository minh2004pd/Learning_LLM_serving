// Dò trang thật: node crawl.mjs <base-url>
import { chromium } from "playwright";
const base = process.argv[2].replace(/\/$/, "") + "/";
const b = await chromium.launch();
const ctx = await b.newContext();
const p = await ctx.newPage();
const seen = new Set(), queue = [base], problems = [];
p.on("pageerror", e => problems.push(`JS error @ ${p.url()}: ${e}`));
p.on("response", r => { if (r.status() >= 400) problems.push(`${r.status()} ${r.url()}`); });
while (queue.length) {
  const u = queue.shift(); if (seen.has(u)) continue; seen.add(u);
  await p.goto(u, { waitUntil: "networkidle" });
  if (!u.endsWith(".html") && !u.endsWith("/")) continue;
  const hrefs = await p.evaluate(() => [...document.querySelectorAll("a[href]")].map(a => a.href));
  for (const h of hrefs) {
    const clean = h.split("#")[0];
    if (clean.startsWith(base) && !seen.has(clean)) queue.push(clean);
    else if (!clean.startsWith(base) && clean.startsWith("http")) seen.add(clean); // external: not crawled
  }
}
// Quiz flow: answer all questions -> score shows on homepage
await p.goto(base + "lectures/ch01-inference-basics/quiz.html");
const n = await p.evaluate(() => Q.length);
for (let i = 0; i < n; i++) await p.locator(".q").nth(i).locator(".opt").first().click();
const pts = await p.textContent("#pts");
await p.goto(base);
const score = await p.textContent(".score");
console.log("pages crawled:", [...seen].filter(u => u.startsWith(base)).length, "| external links found:", [...seen].filter(u => !u.startsWith(base)).length);
console.log("quiz answered:", n, "points:", pts, "| homepage shows:", JSON.stringify(score));
console.log("problems:", problems.length ? problems : "none");
await b.close();
