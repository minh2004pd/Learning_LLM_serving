// Điện thoại: chạm vào thuật ngữ (abbr có title) để xem giải thích — vì màn cảm ứng không có "rê chuột".
// Chạm vào hình trong bài giảng để mở riêng (phóng to bằng 2 ngón). Không làm gì trên máy có chuột.
(() => {
  if (!matchMedia("(hover: none)").matches) return;
  const tip = document.createElement("div"); tip.id = "tip"; tip.setAttribute("role", "tooltip"); document.body.appendChild(tip);
  let cur = null;
  const hide = () => { tip.classList.remove("on"); cur = null; };
  document.addEventListener("click", e => {
    const a = e.target.closest("abbr[title], abbr[data-tip]");
    if (a) {
      e.preventDefault();
      if (!a.dataset.tip) { a.dataset.tip = a.title; a.removeAttribute("title"); }   // tránh tooltip mặc định chồng lên
      if (cur === a) return hide();
      cur = a; tip.textContent = a.dataset.tip; tip.classList.add("on");
      const r = a.getBoundingClientRect(), w = tip.offsetWidth, h = tip.offsetHeight;
      tip.style.left = Math.max(12, Math.min(innerWidth - w - 12, r.left)) + "px";
      tip.style.top = (r.bottom + 8 + h < innerHeight ? r.bottom + 8 : Math.max(8, r.top - h - 8)) + "px";
      return;
    }
    if (!e.target.closest("#tip")) hide();
    const im = e.target.closest("figure img, main img");
    if (im && !im.closest("a") && innerWidth <= 760) open(im.src, "_blank");
  });
  addEventListener("scroll", hide, { passive: true });
  addEventListener("keydown", e => { if (e.key === "Escape") hide(); });   // WCAG 1.4.13: đóng được
})();
