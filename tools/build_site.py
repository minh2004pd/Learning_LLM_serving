"""Dựng trang học tập (GitHub Pages) từ curriculum/chapters.json.

  uv run python tools/build_site.py

- index.html ở thư mục gốc: trang chủ kiểu blog (danh sách chương, tiến độ, nhật ký cập nhật).
- Mỗi chương đã xuất bản: chuyển lab/chXX_lab.ipynb -> lab/chXX_lab.html để đọc trên web.
- Kiểm tra mọi file được link tới đều tồn tại.
Thêm chương mới: sửa chapters.json (status "published", dir, ngày) + thêm 1 dòng "updates", rồi chạy lại script.
"""
import html
import re, json, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
REPO = "https://github.com/minh2004pd/Learning_LLM_serving"
data = json.loads((ROOT / "curriculum/chapters.json").read_text())
E = html.escape


def notebook_html(ch_dir: pathlib.Path):
    nbs = sorted((ch_dir / "lab").glob("ch*_lab.ipynb"))
    for nb in nbs:
        subprocess.run([sys.executable, "-m", "jupyter", "nbconvert", "--to", "html", "--log-level", "WARN", str(nb)], check=True)
        add_nav(nb.with_suffix(".html"))
    return nbs


# Thanh điều hướng cho notebook HTML (nbconvert không có): luôn có đường về trang chủ, cả trên điện thoại.
NB_NAV = ('<div id="sitenav" style="position:sticky;top:0;z-index:100;background:#0f172a;padding:10px 14px;'
          'font:15px/1.5 system-ui,-apple-system,Segoe UI,sans-serif">'
          '<a href="../../../index.html" style="color:#93c5fd;font-weight:600;text-decoration:none">← Trang chủ</a>'
          '<span style="color:#64748b"> · </span><a href="../lecture.html" style="color:#cbd5e1;text-decoration:none">Bài giảng</a>'
          '<span style="color:#64748b"> · </span><a href="../slides.html" style="color:#cbd5e1;text-decoration:none">Slide</a>'
          '<span style="color:#64748b"> · </span><a href="../quiz.html" style="color:#cbd5e1;text-decoration:none">Quiz</a></div>')


def add_nav(f: pathlib.Path):
    s = f.read_text(encoding="utf-8")
    if 'id="sitenav"' in s:
        return
    s = re.sub(r"(<body[^>]*>)", lambda m: m.group(1) + "\n" + NB_NAV, s, count=1)
    s = s.replace("</head>", '<link rel="stylesheet" href="../../../design-system/mobile.css">\n</head>', 1)
    f.write_text(s, encoding="utf-8")


def links(c):
    d = c["dir"]
    base = f"lectures/{d}"
    nb = sorted((ROOT / base / "lab").glob("ch*_lab.ipynb"))
    items = [("Bài giảng", f"{base}/lecture.html", "primary"),
             ("Slide", f"{base}/slides.html", ""),
             ("Quiz", f"{base}/quiz.html", "")]
    if nb:
        items.append(("Notebook", f"{base}/lab/{nb[0].stem}.html", ""))
    inter = {"roofline.html": "Mô phỏng roofline", "vram-planner.html": "Mô phỏng ngân sách VRAM", "attention-heads.html": "Mô phỏng: head nhìn vào đâu", "gqa-heads.html": "Mô phỏng head / GQA", "kv-cache.html": "Mô phỏng KV cache", "vram-calculator.html": "Máy tính VRAM"}
    for f, name in inter.items():
        if (ROOT / base / "interactive" / f).exists():
            items.append((name, f"{base}/interactive/{f}", "sim"))
    items.append(("Code trên GitHub", f"{REPO}/tree/main/{base}/lab", "ext"))
    for _, href, kind in items:
        if kind != "ext":
            assert (ROOT / href).exists(), f"thiếu file: {href}"
    return items


def card(c):
    num = f"{c['num']:02d}"
    tags = "".join(f'<span class="tag">{E(t)}</span>' for t in c["tags"])
    if c["status"] != "published":
        return f'''<article class="card planned"><div class="num">Chương {num}</div><h3>{E(c["title"])}</h3>
<p>{E(c["summary"])}</p><div class="meta">{tags}<span class="soon">sắp ra</span></div></article>'''
    btns = "".join(
        f'<a class="btn {k}" href="{E(h)}"{" target=_blank rel=noopener" if k == "ext" else ""}>{E(t)}{" ↗" if k == "ext" else ""}</a>'
        for t, h, k in links(c))
    key = f"quiz:{c['dir']}"
    return f'''<article class="card"><div class="num">Chương {num} <span class="new">đã xuất bản</span></div>
<h3><a href="lectures/{E(c["dir"])}/lecture.html">{E(c["title"])}</a></h3>
<p>{E(c["summary"])}</p>
<div class="btns">{btns}</div>
<div class="meta">{tags}<span class="date">đăng {c["published"]} · cập nhật {c["updated"]}</span>
<span class="score" data-key="{E(key)}"></span></div></article>'''


chs = data["chapters"]
pub = [c for c in chs if c["status"] == "published"]
for c in pub:
    notebook_html(ROOT / "lectures" / c["dir"])

phase_html = ""
for pid, pname in data["phases"].items():
    cards = "\n".join(card(c) for c in chs if c["phase"] == pid)
    phase_html += f'<section class="phase"><h2><span>Giai đoạn {pid}</span> {E(pname)}</h2><div class="grid">{cards}</div></section>\n'
latest = max(pub, key=lambda c: c["updated"])
updates = "".join(f"<li><time>{u['date']}</time> {E(u['text'])}</li>" for u in data["updates"])
pct = round(100 * len(pub) / len(chs))

page = f'''<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(data["course"])} — sổ tay học tập</title>
<meta name="description" content="Sổ tay tự học LLM inference & serving: bài giảng, slide, quiz, notebook với số đo thật trên laptop RTX 3060 6 GB.">
<style>
  :root{{--bg:#f8fafc;--card:#fff;--ink:#0f172a;--mute:#475569;--line:#e2e8f0;--acc:#2563eb;--accbg:#eff6ff;--soft:#f1f5f9}}
  :root[data-theme=dark]{{--bg:#030712;--card:#111827;--ink:#e5e7eb;--mute:#9ca3af;--line:#1f2937;--acc:#60a5fa;--accbg:#172554;--soft:#1f2937}}
  *{{box-sizing:border-box}}
  body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.65 "Inter","Segoe UI",Arial,sans-serif}}
  a{{color:var(--acc)}}
  .wrap{{max-width:1080px;margin:0 auto;padding:0 20px}}
  header{{padding:44px 0 18px}}
  .top{{display:flex;justify-content:space-between;align-items:center;gap:12px}}
  .kicker{{color:var(--acc);font-weight:700;letter-spacing:.04em;font-size:13px;text-transform:uppercase}}
  h1{{font-size:clamp(28px,4vw,42px);line-height:1.15;margin:6px 0 10px}}
  .lead{{color:var(--mute);max-width:760px;margin:0}}
  #theme{{border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:99px;padding:6px 14px;cursor:pointer;font:inherit;font-size:14px}}
  .facts{{display:flex;flex-wrap:wrap;gap:10px;margin:18px 0 0}}
  .fact{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:8px 12px;font-size:14px;color:var(--mute)}}
  .fact b{{color:var(--ink)}}
  .progress{{margin:22px 0 0;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 16px}}
  .bar{{height:8px;background:var(--soft);border-radius:99px;overflow:hidden;margin-top:8px}}
  .bar i{{display:block;height:100%;width:{pct}%;background:var(--acc)}}
  .latest{{margin:22px 0 0;padding:18px 20px;border-radius:14px;background:var(--accbg);border:1px solid var(--line)}}
  .latest h2{{margin:2px 0 6px;font-size:22px}}
  .phase h2{{font-size:19px;margin:40px 0 12px}}
  .phase h2 span{{color:var(--acc);font-size:13px;display:block;letter-spacing:.04em;text-transform:uppercase}}
  .grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(310px,1fr));gap:14px}}
  .card{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 18px;display:flex;flex-direction:column}}
  .card.planned{{opacity:.6}}
  .card h3{{margin:4px 0 6px;font-size:17px;line-height:1.35}}
  .card h3 a{{color:var(--ink);text-decoration:none}} .card h3 a:hover{{color:var(--acc)}}
  .card p{{margin:0 0 10px;color:var(--mute);font-size:14.5px}}
  .num{{font-size:12.5px;color:var(--mute);font-weight:700}}
  .new{{background:#16a34a;color:#fff;border-radius:99px;padding:1px 8px;margin-left:6px;font-weight:600}}
  .btns{{display:flex;flex-wrap:wrap;gap:6px;margin:2px 0 10px}}
  .btn{{text-decoration:none;font-size:13.5px;border:1px solid var(--line);border-radius:8px;padding:4px 10px;color:var(--ink);background:var(--soft)}}
  .btn.primary{{background:var(--acc);border-color:var(--acc);color:#fff}}
  .btn:hover{{border-color:var(--acc)}}
  .btn.sim{{border-color:#19A88A;color:var(--ink)}} .btn.sim::before{{content:"▶ ";color:#19A88A}}
  .meta{{margin-top:auto;display:flex;flex-wrap:wrap;gap:6px;align-items:center;font-size:12.5px;color:var(--mute)}}
  .tag{{background:var(--soft);border-radius:99px;padding:1px 8px}}
  .soon{{margin-left:auto;font-style:italic}}
  .date{{margin-left:auto}}
  .score:not(:empty){{background:#16a34a22;color:#16a34a;border-radius:99px;padding:1px 8px;font-weight:600}}
  .log{{margin:44px 0 0}} .log ul{{padding-left:18px}} .log time{{color:var(--mute);font-variant-numeric:tabular-nums;margin-right:8px}}
  footer{{margin:48px 0 0;padding:20px 0 40px;border-top:1px solid var(--line);color:var(--mute);font-size:14px}}
</style>
<script>document.documentElement.dataset.theme=localStorage.getItem("theme")||(matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light")</script>
<link rel="stylesheet" href="design-system/mobile.css">
</head>
<body>
<div class="wrap">
<header>
  <div class="top"><span class="kicker">Sổ tay tự học</span><button id="theme" aria-label="Đổi giao diện sáng/tối">◐ Sáng / Tối</button></div>
  <h1>{E(data["course"])}</h1>
  <p class="lead">Học cách chạy, phục vụ (serving) và tối ưu LLM — bắt đầu trên một laptop GPU 6 GB. Mỗi chương gồm bài giảng, slide, quiz và notebook; mọi con số đều có nguồn hoặc là số đo thật kèm script.</p>
  <div class="facts">
    <span class="fact">GPU: <b>RTX 3060 Laptop 6 GB</b></span>
    <span class="fact">Môi trường: <b>WSL2 · PyTorch · Transformers · uv</b></span>
    <span class="fact">Nguyên tắc: <b>hiểu cơ chế → code → đo → giải thích</b></span>
  </div>
  <div class="progress"><b>{len(pub)}/{len(chs)} chương</b> đã xuất bản <span style="color:var(--mute)">· bài mới được cập nhật liên tục</span><div class="bar"><i></i></div></div>
  <div class="latest"><div class="num">Bài mới nhất · cập nhật {latest["updated"]}</div>
    <h2><a href="lectures/{E(latest["dir"])}/lecture.html">Chương {latest["num"]:02d} — {E(latest["title"])}</a></h2>
    <p style="margin:0;color:var(--mute)">{E(latest["summary"])}</p></div>
</header>
<main>
{phase_html}
<section class="log"><h2>Nhật ký cập nhật</h2><ul>{updates}</ul></section>
</main>
<footer>
  Mã nguồn, lab và số liệu: <a href="{REPO}">{REPO.replace("https://", "")}</a> · Nguồn tham khảo đã kiểm chứng: <a href="{REPO}/blob/main/knowledge_base/sources.md">knowledge_base/sources.md</a><br>
  Điểm quiz chỉ lưu trong trình duyệt của bạn (localStorage), không gửi đi đâu.
</footer>
</div>
<script>
const t=document.getElementById("theme");
t.onclick=()=>{{const d=document.documentElement;d.dataset.theme=d.dataset.theme==="dark"?"light":"dark";localStorage.setItem("theme",d.dataset.theme)}};
document.querySelectorAll(".score").forEach(el=>{{try{{const s=JSON.parse(localStorage.getItem(el.dataset.key));if(s)el.textContent=`quiz tốt nhất: ${{s.best}}/${{s.total}}`}}catch(e){{}}}});
</script>
<script src="design-system/mobile.js"></script>
</body>
</html>
'''
(ROOT / "index.html").write_text(page)
(ROOT / ".nojekyll").write_text("")
print(f"index.html: {len(pub)}/{len(chs)} chương đã xuất bản")
