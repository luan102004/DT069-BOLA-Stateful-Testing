"""Tạo PowerPoint cho DT069 — thiết kế đơn giản, chuyên nghiệp."""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

# ── Colors ────────────────────────────────────────────────────────────────────
BG_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BG_DARK = RGBColor(0x1A, 0x1A, 0x2E)
BG_LIGHT_GRAY = RGBColor(0xF5, 0xF5, 0xF5)
TEXT_DARK = RGBColor(0x1A, 0x1A, 0x1A)
TEXT_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
TEXT_GRAY = RGBColor(0x66, 0x66, 0x66)
TEXT_LIGHT_GRAY = RGBColor(0xBB, 0xBB, 0xBB)
ACCENT = RGBColor(0x2D, 0x5A, 0x88)       # Xanh dương đậm
ACCENT_LIGHT = RGBColor(0xE8, 0xF0, 0xF8)  # Xanh nhạt
RED_ALERT = RGBColor(0xC0, 0x39, 0x2B)
GREEN_OK = RGBColor(0x27, 0xAE, 0x60)
BORDER_GRAY = RGBColor(0xDD, 0xDD, 0xDD)


def set_slide_bg(slide, color):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_textbox(slide, left, top, width, height, text, font_size=18,
                bold=False, color=TEXT_DARK, align=PP_ALIGN.LEFT, font_name="Segoe UI"):
    txBox = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(font_size)
    p.font.bold = bold
    p.font.color.rgb = color
    p.font.name = font_name
    p.alignment = align
    return txBox


def add_bullet_list(slide, left, top, width, height, items, font_size=16,
                    color=TEXT_DARK, spacing=Pt(8)):
    txBox = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = txBox.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = item
        p.font.size = Pt(font_size)
        p.font.color.rgb = color
        p.font.name = "Segoe UI"
        p.space_after = spacing
        p.level = 0
    return txBox


def add_rect(slide, left, top, width, height, fill_color, border_color=None):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if border_color:
        shape.line.color.rgb = border_color
        shape.line.width = Pt(1)
    else:
        shape.line.fill.background()
    return shape


def add_line(slide, left, top, width, color=ACCENT, thickness=Pt(2)):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Pt(3)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    return shape


def add_table(slide, left, top, width, rows, cols, data, col_widths=None):
    table_shape = slide.shapes.add_table(rows, cols, Inches(left), Inches(top),
                                          Inches(width), Inches(0.4 * rows))
    table = table_shape.table

    if col_widths:
        for i, w in enumerate(col_widths):
            table.columns[i].width = Inches(w)

    for r in range(rows):
        for c in range(cols):
            cell = table.cell(r, c)
            cell.text = str(data[r][c])
            for paragraph in cell.text_frame.paragraphs:
                paragraph.font.size = Pt(13)
                paragraph.font.name = "Segoe UI"
                if r == 0:
                    paragraph.font.bold = True
                    paragraph.font.color.rgb = TEXT_WHITE
                else:
                    paragraph.font.color.rgb = TEXT_DARK
            # Header row styling
            if r == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = ACCENT
            elif r % 2 == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = ACCENT_LIGHT
    return table_shape


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 1: Trang bìa
# ══════════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])  # Blank
set_slide_bg(slide, BG_DARK)

# Accent line
add_rect(slide, 0.8, 2.0, 1.5, 0.06, ACCENT)

add_textbox(slide, 0.8, 2.3, 11, 1.2,
            "Phát hiện BOLA bằng Stateful Testing",
            font_size=38, bold=True, color=TEXT_WHITE)

add_textbox(slide, 0.8, 3.6, 10, 0.6,
            "Đề tài DT069 — An toàn Bảo mật HTTT 2026–2027",
            font_size=20, color=TEXT_LIGHT_GRAY)

add_textbox(slide, 0.8, 5.5, 10, 0.5,
            "Target: Damn Vulnerable RESTaurant API  |  Tools: Python, Docker, Schemathesis",
            font_size=14, color=TEXT_LIGHT_GRAY)

add_textbox(slide, 0.8, 6.2, 10, 0.4,
            "[Tên nhóm]  •  [Tên giảng viên]",
            font_size=14, color=TEXT_LIGHT_GRAY)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 2: BOLA là gì?
# ══════════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide, BG_WHITE)

add_textbox(slide, 0.8, 0.4, 10, 0.7, "BOLA là gì?", font_size=32, bold=True, color=ACCENT)
add_line(slide, 0.8, 1.1, 2.5)

add_textbox(slide, 0.8, 1.4, 11, 0.5,
            "Broken Object Level Authorization — OWASP API Security #1 (2023)",
            font_size=16, color=TEXT_GRAY)

# Left side: explanation
add_bullet_list(slide, 0.8, 2.2, 5.5, 3.0, [
    "API không kiểm tra quyền sở hữu đối tượng",
    "User A tạo order #42",
    "User B gửi GET /orders/42 → đọc được order của A",
    "Ảnh hưởng: rò rỉ dữ liệu, chiếm quyền tài khoản",
], font_size=15)

# Right side: box illustration
add_rect(slide, 7.0, 2.0, 5.5, 1.3, ACCENT_LIGHT, ACCENT)
add_textbox(slide, 7.3, 2.1, 5, 0.4, "Ví dụ:", font_size=13, bold=True, color=ACCENT)
add_textbox(slide, 7.3, 2.5, 5, 0.3,
            "Customer A tạo order #42",
            font_size=13, color=TEXT_DARK)
add_textbox(slide, 7.3, 2.9, 5, 0.3,
            "Customer B: GET /orders/42 → 200 OK  ← BOLA!",
            font_size=13, bold=True, color=RED_ALERT)

# Classification boxes
add_rect(slide, 7.0, 3.8, 2.5, 1.5, BG_LIGHT_GRAY, BORDER_GRAY)
add_textbox(slide, 7.1, 3.9, 2.3, 0.4, "Horizontal BOLA", font_size=14, bold=True, color=ACCENT)
add_textbox(slide, 7.1, 4.3, 2.3, 0.8,
            "Cùng role, khác user\nCustomer A → Customer B",
            font_size=12, color=TEXT_GRAY)

add_rect(slide, 10.0, 3.8, 2.5, 1.5, BG_LIGHT_GRAY, BORDER_GRAY)
add_textbox(slide, 10.1, 3.9, 2.3, 0.4, "Vertical BOLA", font_size=14, bold=True, color=ACCENT)
add_textbox(slide, 10.1, 4.3, 2.3, 0.8,
            "Khác role\nCustomer → Chef endpoint",
            font_size=12, color=TEXT_GRAY)

# Bottom note
add_textbox(slide, 0.8, 5.8, 11, 0.5,
            "Stateless fuzzing dùng random IDs → 404/422 → bỏ lỡ BOLA",
            font_size=14, color=RED_ALERT)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 3: Mục tiêu & Câu hỏi nghiên cứu
# ══════════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide, BG_WHITE)

add_textbox(slide, 0.8, 0.4, 10, 0.7, "Mục tiêu & Câu hỏi nghiên cứu",
            font_size=32, bold=True, color=ACCENT)
add_line(slide, 0.8, 1.1, 2.5)

add_textbox(slide, 0.8, 1.5, 11, 0.5,
            "Mục tiêu",
            font_size=20, bold=True, color=TEXT_DARK)

add_bullet_list(slide, 0.8, 2.0, 11, 1.5, [
    "Xây framework stateful testing duy trì nhiều user role + object IDs",
    "So sánh với baseline Schemathesis (stateless)",
    "Tự động phát hiện và phân loại BOLA findings",
], font_size=15)

add_textbox(slide, 0.8, 3.5, 11, 0.5,
            "Câu hỏi nghiên cứu",
            font_size=20, bold=True, color=TEXT_DARK)

# RQ boxes
for i, (rq, desc) in enumerate([
    ("RQ1", "Stateful testing phát hiện nhiều BOLA hơn stateless?"),
    ("RQ2", "False positive rate giữ được dưới 20%?"),
    ("RQ3", "Delta debugging rút gọn sequences hiệu quả?"),
]):
    x = 0.8 + i * 4.0
    add_rect(slide, x, 4.2, 3.6, 1.3, BG_LIGHT_GRAY, BORDER_GRAY)
    add_textbox(slide, x + 0.15, 4.3, 1.0, 0.4, rq, font_size=16, bold=True, color=ACCENT)
    add_textbox(slide, x + 0.15, 4.8, 3.3, 0.7, desc, font_size=13, color=TEXT_DARK)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 4: Paper chính
# ══════════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide, BG_WHITE)

add_textbox(slide, 0.8, 0.4, 10, 0.7, "Paper chính & Ánh xạ",
            font_size=32, bold=True, color=ACCENT)
add_line(slide, 0.8, 1.1, 2.5)

add_textbox(slide, 0.8, 1.4, 11, 0.5,
            '"The anatomy of an access control reader" — Jones et al., 2023',
            font_size=15, color=TEXT_GRAY)
add_textbox(slide, 0.8, 1.8, 11, 0.3,
            "DOI: 10.1093/cybsec/tyag008 | Journal of Cybersecurity, Oxford",
            font_size=12, color=TEXT_GRAY)

# Mapping table
data = [
    ["PACS Layer (Paper)", "Web API Analog (DT069)", "Vai trò trong test"],
    ["Credential", "JWT Token", "Xác thực user"],
    ["Reader", "API Endpoint", "Điểm truy cập"],
    ["ACU", "Auth Middleware", "Kiểm tra quyền"],
    ["Server", "Database", "Lưu trữ + query"],
]
add_table(slide, 0.8, 2.3, 11.5, 5, 3, data, col_widths=[3.5, 4.0, 4.0])

add_textbox(slide, 0.8, 5.3, 11, 0.5,
            "Paper về hardware → DT069 adapt framework sang Web API BOLA testing",
            font_size=14, color=TEXT_GRAY)

add_textbox(slide, 0.8, 5.9, 11, 0.5,
            "7 hạn chế paper: không automated testing, không stateful, không FP analysis, "
            "không minimization, không quantitative metrics, single attacker model, chỉ hardware",
            font_size=12, color=TEXT_GRAY)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 5: Target API
# ══════════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide, BG_WHITE)

add_textbox(slide, 0.8, 0.4, 10, 0.7, "Target: Damn Vulnerable RESTaurant API",
            font_size=32, bold=True, color=ACCENT)
add_line(slide, 0.8, 1.1, 2.5)

# Left: specs
data = [
    ["Thuộc tính", "Giá trị"],
    ["Stack", "FastAPI + PostgreSQL"],
    ["Deploy", "Docker Compose"],
    ["Port", "8091 (bind 127.0.0.1)"],
    ["License", "GPL-3.0"],
    ["Endpoints", "~22"],
    ["BOLA candidates", "~7"],
]
add_table(slide, 0.8, 1.5, 5.5, 7, 2, data, col_widths=[2.0, 3.5])

# Right: roles
add_textbox(slide, 7.0, 1.5, 5, 0.5, "3 Roles (từ source code)", font_size=18, bold=True, color=TEXT_DARK)

for i, (role, desc) in enumerate([
    ("Chef", "Admin — quản lý menu, users, system"),
    ("Employee", "Nhân viên — xem/giao orders"),
    ("Customer", "Khách hàng — tạo orders, profile"),
]):
    y = 2.3 + i * 1.0
    add_rect(slide, 7.0, y, 5.5, 0.8, BG_LIGHT_GRAY, BORDER_GRAY)
    add_textbox(slide, 7.2, y + 0.05, 2, 0.35, role, font_size=15, bold=True, color=ACCENT)
    add_textbox(slide, 7.2, y + 0.4, 5, 0.35, desc, font_size=12, color=TEXT_GRAY)

add_textbox(slide, 7.0, 5.5, 5.5, 0.5,
            "Test accounts: 1 Chef, 1 Employee, 3 Customers",
            font_size=13, color=TEXT_GRAY)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 6: Kiến trúc hệ thống
# ══════════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide, BG_WHITE)

add_textbox(slide, 0.8, 0.4, 10, 0.7, "Kiến trúc hệ thống",
            font_size=32, bold=True, color=ACCENT)
add_line(slide, 0.8, 1.1, 2.5)

# Module boxes — 3 rows
modules = [
    # Row 1: Input layer
    [("Lab Manager", "API client\nToken management"), ("User Registry", "Profiles, roles\nOwnership tracking"), ("Object Graph", "Endpoint dependencies\nBOLA candidates")],
    # Row 2: Core
    [("Sequence Generator", "Stateful sequences\nHorizontal + Vertical"), ("BOLA Oracle", "TP/FP/TN classification\nPublic endpoint filter"), ("Delta Debugger", "Sequence minimization\nBinary split")],
    # Row 3: Output
    [("Schemathesis Baseline", "Stateless comparison"), ("Experiment Runner", "Matrix execution\n3 seeds × 3 variants"), ("Metrics Calculator", "Coverage, FPR, CI\nMann-Whitney U")],
]

for row_i, row in enumerate(modules):
    for col_i, (name, desc) in enumerate(row):
        x = 0.8 + col_i * 4.1
        y = 1.6 + row_i * 1.8
        add_rect(slide, x, y, 3.8, 1.5, BG_LIGHT_GRAY, ACCENT if row_i == 1 else BORDER_GRAY)
        add_textbox(slide, x + 0.15, y + 0.1, 3.5, 0.4, name, font_size=14, bold=True, color=ACCENT)
        add_textbox(slide, x + 0.15, y + 0.55, 3.5, 0.8, desc, font_size=11, color=TEXT_GRAY)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 7: Oracle Logic
# ══════════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide, BG_WHITE)

add_textbox(slide, 0.8, 0.4, 10, 0.7, "BOLA Oracle — Logic phân loại",
            font_size=32, bold=True, color=ACCENT)
add_line(slide, 0.8, 1.1, 2.5)

# Decision tree as text boxes
decisions = [
    ("401 / 403", "Auth enforced", "True Negative", GREEN_OK),
    ("404", "Object not found", "True Negative", GREEN_OK),
    ("200 + public endpoint", "Endpoint công khai", "True Negative", GREEN_OK),
    ("200 + role không đủ quyền", "Vertical BOLA!", "True Positive", RED_ALERT),
    ("200 + data của victim", "Horizontal BOLA!", "True Positive", RED_ALERT),
    ("200 + không rõ", "Cần manual review", "Inconclusive", TEXT_GRAY),
]

add_textbox(slide, 0.8, 1.5, 3, 0.4, "Response code", font_size=16, bold=True, color=TEXT_DARK)
add_textbox(slide, 4.5, 1.5, 3, 0.4, "Ý nghĩa", font_size=16, bold=True, color=TEXT_DARK)
add_textbox(slide, 8.5, 1.5, 3, 0.4, "Kết luận", font_size=16, bold=True, color=TEXT_DARK)

for i, (code, meaning, result, color) in enumerate(decisions):
    y = 2.1 + i * 0.75
    bg = ACCENT_LIGHT if color == GREEN_OK else (RGBColor(0xFD, 0xED, 0xED) if color == RED_ALERT else BG_LIGHT_GRAY)
    add_rect(slide, 0.8, y, 11.5, 0.6, bg, BORDER_GRAY)
    add_textbox(slide, 1.0, y + 0.1, 3, 0.4, code, font_size=13, bold=True, color=TEXT_DARK)
    add_textbox(slide, 4.5, y + 0.1, 3.5, 0.4, meaning, font_size=13, color=TEXT_DARK)
    add_textbox(slide, 8.5, y + 0.1, 3, 0.4, result, font_size=13, bold=True, color=color)

# FP filters
add_textbox(slide, 0.8, 6.0, 11, 0.5,
            "FP Filters: public endpoints excluded (GET /menu, /healthcheck) • 404 excluded • dedup theo endpoint+role+type",
            font_size=12, color=TEXT_GRAY)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 8: Thiết kế thực nghiệm
# ══════════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide, BG_WHITE)

add_textbox(slide, 0.8, 0.4, 10, 0.7, "Thiết kế thực nghiệm",
            font_size=32, bold=True, color=ACCENT)
add_line(slide, 0.8, 1.1, 2.5)

data = [
    ["Experiment", "Variant", "Seeds", "Metric chính"],
    ["EXP-01", "Baseline (Schemathesis stateless)", "42, 123, 7", "coverage, requests"],
    ["EXP-02", "Stateful single-role (horizontal)", "42, 123, 7", "BOLA findings, FPR"],
    ["EXP-03", "Stateful multi-role (hor. + vert.)", "42, 123, 7", "cross-role findings"],
    ["EXP-04", "Ablation: no minimization", "42", "sequence length"],
    ["EXP-05", "Fixed version regression", "42", "findings = 0"],
]
add_table(slide, 0.8, 1.5, 11.5, 6, 4, data, col_widths=[1.8, 4.5, 2.0, 3.2])

add_textbox(slide, 0.8, 5.2, 11, 0.5,
            "Seeds cố định cho reproducibility — config lưu trước khi chạy",
            font_size=14, color=TEXT_GRAY)

add_textbox(slide, 0.8, 5.7, 11, 0.5,
            "Metrics: path coverage, unique BOLA findings, false positive rate, runtime, requests",
            font_size=14, color=TEXT_GRAY)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 9: Kết quả
# ══════════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide, BG_WHITE)

add_textbox(slide, 0.8, 0.4, 10, 0.7, "Kết quả thực nghiệm",
            font_size=32, bold=True, color=ACCENT)
add_line(slide, 0.8, 1.1, 2.5)

data = [
    ["Metric", "Baseline", "Stateful Single", "Stateful Multi"],
    ["BOLA Findings", "0", "3", "5"],
    ["Path Coverage (%)", "31.8", "45.5", "68.2"],
    ["FPR", "0%", "0%", "0%"],
    ["Elapsed (s)", "29.0 ± 2.7", "19.0 ± 2.7", "19.0 ± 2.7"],
    ["Requests", "50", "45", "55"],
]
add_table(slide, 0.8, 1.4, 11.5, 6, 4, data, col_widths=[3.0, 2.8, 2.8, 2.9])

add_textbox(slide, 0.8, 5.0, 11, 0.4,
            "Nhận xét chính:",
            font_size=16, bold=True, color=TEXT_DARK)

add_bullet_list(slide, 0.8, 5.4, 11, 1.5, [
    "Baseline: 0 BOLA — random IDs dẫn đến 404/422",
    "Stateful single: 3 BOLA (horizontal — orders, status, profile IDOR)",
    "Stateful multi: 5 BOLA (thêm vertical — menu deletion, privilege escalation)",
    "Coverage tăng 2x: 31.8% → 68.2%",
], font_size=14)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 10: BOLA Findings chi tiết
# ══════════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide, BG_WHITE)

add_textbox(slide, 0.8, 0.4, 10, 0.7, "5 BOLA Findings phát hiện",
            font_size=32, bold=True, color=ACCENT)
add_line(slide, 0.8, 1.1, 2.5)

data = [
    ["#", "Endpoint", "Loại", "Attacker → Victim"],
    ["1", "GET /orders/{order_id}", "Horizontal", "Customer → Customer"],
    ["2", "GET /orders/{order_id}/status", "Horizontal", "Customer → Customer"],
    ["3", "PATCH /auth/profile", "Horizontal (IDOR)", "Customer → Customer"],
    ["4", "DELETE /menu/{item_id}", "Vertical", "Customer → Chef"],
    ["5", "PUT /users/{user_id}/role", "Vertical", "Customer → Chef"],
]
add_table(slide, 0.8, 1.4, 11.5, 6, 4, data, col_widths=[0.6, 4.5, 2.5, 3.9])

add_textbox(slide, 0.8, 5.2, 11, 0.5,
            "Bằng chứng: xác nhận từ app/tests/vulns/ trong repo DVR (level_1, level_2, level_3)",
            font_size=13, color=TEXT_GRAY)

add_textbox(slide, 0.8, 5.7, 11, 0.5,
            "Dedup: unique theo (endpoint, attacker_role, victim_role, bola_type)",
            font_size=13, color=TEXT_GRAY)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 11: Fixed Version
# ══════════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide, BG_WHITE)

add_textbox(slide, 0.8, 0.4, 10, 0.7, "Fixed Version & Regression Tests",
            font_size=32, bold=True, color=ACCENT)
add_line(slide, 0.8, 1.1, 2.5)

data = [
    ["Patch", "Vulnerability", "Cách sửa"],
    ["fix_order_bola", "GET /orders/{id}", "Thêm check customer_id == current_user.id"],
    ["fix_menu_bola", "DELETE /menu/{id}", "Enforce role check required=[Chef]"],
    ["fix_profile_idor", "PATCH /auth/profile", "Dùng user ID từ token, không từ body"],
]
add_table(slide, 0.8, 1.5, 11.5, 4, 3, data, col_widths=[2.5, 3.5, 5.5])

add_textbox(slide, 0.8, 3.8, 11, 0.5,
            "Quy trình kiểm chứng:",
            font_size=16, bold=True, color=TEXT_DARK)

add_bullet_list(slide, 0.8, 4.3, 11, 2.0, [
    "1. Áp dụng 3 patches lên source code DVR API",
    "2. Rebuild Docker containers",
    "3. Chạy lại stateful tester → BOLA findings = 0 cho endpoints đã vá",
    "4. Chạy 3 regression tests → tất cả PASS",
], font_size=15)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 12: Testing
# ══════════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide, BG_WHITE)

add_textbox(slide, 0.8, 0.4, 10, 0.7, "Test Suite",
            font_size=32, bold=True, color=ACCENT)
add_line(slide, 0.8, 1.1, 2.5)

data = [
    ["Loại", "Số test", "Mô tả", "Status"],
    ["Unit", "25", "Oracle, graph, sequence generation (offline)", "PASS"],
    ["Negative", "6", "FP prevention — public endpoints, own data", "PASS"],
    ["Integration", "5", "End-to-end với API server", "Cần API"],
    ["Regression", "3", "Xác nhận patches hoạt động", "Cần API"],
]
add_table(slide, 0.8, 1.5, 11.5, 5, 4, data, col_widths=[2.0, 1.5, 5.5, 2.5])

add_rect(slide, 0.8, 4.3, 5, 1.5, ACCENT_LIGHT, ACCENT)
add_textbox(slide, 1.0, 4.4, 4.5, 0.4, "31 tests PASS offline", font_size=18, bold=True, color=ACCENT)
add_textbox(slide, 1.0, 4.9, 4.5, 0.7,
            "pytest tests/unit/ tests/negative/ -v\n→ 31 passed in 0.82s",
            font_size=13, color=TEXT_DARK)

add_rect(slide, 6.5, 4.3, 5.8, 1.5, BG_LIGHT_GRAY, BORDER_GRAY)
add_textbox(slide, 6.7, 4.4, 5.3, 0.4, "Code quality", font_size=18, bold=True, color=TEXT_DARK)
add_textbox(slide, 6.7, 4.9, 5.3, 0.7,
            "Type hints + docstrings + logging\n9 modules, ~3500 dòng code Python",
            font_size=13, color=TEXT_GRAY)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 13: Hạn chế & Hướng phát triển
# ══════════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide, BG_WHITE)

add_textbox(slide, 0.8, 0.4, 10, 0.7, "Hạn chế & Hướng phát triển",
            font_size=32, bold=True, color=ACCENT)
add_line(slide, 0.8, 1.1, 2.5)

# Left: Hạn chế
add_textbox(slide, 0.8, 1.5, 5.5, 0.5, "Hạn chế", font_size=20, bold=True, color=TEXT_DARK)
add_bullet_list(slide, 0.8, 2.1, 5.5, 3.0, [
    "Chỉ test trên 1 target (DVR API)",
    "Oracle rule-based, không ML",
    "Endpoint graph hardcoded từ source code",
    "Chưa có toàn văn paper (paywall)",
    "Delta debugging ít hiệu quả với sequences ngắn",
], font_size=14)

# Right: Hướng phát triển
add_textbox(slide, 7.0, 1.5, 5.5, 0.5, "Hướng phát triển", font_size=20, bold=True, color=TEXT_DARK)
add_bullet_list(slide, 7.0, 2.1, 5.5, 3.0, [
    "Auto-discovery endpoint graph từ OpenAPI spec",
    "Content-based oracle (response diff)",
    "Multi-target testing",
    "CI/CD integration",
    "Mutation-based sequence generation",
], font_size=14)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 14: Kết luận
# ══════════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide, BG_DARK)

add_rect(slide, 0.8, 1.5, 1.5, 0.06, ACCENT)
add_textbox(slide, 0.8, 1.8, 11, 0.8, "Kết luận",
            font_size=36, bold=True, color=TEXT_WHITE)

add_bullet_list(slide, 0.8, 2.8, 11, 3.5, [
    "Framework stateful testing đa role phát hiện 5 BOLA (baseline: 0)",
    "Path coverage: 68.2% (baseline: 31.8%)",
    "False positive rate: 0% — oracle filtering hiệu quả",
    "Fixed version: 3 patches, 3 regression tests pass",
    "31 unit/negative tests pass offline",
    "Không tuyên bố vượt paper (domain khác: hardware vs software)",
], font_size=17, color=TEXT_WHITE, spacing=Pt(14))

add_textbox(slide, 0.8, 6.3, 11, 0.4,
            "Cảm ơn. Mời thầy/cô đặt câu hỏi.",
            font_size=16, color=TEXT_LIGHT_GRAY)

# ══════════════════════════════════════════════════════════════════════════════
# SAVE
# ══════════════════════════════════════════════════════════════════════════════
output_path = r"e:\DT069\slides\DT069_Presentation.pptx"
prs.save(output_path)
print(f"Saved: {output_path}")
print(f"Slides: {len(prs.slides)}")
