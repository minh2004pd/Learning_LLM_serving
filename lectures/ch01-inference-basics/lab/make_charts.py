"""Biểu đồ tương tác (Plotly) cho kết quả lab 3: vẽ cả 2 lần đo để thấy dao động.

  uv run python lab/make_charts.py      (chạy từ thư mục chương)
Nguồn dữ liệu: results/prefill_decode.csv (script 03, median 3 lần) và output notebook cell 12 (1 lần).
"""
import csv, json, pathlib, re
import plotly.graph_objects as go
from plotly.subplots import make_subplots

CH = pathlib.Path(__file__).resolve().parent.parent
a = list(csv.DictReader(open(CH / "results/prefill_decode.csv")))
nb = json.load(open(CH / "lab/ch01_lab.ipynb"))
out = next("".join("".join(o["text"]) for o in c["outputs"] if o.get("name") == "stdout")
           for c in nb["cells"] if c["cell_type"] == "code" and "def bench(" in "".join(c["source"]))
rows = [(int(m[1]), float(m[2]), float(m[3])) for m in re.finditer(r"prompt\s+(\d+) \| prefill\s+([\d.]+) ms.*?decode\s+([\d.]+) ms", out)]
with open(CH / "results/prefill_decode_notebook.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["prompt_len", "prefill_ms", "decode_ms_per_tok"]); w.writerows(rows)

fig = make_subplots(rows=1, cols=2, subplot_titles=("Prefill (≈ TTFT): ms", "Decode: ms mỗi token"))
S = [("script 03 (median 3 lần)", [int(r["prompt_len"]) for r in a], [float(r["prefill_ms"]) for r in a], [float(r["decode_ms_per_tok"]) for r in a], "#3478F6"),
     ("notebook cell 12 (1 lần)", [r[0] for r in rows], [r[1] for r in rows], [r[2] for r in rows], "#F5A524")]
for name, x, p, d, c in S:
    fig.add_trace(go.Scatter(x=x, y=p, name=name, mode="lines+markers", line=dict(color=c), legendgroup=name,
                             hovertemplate="prompt %{x} token<br>prefill %{y:.1f} ms<extra>" + name + "</extra>"), 1, 1)
    fig.add_trace(go.Scatter(x=x, y=d, name=name, mode="lines+markers", line=dict(color=c), legendgroup=name, showlegend=False,
                             hovertemplate="prompt %{x} token<br>decode %{y:.1f} ms/token<extra>" + name + "</extra>"), 1, 2)
fig.update_xaxes(type="log", tickvals=[16, 64, 128, 256, 512, 1024, 2048, 4096], title="số token prompt (trục log)")
fig.update_yaxes(title="ms", rangemode="tozero")
fig.update_layout(template="plotly_dark", paper_bgcolor="#14243A", plot_bgcolor="#14243A", height=460,
                  title="Prefill vs decode trên RTX 3060 Laptop — Qwen2.5-0.5B-Instruct, BF16, batch 1 (rê chuột để xem số)",
                  legend=dict(orientation="h", y=-0.25), margin=dict(t=80, b=40))
fig.write_html(CH / "results/prefill_decode_interactive.html", include_plotlyjs="cdn", full_html=True)
print("rows notebook:", rows)
