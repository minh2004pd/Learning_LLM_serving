// In đáp án đúng của từng câu quiz để kiểm tra sau khi xáo: node quiz_check.mjs <quiz.html>
import { chromium } from "playwright"; import path from "node:path";
const b = await chromium.launch(); const p = await b.newPage(); const errs = []; p.on("pageerror", e => errs.push(String(e)));
await p.goto("file://" + path.resolve(process.argv[2]));
const Q = await p.evaluate(() => Q.map((q, i) => `${i + 1}. [${"ABCD"[q.a]}] ${q.o[q.a].replace(/<[^>]+>/g, "").slice(0, 90)}`));
console.log(Q.join("\n")); console.log("JS errors:", errs.length ? errs : "none"); await b.close();
