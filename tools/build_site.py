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
ICONS = json.loads((ROOT / "design-system" / "icons.json").read_text(encoding="utf-8"))


def ic(n, cls="ic"):
    """Icon Lucide (ISC) chèn thẳng SVG lúc build — trang chủ không phụ thuộc JS để hiện icon."""
    return (f'<svg class="{cls}" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[n]}</svg>')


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


def hl_html(c):
    h = c.get("highlight")
    if not h:
        return ""
    return (f'<div class="hl"><span class="v">{E(h["value"])}</span><span>{E(h["text"])} '
            f'<small>đo thật · {E(h["src"])}</small></span></div>')


BTN_ICON = {"Bài giảng": "book-open", "Slide": "presentation", "Quiz": "list-checks", "Notebook": "notebook-pen", "Code trên GitHub": "code"}


def card(c):
    num = f"{c['num']:02d}"
    tags = "".join(f'<span class="tag">{E(t)}</span>' for t in c["tags"])
    if c["status"] != "published":
        return f'''<article class="card planned"><div class="num">Chương {num}</div><h3>{E(c["title"])}</h3>
<p>{E(c["summary"])}</p><div class="meta">{tags}<span class="soon">sắp ra</span></div></article>'''
    btns = "".join(
        f'<a class="btn {k}" href="{E(h)}"{" target=_blank rel=noopener" if k == "ext" else ""}>{ic(BTN_ICON.get(t, "sliders-horizontal" if k == "sim" else "code"))}<span>{E(t)}</span>{ic("external-link", "ic sm") if k == "ext" else ""}</a>'
        for t, h, k in links(c))
    key = f"quiz:{c['dir']}"
    return f'''<article class="card"><div class="num">Chương {num} <span class="new">đã xuất bản</span></div>
<h3><a href="lectures/{E(c["dir"])}/lecture.html">{E(c["title"])}</a></h3>
<p>{E(c["summary"])}</p>
{hl_html(c)}<div class="btns">{btns}</div>
<div class="steps" data-dir="{E(c["dir"])}"></div>
<div class="meta">{tags}<span class="date">đăng {c["published"]} · cập nhật {c["updated"]}</span>
<span class="score" data-key="{E(key)}"></span></div></article>'''


chs = data["chapters"]
pub = [c for c in chs if c["status"] == "published"]
for c in pub:
    notebook_html(ROOT / "lectures" / c["dir"])

phase_html = ""
for pid, pname in data["phases"].items():
    cards = "\n".join(card(c) for c in chs if c["phase"] == pid)
    phase_html += f'<section class="phase"><h2><span><b class="ph">{pid}</b> Giai đoạn {pid}</span> {E(pname)}</h2><div class="grid">{cards}</div></section>\n'
latest = max(pub, key=lambda c: (c["updated"], c["num"]))   # trùng ngày → chương mới hơn

# Số liệu thật của khóa học (đếm từ file, không nhập tay)
def count(c):
    d = ROOT / "lectures" / c["dir"]
    return {"slides": (d / "slides.html").read_text(encoding="utf-8").count('<section class="slide'),
            "quiz": len(re.findall(r"\{q:", (d / "quiz.html").read_text(encoding="utf-8"))),
            "labs": len([f for f in (d / "lab").glob("*.py") if f.name[0].isdigit()]),
            "sims": len(list((d / "interactive").glob("*.html"))),
            "figs": len(list((d / "assets").glob("*.svg")))}
STATS = {c["num"]: count(c) for c in pub}
TOT = {k: sum(v[k] for v in STATS.values()) for k in ["slides", "quiz", "labs", "sims", "figs"]}
# Hành trình: 6 giai đoạn → đích nghề nghiệp
def phase_node(pid, pname):
    cs = [c for c in chs if c["phase"] == pid]
    n = sum(c["status"] == "published" for c in cs)
    st = "done" if n == len(cs) else ("now" if n else "")
    return (f'<li class="{st}"><span class="dot">{ic("check") if st == "done" else pid}</span>'
            f'<b>{E(pname)}</b><small>{n}/{len(cs)} chương</small></li>')
journey = "".join(phase_node(k, v) for k, v in data["phases"].items())
journey += (f'<li class="goal"><span class="dot">{ic("target")}</span><b>LLM serving engineer</b>'
            f'<small>3 dự án cho CV: P1 · P2 · P3</small></li>')
first_now = next((k for k, v in data["phases"].items() if any(c["phase"] == k and c["status"] != "published" for c in chs)), None)
stats_html = "".join(f'<span><b>{TOT[k]}</b> {lab}</span>' for k, lab in
                     [("slides", "slide"), ("quiz", "câu quiz"), ("labs", "lab chạy thật"), ("sims", "mô phỏng"), ("figs", "hình tự vẽ")])

# Sơ đồ kiến thức (concept map): chỉ chương đã xuất bản; kèm bản danh sách (mô tả dài + bản điện thoại)
KM = json.loads((ROOT / "curriculum" / "knowledge_map.json").read_text(encoding="utf-8"))
pubn = {str(c["num"]) for c in pub}
km_nodes = [n for n in KM["nodes"] if str(n["ch"]) in pubn]
km_ids = {n["id"] for n in km_nodes}
km_links = [l for l in KM["links"] if l["from"] in km_ids and l["to"] in km_ids]
for n in km_nodes:
    assert f'id="{n["anchor"]}"' in (ROOT / "lectures" / next(c["dir"] for c in pub if c["num"] == n["ch"]) / "lecture.html").read_text(encoding="utf-8"), f"thiếu anchor {n['anchor']}"
KMAP = {"focus": KM["focus"], "chapters": {k: v for k, v in KM["chapters"].items() if k in pubn},
        "chapterDirs": {str(c["num"]): c["dir"] for c in pub}, "nodes": km_nodes, "links": km_links}
lab_of = {n["id"]: n["label"] for n in km_nodes}
km_list = ""
for k, v in KMAP["chapters"].items():
    d = KMAP["chapterDirs"][k]
    items = "".join(f'<li><a href="lectures/{d}/lecture.html#{n["anchor"]}"><b>{E(n["label"])}</b></a> — {E(n["def"])}</li>' for n in km_nodes if str(n["ch"]) == k)
    props = "".join(f'<li class="prop"><b>{E(lab_of[l["from"]])}</b> —{E(l["label"])}→ <b>{E(lab_of[l["to"]])}</b></li>'
                    for l in km_links if str(next(n["ch"] for n in km_nodes if n["id"] == l["from"])) == k)
    nprop = sum(1 for l in km_links if str(next(n["ch"] for n in km_nodes if n["id"] == l["from"])) == k)
    km_list += (f'<details class="kch"{" open" if k == max(KMAP["chapters"], key=int) else ""}><summary><h3>{E(v["label"])}</h3>'
                f'<span>{sum(1 for n in km_nodes if str(n["ch"]) == k)} khái niệm · {nprop} quan hệ</span></summary><ul>{items}</ul><ul>{props}</ul></details>')
kmap_html = f'''<section class="kmap" id="kmap" aria-labelledby="kmap-h">
  <div class="kmap-head"><div><h2 id="kmap-h">Sơ đồ kiến thức · {len(pub)} chương</h2>
    <p>{E(KM["focus"])}<span class="kmap-desk"> — bấm một khái niệm để xem định nghĩa và mục bài giảng; bấm tên chương để làm nổi bật chương đó.</span></p></div>
    <div class="kmap-tools"><button type="button" class="kmap-x" aria-pressed="false">{ic("layers")} Hiện nhãn liên kết chéo</button><button type="button" class="kmap-quiz" aria-pressed="false">{ic("target")} Tự kiểm tra: ẩn nhãn</button></div></div>
  <p class="kmap-hint" aria-live="polite"></p>
  <div class="kmap-legend"><span><i class="lc"></i>khái niệm</span><span><i class="lq"></i>đại lượng / số đo</span><span><i class="lt"></i>kỹ thuật / công cụ</span><span><i class="lx"></i>liên kết giữa các chương</span><span>mũi tên đọc thành câu: A —quan hệ→ B</span></div>
  <div class="kmap-stage"><div class="kmap-tip" hidden></div></div>
  <details class="kmap-list"><summary>Xem dạng danh sách (cùng nội dung)</summary>{km_list}</details>
</section>
<script>window.KMAP={json.dumps(KMAP, ensure_ascii=False)};</script>'''

site_data = {"chapters": [{k: c.get(k) for k in ["num", "dir", "title", "status", "phase", "summary", "highlight", "hook"]} for c in chs],
             "phases": data["phases"]}
(ROOT / "design-system" / "site-data.js").write_text("// Sinh bởi tools/build_site.py từ curriculum/chapters.json — đừng sửa tay.\nwindow.SITE = "
                                                    + json.dumps(site_data, ensure_ascii=False) + ";\n", encoding="utf-8")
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
  header{{padding:44px 0 18px;position:relative}}
  header::before{{content:"";position:absolute;top:-40px;bottom:0;left:calc(50% - 50vw);right:calc(50% - 50vw);z-index:-1;pointer-events:none;
    background:radial-gradient(600px 260px at 18% 10%,color-mix(in srgb,var(--acc) 14%,transparent),transparent 70%),radial-gradient(520px 240px at 85% 0%,color-mix(in srgb,#19a88a 12%,transparent),transparent 70%)}}
  body{{overflow-x:hidden}}
  .ic{{width:1.05em;height:1.05em;vertical-align:-.17em;flex:none}} .ic.sm{{width:.85em;height:.85em;opacity:.7}}
  .kicker{{display:inline-flex;align-items:center;gap:6px}}
  .fact{{display:inline-block}} .fact .ic{{color:var(--acc);margin-right:5px}}
  #cont{{display:none;margin:22px 0 0;padding:16px 18px;border-radius:14px;background:var(--card);border:1px solid var(--line);box-shadow:0 1px 2px rgba(15,23,42,.05),0 6px 18px rgba(15,23,42,.05);align-items:center;gap:14px;text-decoration:none;color:var(--ink)}}
  #cont.on{{display:flex}} #cont .ico{{flex:none;display:grid;place-items:center;width:44px;height:44px;border-radius:12px;background:var(--accbg);color:var(--acc)}}
  #cont .ico .ic{{width:22px;height:22px}} #cont small{{display:block;color:var(--mute);font-size:13px}} #cont b{{display:block;line-height:1.35}}
  #cont .go{{margin-left:auto;color:var(--acc)}}
  #cont:hover{{border-color:var(--acc)}}
  .ph{{display:inline-grid;place-items:center;width:24px;height:24px;border-radius:7px;background:var(--accbg);color:var(--acc);font-size:12px;margin-right:4px}}
  @media (prefers-reduced-motion:no-preference){{
    .card:not(.planned){{transition:transform .18s ease-out,box-shadow .18s ease-out,border-color .18s ease-out}}
    .card:not(.planned):hover{{transform:translateY(-2px);box-shadow:0 10px 28px rgba(15,23,42,.10);border-color:color-mix(in srgb,var(--acc) 45%,var(--line))}}
    .btn{{transition:border-color .15s ease-out,background .15s ease-out}}
    @view-transition{{navigation:auto}}
  }}
  :focus-visible{{outline:3px solid #60a5fa;outline-offset:2px;border-radius:6px}}
  .hero{{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(0,1fr);gap:28px;align-items:center}}
  @media (max-width:860px){{.hero{{grid-template-columns:minmax(0,1fr)}}}}
  .tok{{margin:0;padding:16px 16px 12px;border-radius:16px;background:var(--card);border:1px solid var(--line);box-shadow:0 1px 2px rgba(15,23,42,.05),0 8px 24px rgba(15,23,42,.06)}}
  .tok .row{{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:0 0 10px}}
  .tok .lb{{width:56px;font-size:12px;color:var(--mute);text-transform:uppercase;letter-spacing:.04em}}
  .tok .t{{font:500 14px/1 "JetBrains Mono",Consolas,monospace;padding:6px 8px;border-radius:7px}}
  .tok .t.p,.tok .k.p{{background:color-mix(in srgb,var(--acc) 16%,transparent);color:var(--ink)}}
  .tok .t.d,.tok .k.d{{background:color-mix(in srgb,#19a88a 20%,transparent);color:var(--ink)}}
  .tok .cur{{width:8px;height:18px;background:#19a88a;border-radius:2px}}
  .tok figcaption{{font-size:12.5px;color:var(--mute);line-height:1.5}} .tok .k{{display:inline-block;width:10px;height:10px;border-radius:3px;margin:0 4px 0 0;vertical-align:-1px}}
  .tok figcaption .k.d{{margin-left:6px}}
  @media (prefers-reduced-motion:no-preference){{
    .tok .t.p{{animation:tk-in .35s ease-out both}}
    .tok .t.d{{animation:tk-in .3s ease-out both;animation-delay:calc(.7s + var(--i) * .32s)}}
    .tok .cur{{animation:tk-in .2s ease-out both;animation-delay:3s}}
  }}
  @keyframes tk-in{{from{{opacity:0;transform:translateY(4px)}}to{{opacity:1;transform:none}}}}
  .stats{{display:flex;flex-wrap:wrap;gap:8px 18px;margin:18px 0 0;color:var(--mute);font-size:14.5px}}
  .stats b{{color:var(--ink);font-size:18px;font-variant-numeric:tabular-nums}} .stats .sm{{font-size:13px}}
  .journey{{margin:22px 0 0;padding:16px 18px;border-radius:14px;background:var(--card);border:1px solid var(--line)}}
  .journey .jh{{display:flex;flex-wrap:wrap;gap:4px 10px;align-items:baseline;margin-bottom:12px}} .journey .jh span{{color:var(--mute);font-size:14px}}
  .journey ol{{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:8px;position:relative}}
  .journey ol::before{{content:"";position:absolute;left:4%;right:4%;top:15px;height:2px;background:var(--line)}}
  .journey li{{position:relative;display:flex;flex-direction:column;align-items:center;text-align:center;gap:3px;font-size:13px}}
  .journey .dot{{display:grid;place-items:center;width:32px;height:32px;border-radius:50%;border:2px solid var(--line);background:var(--card);color:var(--mute);font-weight:700;font-size:12.5px;position:relative}}
  .journey li.done .dot{{background:#16a34a;border-color:#16a34a;color:#fff}}
  .journey li.now .dot{{border-color:var(--acc);color:var(--acc);box-shadow:0 0 0 4px color-mix(in srgb,var(--acc) 18%,transparent)}}
  .journey li.goal .dot{{border-color:#d97706;color:#d97706}}
  .journey li b{{font-size:12.5px;line-height:1.3}} .journey li small{{color:var(--mute);font-size:11.5px}}
  @media (max-width:760px){{.journey ol{{grid-template-columns:minmax(0,1fr);gap:10px}} .journey ol::before{{left:15px;right:auto;top:6px;bottom:6px;width:2px;height:auto}}
    .journey li{{flex-direction:row;text-align:left;gap:10px}} .journey li b{{font-size:14px}} .journey li small{{margin-left:auto}}}}
  #review:not(:empty){{margin:14px 0 0;padding:12px 16px;border-radius:12px;border:1px dashed #d97706;background:color-mix(in srgb,#d97706 7%,var(--card));font-size:14.5px}}
  #review a{{font-weight:600}}
  .card .hl{{display:flex;gap:10px;align-items:center;margin:0 0 12px;padding:9px 11px;border-radius:10px;background:var(--accbg);font-size:13.5px;line-height:1.45}}
  .card .hl .v{{flex:none;font-weight:800;font-size:19px;color:var(--acc);font-variant-numeric:tabular-nums}} .card .hl small{{color:var(--mute)}}
  .steps{{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:0 0 10px;font-size:12.5px;color:var(--mute)}}
  .steps .s{{display:inline-flex;align-items:center;gap:4px;padding:1px 8px;border-radius:99px;border:1px solid var(--line)}}
  .steps .s.ok{{color:#16a34a;border-color:#16a34a66}}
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
  .btn{{display:inline-flex;align-items:center;gap:6px;text-decoration:none;font-size:13.5px;border:1px solid var(--line);border-radius:8px;padding:5px 10px;color:var(--ink);background:var(--soft)}}
  .btn.primary{{background:var(--acc);border-color:var(--acc);color:#fff}}
  .btn:hover{{border-color:var(--acc)}}
  .btn.sim{{border-color:#19A88A;color:var(--ink)}} .btn.sim .ic{{color:#19A88A}}
  .meta{{margin-top:auto;display:flex;flex-wrap:wrap;gap:6px;align-items:center;font-size:12.5px;color:var(--mute)}}
  .tag{{background:var(--soft);border-radius:99px;padding:1px 8px}}
  .soon{{margin-left:auto;font-style:italic}}
  .date{{margin-left:auto}}
  .score:not(:empty){{display:inline-flex;align-items:center;gap:4px;background:var(--soft);color:var(--mute);border-radius:99px;padding:1px 9px;font-weight:600}}
  .score.pass{{background:#16a34a22;color:#16a34a}}
  #theme{{display:inline-flex;align-items:center;gap:6px}}
  .log{{margin:44px 0 0}} .log ul{{padding-left:18px}} .log time{{color:var(--mute);font-variant-numeric:tabular-nums;margin-right:8px}}
  footer{{margin:48px 0 0;padding:20px 0 40px;border-top:1px solid var(--line);color:var(--mute);font-size:14px}}
</style>
<script>document.documentElement.dataset.theme=localStorage.getItem("theme")||(matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light")</script>
<link rel="stylesheet" href="design-system/mobile.css">
<link rel="stylesheet" href="design-system/kmap.css">
</head>
<body>
<div class="wrap">
<header>
  <div class="top"><span class="kicker">{ic("book-open")} Sổ tay tự học</span><button id="theme" type="button" aria-label="Đổi giao diện sáng/tối"></button></div>
  <div class="hero"><div>
  <h1>{E(data["course"])}</h1>
  <p class="lead">Học cách chạy, phục vụ (serving) và tối ưu LLM — bắt đầu trên một laptop GPU 6 GB. Mỗi chương gồm bài giảng, slide, quiz và notebook; mọi con số đều có nguồn hoặc là số đo thật kèm script.</p>
  </div>
  <figure class="tok" aria-label="Minh họa: prefill xử lý cả prompt một lần, decode sinh từng token">
    <div class="row"><span class="lb">prompt</span><span class="t p">Vì</span><span class="t p">sao</span><span class="t p">chữ</span><span class="t p">hiện</span><span class="t p">từng</span><span class="t p">chút?</span></div>
    <div class="row"><span class="lb">output</span><span class="t d" style="--i:0">Mỗi</span><span class="t d" style="--i:1">token</span><span class="t d" style="--i:2">mới</span><span class="t d" style="--i:3">cần</span><span class="t d" style="--i:4">một</span><span class="t d" style="--i:5">lượt</span><span class="t d" style="--i:6">forward</span><span class="cur"></span></div>
    <figcaption><span class="k p"></span>prefill: cả prompt trong 1 lượt · <span class="k d"></span>decode: từng token một <small>— minh họa Chương 1 (chia theo từ, không phải token thật)</small></figcaption>
  </figure></div>
  <div class="facts">
    <span class="fact">{ic("cpu")} GPU: <b>RTX 3060 Laptop 6 GB</b></span>
    <span class="fact">{ic("layers")} Môi trường: <b>WSL2 · PyTorch · Transformers · uv</b></span>
    <span class="fact">{ic("flask-conical")} Nguyên tắc: <b>hiểu cơ chế → code → đo → giải thích</b></span>
  </div>
  <div class="stats">{stats_html}<span class="sm">· đếm từ {len(pub)} chương đã xuất bản</span></div>
  <section class="journey" aria-label="Hành trình học"><div class="jh"><b>Hành trình</b> <span>{len(pub)}/{len(chs)} chương đã xuất bản · 6 giai đoạn → đích</span></div><ol>{journey}</ol></section>
  <div id="review"></div>
  <a id="cont" href="#"><span class="ico">{ic("history")}</span><span><small>Tiếp tục học</small><b id="cont-t"></b><small id="cont-s"></small></span><span class="go">{ic("chevron-right")}</span></a>
  {kmap_html}
</header>
<main>
{phase_html}
</main>
<footer>
  Mã nguồn, lab và số liệu: <a href="{REPO}">{REPO.replace("https://", "")}</a> · Nguồn tham khảo đã kiểm chứng: <a href="{REPO}/blob/main/knowledge_base/sources.md">knowledge_base/sources.md</a><br>
  Điểm quiz chỉ lưu trong trình duyệt của bạn (localStorage), không gửi đi đâu.
</footer>
</div>
<script>
const t=document.getElementById("theme");
const SUN=`{ic("sun")}`,MOON=`{ic("moon")}`;
const lab=()=>{{const d=document.documentElement.dataset.theme==="dark";t.innerHTML=(d?SUN+" Sáng":MOON+" Tối")}};lab();
t.onclick=()=>{{const d=document.documentElement;d.dataset.theme=d.dataset.theme==="dark"?"light":"dark";localStorage.setItem("theme",d.dataset.theme);lab()}};
const OK=`{ic("badge-check")}`;
document.querySelectorAll(".score").forEach(el=>{{try{{const s=JSON.parse(localStorage.getItem(el.dataset.key));if(s){{const p=s.best/s.total>=0.8;el.classList.toggle("pass",p);el.innerHTML=(p?OK:"")+`quiz tốt nhất: ${{s.best}}/${{s.total}}`}}}}catch(e){{}}}});
// Tiến độ theo việc thật của từng chương: đọc hết bài · làm quiz · đạt ≥ 80% (ui.js ghi localStorage)
const CK=`{ic("circle-check")}`,TG=`{ic("target")}`,HI=`{ic("history")}`;
const J=k=>{{try{{return JSON.parse(localStorage.getItem(k))}}catch(e){{return null}}}};
document.querySelectorAll(".steps[data-dir]").forEach(el=>{{const d=el.dataset.dir,q=J("quiz:"+d);
  const st=[["Đọc hết bài",!!localStorage.getItem("read:"+d)],["Làm quiz",!!q],["Quiz ≥ 80%",!!(q&&q.best/q.total>=.8)]];
  const left=st.filter(x=>!x[1]).length;
  el.innerHTML=st.map(([t,ok])=>`<span class="s ${{ok?"ok":""}}">${{ok?CK:TG}}${{t}}</span>`).join("")+`<span>${{left?"còn "+left+" bước":"xong 3 bước"}}</span>`}});
// Ôn lại giãn cách: quiz đã làm ≥ 3 ngày trước → gợi ý làm lại (retrieval practice + spacing)
const due=[...document.querySelectorAll(".steps[data-dir]")].map(el=>{{const d=el.dataset.dir,t=+localStorage.getItem("quizt:"+d);
  return t&&Date.now()-t>=3*864e5?{{d,days:Math.floor((Date.now()-t)/864e5),name:el.closest(".card").querySelector(".num").firstChild.textContent.trim()}}:null}}).filter(Boolean);
if(due.length)document.getElementById("review").innerHTML=HI+" <b>Đến lúc ôn lại:</b> "+due.map(x=>`<a href="lectures/${{x.d}}/quiz.html">quiz ${{x.name}}</a> (làm ${{x.days}} ngày trước)`).join(" · ")+" — tự nhớ lại sau vài ngày giúp nhớ lâu hơn đọc lại.";
// "Tiếp tục học": trang bài giảng / quiz mở gần nhất (ui.js ghi vào localStorage "last")
try{{const L=JSON.parse(localStorage.getItem("last"));if(L&&L.href){{const c=document.getElementById("cont");c.href=L.href;
  document.getElementById("cont-t").textContent=L.title;
  const d=Math.round((Date.now()-L.t)/864e5);document.getElementById("cont-s").textContent=(L.kind==="quiz"?"Quiz":"Bài giảng")+" · mở "+(d<1?"hôm nay":d+" ngày trước");c.classList.add("on")}}}}catch(e){{}}
</script>
<script src="design-system/vendor/rough.min.js"></script>
<script src="design-system/kmap.js"></script>
<script src="design-system/mobile.js"></script>
</body>
</html>
'''
(ROOT / "index.html").write_text(page)
(ROOT / ".nojekyll").write_text("")
print(f"index.html: {len(pub)}/{len(chs)} chương đã xuất bản")
