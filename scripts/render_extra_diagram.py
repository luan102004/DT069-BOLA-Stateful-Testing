"""
render_extra_diagram.py
Vẽ sơ đồ luồng kiểm soát truy cập (Access Control Request Flow) từ Tester -> FastAPI -> Handler -> PostgreSQL.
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

def draw_arrow_down(draw, x, y0, y1, label=""):
    draw.line([(x, y0), (x, y1 - 8)], fill="#334155", width=3)
    draw.polygon([(x, y1), (x - 6, y1 - 10), (x + 6, y1 - 10)], fill="#334155")
    if label:
        draw.text((x + 18, (y0 + y1) // 2), label, fill="#1e293b", font=get_font(15, False), anchor="lm")

img = Image.new("RGB", (980, 560), "white")
d = ImageDraw.Draw(img)
d.text((490, 28), "Luong kiem soat truy cap va Diem phat sinh lo hong BOLA (ACU Analog)", fill="#0f3b6a", font=get_font(20, True), anchor="mm")

draw_box(d, 220, 65, 760, 145, "1. DT069 Stateful Tester (Client Layer)", "Gui HTTP Request kem JWT Bearer Token cua Attacker", fill="#f8fafc")
draw_arrow_down(d, 490, 145, 195, "POST /auth/token -> GET /orders/{victim_order_id}")

draw_box(d, 220, 195, 760, 275, "2. FastAPI & RolesBasedAuthChecker (Reader Layer)", "Xac thuc chu ky JWT token hop le (Auth PASSED)", fill="#eff6ff")
draw_arrow_down(d, 490, 275, 325, "Chuyen tiep request xuong tang nghiep vu")

draw_box(d, 220, 325, 760, 415, "3. Endpoint Handler (ACU Analog - Diem kiem tra quyen)", "LOI BOLA: Truy van Order.id ma THIEU kiem tra Order.customer_id == current_user.id", fill="#fef2f2", outline="#b91c1c", title_col="#b91c1c")
draw_arrow_down(d, 490, 415, 465, "SQLAlchemy thuc thi truy van DB")

draw_box(d, 220, 465, 760, 540, "4. PostgreSQL Database -> Tra ve HTTP 200 OK", "Ro ri du lieu don hang cua nan nhan -> Phat hien BOLA (TP)", fill="#fff7ed", outline="#c2410c", title_col="#c2410c")

img.save(os.path.join(OUT_DIR, "diagram_access_flow.png"))
print("Rendered diagram_access_flow.png successfully.")
