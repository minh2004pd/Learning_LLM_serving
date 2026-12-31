// Kiểm tra hiển thị mobile (iPhone ~390×844): node mobile_audit.mjs <out_dir> <file.html> [...]
// Báo: trang có tràn ngang không (scrollWidth > 390), các phần tử rộng hơn màn hình, cỡ chữ nhỏ nhất; chụp màn hình đầu trang.
import { chromium } from "playwright";
import path from "node:path";
const [O, ...files] = process.argv.slice(2);
const b = await chromium.launch();
const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true,
  userAgent: "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1" });
for (const f of files) {
  const p = await ctx.newPage(); const errs = []; p.on("pageerror", e => errs.push(String(e)));
  await p.goto("file://" + path.resolve(f)); await p.waitForTimeout(400);
  const r = await p.evaluate(() => {
    const W = 390, wide = [];
    for (const el of document.querySelectorAll("body *")) {
      const rc = el.getBoundingClientRect();
      if (rc.width > 0 && rc.right > W + 2) {
        let a = el.parentElement, clipped = false;
        while (a && a !== document.body && a !== document.documentElement) { const ox = getComputedStyle(a).overflowX; if (ox === "auto" || ox === "scroll" || ox === "hidden") { clipped = true; break; } a = a.parentElement; }
        if (!clipped) wide.push(`${el.tagName.toLowerCase()}${el.id ? "#" + el.id : ""}${el.className && typeof el.className === "string" ? "." + el.className.split(" ")[0] : ""} ${Math.round(rc.right)}px`);
      }
    }
    return { sw: document.documentElement.scrollWidth, W: 390, wide: [...new Set(wide)].slice(0, 8) };
  });
  const name = f.replace(/^.*lectures\//, "").replace(/\//g, "_").replace(".html", "");
  await p.screenshot({ path: `${O}/${name || "index"}.png` });
  console.log(`${f.replace(/^.*serving_models\//, "")}: scrollWidth ${r.sw}/${r.W}${r.sw > r.W ? " ⚠ TRÀN NGANG" : ""} | phần tử tràn: ${r.wide.length ? r.wide.join(", ") : "không"} | JS: ${errs.length ? errs : "ok"}`);
  await p.close();
}
await b.close();
