// Concept map vẽ tay cho trang chủ (xem skill learner-engagement, mục "Sơ đồ kiến thức").
// Dữ liệu: window.KMAP (build_site.py nhúng từ curriculum/knowledge_map.json, chỉ chương đã xuất bản).
// Khung + mũi tên: Rough.js (seed cố định → không rung khi vẽ lại). Chữ: <text> SVG thường, luôn sắc nét.
// Màu đặt bằng CSS class (kmap.css) nên đổi theme sáng/tối không cần vẽ lại.
(() => {
  const L = document.querySelector(".kmap-list");                     // điện thoại: bản danh sách luôn mở
  const syncList = () => { if (L && matchMedia("(max-width: 720px)").matches) L.open = true; };
  syncList(); addEventListener("resize", syncList);
  const M = window.KMAP, host = document.getElementById("kmap");
  if (!M || !host || !window.rough) return;
  const NS = "http://www.w3.org/2000/svg", W = 1200, Y0 = 118, H = 600, FILL = "#010203";
  const svg = document.createElementNS(NS, "svg");
  svg.setAttribute("viewBox", `0 ${Y0} ${W} ${H}`); svg.setAttribute("class", "kmap-svg");
  svg.setAttribute("role", "img"); svg.setAttribute("aria-label", "Sơ đồ kiến thức: " + M.focus + " Bản dạng danh sách ở ngay dưới.");
  host.querySelector(".kmap-stage").appendChild(svg);
  const rc = rough.svg(svg);
  const el = (tag, attrs = {}, parent = svg) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); parent.appendChild(e); return e; };
  const mark = (g, cls) => { g.classList.add(...cls.split(" ")); g.querySelectorAll("path").forEach(p => { if (p.getAttribute("stroke") === FILL) p.classList.add("f"); else if (p.getAttribute("fill") === FILL) p.classList.add("fs"); }); return g; };
  let seed = 7; const S = () => ({ seed: seed++ });

  // đo chữ để định cỡ khung
  const meas = el("text", { class: "kn-t", x: -999, y: -999 });
  const tw = (t, cls) => { meas.setAttribute("class", cls); meas.textContent = t; return meas.getComputedTextLength(); };

  const layers = { region: el("g"), links: el("g"), labels: el("g"), nodes: el("g") };
  const N = {}; M.nodes.forEach(n => { N[n.id] = n; n.w = Math.max(96, tw(n.label, "kn-t") + 34); n.h = 42; });

  // 1) vùng của mỗi chương (khung vẽ tay, tô nét gạch rất nhạt) + nhãn chương
  for (const [ch, c] of Object.entries(M.chapters)) {
    const ns = M.nodes.filter(n => String(n.ch) === ch); if (!ns.length) continue;
    const x0 = c.x - 190, x1 = c.x + 190;                          // mỗi chương một cột rộng 380
    const g = rc.rectangle(x0, 150, x1 - x0, 545, { ...S(), roughness: 1.6, bowing: 1.2, fill: FILL, fillStyle: "hachure", hachureGap: 14, hachureAngle: -41, strokeWidth: 1.4, fillWeight: .6 });
    const r = layers.region.appendChild(mark(g, `kr c${ch}`)); r.dataset.ch = ch;
    const lw = tw(c.label, "kc-t") + 40, lx = (x0 + x1) / 2;
    const pill = mark(rc.ellipse(lx, 150, lw, 44, { ...S(), roughness: 1.3, fill: FILL, fillStyle: "solid", strokeWidth: 1.8 }), `kc c${ch}`);
    const cg = el("g", { class: `kc-g c${ch}`, tabindex: 0, role: "button", "aria-label": c.label + " — làm nổi bật chương này" }, layers.nodes);
    cg.dataset.ch = ch; cg.appendChild(pill);
    el("text", { class: "kc-t", x: lx, y: 156, "text-anchor": "middle" }, cg).textContent = c.label;
  }

  // 2) mũi tên có nhãn (mỗi mũi tên = 1 mệnh đề). Điểm đầu/cuối dừng ở mép khung.
  const edge = (n, tx, ty) => {                       // giao điểm tia (tâm → điểm hướng) với hình chữ nhật của nút
    const dx = tx - n.x, dy = ty - n.y, hw = n.w / 2 + 4, hh = n.h / 2 + 4;
    const k = 1 / Math.max(Math.abs(dx) / hw, Math.abs(dy) / hh, 1e-6); return [n.x + dx * k, n.y + dy * k];
  };
  M.links.forEach((l, i) => {
    const a = N[l.from], b = N[l.to]; if (!a || !b) return;
    const mx = (a.x + b.x) / 2, my = (a.y + b.y) / 2;
    const cx = mx, cy = my + (l.curve || 0);                     // điểm điều khiển (Bezier bậc 2)
    const [x1, y1] = edge(a, l.curve ? cx : b.x, l.curve ? cy : b.y), [x2, y2] = edge(b, l.curve ? cx : a.x, l.curve ? cy : a.y);
    const d = l.curve ? `M${x1} ${y1} Q${cx} ${cy} ${x2} ${y2}` : `M${x1} ${y1} L${x2} ${y2}`;
    const g = el("g", { class: "kl" + (l.cross ? " cross" : "") + ` c${a.ch}` }, layers.links);
    g.dataset.a = l.from; g.dataset.b = l.to;
    g.appendChild(mark(rc.path(d, { ...S(), roughness: .9, bowing: .6, strokeWidth: l.cross ? 1.6 : 1.9, strokeLineDash: l.cross ? [7, 6] : undefined }), "ln"));
    // đầu mũi tên theo hướng tiếp tuyến tại điểm cuối
    const [px, py] = l.curve ? [cx, cy] : [x1, y1], ang = Math.atan2(y2 - py, x2 - px), s = 11;
    const p1 = [x2 - s * Math.cos(ang - .42), y2 - s * Math.sin(ang - .42)], p2 = [x2 - s * Math.cos(ang + .42), y2 - s * Math.sin(ang + .42)];
    g.appendChild(mark(rc.polygon([[x2, y2], p1, p2], { ...S(), roughness: .5, fill: FILL, fillStyle: "solid", strokeWidth: 1.2 }), "ah"));
    // nhãn ở giữa đường (Bezier: điểm t = 0.5)
    let lx = l.curve ? .25 * x1 + .5 * cx + .25 * x2 : (x1 + x2) / 2, ly = l.curve ? .25 * y1 + .5 * cy + .25 * y2 : (y1 + y2) / 2;
    if (!l.curve && Math.abs(y2 - y1) < 20) ly -= 30;                // đường gần nằm ngang, ngắn: đặt nhãn phía trên để nút không che
    const lg = el("g", { class: "klb" + (l.cross ? " cross" : ""), tabindex: -1 }, layers.labels);
    lg.dataset.a = l.from; lg.dataset.b = l.to;
    const w = tw(l.label, "kl-t") + 14;
    el("rect", { x: lx - w / 2, y: ly - 12, width: w, height: 22, rx: 6, class: "kl-bg" }, lg);
    el("text", { x: lx, y: ly + 4, "text-anchor": "middle", class: "kl-t" }, lg).textContent = l.label;
    el("text", { x: lx, y: ly + 4, "text-anchor": "middle", class: "kl-q" }, lg).textContent = "?";
    lg.addEventListener("click", e => { e.stopPropagation(); lg.classList.toggle("rev"); });
  });

  // 3) nút: hình theo loại (concept = chữ nhật, qty = lục giác, tech = viên thuốc), màu theo chương
  const shape = n => {
    const x = n.x - n.w / 2, y = n.y - n.h / 2, o = { ...S(), roughness: 1.1, fill: FILL, fillStyle: "solid", strokeWidth: 2 };
    if (n.type === "qty") { const k = 14; return rc.polygon([[x + k, y], [x + n.w - k, y], [x + n.w, n.y], [x + n.w - k, y + n.h], [x + k, y + n.h], [x, n.y]], o); }
    if (n.type === "tech") { const r = n.h / 2; return rc.path(`M${x + r} ${y} H${x + n.w - r} A${r} ${r} 0 0 1 ${x + n.w - r} ${y + n.h} H${x + r} A${r} ${r} 0 0 1 ${x + r} ${y} Z`, o); }
    return rc.rectangle(x, y, n.w, n.h, o);
  };
  M.nodes.forEach(n => {
    const g = el("g", { class: `kn c${n.ch} t-${n.type}`, tabindex: 0, role: "button", "aria-label": `${n.label}: ${n.def}` }, layers.nodes);
    g.dataset.id = n.id; g.appendChild(mark(shape(n), "sh"));
    el("text", { x: n.x, y: n.y + 5.5, "text-anchor": "middle", class: "kn-t" + (n.type === "qty" ? " mono" : "") }, g).textContent = n.label;
  });
  meas.remove();

  // 4) tương tác: chọn nút → nổi bật nút + mũi tên liên quan, hiện định nghĩa ngay cạnh nút, link tới mục bài giảng
  const tip = host.querySelector(".kmap-tip"), stage = host.querySelector(".kmap-stage");
  const clear = () => { svg.classList.remove("focus"); svg.querySelectorAll(".on").forEach(e => e.classList.remove("on")); tip.hidden = true; cur = null; };
  let cur = null, collapsed = localStorage.getItem("kmap:tipmin") === "1";
  const select = id => {
    if (cur === id) return clear(); clear(); cur = id; const n = N[id];
    svg.classList.add("focus");
    svg.querySelector(`.kn[data-id="${id}"]`).classList.add("on");
    svg.querySelectorAll(`.kl, .klb`).forEach(e => { if (e.dataset.a === id || e.dataset.b === id) { e.classList.add("on");
      svg.querySelector(`.kn[data-id="${e.dataset.a === id ? e.dataset.b : e.dataset.a}"]`).classList.add("on"); } });
    const c = M.chapters[n.ch], ch = M.chapterDirs[n.ch];
    tip.innerHTML = `<div class="kt-h"><b>${n.label}</b><button type="button" class="kt-tg" aria-expanded="${!collapsed}" aria-label="${collapsed ? "Mở" : "Thu gọn"} định nghĩa">${collapsed ? "▸" : "▾"}</button></div>
      <div class="kt-b"><span>${n.def}</span><a href="lectures/${ch}/lecture.html#${n.anchor}">Đọc mục này trong ${c.label.split(" · ")[0]} →</a></div>`;
    tip.classList.toggle("min", collapsed); tip.hidden = false;
    tip.querySelector(".kt-tg").onclick = e => { e.stopPropagation(); collapsed = !collapsed; localStorage.setItem("kmap:tipmin", collapsed ? "1" : "");
      const b = e.currentTarget; b.setAttribute("aria-expanded", !collapsed); b.textContent = collapsed ? "▸" : "▾"; b.setAttribute("aria-label", (collapsed ? "Mở" : "Thu gọn") + " định nghĩa");
      tip.classList.toggle("min", collapsed); place(n);
      if (!matchMedia("(prefers-reduced-motion: reduce)").matches) tip.animate([{ opacity: .5, transform: "scale(.96)" }, { opacity: 1, transform: "none" }], { duration: 180, easing: "ease-out" }); };
    place(n);
  };
  // Đặt ô định nghĩa ở phía che ÍT NHẤT các nút + nhãn đang được làm nổi bật (thử phải, trái, dưới, trên)
  function place(n) {
    const r = svg.getBoundingClientRect(), s = r.width / W, sr = stage.getBoundingClientRect(), ox = r.left - sr.left, oy = r.top - sr.top;
    const tw = tip.offsetWidth, th = tip.offsetHeight, g = 12;
    const nx0 = (n.x - n.w / 2) * s + ox, nx1 = (n.x + n.w / 2) * s + ox, ny0 = (n.y - Y0 - n.h / 2) * s + oy, ny1 = (n.y - Y0 + n.h / 2) * s + oy, ncx = (nx0 + nx1) / 2;
    const cands = [[nx1 + g, ny0], [nx0 - g - tw, ny0], [ncx - tw / 2, ny1 + g], [ncx - tw / 2, ny0 - g - th],
                   [nx0, ny1 + g], [nx1 - tw, ny1 + g], [nx1 + g, ny1 - th], [nx0 - g - tw, ny1 - th], [nx1 + g, ny1 + g], [nx0 - g - tw, ny1 + g]];
    const busy = [...svg.querySelectorAll(".kn.on, .klb.on")].map(e => { const b = e.getBoundingClientRect(); return [b.left - sr.left, b.top - sr.top, b.right - sr.left, b.bottom - sr.top]; });
    const cost = ([x, y]) => {
      const cx = Math.min(Math.max(4, x), sr.width - tw - 4), cy = Math.min(Math.max(4, y), sr.height - th - 4);
      let c = (cx !== x || cy !== y) ? 4000 : 0;                                       // phải dịch vào trong khung → kém hơn
      for (const [a, b, c2, d] of busy) c += Math.max(0, Math.min(cx + tw, c2) - Math.max(cx, a)) * Math.max(0, Math.min(cy + th, d) - Math.max(cy, b));
      return [c, cx, cy];
    };
    const best = cands.map(cost).sort((p, q) => p[0] - q[0])[0];
    tip.style.left = best[1] + "px"; tip.style.top = best[2] + "px";
  }
  const focusCh = ch => { clear(); svg.classList.add("focus"); svg.querySelectorAll(`.c${ch}`).forEach(e => e.classList.add("on"));
    M.nodes.filter(n => String(n.ch) === ch).forEach(n => svg.querySelectorAll(`.klb`).forEach(e => { if (e.dataset.a === n.id) e.classList.add("on"); })); cur = "ch" + ch; };
  svg.addEventListener("click", e => {
    const n = e.target.closest(".kn"), c = e.target.closest(".kc-g");
    if (n) return select(n.dataset.id); if (c) return cur === "ch" + c.dataset.ch ? clear() : focusCh(c.dataset.ch); clear();
  });
  svg.addEventListener("keydown", e => { if (e.key !== "Enter" && e.key !== " ") return; const n = e.target.closest(".kn"), c = e.target.closest(".kc-g");
    if (n || c) { e.preventDefault(); n ? select(n.dataset.id) : focusCh(c.dataset.ch); } });
  addEventListener("keydown", e => { if (e.key === "Escape") clear(); });

  // 5) chế độ "Tự kiểm tra": ẩn nhãn mũi tên → tự nhớ quan hệ rồi bấm "?" để lật (retrieval practice)
  const xb = host.querySelector(".kmap-x");
  xb.addEventListener("click", () => xb.setAttribute("aria-pressed", svg.classList.toggle("showx")));
  const quiz = host.querySelector(".kmap-quiz");
  quiz.addEventListener("click", () => { const on = svg.classList.toggle("selftest"); quiz.setAttribute("aria-pressed", on);
    svg.querySelectorAll(".klb.rev").forEach(e => e.classList.remove("rev"));
    host.querySelector(".kmap-hint").textContent = on ? "Nhìn 2 khái niệm hai đầu mũi tên, tự nói quan hệ giữa chúng, rồi bấm “?” để lật." : ""; });

  // 6) vẽ hiện dần một lần khi cuộn tới (≤ 600 ms, bỏ qua nếu giảm chuyển động)
  if (!matchMedia("(prefers-reduced-motion: reduce)").matches && "IntersectionObserver" in window) {
    svg.classList.add("pre");
    const io = new IntersectionObserver(es => { if (es.some(e => e.isIntersecting)) { svg.classList.remove("pre"); svg.classList.add("drawn"); io.disconnect(); } }, { threshold: .25 });
    io.observe(svg);
  }
})();
