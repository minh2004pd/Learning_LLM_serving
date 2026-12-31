// Điều khiển slide: scale canvas 1280x720, phím ← → / Space, N = notes, số trang, tiến độ, checklist lưu localStorage
(() => {
  const stage = document.getElementById("stage");
  const S = [...document.querySelectorAll(".slide")];
  const notes = document.getElementById("notes");
  const key = "slide:" + location.pathname;
  let i = Math.min(+(location.hash.slice(1) || 1) - 1, S.length - 1) || 0;
  // Điện thoại: chế độ đọc (slide xếp dọc) — xem cuối slides.css
  const mq = matchMedia("(max-width: 760px), (max-height: 500px)");
  function readMode() {
    const on = mq.matches;
    document.documentElement.classList.toggle("read", on);
    const bar = document.getElementById("bar");          // chế độ đọc: thanh trên chỉ giữ link, bỏ hướng dẫn phím
    if (!bar.dataset.full) bar.dataset.full = bar.innerHTML;
    bar.innerHTML = on ? [...new DOMParser().parseFromString(bar.dataset.full, "text/html").querySelectorAll("a")].map(a => a.outerHTML).join(" · ") : bar.dataset.full;
    if (!on) { document.getElementById("prev").onclick = () => go(i - 1); document.getElementById("next").onclick = () => go(i + 1); }
    if (on && !document.querySelector("details.mnotes")) {
      S.forEach(s => {
        const a = s.querySelector("aside.notes");
        if (a && a.innerHTML.trim()) { const d = document.createElement("details"); d.className = "mnotes";
          d.innerHTML = "<summary>Ghi chú giảng viên</summary>" + a.innerHTML; s.appendChild(d); }
        s.querySelectorAll(".fig img").forEach(im => im.addEventListener("click", () => {   // bấm hình → mở riêng để phóng to
          if (document.documentElement.classList.contains("read")) open(im.src, "_blank"); }));
      });
    }
    return on;
  }
  function fit() {   // canvas giữ nguyên 1280x720, chỉ phóng to/thu nhỏ cho vừa cửa sổ
    const k = Math.min(innerWidth / 1280, (innerHeight - 28) / 720) * 0.98;
    stage.style.transform = `translate(-50%, calc(-50% - 12px)) scale(${k})`;
    stage.style.transformOrigin = "center";
  }
  S.forEach((s, k) => { const f = document.createElement("div"); f.className = "foot"; f.textContent = `${k + 1} / ${S.length}`; s.appendChild(f); });
  function go(n) {
    S[i].classList.remove("on"); i = Math.max(0, Math.min(S.length - 1, n)); S[i].classList.add("on");
    if (!document.documentElement.classList.contains("read")) history.replaceState(null, "", "#" + (i + 1));
    document.getElementById("prog").style.width = ((i + 1) / S.length * 100) + "%";
    const a = S[i].querySelector("aside.notes");
    notes.innerHTML = "<h5>Speaker notes — slide " + (i + 1) + "</h5>" + (a ? a.innerHTML : "<i>(không có)</i>");
  }
  window.go = go;
  document.getElementById("prev").onclick = () => go(i - 1);
  document.getElementById("next").onclick = () => go(i + 1);
  addEventListener("resize", () => { readMode(); fit(); });
  addEventListener("keydown", e => {
    if (["ArrowRight", "PageDown", " "].includes(e.key)) { e.preventDefault(); go(i + 1); }
    if (["ArrowLeft", "PageUp"].includes(e.key)) go(i - 1);
    if (e.key === "Home") go(0); if (e.key === "End") go(S.length - 1);
    if (e.key === "n" || e.key === "N") notes.classList.toggle("on");
  });
  document.querySelectorAll(".qa").forEach(q => q.addEventListener("click", () => q.classList.toggle("open")));
  document.querySelectorAll(".ck input").forEach((c, k) => {
    const id = key + ":ck" + k; c.checked = localStorage.getItem(id) === "1";
    c.addEventListener("change", () => localStorage.setItem(id, c.checked ? "1" : "0"));
  });
  fit(); go(i);
  // bộ chuyển slide (← →) chỉ cho chế độ trình chiếu; ở chế độ đọc, #n trên URL cuộn tới slide n
  // (đã thêm id slide-n ở mọi slide)
  S.forEach((s, k) => s.id = s.id || "slide-" + (k + 1));
  if (readMode() && i > 0) S[i].scrollIntoView();
})();
// tooltip chạm trên điện thoại (dùng chung với bài giảng)
(() => { const s = document.createElement("script"); s.src = document.currentScript ? document.currentScript.src.replace("slides.js", "mobile.js") : "../../design-system/mobile.js"; document.head.appendChild(s);
  const l = document.createElement("link"); l.rel = "stylesheet"; l.href = s.src.replace("mobile.js", "mobile.css"); document.head.appendChild(l); })();
