"""
generate_report_charts.py
Vẽ 4 biểu đồ khoa học sắc nét bằng Pillow (không phụ thuộc numpy/matplotlib)
từ dữ liệu thật của dự án DT069 (data_quality.json, summary.csv).
"""
import os
import json
import csv
from PIL import Image, ImageDraw, ImageFont

ROOT = "E:/DT069"
OUT_DIR = os.path.join(ROOT, "slides", "charts")
os.makedirs(OUT_DIR, exist_ok=True)

def get_font(size=18, bold=False):
    candidates = [
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/timesbd.ttf" if bold else "C:/Windows/Fonts/times.ttf",
        "C:/Windows/Fonts/seguisb.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def draw_bar_chart(filename, title, x_labels, series_dict, y_max, y_label, colors, fmt="{:.0f}"):
    W, H = 1100, 660
    img = Image.new("RGB", (W, H), "white")
    draw = ImageDraw.Draw(img)

    f_title = get_font(24, bold=True)
    f_axis = get_font(18, bold=False)
    f_val = get_font(16, bold=True)
    f_leg = get_font(16, bold=False)

    draw.text((W // 2, 30), title, fill="#111111", font=f_title, anchor="mm")

    left, top, right, bottom = 110, 90, W - 50, H - 110
    draw.line([(left, top), (left, bottom)], fill="#333333", width=2)
    draw.line([(left, bottom), (right, bottom)], fill="#333333", width=2)

    n_ticks = 5
    for i in range(n_ticks + 1):
        val = y_max * i / n_ticks
        y = bottom - (bottom - top) * (i / n_ticks)
        draw.line([(left, y), (right, y)], fill="#e0e0e0", width=1)
        lbl = f"{val:.1f}" if y_max <= 2.0 else f"{int(round(val))}"
        draw.text((left - 12, y), lbl, fill="#444444", font=f_axis, anchor="rm")

    draw.text((25, (top + bottom) // 2), y_label, fill="#222222", font=f_axis, anchor="lm")

    n_groups = len(x_labels)
    n_series = len(series_dict)
    group_w = (right - left) / n_groups
    bar_w = min(65, (group_w * 0.68) / n_series)

    for g_idx, x_lbl in enumerate(x_labels):
        cx = left + group_w * (g_idx + 0.5)
        draw.text((cx, bottom + 22), x_lbl, fill="#222222", font=f_axis, anchor="mt")

        start_x = cx - (n_series * bar_w) / 2
        for s_idx, (s_name, s_vals) in enumerate(series_dict.items()):
            val = s_vals[g_idx]
            bx0 = start_x + s_idx * bar_w + 3
            bx1 = start_x + (s_idx + 1) * bar_w - 3
            bh = (val / y_max) * (bottom - top) if y_max > 0 else 0
            by0 = bottom - bh
            col = colors[s_idx % len(colors)]
            draw.rectangle([bx0, by0, bx1, bottom], fill=col, outline="#222222", width=1)
            draw.text(((bx0 + bx1) / 2, by0 - 8), fmt.format(val), fill="#111111", font=f_val, anchor="mb")

    if n_series > 1:
        lx = left + 20
        ly = top - 28
        for s_idx, s_name in enumerate(series_dict.keys()):
            col = colors[s_idx % len(colors)]
            draw.rectangle([lx, ly, lx + 18, ly + 14], fill=col, outline="#222222")
            draw.text((lx + 24, ly + 7), s_name, fill="#222222", font=f_leg, anchor="lm")
            lx += 160

    img.save(os.path.join(OUT_DIR, filename))

with open(os.path.join(ROOT, "data", "processed", "data_quality.json"), "r", encoding="utf-8") as f:
    dq = json.load(f)
methods = dq.get("methods", {"GET": 9, "POST": 6, "PUT": 4, "DELETE": 1, "PATCH": 1})
draw_bar_chart(
    "fig1_methods_dist.png",
    "Phan bo 21 Endpoints cua RESTaurant API theo phuong thuc HTTP",
    list(methods.keys()),
    {"So luong": list(methods.values())},
    10,
    "So luong",
    ["#1f77b4"],
    fmt="{:.0f}"
)

rows = []
with open(os.path.join(ROOT, "experiments", "results", "aggregated", "summary.csv"), "r", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for r in reader:
        rows.append(r)

variants = ["v0_baseline", "v1_stateful_single", "v2_stateful_multi", "v3_minimize"]
v_labels = ["V0: Baseline", "V1: Single-pair", "V2: Multi-role", "V3: Minimizer"]

def mean_of(var, col):
    vals = [float(r[col]) for r in rows if r["variant"] == var]
    return sum(vals) / len(vals) if vals else 0.0

draw_bar_chart(
    "fig2_variant_comparison.png",
    "So sanh Precision, Recall va F1-Score giua 4 bien the (n = 5 seeds)",
    v_labels,
    {
        "Precision": [mean_of(v, "precision") for v in variants],
        "Recall": [mean_of(v, "recall") for v in variants],
        "F1-Score": [mean_of(v, "f1") for v in variants],
    },
    1.2,
    "Gia tri",
    ["#1f77b4", "#2ca02c", "#ff7f0e"],
    fmt="{:.2f}"
)

draw_bar_chart(
    "fig3_requests_comparison.png",
    "So sanh so luong HTTP Requests trung binh giua 4 bien the",
    v_labels,
    {"HTTP Requests": [mean_of(v, "total_requests") for v in variants]},
    16,
    "Requests",
    ["#2c5282"],
    fmt="{:.1f}"
)

draw_bar_chart(
    "fig4_ram_comparison.png",
    "So sanh bo nho RAM dinh trung binh (RSS MB) giua 4 bien the",
    v_labels,
    {"RAM (MB)": [mean_of(v, "rss_mb_max") for v in variants]},
    40,
    "RAM (MB)",
    ["#2b6cb0"],
    fmt="{:.2f}"
)

print("Generated 4 charts successfully in", OUT_DIR)
