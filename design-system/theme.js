// Nút Sáng / Tối cho bài giảng + quiz. Nạp trong <head> (không defer) để đặt theme trước khi vẽ trang — tránh nháy trắng.
(() => {
  const root = document.documentElement;
  const pick = () => localStorage.getItem("theme") || (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
  root.dataset.theme = pick();
  // Hình: assets/x.svg ⇄ assets/dark/x.svg, results/x.png ⇄ results/x_dark.png (bản tối do tools/make_dark_assets.py sinh)
  const darkSrc = s => s.replace(/assets\/(?!dark\/|sketch-dark\/)([^/]+\.svg)$/, "assets/dark/$1").replace(/results\/([^/]+?)(?<!_dark)\.png$/, "results/$1_dark.png");
  function swap(img) {
    const light = img.dataset.light || img.getAttribute("src"); if (!light || /^(data:|https?:)/.test(light)) return;
    img.dataset.light = light;
    const want = root.dataset.theme === "dark" ? darkSrc(light) : light;
    if (img.getAttribute("src") !== want) { img.onerror = () => { img.onerror = null; img.src = light; }; img.src = want; }
  }
  const swapAll = () => document.querySelectorAll("main img, figure img, .q img").forEach(swap);
  function set(t) { root.dataset.theme = t; localStorage.setItem("theme", t); swapAll(); btn && label(); }
  let btn;
  const label = () => { const d = root.dataset.theme === "dark";
    btn.innerHTML = window.icon ? window.icon(d ? "sun" : "moon") + (d ? " Sáng" : " Tối") : (d ? "☀ Sáng" : "☾ Tối"); };
  document.addEventListener("DOMContentLoaded", () => {
    btn = document.createElement("button"); btn.id = "themebtn"; btn.type = "button";
    btn.setAttribute("aria-label", "Đổi giao diện sáng / tối");
    label();
    btn.onclick = () => set(root.dataset.theme === "dark" ? "light" : "dark");
    document.body.appendChild(btn);
    swapAll();
    new MutationObserver(swapAll).observe(document.body, { childList: true, subtree: true });   // quiz vẽ câu hỏi bằng JS
  });
})();
