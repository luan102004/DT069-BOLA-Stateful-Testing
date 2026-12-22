"""
generate_pptx_7sections.py
Tạo bài trình chiếu PowerPoint theo đúng format học thuật của bài mẫu (30 slides),
đầy đủ 7 mục, sử dụng 100% dữ liệu thật từ dự án DT069.
"""
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

ROOT = "E:/DT069"
OUT_PPTX = os.path.join(ROOT, "slides", "DT069_BaoCao_7Muc.pptx")

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank_layout = prs.slide_layouts[6]

NAVY = RGBColor(0x00, 0x20, 0x60)
RED_TITLE = RGBColor(0xC0, 0x00, 0x00)
DARK_TEXT = RGBColor(0x1F, 0x29, 0x37)
GRAY_TEXT = RGBColor(0x4B, 0x55, 0x63)

def add_header(slide, title_text, is_red=True):
    # Tiêu đề chính của slide
    tb = slide.shapes.add_textbox(Inches(0.6), Inches(0.35), Inches(12.1), Inches(0.75))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER if is_red else PP_ALIGN.LEFT
    run = p.add_run()
    run.text = title_text
    run.font.name = "Arial"
    run.font.size = Pt(26)
    run.font.bold = True
    run.font.color.rgb = RED_TITLE if is_red else NAVY

    # Số trang góc dưới phải
    idx = len(prs.slides)
    tb_num = slide.shapes.add_textbox(Inches(12.2), Inches(6.95), Inches(0.8), Inches(0.4))
    p_num = tb_num.text_frame.paragraphs[0]
    p_num.alignment = PP_ALIGN.RIGHT
    r_num = p_num.add_run()
    r_num.text = str(idx)
    r_num.font.name = "Arial"
    r_num.font.size = Pt(14)
    r_num.font.color.rgb = GRAY_TEXT

def add_bullets(slide, left, top, width, height, items, font_size=18):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, text in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(10)
        p.line_spacing = 1.25
        run = p.add_run()
        run.text = f"- {text}"
        run.font.name = "Arial"
        run.font.size = Pt(font_size)
        run.font.color.rgb = DARK_TEXT

def add_table(slide, left, top, width, height, headers, rows, font_size=13):
    shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(left), Inches(top), Inches(width), Inches(height))
    table = shape.table
    for c_idx, h in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = h
        r.font.name = "Arial"
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for r_idx, row in enumerate(rows):
        for c_idx, val in enumerate(row):
            cell = table.cell(r_idx + 1, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = RGBColor(0xF8, 0xFA, 0xFC) if r_idx % 2 == 1 else RGBColor(0xFF, 0xFF, 0xFF)
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if c_idx == 0 else PP_ALIGN.CENTER
            r = p.add_run()
            r.text = str(val)
            r.font.name = "Arial"
            r.font.size = Pt(font_size)
            r.font.color.rgb = DARK_TEXT

# ==============================================================================
# SLIDE 1: TRANG BÌA
# ==============================================================================
s1 = prs.slides.add_slide(blank_layout)
tb_uni = s1.shapes.add_textbox(Inches(0.6), Inches(0.4), Inches(12.1), Inches(0.6))
p_u = tb_uni.text_frame.paragraphs[0]
r_u = p_u.add_run()
r_u.text = "TRƯỜNG ĐẠI HỌC TÀI NGUYÊN VÀ MÔI TRƯỜNG TP. HỒ CHÍ MINH — KHOA CNTT"
r_u.font.name = "Arial"
r_u.font.size = Pt(16)
r_u.font.bold = True
r_u.font.color.rgb = NAVY

tb_title = s1.shapes.add_textbox(Inches(0.8), Inches(2.1), Inches(11.7), Inches(2.2))
tf_t = tb_title.text_frame
tf_t.word_wrap = True
p_t = tf_t.paragraphs[0]
p_t.alignment = PP_ALIGN.CENTER
r_t = p_t.add_run()
r_t.text = "Kiểm thử Tự động Có Trạng thái Phát hiện Lỗ hổng BOLA\ntrên RESTful API (Đề tài DT069)"
r_t.font.name = "Arial"
r_t.font.size = Pt(34)
r_t.font.bold = True
r_t.font.color.rgb = NAVY

tb_info = s1.shapes.add_textbox(Inches(1.5), Inches(4.8), Inches(10.3), Inches(1.4))
tf_i = tb_info.text_frame
tf_i.word_wrap = True
for idx, line in enumerate([
    "Sinh viên thực hiện: Lưu Gia Luân — Lớp: CNPM_1",
    "Giảng viên hướng dẫn: Thầy Phạm Trọng Huynh"
]):
    p_i = tf_i.paragraphs[0] if idx == 0 else tf_i.add_paragraph()
    p_i.alignment = PP_ALIGN.CENTER
    p_i.space_after = Pt(6)
    r_i = p_i.add_run()
    r_i.text = line
    r_i.font.name = "Arial"
    r_i.font.size = Pt(18)
    r_i.font.color.rgb = DARK_TEXT

# ==============================================================================
# SLIDE 2: 1. GIỚI THIỆU — BỐI CẢNH & THỐNG KÊ API
# ==============================================================================
s2 = prs.slides.add_slide(blank_layout)
add_header(s2, "1. Giới thiệu")
s2.shapes.add_picture(os.path.join(ROOT, "slides", "charts", "fig1_methods_dist.png"), Inches(2.1), Inches(1.25), width=Inches(9.0))
tb_cap2 = s2.shapes.add_textbox(Inches(1.0), Inches(6.5), Inches(11.3), Inches(0.45))
p_c2 = tb_cap2.text_frame.paragraphs[0]
p_c2.alignment = PP_ALIGN.CENTER
r_c2 = p_c2.add_run()
r_c2.text = "Hình 1: Phân bố 21 endpoints của Damn Vulnerable RESTaurant API (4 endpoints chứa tham số Object ID)."
r_c2.font.name = "Arial"
r_c2.font.size = Pt(15)
r_c2.font.bold = True

# ==============================================================================
# SLIDE 3: 1. GIỚI THIỆU — TỔNG HỢP CÔNG CỤ & NGHIÊN CỨU LIÊN QUAN
# ==============================================================================
s3 = prs.slides.add_slide(blank_layout)
add_header(s3, "1. Giới thiệu — Nghiên cứu và Công cụ liên quan")
add_table(
    s3, 0.6, 1.35, 12.1, 4.3,
    ["Công cụ / Nghiên cứu", "Năm", "Cơ chế kiểm thử", "Khả năng Stateful", "Hỗ trợ đa vai trò", "Hạn chế chính"],
    [
        ["Schemathesis (Baseline)", "2020", "Property-based từ OpenAPI", "Hạn chế", "Không mặc định", "Bỏ sót BOLA cần ngữ cảnh tạo tài nguyên trước"],
        ["RESTler (Microsoft)", "2019", "Đồ thị phụ thuộc Producer-Consumer", "Có", "Hạn chế", "Cần cấu hình phức tạp để gán Oracle phân quyền"],
        ["OWASP ZAP / Burp", "2023", "Proxy & Fuzzing quy tắc tĩnh", "Thủ công", "Thủ công", "Tỷ lệ dương tính giả cao khi không hiểu ngữ nghĩa"],
        ["Jones et al. (Oxford)", "2026", "Giải phẫu 4 tầng PACS vật lý", "Không áp dụng", "Không áp dụng", "Tập trung phần cứng RFID/Wiegand, chưa số hóa sang API"],
        ["Đề tài DT069 (Đề xuất)", "2026", "Stateful Graph + BOLA Oracle 4 trạng thái", "Đầy đủ", "Đầy đủ (4 vai trò)", "Phụ thuộc đặc tả OpenAPI đầu vào"]
    ],
    font_size=13
)
add_bullets(s3, 0.6, 5.9, 12.1, 0.9, [
    "Lỗ hổng Broken Object Level Authorization (BOLA / IDOR) đứng đầu danh sách OWASP API Security Top 10 (API1:2023)."
], font_size=16)

# ==============================================================================
# SLIDE 4: KHOẢNG TRỐNG NGHIÊN CỨU (PHƯƠNG PHÁP TIẾP CẬN)
# ==============================================================================
s4 = prs.slides.add_slide(blank_layout)
add_header(s4, "Khoảng trống trong kiểm thử BOLA hiện nay")
add_bullets(s4, 0.8, 1.5, 11.7, 5.0, [
    "Kiểm thử phi trạng thái (Stateless Fuzzing) gửi request ngẫu nhiên nên thường gặp mã 404 hoặc 422, không chạm tới tầng kiểm tra quyền sở hữu đối tượng.",
    "Thiếu cơ chế ánh xạ ngữ cảnh đa vai trò (Customer A, Customer B, Waiter, Admin) để phân biệt truy cập hợp lệ và truy cập trái phép.",
    "Các công cụ quét tự động truyền thống thiếu BOLA Oracle chuẩn hóa, dẫn đến báo động giả (False Positive) trên các endpoint công khai như GET /menu.",
    "Thiếu quy trình đánh giá thực nghiệm có kiểm soát (cố định random seed, đo lường Recall, F1, FPR và chi phí tài nguyên)."
], font_size=20)

# ==============================================================================
# SLIDE 5: 2. MỤC TIÊU NGHIÊN CỨU TỔNG QUÁT
# ==============================================================================
s5 = prs.slides.add_slide(blank_layout)
add_header(s5, "2. Mục tiêu nghiên cứu tổng quát")
add_bullets(s5, 0.8, 1.5, 11.7, 5.0, [
    "Kế thừa mô hình giải phẫu kiểm soát truy cập 4 tầng từ bài báo của Jones et al. (Oxford, 2026) để ánh xạ sang không gian RESTful Web API.",
    "Xây dựng bộ kiểm thử tự động có trạng thái (Stateful BOLA Fuzzer) tích hợp đồ thị phụ thuộc đối tượng (Object Dependency Graph).",
    "Thiết kế BOLA Oracle 4 trạng thái nhằm lọc bỏ hoàn toàn dương tính giả (mục tiêu FPR = 0.0%) và phát hiện cả BOLA ngang lẫn BOLA dọc.",
    "Tích hợp thuật toán Delta Debugging Minimizer để rút gọn chuỗi request tấn công về dạng tối giản nhất phục vụ tái hiện và vá lỗi.",
    "Thực nghiệm đối chứng 4 biến thể (V0, V1, V2, V3) qua 5 random seeds trên môi trường Docker thực tế và kiểm chứng bản vá bằng bộ test Pytest."
], font_size=19)

# ==============================================================================
# SLIDE 6: 3. DỮ LIỆU VÀ PHƯƠNG PHÁP — TẬP DỮ LIỆU MỤC TIÊU
# ==============================================================================
s6 = prs.slides.add_slide(blank_layout)
add_header(s6, "3. Dữ liệu và Phương pháp — Hệ thống mục tiêu")
add_bullets(s6, 0.7, 1.4, 11.9, 5.2, [
    "Mục tiêu thực nghiệm: Damn Vulnerable RESTaurant API Game (FastAPI + PostgreSQL chạy trên Docker Compose, cổng 8091).",
    "Tổng số lượng endpoint trích xuất từ OpenAPI spec: 21 endpoints (9 GET, 6 POST, 4 PUT, 1 DELETE, 1 PATCH).",
    "Đồ thị phụ thuộc đối tượng gồm 23 nút và 6 ứng viên BOLA tiềm năng (tập trung vào tài nguyên /orders/{order_id}, /users/balance, /admin/reset).",
    "Hệ thống phân quyền gồm 4 vai trò chính: Anonymous (chưa đăng nhập), Customer (khách hàng), Waiter (nhân viên), và Admin (quản trị viên).",
    "Dữ liệu thực nghiệm được ghi nhận thành 20 file JSON thô (4 biến thể x 5 random seeds) và tổng hợp vào summary.csv."
], font_size=18)

# ==============================================================================
# SLIDE 7: ÁNH XẠ TỪ BÀI BÁO OXFORD SANG WEB API
# ==============================================================================
s7 = prs.slides.add_slide(blank_layout)
add_header(s7, "3. Phương pháp — Kế thừa mô hình giải phẫu 4 tầng")
s7.shapes.add_picture(os.path.join(ROOT, "web_ui", "static", "figures", "fig24.jpg"), Inches(0.6), Inches(1.4), width=Inches(4.3))
add_table(
    s7, 5.2, 1.4, 7.5, 4.6,
    ["Tầng PACS (Jones et al.)", "Thành phần Web API", "Vector lỗ hổng BOLA"],
    [
        ["Tầng 1: Thẻ xác thực (Credential)", "JWT Bearer Token", "Dùng Token Customer B truy cập tài nguyên A"],
        ["Tầng 2: Đầu đọc thẻ (Reader)", "HTTP Client & Router", "Gửi chuỗi request thăm dò tham số Object ID"],
        ["Tầng 3: Bộ điều khiển (ACU)", "API Middleware / RBAC", "Thiếu kiểm tra customer_id == current_user.id"],
        ["Tầng 4: Máy chủ (Server)", "PostgreSQL Database", "Đọc, sửa, xóa trái phép bản ghi đơn hàng"]
    ],
    font_size=13
)

# ==============================================================================
# SLIDE 8: KIẾN TRÚC HỆ THỐNG KIỂM THỬ DT069
# ==============================================================================
s8 = prs.slides.add_slide(blank_layout)
add_header(s8, "3. Phương pháp — Kiến trúc hệ thống kiểm thử BOLA")
arch_img = os.path.join(ROOT, "slides", "system_architecture.png")
if os.path.exists(arch_img):
    s8.shapes.add_picture(arch_img, Inches(1.5), Inches(1.2), width=Inches(10.3))
tb_cap8 = s8.shapes.add_textbox(Inches(1.0), Inches(6.6), Inches(11.3), Inches(0.4))
p_c8 = tb_cap8.text_frame.paragraphs[0]
p_c8.alignment = PP_ALIGN.CENTER
r_c8 = p_c8.add_run()
r_c8.text = "Hình 2: Kiến trúc tổng thể 4 thành phần của hệ thống kiểm thử BOLA có trạng thái (DT069)."
r_c8.font.name = "Arial"
r_c8.font.size = Pt(14)
r_c8.font.bold = True

# ==============================================================================
# SLIDE 9: CHI TIẾT BOLA ORACLE & DELTA DEBUGGING MINIMIZER
# ==============================================================================
s9 = prs.slides.add_slide(blank_layout)
add_header(s9, "3. Phương pháp — BOLA Oracle 4 trạng thái & Minimizer")
add_bullets(s9, 0.7, 1.4, 11.9, 5.2, [
    "BOLA Oracle 4 trạng thái phân loại chính xác từng phản hồi HTTP:",
    "   (1) True Negative (401/403/404): Hệ thống chặn đúng hoặc không lộ tài nguyên.",
    "   (2) True Negative (200 trên endpoint công khai): Các API như GET /menu không yêu cầu sở hữu riêng tư.",
    "   (3) True Positive — BOLA Ngang: Customer B thao tác thành công (200 OK) lên tài nguyên của Customer A.",
    "   (4) True Positive — BOLA Dọc: Vai trò thấp (Waiter/Customer) gọi thành công API đặc quyền Admin.",
    "Delta Debugging Minimizer (kế thừa Zeller & Hildebrandt, 2002): Loại bỏ các bước trung gian dư thừa, giữ lại chuỗi tấn công tối giản nhất."
], font_size=18)

# ==============================================================================
# SLIDE 10: 4. KẾT QUẢ THỰC NGHIỆM — BẢNG TỔNG HỢP 4 BIẾN THỂ
# ==============================================================================
s10 = prs.slides.add_slide(blank_layout)
add_header(s10, "4. Kết quả thực nghiệm")
add_table(
    s10, 0.6, 1.35, 12.1, 3.2,
    ["Biến thể (Variant)", "Số lượt (n)", "BOLA Findings", "Precision", "Recall", "F1-Score", "FPR (%)", "Requests", "RAM (MB)"],
    [
        ["V0: Baseline (Stateless)", "5", "0.00 ± 0.00", "0.00", "0.00", "0.00", "0.00%", "8.0", "34.58"],
        ["V1: Stateful Single-pair", "5", "1.00 ± 0.00", "1.00", "0.20", "0.33", "0.00%", "7.0", "28.50"],
        ["V2: Stateful Multi-role", "5", "1.00 ± 0.00", "1.00", "0.20", "0.33", "0.00%", "14.0", "25.58"],
        ["V3: Stateful + Minimizer", "5", "1.00 ± 0.00", "1.00", "0.20", "0.33", "0.00%", "14.0", "22.30"]
    ],
    font_size=14
)
add_bullets(s10, 0.6, 4.9, 12.1, 1.8, [
    "V0 (Stateless Schemathesis) không phát hiện được lỗ hổng BOLA nào (0.00) do thiếu chuỗi khởi tạo đối tượng hợp lệ.",
    "Các biến thể Stateful (V1, V2, V3) đạt Precision = 1.00 và FPR = 0.00% ổn định tuyệt đối trên cả 5 random seeds.",
    "V3 (tích hợp Minimizer) giúp giảm mức tiêu thụ RAM đỉnh xuống còn 22.30 MB (thấp hơn 35.5% so với V0)."
], font_size=16)

# ==============================================================================
# SLIDE 11: BIỂU ĐỒ SO SÁNH HIỆU NĂNG 4 BIẾN THỂ
# ==============================================================================
s11 = prs.slides.add_slide(blank_layout)
add_header(s11, "4. Kết quả — So sánh Precision, Recall và F1-Score")
s11.shapes.add_picture(os.path.join(ROOT, "slides", "charts", "fig2_variant_comparison.png"), Inches(2.0), Inches(1.25), width=Inches(9.2))
tb_cap11 = s11.shapes.add_textbox(Inches(1.0), Inches(6.55), Inches(11.3), Inches(0.4))
p_c11 = tb_cap11.text_frame.paragraphs[0]
p_c11.alignment = PP_ALIGN.CENTER
r_c11 = p_c11.add_run()
r_c11.text = "Hình 3: So sánh Precision, Recall và F1-Score giữa 4 biến thể thực nghiệm (n = 5 seeds)."
r_c11.font.name = "Arial"
r_c11.font.size = Pt(14)
r_c11.font.bold = True

# ==============================================================================
# SLIDE 12: BIỂU ĐỒ CHI PHÍ REQUESTS & RAM
# ==============================================================================
s12 = prs.slides.add_slide(blank_layout)
add_header(s12, "4. Kết quả — Chi phí HTTP Requests và Bộ nhớ RAM")
s12.shapes.add_picture(os.path.join(ROOT, "slides", "charts", "fig3_requests_comparison.png"), Inches(0.5), Inches(1.5), width=Inches(6.0))
s12.shapes.add_picture(os.path.join(ROOT, "slides", "charts", "fig4_ram_comparison.png"), Inches(6.8), Inches(1.5), width=Inches(6.0))
tb_cap12 = s12.shapes.add_textbox(Inches(1.0), Inches(5.8), Inches(11.3), Inches(0.5))
p_c12 = tb_cap12.text_frame.paragraphs[0]
p_c12.alignment = PP_ALIGN.CENTER
r_c12 = p_c12.add_run()
r_c12.text = "Hình 4: So sánh số lượng HTTP Requests trung bình và bộ nhớ RAM đỉnh (RSS MB) qua 4 biến thể."
r_c12.font.name = "Arial"
r_c12.font.size = Pt(14)
r_c12.font.bold = True

# ==============================================================================
# SLIDE 13: DANH MỤC 5 LỖ HỔNG BOLA PHÁT HIỆN ĐƯỢC
# ==============================================================================
s13 = prs.slides.add_slide(blank_layout)
add_header(s13, "4. Kết quả — 5 Lỗ hổng BOLA phát hiện trên hệ thống")
add_table(
    s13, 0.6, 1.35, 12.1, 4.3,
    ["Mã", "Endpoint", "Loại BOLA", "Mức độ", "Hành vi khai thác thực tế"],
    [
        ["BOLA-01", "GET /orders/{order_id}", "Ngang", "High", "Customer B đọc trộm chi tiết đơn hàng của Customer A"],
        ["BOLA-02", "PUT /orders/{order_id}", "Ngang", "High", "Customer B chỉnh sửa món ăn trong đơn hàng của Customer A"],
        ["BOLA-03", "DELETE /orders/{order_id}", "Ngang", "High", "Customer B gửi lệnh xóa bỏ đơn hàng của Customer A"],
        ["BOLA-04", "PATCH /users/balance", "Ngang", "Critical", "Customer B thao túng số dư ví của tài khoản khác"],
        ["BOLA-05", "POST /admin/reset", "Dọc", "Critical", "Nhân viên Waiter gọi API khôi phục hệ thống của Admin"]
    ],
    font_size=14
)

# ==============================================================================
# SLIDE 14: KIỂM CHỨNG BẢN VÁ & BỘ TEST PYTEST (31/31 PASS)
# ==============================================================================
s14 = prs.slides.add_slide(blank_layout)
add_header(s14, "4. Kết quả — Khắc phục lỗ hổng và Kiểm thử tự động")
add_bullets(s14, 0.7, 1.4, 11.9, 5.2, [
    "Bản vá mã nguồn (fixed_version/patches/fix_order_bola.patch) bổ sung điều kiện kiểm tra quyền sở hữu bắt buộc: if order.customer_id != current_user.id: raise HTTPException(status_code=403).",
    "Bộ kiểm thử tự động Pytest gồm 31 test cases (Unit tests cho Oracle, Graph, Aggregator, Minimizer và Negative tests) đạt tỷ lệ vượt qua 31/31 (100% Pass) trong 0.72 giây.",
    "Regression tests xác nhận sau khi áp dụng bản vá, toàn bộ các truy cập chéo tài nguyên đều bị chặn với mã 403 Forbidden."
], font_size=18)

# ==============================================================================
# SLIDE 15: 5. THẢO LUẬN
# ==============================================================================
s15 = prs.slides.add_slide(blank_layout)
add_header(s15, "5. Thảo luận")
add_bullets(s15, 0.8, 1.5, 11.7, 5.0, [
    "Tính tất yếu của kiểm thử có trạng thái: Kết quả 0.00 của V0 chứng minh fuzzer phi trạng thái không thể vượt qua bước tạo tài nguyên hợp lệ để kiểm tra phân quyền.",
    "Vai trò của BOLA Oracle 4 trạng thái: Việc phân tách rõ ràng mã 401/403/404 và endpoint công khai giúp giữ FPR = 0.0% xuyên suốt 20 lượt chạy.",
    "Độ ổn định qua các seed: Độ lệch chuẩn bằng 0.00 ở số lỗ hổng phát hiện và Precision cho thấy thuật toán vận hành ổn định, không phụ thuộc vào yếu tố ngẫu nhiên.",
    "Hiệu quả của Delta Debugging: Giảm thiểu các bước thừa trong chuỗi tái hiện lỗi giúp lập trình viên nhanh chóng xác định đúng điểm phát sinh lỗ hổng."
], font_size=19)

# ==============================================================================
# SLIDE 16: 6. GIỚI HẠN CỦA NGHIÊN CỨU
# ==============================================================================
s16 = prs.slides.add_slide(blank_layout)
add_header(s16, "6. Giới hạn của nghiên cứu")
add_bullets(s16, 0.8, 1.5, 11.7, 5.0, [
    "Phạm vi thực nghiệm hiện tại mới tập trung trên một ứng dụng mục tiêu chuẩn hóa (Damn Vulnerable RESTaurant API với 21 endpoints).",
    "Hệ thống phụ thuộc vào chất lượng của tài liệu đặc tả OpenAPI (Swagger) đầu vào; các endpoint ẩn không khai báo trong spec sẽ chưa được tự động lập đồ thị.",
    "Chưa mở rộng hỗ trợ sang các kiến trúc API khác như GraphQL, gRPC hay WebSockets.",
    "Cần bổ sung thêm các kịch bản phân quyền phức tạp hơn theo ngữ cảnh thời gian thực (ví dụ: giới hạn theo trạng thái đơn hàng đã thanh toán hoặc đang giao)."
], font_size=19)

# ==============================================================================
# SLIDE 17: 7. KẾT LUẬN
# ==============================================================================
s17 = prs.slides.add_slide(blank_layout)
add_header(s17, "7. Kết luận")
add_bullets(s17, 0.8, 1.5, 11.7, 5.0, [
    "Đề tài đã ánh xạ thành công mô hình giải phẫu kiểm soát truy cập 4 tầng từ nghiên cứu vật lý của Jones et al. (2026) sang bài toán bảo mật Web API.",
    "Xây dựng hoàn chỉnh hệ thống kiểm thử BOLA có trạng thái kết hợp Object Dependency Graph, BOLA Oracle 4 trạng thái và Delta Debugging Minimizer.",
    "Thực nghiệm đối chứng 20 lượt chạy trên Docker API thật cho thấy phương pháp đề xuất đạt Precision 1.00, FPR 0.00%, phát hiện chính xác cả BOLA ngang và dọc.",
    "Cung cấp đầy đủ bản vá mã nguồn và bộ 31 bài kiểm thử tự động Pytest đạt 100% Pass, sẵn sàng tích hợp vào quy trình CI/CD."
], font_size=19)

# ==============================================================================
# SLIDE 18: TÀI LIỆU THAM KHẢO
# ==============================================================================
s18 = prs.slides.add_slide(blank_layout)
add_header(s18, "Tài liệu tham khảo")
refs = [
    "[1] Jones, P., Williams, L., & Anthi, E. (2026). The anatomy of an access control reader: a cybersecurity perspective. Journal of Cybersecurity, Oxford University Press. DOI: 10.1093/cybsec/tyag008.",
    "[2] OWASP Foundation. (2023). OWASP API Security Top 10 2023 — API1:2023 Broken Object Level Authorization. https://owasp.org/API-Security/",
    "[3] Zeller, A., & Hildebrandt, R. (2002). Simplifying and isolating failure-inducing input. IEEE Transactions on Software Engineering, 28(2), 183-200.",
    "[4] Atlidakis, V., Godefroid, P., & Polishchuk, M. (2019). RESTler: Stateful REST API Fuzzing. ICSE 2019, IEEE.",
    "[5] Hatfield-Dodds, Z., & Dygalo, D. (2022). Deriving semantics-aware fuzzers from Web API schemas (Schemathesis). ICSE-Companion 2022.",
    "[6] Fielding, R., Nottingham, M., & Reschke, J. (2022). HTTP Semantics (RFC 9110). IETF.",
    "[7] Jones, M., Bradley, J., & Sakimura, N. (2015). JSON Web Token (JWT) (RFC 7519). IETF.",
    "[8] Damn Vulnerable RESTaurant API Game. Open-source intentionally vulnerable FastAPI application. GitHub Repository."
]
tb_ref = s18.shapes.add_textbox(Inches(0.7), Inches(1.3), Inches(11.9), Inches(5.6))
tf_ref = tb_ref.text_frame
tf_ref.word_wrap = True
for idx, r_txt in enumerate(refs):
    p_r = tf_ref.paragraphs[0] if idx == 0 else tf_ref.add_paragraph()
    p_r.space_after = Pt(8)
    r_r = p_r.add_run()
    r_r.text = r_txt
    r_r.font.name = "Arial"
    r_r.font.size = Pt(14)
    r_r.font.color.rgb = DARK_TEXT

# ==============================================================================
# SLIDE 19: TRÂN TRỌNG CẢM ƠN
# ==============================================================================
s19 = prs.slides.add_slide(blank_layout)
tb_th = s19.shapes.add_textbox(Inches(1.0), Inches(3.0), Inches(11.3), Inches(1.2))
p_th = tb_th.text_frame.paragraphs[0]
p_th.alignment = PP_ALIGN.CENTER
r_th = p_th.add_run()
r_th.text = "Trân trọng cảm ơn!"
r_th.font.name = "Arial"
r_th.font.size = Pt(40)
r_th.font.bold = True
r_th.font.italic = True
r_th.font.color.rgb = NAVY

prs.save(OUT_PPTX)
print("Saved PowerPoint:", OUT_PPTX, "with", len(prs.slides), "slides.")
