// Lớp giao diện chung cho bài giảng + quiz (xem ui-refresh.md). Cần icons.js nạp trước.
// Không đổi nội dung; chỉ thêm: tiến độ đọc, mục lục sáng mục đang đọc, icon callout, nút copy code, lên đầu trang,
// thời gian đọc, giao diện quiz (chữ cái, ✓/✗, tiến độ, thẻ kết quả), và ghi nhớ trang mở gần nhất cho trang chủ.
(() => {
  const I = (n, c) => (window.icon ? window.icon(n, c) : "");
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const DIR = (decodeURIComponent(location.pathname).match(/\/lectures\/([^/]+)\//) || [])[1];
  const getJ = k => { try { return JSON.parse(localStorage.getItem(k)); } catch (e) { return null; } };
  const chap = () => (window.SITE && DIR) ? window.SITE.chapters.find(c => c.dir === DIR) : null;

  // Ghi nhớ trang gần nhất (đường dẫn tính từ gốc site) → trang chủ hiện thẻ "Tiếp tục học"
  function remember(kind) {
    const p = decodeURIComponent(location.pathname), k = p.lastIndexOf("/lectures/");
    if (k < 0) return;
    const title = (document.querySelector("h1") || {}).textContent || document.title;
    localStorage.setItem("last", JSON.stringify({ href: p.slice(k + 1), title: title.trim(), kind, t: Date.now() }));
  }

  function lecture() {
    const main = document.querySelector("main");
    remember("lecture");
    // thời gian đọc (ước tính ~200 từ/phút)
    const words = main.innerText.split(/\s+/).length, lead = main.querySelector(".lead");
    if (lead) lead.insertAdjacentHTML("afterend", `<div class="readtime">${I("clock")} ~${Math.max(1, Math.round(words / 200))} phút đọc <span style="opacity:.7">(ước tính ~200 từ/phút)</span></div>`);
    // thanh tiến độ đọc
    const bar = document.createElement("div"); bar.id = "readprog"; document.body.appendChild(bar);
    const top = document.createElement("button"); top.id = "totop"; top.type = "button"; top.setAttribute("aria-label", "Lên đầu trang");
    top.innerHTML = I("arrow-up"); top.onclick = () => scrollTo({ top: 0, behavior: reduce ? "auto" : "smooth" }); document.body.appendChild(top);
    let ticking = false;
    const onScroll = () => { if (ticking) return; ticking = true; requestAnimationFrame(() => {
      const h = document.documentElement.scrollHeight - innerHeight;
      const f = h > 0 ? Math.min(1, scrollY / h) : 0;
      bar.style.transform = `scaleX(${f})`;
      if (f > 0.9 && DIR && !localStorage.getItem("read:" + DIR)) {                  // đã đọc tới cuối bài
        localStorage.setItem("read:" + DIR, Date.now());
        const old = document.querySelector(".endcard"); if (old) { old.remove(); endCard(main); }
      }
      top.classList.toggle("on", scrollY > innerHeight * 1.2); ticking = false; }); };
    addEventListener("scroll", onScroll, { passive: true }); onScroll();
    // mục lục: sáng mục đang đọc + icon cho link tài liệu
    const nav = document.querySelector("nav");
    if (nav) {
      const map = [[/index\.html$/, "arrow-left"], [/slides\.html/, "presentation"], [/quiz\.html/, "list-checks"], [/lab\//, "notebook-pen"], [/interactive\//, "sliders-horizontal"]];
      nav.querySelectorAll("a[href]").forEach(a => {
        const h = a.getAttribute("href"), m = map.find(([re]) => re.test(h));
        if (m) a.innerHTML = I(m[1]) + "<span>" + a.textContent.replace(/^\s*[←→▶]\s*/, "") + "</span>";
      });
      const links = [...nav.querySelectorAll('a[href^="#"]')], secs = links.map(a => document.getElementById(a.getAttribute("href").slice(1))).filter(Boolean);
      if (secs.length) {                                   // mục đang đọc = tiêu đề cuối cùng đã qua 30% chiều cao màn hình
        let raf = 0;
        const spy = () => { raf = 0; let cur = secs[0].id;
          for (const s of secs) if (s.getBoundingClientRect().top < innerHeight * 0.3) cur = s.id;
          links.forEach(a => a.classList.toggle("active", a.getAttribute("href") === "#" + cur)); };
        addEventListener("scroll", () => { if (!raf) raf = requestAnimationFrame(spy); }, { passive: true }); spy();
      }
    }
    document.querySelectorAll(".topnav a").forEach(a => {
      const h = a.getAttribute("href"); const n = /index/.test(h) ? "house" : /slides/.test(h) ? "presentation" : /quiz/.test(h) ? "list-checks" : /lab\//.test(h) ? "notebook-pen" : "";
      if (n) a.innerHTML = I(n) + "<span>" + a.textContent.replace(/^\s*←\s*/, "") + "</span>";
    });
    // callout có icon (không chỉ dựa vào màu — WCAG 1.4.1)
    const bi = { key: "lightbulb", warn: "triangle-alert", fact: "info" };
    main.querySelectorAll(".box").forEach(b => { const k = Object.keys(bi).find(c => b.classList.contains(c)); if (k) b.insertAdjacentHTML("afterbegin", I(bi[k], "bi")); });
    // nút copy cho khối code
    main.querySelectorAll("pre").forEach(pre => {
      const w = document.createElement("div"); w.className = "codewrap"; pre.parentNode.insertBefore(w, pre); w.appendChild(pre);
      const b = document.createElement("button"); b.type = "button"; b.className = "copybtn"; b.innerHTML = I("copy") + "Copy"; b.setAttribute("aria-label", "Copy đoạn code");
      b.onclick = async () => {
        const txt = pre.innerText;
        try { await navigator.clipboard.writeText(txt); } catch (e) { const t = document.createElement("textarea"); t.value = txt; document.body.appendChild(t); t.select(); document.execCommand("copy"); t.remove(); }
        b.classList.add("done"); b.innerHTML = I("check") + "Đã copy"; setTimeout(() => { b.classList.remove("done"); b.innerHTML = I("copy") + "Copy"; }, 1600);
      };
      w.appendChild(b);
    });
    endCard(main);
    rail(main);
  }

  // Cột phải trên màn rộng (≥ 1440 px): mục con của phần đang đọc (NN/g: sticky TOC ở rail, sáng mục hiện tại)
  // + định nghĩa các thuật ngữ đang hiện trên màn hình (Tufte: ghi chú bên lề, mắt không phải nhảy) + tiến độ chương.
  function rail(main) {
    if (!matchMedia("(min-width: 1440px)").matches && !matchMedia("print").matches) { addEventListener("resize", function once() { if (innerWidth >= 1440) { removeEventListener("resize", once); rail(main); } }); return; }
    if (document.getElementById("rail")) return;
    const r = document.createElement("aside"); r.id = "rail"; r.setAttribute("aria-label", "Trong mục này và thuật ngữ");
    r.innerHTML = `<div class="rb"><h4>${I("list-checks")} Trong mục này</h4><ol id="rail-sub"></ol></div>
      <div class="rb"><h4>${I("lightbulb")} Thuật ngữ ở đoạn đang đọc</h4><dl id="rail-terms"></dl></div>
      <div class="rb" id="rail-prog"></div>`;
    document.body.appendChild(r);
    const h2s = [...main.querySelectorAll("h2[id]")];
    main.querySelectorAll("h3").forEach((h, i) => { if (!h.id) h.id = "sec-" + (i + 1); });
    const sub = r.querySelector("#rail-sub"), terms = r.querySelector("#rail-terms"), prog = r.querySelector("#rail-prog");
    let curH2 = null;
    const update = () => {
      // phần (h2) đang đọc và các h3 của nó
      let h2 = h2s[0]; for (const h of h2s) if (h.getBoundingClientRect().top < innerHeight * 0.3) h2 = h;
      if (h2 !== curH2) { curH2 = h2; const list = [];
        for (let e = h2 && h2.nextElementSibling; e && e.tagName !== "H2"; e = e.nextElementSibling) if (e.tagName === "H3") list.push(e);
        sub.innerHTML = list.length ? list.map(h => `<li><a href="#${h.id}">${h.textContent}</a></li>`).join("") : `<li class="none">${h2 ? h2.textContent : ""}</li>`; }
      let cur = null; sub.querySelectorAll("a").forEach(a => { const t = document.getElementById(a.getAttribute("href").slice(1)); if (t.getBoundingClientRect().top < innerHeight * 0.35) cur = a; });
      sub.querySelectorAll("a").forEach(a => a.classList.toggle("active", a === cur));
      // thuật ngữ đang hiện (tối đa 6, theo thứ tự xuất hiện)
      const seen = new Map();
      for (const ab of main.querySelectorAll("abbr.t")) { const b = ab.getBoundingClientRect(); if (b.bottom < 60 || b.top > innerHeight) continue;
        const k = ab.textContent.trim(); if (!seen.has(k)) seen.set(k, ab.dataset.tip || ab.title); if (seen.size >= 6) break; }
      terms.innerHTML = seen.size ? [...seen].map(([k, v]) => `<dt>${k}</dt><dd>${v}</dd>`).join("") : `<dd class="none">Đoạn này không có thuật ngữ mới. Tra mọi thuật ngữ của chương ở <a href="#glossary">Glossary</a>.</dd>`;
    };
    const q = getJ("quiz:" + DIR), st = [["Đọc hết bài", !!localStorage.getItem("read:" + DIR)], ["Làm quiz", !!q], ["Quiz ≥ 80%", !!(q && q.best / q.total >= .8)]];
    prog.innerHTML = `<h4>${I("target")} Tiến độ chương</h4><ul class="rp">${st.map(([t, ok]) => `<li class="${ok ? "ok" : ""}">${I(ok ? "circle-check" : "target")}${t}</li>`).join("")}</ul>
      <p class="rl"><a href="slides.html">${I("presentation")} Slide</a> <a href="quiz.html">${I("list-checks")} Quiz</a></p>`;
    let raf = 0; addEventListener("scroll", () => { if (!raf) raf = requestAnimationFrame(() => { raf = 0; update(); }); }, { passive: true }); update();
  }

  // Thẻ cuối bài (peak-end + curiosity gap): việc đã làm được, kết quả đo thật, câu hỏi mở của chương sau
  function endCard(main) {
    const c = chap(), anchor = document.getElementById("glossary"); if (!c || !anchor) return;
    const next = window.SITE.chapters.find(x => x.num === c.num + 1);
    const q = getJ("quiz:" + DIR), pass = q && q.best / q.total >= 0.8;
    const steps = [["Đọc hết bài giảng", !!localStorage.getItem("read:" + DIR), null],
                   ["Làm quiz", !!q, "quiz.html"], ["Quiz đạt ≥ 80%", !!pass, "quiz.html"]];
    const left = steps.filter(x => !x[1]).length;
    const hl = c.highlight ? `<div class="hl"><span class="v">${c.highlight.value}</span><span>${c.highlight.text} <small>(${c.highlight.src})</small></span></div>` : "";
    const nx = next ? `<div class="nx"><small>Tiếp theo · Chương ${next.num}</small><b>${next.title}</b>${next.hook ? `<p>${I("lightbulb")} ${next.hook}</p>` : ""}
      ${next.status === "published" ? `<a class="pri" href="../${next.dir}/lecture.html">${I("book-open")} Đọc Chương ${next.num} ${I("chevron-right")}</a>` : `<span class="soon">${I("clock")} Sắp ra</span>`}</div>` : "";
    anchor.insertAdjacentHTML("beforebegin", `<section class="endcard" aria-label="Kết thúc chương">
      <h3>${I("flask-conical")} Chương ${c.num} — bạn đã đi tới cuối bài</h3>${hl}
      <ul class="steps">${steps.map(([t, ok, h]) => `<li class="${ok ? "ok" : ""}">${I(ok ? "circle-check" : "target")}${h && !ok ? `<a href="${h}">${t}</a>` : t}</li>`).join("")}</ul>
      <p class="left">${left ? `Còn <b>${left}</b> bước để hoàn thành chương (thêm 3 câu tự giải thích ở mục 10).` : "Đã xong 3 bước. Còn lại: 3 câu tự giải thích ở mục 10."}</p>${nx}</section>`);
  }

  function quiz() {
    remember("quiz");
    const root = document.getElementById("quiz"), score = document.getElementById("score");
    const tot = () => +document.getElementById("tot").textContent, done = () => +document.getElementById("done").textContent, pts = () => +document.getElementById("pts").textContent;
    // chữ cái trong ô tròn + chỗ cho icon ✓/✗
    const dress = o => { if (o.dataset.dressed) return; o.dataset.dressed = 1;
      const m = o.innerHTML.match(/^([A-H])\.\s*/); if (!m) return;
      o.innerHTML = `<span class="L">${m[1]}</span><span class="T">${o.innerHTML.slice(m[0].length)}</span><span class="R"></span>`; };
    root.querySelectorAll(".opt").forEach(dress);
    // thanh tiến độ trong thanh điểm
    const qp = document.createElement("div"); qp.id = "qprog"; score.prepend(qp);
    const btn = score.querySelector("button"); if (btn) btn.innerHTML = I("rotate-ccw") + " Làm lại";
    const update = () => {
      qp.style.transform = `scaleX(${tot() ? done() / tot() : 0})`;
      root.querySelectorAll(".opt.ok .R:empty").forEach(r => r.innerHTML = I("circle-check", "R"));
      root.querySelectorAll(".opt.bad .R:empty").forEach(r => r.innerHTML = I("x", "R"));
      if (done() === tot() && tot() && !document.querySelector(".result")) showResult();
    };
    new MutationObserver(update).observe(root, { subtree: true, attributes: true, attributeFilter: ["class"] });
    function showResult() {
      const p = pts(), t = tot(), pct = Math.round(100 * p / t), pass = p / t >= 0.8, r = 40, C = 2 * Math.PI * r;
      const col = pass ? "#16a34a" : "#ea580c";
      if (DIR) localStorage.setItem("quizt:" + DIR, Date.now());                    // để trang chủ nhắc ôn lại sau vài ngày
      const wrong = [...root.querySelectorAll(".q")].map((q, i) => q.querySelector(".opt.bad") ? i : -1).filter(i => i >= 0);
      const rev = wrong.length ? `<p class="rev">Xem lại giải thích: ${wrong.map(i => `<button type="button" class="qj" data-i="${i}">Câu ${i + 1}</button>`).join(" ")}</p>` : "";
      const el = document.createElement("section"); el.className = "result"; el.setAttribute("role", "status");
      el.innerHTML = `<svg class="ring" viewBox="0 0 96 96" aria-hidden="true"><circle cx="48" cy="48" r="${r}" fill="none" stroke="var(--ui-soft)" stroke-width="9"/>
        <circle cx="48" cy="48" r="${r}" fill="none" stroke="${col}" stroke-width="9" stroke-linecap="round" stroke-dasharray="${C * p / t} ${C}" transform="rotate(-90 48 48)"/>
        <text x="48" y="54" text-anchor="middle" font-size="20" font-weight="700" fill="currentColor">${pct}%</text></svg>
        <div><h3>${I(pass ? "trophy" : "target")} ${p} / ${t} câu đúng</h3>
        ${rev}<p>${pass ? "Đạt mốc 80% của chương. Bước tiếp theo: trả lời 3 câu tự giải thích ở cuối bài giảng." : `Mốc đạt là ${Math.ceil(0.8 * t)} / ${t} câu (80%). Đọc giải thích của các câu trên, xem lại mục tương ứng trong bài giảng.`}</p>
        <p class="spc">${I("history")} Làm lại quiz này sau vài ngày — tự nhớ lại sau một khoảng nghỉ giúp nhớ lâu hơn đọc lại.</p>
        <div class="acts"><a class="pri" href="lecture.html#s10">${I("book-open")} Về bài giảng</a><button type="button" onclick="location.reload()">${I("rotate-ccw")} Làm lại</button><a href="../../index.html">${I("house")} Trang chủ</a></div></div>`;
      root.appendChild(el);
      el.querySelectorAll(".qj").forEach(b => b.onclick = () => root.querySelectorAll(".q")[+b.dataset.i].scrollIntoView({ behavior: reduce ? "auto" : "smooth", block: "start" }));
      el.scrollIntoView({ behavior: reduce ? "auto" : "smooth", block: "center" });
    }
    update();
  }

  document.addEventListener("DOMContentLoaded", () => {
    if (document.getElementById("quiz")) quiz();
    else if (document.querySelector("main") && document.querySelector("nav")) lecture();
  });
})();
