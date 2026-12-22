"""
Sơ đồ kiến trúc LANDSCAPE — khớp tỉ lệ slide PowerPoint (16:9).
Flow trái→phải, ít box, chữ to, dễ đọc trên slide.
"""
from PIL import Image, ImageDraw, ImageFont
import os

def create_architecture_diagram(output_path):
    # Tỉ lệ 16:9 giống slide, resolution cao
    W, H = 2400, 1350
    img = Image.new("RGB", (W, H), color="#FFFFFF")
    draw = ImageDraw.Draw(img)

    f_title = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 28)
    f_sub = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 16)
    f_phase = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 18)
    f_box = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 16)
    f_detail = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 14)
    f_arrow = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 13)
    f_note = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 13)
    f_cap = ImageFont.truetype(r"C:\Windows\Fonts\ariali.ttf", 14)

    # Màu pastel
    BLU = "#DCEEFB"; BLU_B = "#2980B9"
    GRN = "#D5F5E3"; GRN_B = "#27AE60"
    PUR = "#E8DAEF"; PUR_B = "#8E44AD"
    ORG = "#FDEBD0"; ORG_B = "#E67E22"
    RED = "#FADBD8"; RED_B = "#C0392B"
    YEL = "#FEF9E7"; YEL_B = "#B7950B"
    TXT = "#2C3E50"
    GRY = "#7F8C8D"
    WHT = "#FFFFFF"

    # Helpers
    def measure(text, font):
        bb = draw.textbbox((0, 0), text, font=font)
        return bb[2] - bb[0], bb[3] - bb[1]

    def rbox(x, y, w, h, fill, border):
        draw.rectangle([x, y, x + w, y + h], fill=fill, outline=border, width=2)

    def centered_text(x, y, w, h, lines, font, color=TXT):
        total = len(lines) * 20
        sy = y + (h - total) // 2
        for line in lines:
            tw, _ = measure(line, font)
            draw.text((x + (w - tw) // 2, sy), line, font=font, fill=color)
            sy += 20

    def arr_down(x, y1, y2, color=GRY):
        draw.line([(x, y1), (x, y2)], fill=color, width=2)
        draw.polygon([(x, y2), (x - 5, y2 - 8), (x + 5, y2 - 8)], fill=color)

    def arr_right(x1, x2, y, color=GRY, label=None):
        draw.line([(x1, y), (x2, y)], fill=color, width=3)
        draw.polygon([(x2, y), (x2 - 10, y - 6), (x2 - 10, y + 6)], fill=color)
        if label:
            tw, _ = measure(label, f_arrow)
            mid = (x1 + x2) // 2
            draw.rectangle([mid - tw // 2 - 4, y - 18, mid + tw // 2 + 4, y - 4], fill=WHT)
            draw.text((mid, y - 11), label, font=f_arrow, fill=color, anchor="mm")

    def dash_rect(x, y, w, h, color, label):
        x2, y2 = x + w, y + h
        seg, gap = 8, 5
        for px in range(x, x2, seg + gap):
            draw.line([(px, y), (min(px + seg, x2), y)], fill=color, width=2)
            draw.line([(px, y2), (min(px + seg, x2), y2)], fill=color, width=2)
        for py in range(y, y2, seg + gap):
            draw.line([(x, py), (x, min(py + seg, y2))], fill=color, width=2)
            draw.line([(x2, py), (x2, min(py + seg, y2))], fill=color, width=2)
        draw.text((x + 6, y + 4), label, font=f_phase, fill=color)

    # === TIÊU ĐỀ ===
    draw.text((W // 2, 15), "Sơ đồ kiến trúc hệ thống kiểm thử BOLA stateful",
              font=f_title, fill=TXT, anchor="mt")
    draw.text((W // 2, 48), "Đề tài DT069 — SV: Lưu Gia Luân — ĐH Tài nguyên & Môi trường TP.HCM",
              font=f_sub, fill=GRY, anchor="mt")

    # === BỐ CỤC: 5 CỘT THEO LUỒNG XỬ LÝ ===
    # Mỗi cột = 1 giai đoạn, flow trái → phải
    # Y chia 2 hàng: hàng trên = box chính, hàng dưới = chi tiết

    COL_W = 380   # chiều rộng mỗi cột
    COL_GAP = 60  # khoảng cách giữa các cột (cho mũi tên)
    START_X = 50
    TOP_Y = 80

    # Tính vị trí x trung tâm mỗi cột
    cols_x = []
    for i in range(5):
        cx = START_X + i * (COL_W + COL_GAP)
        cols_x.append(cx)

    # ─── CỘT 1: KHỞI TẠO LAB ───
    cx = cols_x[0]
    dash_rect(cx, TOP_Y, COL_W, 530, BLU_B, "① Khởi tạo Lab")

    bx, by, bw, bh = cx + 15, TOP_Y + 35, COL_W - 30, 55
    rbox(bx, by, bw, bh, BLU, BLU_B)
    centered_text(bx, by, bw, bh, ["Docker Container", "FastAPI + PostgreSQL"], f_box)

    by2 = by + bh + 25
    arr_down(bx + bw // 2, by + bh, by2, BLU_B)
    rbox(bx, by2, bw, 55, BLU, BLU_B)
    centered_text(bx, by2, bw, 55, ["Đăng ký 5 tài khoản", "Chef, Employee, A/B/C"], f_box)

    by3 = by2 + 55 + 25
    arr_down(bx + bw // 2, by2 + 55, by3, BLU_B)
    rbox(bx, by3, bw, 55, BLU, BLU_B)
    centered_text(bx, by3, bw, 55, ["Đăng nhập lấy", "JWT Token mỗi user"], f_box)

    # Chi tiết nhỏ
    by4 = by3 + 55 + 20
    rbox(bx, by4, bw, 95, "#F0F4F8", "#BDC3C7")
    details1 = ["• 22 RESTful endpoints", "• 7 endpoint có Object ID", "• OAuth2 Bearer Auth", "• Port 8091 localhost"]
    dy = by4 + 8
    for d in details1:
        draw.text((bx + 10, dy), d, font=f_detail, fill=GRY)
        dy += 20

    # Mũi tên sang cột 2
    arr_right(cx + COL_W, cols_x[1], TOP_Y + 140, BLU_B, "Spec + Token")

    # ─── CỘT 2: NGỮ CẢNH ───
    cx = cols_x[1]
    dash_rect(cx, TOP_Y, COL_W, 530, GRN_B, "② Xây dựng ngữ cảnh")

    bx = cx + 15; bw = COL_W - 30
    by = TOP_Y + 35; bh = 55
    rbox(bx, by, bw, bh, GRN, GRN_B)
    centered_text(bx, by, bw, bh, ["Phân tích OpenAPI 3.0", "Xác định endpoint + ID"], f_box)

    by2 = by + bh + 25
    arr_down(bx + bw // 2, by + bh, by2, GRN_B)
    rbox(bx, by2, bw, 55, PUR, PUR_B)
    centered_text(bx, by2, bw, 55, ["Object Graph", "Quan hệ CRUD endpoint"], f_box)

    by3 = by2 + 55 + 25
    arr_down(bx + bw // 2, by2 + 55, by3, PUR_B)
    rbox(bx, by3, bw, 55, PUR, PUR_B)
    centered_text(bx, by3, bw, 55, ["Ownership Registry", "Object → Chủ sở hữu"], f_box)

    by4 = by3 + 55 + 20
    rbox(bx, by4, bw, 95, "#F0F4F8", "#BDC3C7")
    details2 = ["• POST /orders → tạo ID", "• Order #42 → Cust_A", "• Cặp test: A↔B, A↔Chef", "• Đồ thị phụ thuộc CRUD"]
    dy = by4 + 8
    for d in details2:
        draw.text((bx + 10, dy), d, font=f_detail, fill=GRY)
        dy += 20

    arr_right(cx + COL_W, cols_x[2], TOP_Y + 140, GRN_B, "Graph + Map")

    # ─── CỘT 3: SINH CHUỖI ───
    cx = cols_x[2]
    dash_rect(cx, TOP_Y, COL_W, 530, ORG_B, "③ Sinh chuỗi stateful")

    bx = cx + 15; bw = COL_W - 30
    by = TOP_Y + 35; bh = 55
    rbox(bx, by, bw, bh, ORG, ORG_B)
    centered_text(bx, by, bw, bh, ["Sequence Generator", "5 random seeds cố định"], f_box)

    by2 = by + bh + 25
    arr_down(bx + bw // 2, by + bh, by2, ORG_B)
    rbox(bx, by2, bw, 75, YEL, YEL_B)
    centered_text(bx, by2, bw, 75, ["B1: Cust_A tạo Order", "B2: Chuyển token → Cust_B", "B3: Cust_B GET /orders/42"], f_detail)

    by3 = by2 + 75 + 25
    arr_down(bx + bw // 2, by2 + 75, by3, ORG_B)
    rbox(bx, by3, bw, 55, ORG, ORG_B)
    centered_text(bx, by3, bw, 55, ["Gửi HTTP request", "tới Target API"], f_box)

    by4 = by3 + 55 + 20
    rbox(bx, by4, bw, 95, "#F0F4F8", "#BDC3C7")
    details3 = ["• Đan xen ngữ cảnh vai trò", "• Kiểm thử ngang + dọc", "• 4 biến thể × 5 seeds", "• 20 lượt chạy tổng cộng"]
    dy = by4 + 8
    for d in details3:
        draw.text((bx + 10, dy), d, font=f_detail, fill=GRY)
        dy += 20

    arr_right(cx + COL_W, cols_x[3], TOP_Y + 140, ORG_B, "Response")

    # ─── CỘT 4: BOLA ORACLE ───
    cx = cols_x[3]
    dash_rect(cx, TOP_Y, COL_W, 530, RED_B, "④ BOLA Oracle")

    bx = cx + 15; bw = COL_W - 30
    by = TOP_Y + 35; bh = 55
    rbox(bx, by, bw, bh, RED, RED_B)
    centered_text(bx, by, bw, bh, ["Phân loại response", "Cây quyết định 4 nhánh"], f_box)

    # 2 nhánh kết quả
    by2 = by + bh + 35
    # Nhánh trái: TN
    tn_x = bx; tn_w = bw // 2 - 8
    rbox(tn_x, by2, tn_w, 60, GRN, GRN_B)
    centered_text(tn_x, by2, tn_w, 60, ["True Negative", "401/403/404", "hoặc own obj"], f_detail, GRN_B)

    # Nhánh phải: TP
    tp_x = bx + bw // 2 + 8; tp_w = bw // 2 - 8
    rbox(tp_x, by2, tp_w, 60, RED, RED_B)
    centered_text(tp_x, by2, tp_w, 60, ["TRUE POSITIVE", "BOLA!", "victim data"], f_detail, RED_B)

    # Mũi tên phân nhánh
    mid_x = bx + bw // 2
    arr_down(mid_x, by + bh, by + bh + 10, TXT)
    draw.line([(tn_x + tn_w // 2, by + bh + 10), (tp_x + tp_w // 2, by + bh + 10)], fill=TXT, width=2)
    arr_down(tn_x + tn_w // 2, by + bh + 10, by2, GRN_B)
    arr_down(tp_x + tp_w // 2, by + bh + 10, by2, RED_B)

    by4 = by2 + 60 + 25
    rbox(bx, by4, bw, 95, "#F0F4F8", "#BDC3C7")
    details4 = ["• 200 + public → lọc bỏ FP", "• 200 + own object → TN", "• 200 + victim → TP (BOLA!)", "• Kết quả: Recall 100%"]
    dy = by4 + 8
    for d in details4:
        draw.text((bx + 10, dy), d, font=f_detail, fill=GRY)
        dy += 20

    arr_right(cx + COL_W, cols_x[4], TOP_Y + 140, RED_B, "Findings")

    # ─── CỘT 5: KẾT QUẢ & VÁ ───
    cx = cols_x[4]
    dash_rect(cx, TOP_Y, COL_W, 530, PUR_B, "⑤ Rút gọn & Vá lỗi")

    bx = cx + 15; bw = COL_W - 30
    by = TOP_Y + 35; bh = 55
    rbox(bx, by, bw, bh, PUR, PUR_B)
    centered_text(bx, by, bw, bh, ["Delta Debugger", "Rút gọn chuỗi lỗi"], f_box)

    by2 = by + bh + 25
    arr_down(bx + bw // 2, by + bh, by2, PUR_B)
    rbox(bx, by2, bw, 55, GRN, GRN_B)
    centered_text(bx, by2, bw, 55, ["Bản vá bảo mật", "orders/crud.py + check"], f_box)

    by3 = by2 + 55 + 25
    arr_down(bx + bw // 2, by2 + 55, by3, GRN_B)
    rbox(bx, by3, bw, 55, GRN, GRN_B)
    centered_text(bx, by3, bw, 55, ["Kiểm thử hồi quy", "31 tests → 100% pass"], f_box)

    by4 = by3 + 55 + 20
    rbox(bx, by4, bw, 95, "#F0F4F8", "#BDC3C7")
    details5 = ["• 15 bước → 2 bước tối thiểu", "• if customer_id != user.id", "•   raise HTTPException(403)", "• BOLA = 0, vá thành công"]
    dy = by4 + 8
    for d in details5:
        draw.text((bx + 10, dy), d, font=f_detail, fill=GRY)
        dy += 20

    # === HÀNG DƯỚI: KẾT QUẢ TỔNG HỢP ===
    ry = TOP_Y + 555
    dash_rect(START_X, ry, W - START_X * 2, 220, TXT, "Kết quả & So sánh")

    # Cột trái: kết quả
    res_x = START_X + 20
    res_y = ry + 35
    results = [
        ("5 lỗ hổng BOLA", "3 Horizontal + 2 Vertical", RED_B),
        ("Recall: 100%", "Phát hiện đúng tất cả BOLA", GRN_B),
        ("FPR: 0%", "Không có cảnh báo sai", GRN_B),
        ("Delta Debug", "15 bước → 2 bước", PUR_B),
        ("Bản vá", "31/31 tests pass", GRN_B),
    ]
    for i, (label, detail, color) in enumerate(results):
        rx = res_x + i * 230
        rbox(rx, res_y, 210, 50, WHT, color)
        draw.text((rx + 10, res_y + 6), label, font=f_box, fill=color)
        draw.text((rx + 10, res_y + 28), detail, font=f_detail, fill=GRY)

    # Hàng so sánh ngắn gọn
    comp_y = res_y + 65
    draw.text((res_x, comp_y), "So sánh:", font=f_phase, fill=BLU_B)
    comparisons = [
        "Bài báo: Stateless → DT069: Stateful",
        "Bài báo: Không track object → DT069: Object Graph + Ownership Registry",
        "Bài báo: Không rút gọn → DT069: Delta Debugger",
        "Bài báo: Không test BOLA → DT069: Recall 100%, FPR 0%",
    ]
    cy = comp_y
    for i, comp in enumerate(comparisons):
        col = i % 2
        row = i // 2
        draw.text((res_x + 120 + col * 560, comp_y + row * 20), comp, font=f_detail, fill=TXT)

    # Mũi tên feedback loop (từ cột 3 quay về cột 1)
    loop_y = TOP_Y + 530 + 15
    draw.line([(cols_x[2] + COL_W // 2, TOP_Y + 530), (cols_x[2] + COL_W // 2, loop_y)], fill=GRY, width=2)
    draw.line([(cols_x[0] + COL_W // 2, loop_y), (cols_x[2] + COL_W // 2, loop_y)], fill=GRY, width=2)
    draw.line([(cols_x[0] + COL_W // 2, loop_y), (cols_x[0] + COL_W // 2, TOP_Y + 530)], fill=GRY, width=2)
    draw.polygon([(cols_x[0] + COL_W // 2, TOP_Y + 530),
                   (cols_x[0] + COL_W // 2 - 5, TOP_Y + 538),
                   (cols_x[0] + COL_W // 2 + 5, TOP_Y + 538)], fill=GRY)
    tw, _ = measure("HTTP Requests (lặp)", f_note)
    mid_loop = (cols_x[0] + cols_x[2]) // 2 + COL_W // 2
    draw.rectangle([mid_loop - tw // 2 - 3, loop_y - 16, mid_loop + tw // 2 + 3, loop_y - 2], fill=WHT)
    draw.text((mid_loop, loop_y - 9), "HTTP Requests (lặp)", font=f_note, fill=GRY, anchor="mm")

    # Chú thích cuối
    draw.line([(50, H - 35), (W - 50, H - 35)], fill="#D5D8DC", width=1)
    draw.text((W // 2, H - 15),
              "Hình 8: Kiến trúc hệ thống kiểm thử BOLA stateful — Đề tài DT069",
              font=f_cap, fill=GRY, anchor="mm")

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    img.save(output_path, "PNG", quality=95)
    print(f"[OK] {output_path} ({os.path.getsize(output_path):,} bytes, {W}x{H})")

if __name__ == "__main__":
    create_architecture_diagram(r"e:\DT069\slides\system_architecture.png")
    create_architecture_diagram(r"e:\DT069\report\figures\system_architecture.png")
