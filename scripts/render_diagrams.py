"""
render_diagrams.py
Vẽ 4 sơ đồ khối chuyên nghiệp bằng Pillow thay thế hoàn toàn các ASCII art thô trong báo cáo Word.
"""
import os
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = "E:/DT069/slides/charts"
os.makedirs(OUT_DIR, exist_ok=True)

def get_font(size=17, bold=False):
    for p in [
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/seguisb.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf",
    ]:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def draw_box(draw, x0, y0, x1, y1, title, subtitle="", fill="#edf2f7", outline="#0f3b6a", title_col="#0f3b6a"):
    draw.rounded_rectangle([x0, y0, x1, y1], radius=8, fill=fill, outline=outline, width=2)
    f_t = get_font(18, bold=True)
    f_s = get_font(14, bold=False)
    cy = (y0 + y1) // 2 - (10 if subtitle else 0)
    draw.text(((x0 + x1) // 2, cy), title, fill=title_col, font=f_t, anchor="mm")
    if subtitle:
        draw.text(((x0 + x1) // 2, cy + 24), subtitle, fill="#334155", font=f_s, anchor="mm")

def draw_arrow_right(draw, x0, y, x1):
    draw.line([(x0, y), (x1 - 8, y)], fill="#334155", width=3)
    draw.polygon([(x1, y), (x1 - 10, y - 6), (x1 - 10, y + 6)], fill="#334155")

def draw_arrow_down(draw, x, y0, y1):
    draw.line([(x, y0), (x, y1 - 8)], fill="#334155", width=3)
    draw.polygon([(x, y1), (x - 6, y1 - 10), (x + 6, y1 - 10)], fill="#334155")

# 1. Sơ đồ 4 tầng PACS & Bề mặt tấn công
img1 = Image.new("RGB", (1150, 320), "white")
d1 = ImageDraw.Draw(img1)
d1.text((575, 28), "Mo hinh 4 tang PACS va Be mat tan cong tuong ung (Jones et al., 2026)", fill="#0f3b6a", font=get_font(20, True), anchor="mm")
boxes1 = [
    ("Tang 1: The xac thuc", "RFID / NFC -> JWT Token", "#eff6ff"),
    ("Tang 2: Dau doc the", "Phan cung -> HTTP Client", "#f0fdf4"),
    ("Tang 3: Bo dieu khien", "ACU -> API Middleware", "#fefce8"),
    ("Tang 4: May chu", "Server -> PostgreSQL DB", "#fef2f2"),
]
attacks1 = ["Sao chep the / Token", "Gia mao tham so ID", "Bo qua kiem tra quyen", "Ro ri / Sua du lieu"]
for i, ((t, s, bg), atk) in enumerate(zip(boxes1, attacks1)):
    x0 = 35 + i * 278
    draw_box(d1, x0, 75, x0 + 240, 165, t, s, fill=bg)
    if i < 3:
        draw_arrow_right(d1, x0 + 242, 120, x0 + 276)
    draw_arrow_down(d1, x0 + 120, 225, 170)
    d1.text((x0 + 120, 250), atk, fill="#b91c1c", font=get_font(15, True), anchor="mm")
img1.save(os.path.join(OUT_DIR, "diagram_pacs_layers.png"))

# 2. Sơ đồ Phân loại BOLA (Horizontal vs Vertical)
img2 = Image.new("RGB", (1100, 360), "white")
d2 = ImageDraw.Draw(img2)
d2.text((550, 26), "Phan loai Lo hong BOLA trong De tai DT069", fill="#0f3b6a", font=get_font(20, True), anchor="mm")
draw_box(d2, 410, 60, 690, 125, "Lo hong BOLA (API1:2023)", "Broken Object Level Authorization", fill="#fef2f2", outline="#b91c1c", title_col="#b91c1c")
d2.line([(550, 125), (550, 155)], fill="#334155", width=3)
d2.line([(275, 155), (825, 155)], fill="#334155", width=3)
draw_arrow_down(d2, 275, 155, 185)
draw_arrow_down(d2, 825, 155, 185)
draw_box(d2, 60, 185, 490, 320, "Horizontal BOLA (BOLA Ngang)", "Cung vai tro, khac User (A1 - A5)\nHTTP 200 + Du lieu cua nan nhan", fill="#fff7ed", outline="#c2410c", title_col="#c2410c")
draw_box(d2, 610, 185, 1040, 320, "Vertical BOLA (BOLA Doc)", "Vai tro thap goi API Quan tri (A6 - A8)\nHTTP 200 thay vi 403 Forbidden", fill="#eff6ff", outline="#1d4ed8", title_col="#1d4ed8")
img2.save(os.path.join(OUT_DIR, "diagram_bola_taxonomy.png"))

# 3. Sơ đồ Quy trình 5 bước kế thừa phương pháp luận
img3 = Image.new("RGB", (1150, 260), "white")
d3 = ImageDraw.Draw(img3)
d3.text((575, 28), "Quy trinh 5 buoc kiem thu BOLA co trang thai (DT069)", fill="#0f3b6a", font=get_font(20, True), anchor="mm")
steps3 = [
    ("1. Inventory", "21 Endpoints + Roles"),
    ("2. Object Graph", "23 nut, 6 ung vien"),
    ("3. Stateful Fuzz", "Chuoi da vai tro"),
    ("4. BOLA Oracle", "4 trang thai, FPR=0%"),
    ("5. Minimizer", "Delta Debugging"),
]
for i, (t, s) in enumerate(steps3):
    x0 = 25 + i * 225
    draw_box(d3, x0, 80, x0 + 195, 180, t, s, fill="#f0f9ff")
    if i < 4:
        draw_arrow_right(d3, x0 + 197, 130, x0 + 223)
img3.save(os.path.join(OUT_DIR, "diagram_methodology_flow.png"))

# 4. Sơ đồ Trust Boundaries
img4 = Image.new("RGB", (1100, 250), "white")
d4 = ImageDraw.Draw(img4)
d4.text((550, 26), "Ranh gioi tin cay (Trust Boundaries) trong moi truong Lab Docker", fill="#0f3b6a", font=get_font(20, True), anchor="mm")
draw_box(d4, 40, 75, 310, 175, "DT069 Tester", "Local Python Scripts", fill="#f8fafc")
draw_arrow_right(d4, 312, 125, 390)
d4.text((350, 100), "HTTP", fill="#b91c1c", font=get_font(14, True), anchor="mm")
draw_box(d4, 392, 75, 710, 175, "FastAPI Server (8091)", "Auth Middleware + RBAC", fill="#eff6ff")
draw_arrow_right(d4, 712, 125, 790)
d4.text((750, 100), "SQL", fill="#0f3b6a", font=get_font(14, True), anchor="mm")
draw_box(d4, 792, 75, 1060, 175, "PostgreSQL DB", "Luu tru Orders & Users", fill="#f0fdf4")
img4.save(os.path.join(OUT_DIR, "diagram_trust_boundaries.png"))

print("Rendered 4 professional diagrams successfully.")
