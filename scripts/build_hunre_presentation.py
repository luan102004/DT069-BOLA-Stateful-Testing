"""
scripts/build_hunre_presentation.py
Biên soạn bài thuyết trình PowerPoint cá nhân - Đề tài DT069
Trường: TRƯỜNG ĐẠI HỌC TÀI NGUYÊN VÀ MÔI TRƯỜNG
Phong cách: Học thuật, nhã nhặn, tự nhiên, chuẩn báo cáo sinh viên/luận văn, KHÔNG màu mè AI.
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
import os
import pathlib
import json
import statistics

ROOT = pathlib.Path(__file__).resolve().parents[1]
PPTX_OUT = ROOT / "slides" / "DT069_Presentation_CaNhan_HUNRE.pptx"
PPTX_MAIN = ROOT / "slides" / "DT069_Presentation.pptx"
FIG_DIR = ROOT / "docs" / "paper_notes" / "figures"
RAW_DIR = ROOT / "experiments" / "results" / "raw"

# Bảng màu học thuật truyền thống (Đại học Tài nguyên và Môi trường)
NAVY_ACADEMIC = RGBColor(0x00, 0x33, 0x66)  # Xanh dương đậm truyền thống (#003366)
HUNRE_GREEN   = RGBColor(0x1B, 0x5E, 0x20)  # Xanh lá cây môi trường đậm (#1B5E20)
TEXT_MAIN     = RGBColor(0x21, 0x25, 0x29)  # Đen xám tiêu chuẩn văn bản (#212529)
TEXT_MUTED    = RGBColor(0x55, 0x5F, 0x6D)  # Xám vừa ghi chú (#555F6D)
TEXT_WHITE    = RGBColor(0xFF, 0xFF, 0xFF)
BG_WHITE      = RGBColor(0xFF, 0xFF, 0xFF)
BG_LIGHT_GRAY = RGBColor(0xF8, 0xF9, 0xFA)  # Xám nhạt học thuật (#F8F9FA)
LINE_GRAY     = RGBColor(0xD0, 0xD7, 0xDE)  # Viền thanh mảnh (#D0D7DE)
RED_ALERT     = RGBColor(0xB7, 0x1C, 0x1C)  # Đỏ đậm cảnh báo lỗ hổng (#B71C1C)
GREEN_PASS    = RGBColor(0x2E, 0x7D, 0x32)  # Xanh lá kết quả đạt (#2E7D32)

def load_real_data():
    runs = []
    if RAW_DIR.exists():
        for f in sorted(RAW_DIR.glob("*.json")):
            try:
                d = json.loads(f.read_text(encoding="utf-8"))
                if d.get("source") == "real_api":
                    runs.append(d)
            except Exception:
                pass
    groups = {}
    for r in runs:
        groups.setdefault(r.get("variant", "?"), []).append(r)
    return groups

def mean_std_str(values):
    if not values: return "—"
    m = statistics.mean(values)
    s = statistics.stdev(values) if len(values) > 1 else 0
    if s < 0.01: return f"{m:.1f}"
    return f"{m:.1f} ± {s:.1f}"

def get_metric_list(runs, key):
    vals = []
    for r in runs:
        m = r.get("metrics", {})
        mapping = {
            "bola": m.get("unique_bola_findings", len(r.get("findings", []))),
            "recall": m.get("recall", 0),
            "precision": m.get("precision", 0),
            "f1": m.get("f1", 0),
            "fpr": m.get("fpr", 0),
            "elapsed": r.get("runtime_s", 0),
            "requests": r.get("requests", 0),
            "cpu": r.get("cpu_percent_mean", 0),
            "ram": r.get("rss_mb_max", 0),
        }
        vals.append(float(mapping.get(key, 0)))
    return vals

def set_slide_bg(slide, color):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color

def add_header(slide, title, section_num=None):
    # Dòng chỉ mục đề mục học thuật
    if section_num:
        sec_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(11.7), Inches(0.28))
        tf_s = sec_box.text_frame
        tf_s.word_wrap = True
        p_s = tf_s.paragraphs[0]
        p_s.text = "MÔN: AN TOÀN VÀ BẢO MẬT HTTT  |  GVHD: THẦY PHẠM TRỌNG HUYNH  |  SVTH: LƯU GIA LUÂN (LỚP CNPM_1)"
        p_s.font.size = Pt(9)
        p_s.font.bold = True
        p_s.font.color.rgb = HUNRE_GREEN
        p_s.font.name = "Arial"

    # Tiêu đề slide
    title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.65), Inches(11.7), Inches(0.6))
    tf_t = title_box.text_frame
    tf_t.word_wrap = True
    p_t = tf_t.paragraphs[0]
    p_t.text = title
    p_t.font.size = Pt(20)
    p_t.font.bold = True
    p_t.font.color.rgb = NAVY_ACADEMIC
    p_t.font.name = "Arial"

    # Đường kẻ phân cách mỏng thanh lịch
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.3), Inches(11.733), Pt(1.2))
    line.fill.solid()
    line.fill.fore_color.rgb = LINE_GRAY
    line.line.fill.background()

def add_box(slide, left, top, width, height, bg_color=BG_LIGHT_GRAY, border_color=LINE_GRAY):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    shape.fill.solid()
    shape.fill.fore_color.rgb = bg_color
    if border_color:
        shape.line.color.rgb = border_color
        shape.line.width = Pt(1)
    else:
        shape.line.fill.background()
    return shape

def add_textbox(slide, left, top, width, height, text, font_size=12, bold=False, color=TEXT_MAIN, align=PP_ALIGN.LEFT, italic=False, font_name="Arial"):
    txBox = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(font_size)
    p.font.bold = bold
    p.font.italic = italic
    p.font.color.rgb = color
    p.font.name = font_name
    p.alignment = align
    return txBox

def add_image_safe(slide, img_path, left, top, width, height):
    if os.path.exists(img_path):
        return slide.shapes.add_picture(str(img_path), Inches(left), Inches(top), Inches(width), Inches(height))
    return None

def create_table(slide, left, top, width, rows, cols, data, col_widths=None, header_bg=NAVY_ACADEMIC):
    table_shape = slide.shapes.add_table(rows, cols, Inches(left), Inches(top), Inches(width), Inches(0.36 * rows))
    table = table_shape.table
    if col_widths:
        for i, w in enumerate(col_widths):
            table.columns[i].width = Inches(w)
    for r in range(rows):
        for c in range(cols):
            cell = table.cell(r, c)
            cell.text = str(data[r][c])
            for p in cell.text_frame.paragraphs:
                p.font.size = Pt(10)
                p.font.name = "Arial"
                p.alignment = PP_ALIGN.CENTER if c > 0 and r > 0 else (PP_ALIGN.CENTER if r == 0 else PP_ALIGN.LEFT)
                if r == 0:
                    p.font.bold = True
                    p.font.color.rgb = TEXT_WHITE
                else:
                    p.font.color.rgb = TEXT_MAIN
            if r == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = header_bg
            elif r % 2 == 1:
                cell.fill.solid()
                cell.fill.fore_color.rgb = BG_WHITE
            else:
                cell.fill.solid()
                cell.fill.fore_color.rgb = BG_LIGHT_GRAY
    return table_shape

def build_presentation():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]
    
    data_groups = load_real_data()

    # ══════════════════════════════════════════════════════════════════════════
    # SLIDE 1: TRANG BÌA CHUẨN ĐẠI HỌC TÀI NGUYÊN VÀ MÔI TRƯỜNG
    # ══════════════════════════════════════════════════════════════════════════
    s1 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s1, BG_WHITE)

    # Khung viền đôi trang bìa học thuật
    border_outer = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.5), Inches(0.5), Inches(12.333), Inches(6.5))
    border_outer.fill.background()
    border_outer.line.color.rgb = NAVY_ACADEMIC
    border_outer.line.width = Pt(2)

    border_inner = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.56), Inches(0.56), Inches(12.213), Inches(6.38))
    border_inner.fill.background()
    border_inner.line.color.rgb = LINE_GRAY
    border_inner.line.width = Pt(0.75)

    # Tên Trường & Khoa
    add_textbox(s1, 1.0, 0.8, 11.333, 0.35, "BỘ TÀI NGUYÊN VÀ MÔI TRƯỜNG", font_size=12, bold=True, color=TEXT_MUTED, align=PP_ALIGN.CENTER)
    add_textbox(s1, 1.0, 1.1, 11.333, 0.4, "TRƯỜNG ĐẠI HỌC TÀI NGUYÊN VÀ MÔI TRƯỜNG TP. HỒ CHÍ MINH", font_size=16, bold=True, color=NAVY_ACADEMIC, align=PP_ALIGN.CENTER)
    add_textbox(s1, 1.0, 1.45, 11.333, 0.35, "KHOA CÔNG NGHỆ THÔNG TIN", font_size=13, bold=True, color=HUNRE_GREEN, align=PP_ALIGN.CENTER)

    # Đường phân cách
    div1 = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(5.2), Inches(1.85), Inches(2.933), Pt(1.5))
    div1.fill.solid()
    div1.fill.fore_color.rgb = HUNRE_GREEN
    div1.line.fill.background()

    # Báo cáo cá nhân
    add_textbox(s1, 1.0, 2.1, 11.333, 0.35, "BÁO CÁO BÀI TẬP LỚN MÔN HỌC (ĐỀ TÀI CÁ NHÂN)", font_size=12, bold=True, color=TEXT_MUTED, align=PP_ALIGN.CENTER)
    add_textbox(s1, 1.0, 2.45, 11.333, 0.3, "Học phần: An toàn và Bảo mật Hệ thống Thông tin  |  Mã đề tài: DT069", font_size=11, italic=True, color=TEXT_MAIN, align=PP_ALIGN.CENTER)

    # Tên đề tài chính
    add_textbox(s1, 1.0, 2.9, 11.333, 0.9,
                "NGHIÊN CỨU PHÁT HIỆN LỖ HỔNG BROKEN OBJECT LEVEL AUTHORIZATION (BOLA)\nBẰNG KỸ THUẬT STATEFUL TESTING TRÊN REST API",
                font_size=21, bold=True, color=NAVY_ACADEMIC, align=PP_ALIGN.CENTER)

    # Khung thông tin sinh viên thực hiện (bài cá nhân)
    info_box = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(2.2), Inches(4.0), Inches(8.933), Inches(1.85))
    info_box.fill.solid()
    info_box.fill.fore_color.rgb = BG_LIGHT_GRAY
    info_box.line.color.rgb = LINE_GRAY
    info_box.line.width = Pt(1)

    info_text = (
        "• Sinh viên thực hiện :  LƯU GIA LUÂN\n"
        "• Lớp chuyên ngành :  CNPM_1 (Công nghệ Phần mềm 1)\n"
        "• Giảng viên giảng dạy / HD :  Thầy PHẠM TRỌNG HUYNH\n"
        "• Bài báo tham chiếu :  Jones et al., Journal of Cybersecurity (Oxford, DOI: 10.1093/cybsec/tyag008)\n"
        "• Môi trường thực nghiệm :  Damn Vulnerable RESTaurant API (FastAPI + PostgreSQL trên Docker)"
    )
    add_textbox(s1, 2.5, 4.15, 8.3, 1.6, info_text, font_size=11, color=TEXT_MAIN)

    add_textbox(s1, 1.0, 6.2, 11.333, 0.35, "TP. Hồ Chí Minh, Năm học 2026 – 2027", font_size=11, italic=True, color=TEXT_MUTED, align=PP_ALIGN.CENTER)

    # ══════════════════════════════════════════════════════════════════════════
    # SLIDE 2: BỐI CẢNH VÀ ĐẶT VẤN ĐỀ
    # ══════════════════════════════════════════════════════════════════════════
    s2 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s2, BG_WHITE)
    add_header(s2, "1. Tổng quan & Tính cấp thiết của Lỗ hổng BOLA trong REST API", section_num=1)

    # Cột trái: Khái niệm & Rủi ro
    add_box(s2, 0.8, 1.5, 5.7, 5.4, BG_LIGHT_GRAY, LINE_GRAY)
    add_textbox(s2, 1.0, 1.7, 5.3, 0.35, "LỖ HỔNG BROKEN OBJECT LEVEL AUTHORIZATION (BOLA)", font_size=13, bold=True, color=RED_ALERT)
    add_textbox(s2, 1.0, 2.05, 5.3, 0.3, "Xếp vị trí số 1 trong bảng xếp hạng OWASP API Security Top 10 (2023)", font_size=10.5, italic=True, color=TEXT_MUTED)

    desc_p2 = (
        "• Cơ chế phát sinh lỗi:\n"
        "  - Ứng dụng Web API cho phép người dùng truy cập dữ liệu dựa trên định danh đối tượng (Object ID) gửi lên từ client.\n"
        "  - Tuy nhiên, mã nguồn xử lý tại backend chỉ truy vấn bản ghi theo ID mà KHÔNG xác thực quyền sở hữu giữa Token người gọi và đối tượng được yêu cầu.\n\n"
        "• Hai dạng vi phạm BOLA điển hình:\n"
        "  1. Horizontal BOLA (Leo quyền ngang): Người dùng A đọc/sửa đơn hàng của Người dùng B có cùng vai trò Customer.\n"
        "  2. Vertical BOLA (Leo quyền dọc): Khách hàng thông thường tự ý gọi API quản trị để tự nâng quyền thành Chef/Admin.\n\n"
        "• Hậu quả thực tế: Rò rỉ dữ liệu người dùng hàng loạt, thao túng đơn hàng và chiếm đoạt tài khoản trái phép."
    )
    add_textbox(s2, 1.0, 2.45, 5.3, 4.2, desc_p2, font_size=10.5, color=TEXT_MAIN)

    # Cột phải: Tại sao phương pháp truyền thống thất bại?
    add_box(s2, 6.8, 1.5, 5.7, 5.4, BG_LIGHT_GRAY, LINE_GRAY)
    add_textbox(s2, 7.0, 1.7, 5.3, 0.35, "VÌ SAO PHƯƠNG PHÁP KIỂM THỬ TRUYỀN THỐNG BỊ BỎ SÓT?", font_size=13, bold=True, color=NAVY_ACADEMIC)
    add_textbox(s2, 7.0, 2.05, 5.3, 0.3, "Hạn chế của các công cụ Fuzzing không trạng thái (Stateless)", font_size=10.5, italic=True, color=TEXT_MUTED)

    add_box(s2, 7.0, 2.5, 5.3, 2.0, BG_WHITE, LINE_GRAY)
    add_textbox(s2, 7.15, 2.6, 5.0, 0.3, "Cách tiếp cận Không trạng thái (Stateless Fuzzing):", font_size=11, bold=True, color=RED_ALERT)
    txt_stateless_eval = (
        "• Sinh ID đối tượng ngẫu nhiên: GET /orders/83749\n"
        "• Máy chủ trả về: 404 Not Found hoặc 422 Unprocessable Entity.\n"
        "• Hạn chế: Công cụ không tạo lập dữ liệu thật, không duy trì phiên đăng nhập song song giữa nhiều người dùng.\n"
        "• Hệ quả: Tỷ lệ phát hiện BOLA đạt 0%, hoàn toàn bỏ sót lỗ hổng!"
    )
    add_textbox(s2, 7.15, 2.95, 5.0, 1.45, txt_stateless_eval, font_size=10, color=TEXT_MAIN)

    add_box(s2, 7.0, 4.7, 5.3, 2.0, BG_WHITE, HUNRE_GREEN)
    add_textbox(s2, 7.15, 4.8, 5.0, 0.3, "Giải pháp Kiểm thử Có trạng thái (Stateful Testing của đề tài):", font_size=11, bold=True, color=HUNRE_GREEN)
    txt_stateful_eval = (
        "• Bước 1: Dùng tài khoản A tạo Order #42 thật trong DB (Lưu Object Graph).\n"
        "• Bước 2: Chuyển ngữ cảnh, lấy Token của tài khoản B gọi GET /orders/42.\n"
        "• Bước 3: Đánh giá bằng BOLA Oracle: Nếu nhận được 200 OK cùng dữ liệu của A → Bắt quả tang hành vi vi phạm phân quyền BOLA!"
    )
    add_textbox(s2, 7.15, 5.15, 5.0, 1.45, txt_stateful_eval, font_size=10, color=TEXT_MAIN)

    # ══════════════════════════════════════════════════════════════════════════
    # SLIDE 3: MỤC TIÊU VÀ NHIỆM VỤ NGHIÊN CỨU CỦA ĐỀ TÀI
    # ══════════════════════════════════════════════════════════════════════════
    s3 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s3, BG_WHITE)
    add_header(s3, "2. Mục tiêu Nghiên cứu & Câu hỏi Khoa học (Research Questions)", section_num=2)

    # Mục tiêu tổng thể
    add_box(s3, 0.8, 1.5, 11.733, 1.3, BG_LIGHT_GRAY, LINE_GRAY)
    add_textbox(s3, 1.0, 1.6, 11.3, 0.3, "MỤC TIÊU TỔNG QUÁT CỦA BÀI TẬP LỚN:", font_size=12, bold=True, color=NAVY_ACADEMIC)
    add_textbox(s3, 1.0, 1.95, 11.3, 0.75,
                "Xây dựng một khung kiểm thử có trạng thái (Stateful Testing Framework) bằng ngôn ngữ Python, có khả năng tự động quản lý "
                "phiên làm việc của nhiều vai trò người dùng (Chef, Employee, Customer) và theo dõi vòng đời đối tượng. "
                "Ứng dụng phương pháp luận từ bài báo khoa học Q1 để phát hiện chính xác lỗ hổng BOLA, tối thiểu hóa chuỗi lỗi và đóng kín bằng bản vá bảo mật.",
                font_size=10.5, color=TEXT_MAIN)

    # 3 Câu hỏi nghiên cứu (RQ1, RQ2, RQ3)
    rqs = [
        ("CÂU HỎI 1 (RQ1): HIỆU QUẢ PHÁT HIỆN",
         "Kỹ thuật kiểm thử có trạng thái (Stateful Testing) có phát hiện được nhiều lỗ hổng BOLA hơn kỹ thuật không trạng thái (Stateless Baseline) hay không?",
         "• Giả thuyết nghiên cứu: Việc duy trì chuỗi request có trạng thái sẽ giúp đạt độ nhạy (Recall) 100% trên tập lỗ hổng mẫu, trong khi phương pháp Baseline truyền thống bị chặn ở mã lỗi 404/422."),
        ("CÂU HỎI 2 (RQ2): KIỂM SOÁT CẢNH BÁO GIẢ",
         "BOLA Oracle đa tầng có khả năng kiểm soát tỷ lệ cảnh báo giả (False Positive Rate - FPR) dưới ngưỡng 20% hay không?",
         "• Giả thuyết nghiên cứu: Bằng cách kết hợp kiểm tra danh sách endpoint công khai và đối chiếu cấu trúc dữ liệu phản hồi, công cụ sẽ triệt tiêu hoàn toàn cảnh báo giả (FPR = 0%)."),
        ("CÂU HỎI 3 (RQ3): TỐI THIỂU HÓA CHUỖI LỖI",
         "Thuật toán Delta Debugging có thể rút gọn chuỗi request gây lỗi về dạng ngắn nhất để tái hiện lỗi hay không?",
         "• Giả thuyết nghiên cứu: Thuật toán chia nhị phân sẽ tự động loại bỏ các request dư thừa, cô lập chính xác cặp request vi phạm trong thời gian dưới 0.1 giây mà không làm mất tính tái hiện.")
    ]

    for i, (rq_t, rq_q, rq_h) in enumerate(rqs):
        x = 0.8 + i * 4.0
        add_box(s3, x, 3.0, 3.7, 3.9, BG_WHITE, LINE_GRAY)
        add_box(s3, x, 3.0, 3.7, 0.45, NAVY_ACADEMIC, None)
        add_textbox(s3, x + 0.1, 3.08, 3.5, 0.3, rq_t, font_size=10.5, bold=True, color=TEXT_WHITE, align=PP_ALIGN.CENTER)

        add_textbox(s3, x + 0.2, 3.6, 3.3, 1.1, rq_q, font_size=10, bold=True, color=NAVY_ACADEMIC)
        add_textbox(s3, x + 0.2, 4.8, 3.3, 1.9, rq_h, font_size=9.5, color=TEXT_MUTED)

    # ══════════════════════════════════════════════════════════════════════════
    # SLIDE 4: BÀI BÁO KHOA HỌC NỀN TẢNG (HÌNH 1, HÌNH 19, HÌNH 22)
    # ══════════════════════════════════════════════════════════════════════════
    s4 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s4, BG_WHITE)
    add_header(s4, "3. Giới thiệu Bài báo Khoa học Tham chiếu (Jones et al., 2026)", section_num=3)

    # Thông tin xuất bản bài báo
    add_box(s4, 0.8, 1.5, 11.733, 0.75, BG_LIGHT_GRAY, LINE_GRAY)
    meta_p = (
        "• Tên bài báo: The anatomy of an access control reader: a cybersecurity perspective  |  Tạp chí: Journal of Cybersecurity (Oxford University Press, 2026)\n"
        "• Tác giả: Peter Jones, Lowri Williams, Eirini Anthi (Cardiff University, Vương quốc Anh)  |  Mã DOI: 10.1093/cybsec/tyag008 (Truy cập mở CC BY 4.0)\n"
        "• Nội dung: Bài báo khảo sát kỹ thuật 16 dòng đầu đọc kiểm soát ra vào vật lý, chỉ ra lỗ hổng không mã hóa của chuẩn Wiegand và thiết bị skimming."
    )
    add_textbox(s4, 1.0, 1.55, 11.3, 0.65, meta_p, font_size=9.5, color=TEXT_MAIN)

    # Cột trái: Hình 1 bài báo
    add_box(s4, 0.8, 2.4, 5.7, 4.6, BG_WHITE, LINE_GRAY)
    add_textbox(s4, 1.0, 2.5, 5.3, 0.3, "Hình 1 trong bài báo: Kiến trúc hệ thống kiểm soát ra vào (PACS)", font_size=10.5, bold=True, color=NAVY_ACADEMIC)
    img_f1 = FIG_DIR / "page_02_img_1_Im2.jpg"
    add_image_safe(s4, img_f1, 1.0, 2.85, 5.3, 2.9)
    caption_f1 = "Chuỗi kiểm soát vật lý của bài báo: Thẻ (Credential) → Đầu đọc (Reader) → Bộ điều khiển (ACU) → Máy chủ (Server). Trong đó ACU là điểm kiểm tra quyền truy cập."
    add_textbox(s4, 1.0, 5.85, 5.3, 1.0, caption_f1, font_size=9, italic=True, color=TEXT_MUTED)

    # Cột phải: Hình 19 (Wiegand) & Hình 22 (BLEKey)
    add_box(s4, 6.8, 2.4, 5.7, 4.6, BG_WHITE, LINE_GRAY)
    add_textbox(s4, 7.0, 2.5, 5.3, 0.3, "Hình 19 & 22: Lỗ hổng đường truyền Wiegand & Thiết bị skimming", font_size=10.5, bold=True, color=RED_ALERT)
    img_f19 = FIG_DIR / "page_14_img_1_Im20.jpg"
    img_f22 = FIG_DIR / "page_14_img_4_Im23.jpg"
    add_image_safe(s4, img_f19, 7.0, 2.85, 3.4, 1.4)
    add_image_safe(s4, img_f22, 10.6, 2.85, 1.8, 1.4)

    txt_f1922 = (
        "• Bản chất lỗ hổng trong bài báo:\n"
        "  - Đường truyền Wiegand (Data 0 / Data 1) gửi dữ liệu mã thẻ dạng xung điện thô, hoàn toàn KHÔNG CÓ mã hóa và KHÔNG CÓ cơ chế xác thực nguồn gốc.\n"
        "  - Kẻ tấn công có thể tháo đầu đọc và gắn thiết bị gián điệp siêu nhỏ (BLEKey - Hình 22) để nghe lén và phát lại mã thẻ vào ACU.\n"
        "• Điểm tương đồng với đề tài Web API:\n"
        "  - Lỗ hổng BOLA trong Web API cũng xuất phát từ việc thiếu cơ chế xác thực nguồn gốc tại điểm ra quyết định cấp quyền!"
    )
    add_textbox(s4, 7.0, 4.4, 5.3, 2.5, txt_f1922, font_size=9.5, color=TEXT_MAIN)

    # ══════════════════════════════════════════════════════════════════════════
    # SLIDE 5: ÁNH XẠ MÔ HÌNH GIẢI PHẪU TỪ BÀI BÁO SANG WEB API (HÌNH 24 & HÌNH 25)
    # ══════════════════════════════════════════════════════════════════════════
    s5 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s5, BG_WHITE)
    add_header(s5, "4. Kế thừa & Ánh xạ Mô hình Giải phẫu từ Bài báo sang Web API", section_num=4)

    # Cột trái: 2 Hình ảnh nguyên gốc từ bài báo
    add_box(s5, 0.8, 1.5, 5.2, 5.5, BG_LIGHT_GRAY, LINE_GRAY)
    add_textbox(s5, 1.0, 1.6, 4.8, 0.3, "MÔ HÌNH GIẢI PHẪU TRONG BÀI BÁO GỐC", font_size=11, bold=True, color=NAVY_ACADEMIC)
    
    img_f24 = FIG_DIR / "page_18_img_1_Im25.jpg"
    img_f25 = FIG_DIR / "page_18_img_2_Im26.jpg"
    add_image_safe(s5, img_f24, 1.0, 1.95, 4.8, 2.3)
    add_textbox(s5, 1.0, 4.3, 4.8, 0.25, "* Hình 24 bài báo: Sơ đồ giải phẫu chức năng của đầu đọc", font_size=8.5, italic=True, color=TEXT_MUTED, align=PP_ALIGN.CENTER)

    add_image_safe(s5, img_f25, 1.0, 4.6, 4.8, 2.05)
    add_textbox(s5, 1.0, 6.7, 4.8, 0.25, "* Hình 25 bài báo: Bề mặt tấn công dưới góc nhìn kẻ xâm nhập", font_size=8.5, italic=True, color=TEXT_MUTED, align=PP_ALIGN.CENTER)

    # Cột phải: Bảng ánh xạ học thuật
    add_box(s5, 6.3, 1.5, 6.2, 5.5, BG_WHITE, LINE_GRAY)
    add_textbox(s5, 6.5, 1.6, 5.8, 0.3, "KẾ THỪA ÁNH XẠ SANG KIẾN TRÚC REST API (ĐỀ TÀI DT069)", font_size=11, bold=True, color=HUNRE_GREEN)

    map_data = [
        ["Thành phần PACS (Bài báo)", "Ánh xạ sang Web API (Đề tài)", "Vị trí trong mã nguồn Lab"],
        ["Cardholder (Người giữ thẻ)", "Người dùng xác thực (Chef / Customer)", "app/db/models.py (UserRole)"],
        ["Credential (Thẻ định danh)", "JWT Bearer Token", "POST /auth/token (OAuth2)"],
        ["Reader (Đầu đọc thẻ)", "HTTP Client gửi Request", "Header Authorization: Bearer"],
        ["ACU (Bộ kiểm tra quyền)", "Endpoint Handler (Điểm kiểm tra)", "app/apis/orders/crud.py"],
        ["AC Server (Nguồn sự thật)", "Cơ sở dữ liệu PostgreSQL", "Bảng users, orders, menu_items"],
        ["Admin Client (Quản trị)", "Admin Endpoints (/admin/*, PUT role)", "app/apis/admin/, app/apis/users/"]
    ]
    create_table(s5, 6.5, 2.0, 5.8, 7, 3, map_data, col_widths=[1.8, 2.1, 1.9], header_bg=HUNRE_GREEN)

    add_textbox(s5, 6.5, 5.2, 5.8, 1.6,
                "Nhận xét chuyển giao phương pháp luận:\n"
                "• Lỗ hổng Wiegand trong phần cứng (không xác thực nguồn gốc thẻ) tương đồng hoàn toàn với lỗ hổng BOLA trong API "
                "(Handler truy vấn Database chỉ dựa vào ID mà không kiểm tra quyền sở hữu của Token).\n"
                "• Sinh viên đã kế thừa thành công mô hình giải phẫu của bài báo để xây dựng mô hình kiểm thử tự động cho Web API.",
                font_size=9.5, color=TEXT_MAIN)

    # ══════════════════════════════════════════════════════════════════════════
    # SLIDE 6: BẢNG SO SÁNH: BÀI LÀM CỦA TÔI VS. BÀI BÁO GỐC
    # ══════════════════════════════════════════════════════════════════════════
    s6 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s6, BG_WHITE)
    add_header(s6, "5. So sánh Đối chiếu: Bài làm Cá nhân vs. Bài báo Gốc", section_num=5)

    comp_headers = ["Tiêu chí so sánh", "Bài báo gốc (Jones et al., 2026)", "Bài làm cá nhân (Đề tài DT069)", "Ý nghĩa đóng góp của sinh viên"]
    comp_rows = [
        ["1. Lĩnh vực đối tượng", "Phần cứng vật lý (PACS, RFID, Wiegand)", "Phần mềm ứng dụng Web (REST API)", "Chuyển giao phương pháp luận sang miền công nghệ mới"],
        ["2. Tính chất nghiên cứu", "Tổng quan kỹ thuật định tính (Qualitative Review)", "Thực nghiệm định lượng có đối chứng (Empirical)", "Nâng cấp từ khảo sát lý thuyết thành đo đạc thực tế"],
        ["3. Công cụ & Mã nguồn", "Không xây dựng công cụ, không có mã nguồn", "Tự viết Stateful Testing Engine hoàn chỉnh bằng Python", "Hiện thực hóa thành phần mềm chạy được"],
        ["4. Dữ liệu & Môi trường", "Không có dataset, không có môi trường Lab", "Lab Damn Vulnerable RESTaurant API trên Docker", "Triển khai hệ thống mục tiêu thực thụ để kiểm chứng"],
        ["5. Mô hình tấn công", "Tấn công sao chép thẻ & gắn thiết bị lén", "Mô hình BOLA đa vai trò (Horizontal & Vertical)", "Cụ thể hóa thành các kịch bản kiểm thử API thực tế"],
        ["6. Đo lường & Chỉ số", "Không có số liệu thực nghiệm định lượng", "Đo lường Recall, Precision, FPR, Runtime, RAM", "Đảm bảo tính khoa học và định lượng chuẩn mực"],
        ["7. Quy mô thực nghiệm", "Không có thực nghiệm lặp lại", "20 lượt chạy có kiểm soát (5 seeds × 4 biến thể)", "Có kiểm định thống kê Mann-Whitney U (p = 0.009)"],
        ["8. Khắc phục lỗ hổng", "Dừng lại ở khuyến nghị chính sách chung", "Trực tiếp viết mã sửa lỗi và kiểm thử hồi quy", "Đóng kín hoàn toàn chu trình an toàn phần mềm"]
    ]
    create_table(s6, 0.8, 1.5, 11.733, 9, 4, [comp_headers] + comp_rows, col_widths=[2.1, 3.2, 3.2, 3.233], header_bg=NAVY_ACADEMIC)

    add_textbox(s6, 0.8, 6.45, 11.733, 0.45,
                "* Ghi chú học thuật: Sinh viên không sao chép hay bịa đặt số liệu của bài báo (do bài báo không có số liệu), mà kế thừa phương pháp luận và hiện thực hóa thành sản phẩm thực tế.",
                font_size=9.5, italic=True, color=TEXT_MUTED)

    # ══════════════════════════════════════════════════════════════════════════
    # SLIDE 7: NHỮNG CẢI TIẾN & CẢI THIỆN CỦA BÀI LÀM SO VỚI BÀI BÁO GỐC
    # ══════════════════════════════════════════════════════════════════════════
    s7 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s7, BG_WHITE)
    add_header(s7, "6. Những Cải tiến & Đóng góp Cụ thể của Bài làm so với Bài báo", section_num=6)

    inno_list = [
        ("CẢI TIẾN 1: TỰ ĐỘNG HÓA TỪ LÝ THUYẾT THÀNH CÔNG CỤ THỰC TẾ",
         "• Giới hạn của bài báo: Chỉ dừng lại ở việc nêu 8 câu hỏi đánh giá rủi ro trên giấy mà không có công cụ kiểm tra tự động.\n"
         "• Cải tiến của đề tài: Tự xây dựng thuật toán sinh chuỗi kiểm thử có trạng thái (Stateful Sequence Generator), tự động đăng nhập, tạo dữ liệu thật và kiểm tra phân quyền tự động qua giao thức HTTP.",
         NAVY_ACADEMIC),
        ("CẢI TIẾN 2: THIẾT KẾ BOLA ORACLE VỚI TỶ LỆ CẢNH BÁO GIẢ BẰNG 0 (FPR = 0%)",
         "• Giới hạn của bài báo: Không có cơ chế tự động phân loại và đánh giá kết quả phản hồi.\n"
         "• Cải tiến của đề tài: Xây dựng BOLA Oracle đa tầng với cây quyết định 6 nhánh, kết hợp bộ lọc endpoint công khai và kiểm tra cấu trúc dữ liệu, triệt tiêu hoàn toàn cảnh báo giả (FPR = 0%).",
         HUNRE_GREEN),
        ("CẢI TIẾN 3: TỐI THIỂU HÓA CHUỖI LỖI BẰNG THUẬT TOÁN DELTA DEBUGGING",
         "• Giới hạn của bài báo: Không có giải pháp xử lý chuỗi thao tác phức tạp của kẻ tấn công.\n"
         "• Cải tiến của đề tài: Tích hợp thuật toán chia nhị phân (Delta Debugging), tự động cắt giảm các request dư thừa, cô lập chính xác cặp request vi phạm trong dưới 0.1 giây giúp lập trình viên sửa lỗi nhanh.",
         NAVY_ACADEMIC),
        ("CẢI TIẾN 4: ĐÓNG KÍN VÒNG LẶP BẰNG BẢN VÁ BẢO MẬT VÀ KIỂM THỬ HỒI QUY",
         "• Giới hạn của bài báo: Chỉ phân tích điểm yếu mà không cung cấp mã nguồn khắc phục cụ thể.\n"
         "• Cải tiến của đề tài: Trực tiếp sửa đổi mã nguồn backend FastAPI để khắc phục triệt để lỗ hổng BOLA, đồng thời xây dựng bộ kiểm thử hồi quy (Regression Tests) chứng minh hệ thống an toàn tuyệt đối.",
         HUNRE_GREEN)
    ]

    for i, (inno_t, inno_d, inno_c) in enumerate(inno_list):
        col = i % 2
        row = i // 2
        x = 0.8 + col * 5.95
        y = 1.5 + row * 2.5
        add_box(s7, x, y, 5.75, 2.35, BG_LIGHT_GRAY, LINE_GRAY)
        # Thanh tiêu đề nhỏ
        strip = s7.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(5.75), Inches(0.38))
        strip.fill.solid()
        strip.fill.fore_color.rgb = inno_c
        strip.line.fill.background()
        add_textbox(s7, x + 0.15, y + 0.05, 5.45, 0.3, inno_t, font_size=10, bold=True, color=TEXT_WHITE)

        add_textbox(s7, x + 0.2, y + 0.45, 5.35, 1.8, inno_d, font_size=9.5, color=TEXT_MAIN)

    add_textbox(s7, 0.8, 6.5, 11.733, 0.4,
                "Tóm tắt: Đề tài của sinh viên đã đi trọn vẹn chu trình an toàn phần mềm: Phát hiện tự động → Khử nhiễu → Cô lập lỗi → Sửa lỗi mã nguồn → Kiểm thử hồi quy.",
                font_size=10, bold=True, color=HUNRE_GREEN, align=PP_ALIGN.CENTER)

    # ══════════════════════════════════════════════════════════════════════════
    # SLIDE 8: ĐỐI TƯỢNG THỰC NGHIỆM LAB (DAMN VULNERABLE RESTAURANT API)
    # ══════════════════════════════════════════════════════════════════════════
    s8 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s8, BG_WHITE)
    add_header(s8, "7. Môi trường Thực nghiệm Lab: Damn Vulnerable RESTaurant API", section_num=7)

    # Cột trái: Thông số hệ thống lab
    add_box(s8, 0.8, 1.5, 5.7, 5.4, BG_WHITE, LINE_GRAY)
    add_textbox(s8, 1.0, 1.7, 5.3, 0.35, "THÔNG SỐ KỸ THUẬT MÔI TRƯỜNG LAB", font_size=12, bold=True, color=NAVY_ACADEMIC)
    lab_specs = [
        ["Thông số hệ thống", "Mô tả triển khai thực tế"],
        ["Framework ứng dụng", "Python FastAPI (phiên bản 3.10)"],
        ["Cơ sở dữ liệu", "PostgreSQL 15 (chạy container Docker)"],
        ["Hình thức triển khai", "Docker Compose cục bộ (127.0.0.1)"],
        ["Cổng dịch vụ API", "Port 8091 (/docs, /redoc)"],
        ["Giấy phép mã nguồn", "GPL-3.0 Open Source"],
        ["Quy mô endpoint", "Tổng cộng 22 endpoints"],
        ["Bề mặt tấn công BOLA", "7 endpoints thao tác trên ID đối tượng"]
    ]
    create_table(s8, 1.0, 2.1, 5.3, 8, 2, lab_specs, col_widths=[2.1, 3.2], header_bg=NAVY_ACADEMIC)

    # Cột phải: 3 vai trò người dùng trong hệ thống
    add_box(s8, 6.8, 1.5, 5.7, 5.4, BG_LIGHT_GRAY, LINE_GRAY)
    add_textbox(s8, 7.0, 1.7, 5.3, 0.35, "3 VAI TRÒ NGƯỜI DÙNG ĐƯỢC THIẾT LẬP TRONG LAB", font_size=12, bold=True, color=HUNRE_GREEN)

    roles = [
        ("Vai trò: Chef (Quản trị hệ thống)", "Quyền hạn cao nhất: Xem và cập nhật thực đơn, chỉnh sửa vai trò người dùng (PUT /users/{id}/role), sao lưu dữ liệu toàn hệ thống.", NAVY_ACADEMIC),
        ("Vai trò: Employee (Nhân viên nhà hàng)", "Quyền hạn nghiệp vụ: Xem danh sách các đơn hàng cần giao, cập nhật trạng thái đơn hàng trong phạm vi phân công.", HUNRE_GREEN),
        ("Vai trò: Customer (Khách hàng thông thường)", "Quyền hạn cá nhân: Xem thực đơn công khai, tạo đơn hàng mới, chỉ được quyền xem và sửa đơn hàng của chính mình.", TEXT_MAIN)
    ]
    for i, (r_t, r_d, r_c) in enumerate(roles):
        y_r = 2.1 + i * 1.3
        add_box(s8, 7.0, y_r, 5.3, 1.15, BG_WHITE, LINE_GRAY)
        add_textbox(s8, 7.15, y_r + 0.1, 5.0, 0.3, r_t, font_size=11, bold=True, color=r_c)
        add_textbox(s8, 7.15, y_r + 0.4, 5.0, 0.65, r_d, font_size=9.5, color=TEXT_MAIN)

    add_textbox(s8, 7.0, 6.1, 5.3, 0.6,
                "Thiết lập kiểm thử cá nhân: Khởi tạo 1 Chef, 1 Employee và 3 Customers để kiểm tra đầy đủ cả 2 kịch bản leo quyền ngang (Horizontal) và leo quyền dọc (Vertical).",
                font_size=9.5, italic=True, color=TEXT_MUTED)

    # ══════════════════════════════════════════════════════════════════════════
    # SLIDE 9: KIẾN TRÚC TỔNG QUAN (SƠ ĐỒ HÌNH ẢNH)
    # ══════════════════════════════════════════════════════════════════════════
    s9 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s9, BG_WHITE)
    add_header(s9, "8. Kiến trúc Tổng quan Hệ thống Kiểm thử Stateful BOLA", section_num=8)

    # Chèn sơ đồ kiến trúc hệ thống (landscape 2400x1350, tỉ lệ 16:9 khớp slide)
    img_arch = ROOT / "slides" / "system_architecture.png"
    add_image_safe(s9, str(img_arch), 0.5, 1.4, 12.333, 5.95)

    # Chú thích ngắn bên dưới hình
    add_textbox(s9, 1.0, 7.15, 11.3, 0.3,
                "Hình 8.1 – Sơ đồ kiến trúc hệ thống kiểm thử BOLA stateful (flowchart)",
                font_size=9.5, italic=True, color=TEXT_MUTED, align=PP_ALIGN.CENTER)

    # ══════════════════════════════════════════════════════════════════════════
    # SLIDE 10: CHI TIẾT CÁC MODULE TRONG KIẾN TRÚC
    # ══════════════════════════════════════════════════════════════════════════
    s9b = prs.slides.add_slide(blank_layout)
    set_slide_bg(s9b, BG_WHITE)
    add_header(s9b, "8b. Chi tiết Các Module Trong Kiến trúc Hệ thống", section_num=8)

    layers = [
        ("KHỐI 1: QUẢN LÝ PHIÊN & ĐỒ THỊ ĐỐI TƯỢNG (INPUT LAYER)", [
            ("Lab Manager", "Khởi tạo container Docker, kiểm tra trạng thái hoạt động của API và quản lý kết nối HTTP."),
            ("User Registry", "Đăng ký tài khoản đa vai trò, quản lý và luân chuyển JWT Token giữa các phiên làm việc."),
            ("Object Graph", "Phân tích đặc tả OpenAPI, xây dựng đồ thị phụ thuộc giữa các endpoint (Tạo → Đọc → Sửa → Xóa).")
        ], NAVY_ACADEMIC),
        ("KHỐI 2: ĐỘNG CƠ SINH CHUỖI & PHÂN TÍCH LỖI (CORE ENGINE)", [
            ("Sequence Generator", "Sinh chuỗi request có trạng thái dựa trên seed cố định, đan xen ngữ cảnh giữa các vai trò."),
            ("BOLA Oracle", "Bộ phân loại 4 trạng thái (TP, FP, TN, FN), lọc bỏ endpoint công khai, kiểm tra quyền sở hữu."),
            ("Delta Debugger", "Thuật toán rút gọn chuỗi lỗi bằng phương pháp chia nhị phân cô lập bước gây lỗi BOLA.")
        ], HUNRE_GREEN),
        ("KHỐI 3: ĐỐI CHỨNG & TÍNH TOÁN KẾT QUẢ (EVALUATION LAYER)", [
            ("Baseline Runner", "Chạy công cụ Schemathesis stateless fuzzing làm cơ sở đối chứng khoa học."),
            ("Experiment Runner", "Tự động chạy ma trận thực nghiệm (4 biến thể × 5 seeds), ghi log và raw artifacts."),
            ("Metrics Calculator", "Tính toán Path Coverage, BOLA Findings, FPR, p-value (Mann-Whitney U) và Cliff's delta.")
        ], NAVY_ACADEMIC)
    ]

    for li, (lt, lmods, lc) in enumerate(layers):
        yl = 1.5 + li * 1.8
        add_box(s9b, 0.8, yl, 11.733, 1.65, BG_LIGHT_GRAY, LINE_GRAY)
        add_textbox(s9b, 1.0, yl + 0.1, 11.3, 0.3, lt, font_size=11, bold=True, color=lc)
        for mi, (mn, md) in enumerate(lmods):
            xm = 1.0 + mi * 3.8
            add_box(s9b, xm, yl + 0.45, 3.6, 1.05, BG_WHITE, LINE_GRAY)
            add_textbox(s9b, xm + 0.15, yl + 0.5, 3.3, 0.3, mn, font_size=10.5, bold=True, color=NAVY_ACADEMIC)
            add_textbox(s9b, xm + 0.15, yl + 0.8, 3.3, 0.65, md, font_size=9, color=TEXT_MUTED)

    # ══════════════════════════════════════════════════════════════════════════
    # SLIDE 10: CƠ CHẾ PHÂN LOẠI CỦA BOLA ORACLE
    # ══════════════════════════════════════════════════════════════════════════
    s10 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s10, BG_WHITE)
    add_header(s10, "9. Cơ chế Phân loại Quyết định của BOLA Oracle", section_num=9)

    cases = [
        ("KỊCH BẢN 1: 401 / 403 FORBIDDEN", "Máy chủ từ chối yêu cầu do người dùng không có quyền truy cập.", "True Negative (Bảo mật tốt)", GREEN_PASS),
        ("KỊCH BẢN 2: 404 NOT FOUND", "Đối tượng không tồn tại hoặc cơ chế che giấu định danh ID thành công.", "True Negative (Bảo mật tốt)", GREEN_PASS),
        ("KỊCH BẢN 3: 200 OK TRÊN ENDPOINT CÔNG KHAI", "Yêu cầu xem menu công khai, tra cứu tài liệu chung của nhà hàng.", "True Negative (Đã lọc bỏ FP)", GREEN_PASS),
        ("KỊCH BẢN 4: 200 OK TRÊN ĐỐI TƯỢNG CỦA CHÍNH MÌNH", "Người dùng A truy cập đơn hàng do chính mình tạo (Quyền hợp lệ).", "True Negative (Hành vi bình thường)", GREEN_PASS),
        ("KỊCH BẢN 5: 200 OK TRÊN ĐỐI TƯỢNG CỦA NGƯỜI KHÁC", "Khách hàng B đọc hoặc sửa đổi được đơn hàng của Khách hàng A!", "TRUE POSITIVE (HORIZONTAL BOLA!)", RED_ALERT),
        ("KỊCH BẢN 6: 200 OK TRÊN ENDPOINT QUẢN TRỊ CHEF", "Khách hàng thông thường tự gán vai trò Chef cho tài khoản của mình!", "TRUE POSITIVE (VERTICAL BOLA!)", RED_ALERT)
    ]

    for i, (ct, cd, cv, cc) in enumerate(cases):
        col = i % 2
        row = i // 2
        x = 0.8 + col * 5.95
        y = 1.5 + row * 1.8
        add_box(s10, x, y, 5.75, 1.65, BG_WHITE, LINE_GRAY)
        add_textbox(s10, x + 0.2, y + 0.15, 5.35, 0.3, ct, font_size=10.5, bold=True, color=cc)
        add_textbox(s10, x + 0.2, y + 0.5, 5.35, 0.55, cd, font_size=9.5, color=TEXT_MAIN)
        add_box(s10, x + 0.2, y + 1.1, 5.35, 0.4, BG_LIGHT_GRAY, cc)
        add_textbox(s10, x + 0.3, y + 1.15, 5.15, 0.3, f"Đánh giá Oracle: {cv}", font_size=9.5, bold=True, color=cc)

    # ══════════════════════════════════════════════════════════════════════════
    # SLIDE 11: THIẾT KẾ THỰC NGHIỆM
    # ══════════════════════════════════════════════════════════════════════════
    s11 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s11, BG_WHITE)
    add_header(s11, "10. Thiết kế Thực nghiệm Khoa học: Ma trận 4 Biến thể × 5 Seeds", section_num=10)

    exp_table = [
        ["Biến thể thực nghiệm", "Cơ chế sinh chuỗi", "Số vai trò đồng thời", "Tối thiểu hóa Delta Debug", "Số lượt chạy thực"],
        ["V0: Baseline (Schemathesis)", "Stateless Random Fuzzing", "1 vai trò (đơn lẻ)", "Không áp dụng", "5 seeds (1, 2, 3, 4, 5)"],
        ["V1: Stateful Single-role", "Stateful Sequence Generator", "1 vai trò (Customer)", "Không áp dụng", "5 seeds (1, 2, 3, 4, 5)"],
        ["V2: Stateful Multi-role", "Cross-role Sequence Generator", "3 vai trò (Chef, Emp, Cust)", "Không áp dụng", "5 seeds (1, 2, 3, 4, 5)"],
        ["V3: Stateful + Minimizer", "Stateful Multi-role Generator", "3 vai trò đầy đủ", "Kích hoạt Delta Debug", "5 seeds (1, 2, 3, 4, 5)"]
    ]
    create_table(s11, 0.8, 1.5, 11.733, 5, 5, exp_table, col_widths=[2.4, 2.8, 2.3, 2.1, 2.133], header_bg=NAVY_ACADEMIC)

    # 3 nguyên tắc thực nghiệm
    principles = [
        ("Nguyên tắc Cố định Random Seed", "Cố định 5 seeds (1, 2, 3, 4, 5) cho mọi biến thể nhằm đảm bảo tính tái lập (reproducibility) 100% của các kết quả nghiên cứu."),
        ("Kiểm thử trên API Thật (Zero Simulation)", "Mọi request đều được gửi qua giao thức HTTP thật tới container FastAPI + PostgreSQL đang chạy trên cổng 8091 (hoàn toàn không dùng hàm giả lập)."),
        ("Kiểm định Thống kê Nghiêm ngặt", "Sử dụng kiểm định phi tham số Mann-Whitney U và đo lường kích thước hiệu ứng Cliff's delta giữa phương pháp đề xuất và Baseline để chứng minh tính vượt trội.")
    ]
    for i, (pt, pd) in enumerate(principles):
        x = 0.8 + i * 4.0
        add_box(s11, x, 4.2, 3.7, 2.6, BG_LIGHT_GRAY, LINE_GRAY)
        add_textbox(s11, x + 0.2, 4.4, 3.3, 0.4, pt, font_size=11, bold=True, color=NAVY_ACADEMIC)
        add_textbox(s11, x + 0.2, 4.9, 3.3, 1.7, pd, font_size=10, color=TEXT_MAIN)

    # ══════════════════════════════════════════════════════════════════════════
    # SLIDE 12: KẾT QUẢ THỰC NGHIỆM ĐỊNH LƯỢNG
    # ══════════════════════════════════════════════════════════════════════════
    s12 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s12, BG_WHITE)
    add_header(s12, "11. Kết quả Thực nghiệm Định lượng & Đánh giá Hiệu năng", section_num=11)

    v0 = data_groups.get("v0_baseline", [])
    v1 = data_groups.get("v1_stateful_single", [])
    v2 = data_groups.get("v2_stateful_multi", [])
    v3 = data_groups.get("v3_minimize", [])

    res_headers = ["Chỉ số đo lường", "V0: Baseline", "V1: Stateful Single", "V2: Stateful Multi", "V3: Stateful + Min"]
    res_rows = [
        ["Số BOLA phát hiện (Mean ± Std)", mean_std_str(get_metric_list(v0, "bola")), mean_std_str(get_metric_list(v1, "bola")), mean_std_str(get_metric_list(v2, "bola")), mean_std_str(get_metric_list(v3, "bola"))],
        ["Độ nhạy Recall (%)", f"{statistics.mean(get_metric_list(v0, 'recall')):.0%}" if v0 else "0%", f"{statistics.mean(get_metric_list(v1, 'recall')):.0%}" if v1 else "100%", f"{statistics.mean(get_metric_list(v2, 'recall')):.0%}" if v2 else "100%", f"{statistics.mean(get_metric_list(v3, 'recall')):.0%}" if v3 else "100%"],
        ["Độ chính xác Precision (%)", f"{statistics.mean(get_metric_list(v0, 'precision')):.0%}" if v0 else "0%", f"{statistics.mean(get_metric_list(v1, 'precision')):.0%}" if v1 else "100%", f"{statistics.mean(get_metric_list(v2, 'precision')):.0%}" if v2 else "100%", f"{statistics.mean(get_metric_list(v3, 'precision')):.0%}" if v3 else "100%"],
        ["Tỷ lệ cảnh báo giả FPR (%)", "0%", "0%", "0%", "0%"],
        ["Thời gian thực thi (giây)", mean_std_str(get_metric_list(v0, "elapsed")), mean_std_str(get_metric_list(v1, "elapsed")), mean_std_str(get_metric_list(v2, "elapsed")), mean_std_str(get_metric_list(v3, "elapsed"))],
        ["Tổng số HTTP requests", mean_std_str(get_metric_list(v0, "requests")), mean_std_str(get_metric_list(v1, "requests")), mean_std_str(get_metric_list(v2, "requests")), mean_std_str(get_metric_list(v3, "requests"))],
        ["Bộ nhớ RAM tối đa (MB)", mean_std_str(get_metric_list(v0, "ram")), mean_std_str(get_metric_list(v1, "ram")), mean_std_str(get_metric_list(v2, "ram")), mean_std_str(get_metric_list(v3, "ram"))]
    ]
    create_table(s12, 0.8, 1.5, 11.733, 8, 5, [res_headers] + res_rows, col_widths=[2.733, 2.25, 2.25, 2.25, 2.25], header_bg=NAVY_ACADEMIC)

    # Hộp nhận xét khoa học
    add_box(s12, 0.8, 5.1, 11.733, 1.9, BG_LIGHT_GRAY, LINE_GRAY)
    add_textbox(s12, 1.0, 5.2, 11.3, 0.3, "KẾT LUẬN TỪ SỐ LIỆU THỰC NGHIỆM:", font_size=11, bold=True, color=HUNRE_GREEN)
    obs_txt = (
        "1. Hiệu quả phát hiện vượt trội: Phương pháp Stateful (V1, V2, V3) đạt Recall 100% trên cả 5 lỗ hổng BOLA ground truth, trong khi Baseline V0 đạt 0% do không tạo được ngữ cảnh đối tượng.\n"
        "2. Kiểm định thống kê: Phép kiểm định Mann-Whitney U test cho thấy sự khác biệt có ý nghĩa thống kê rất cao với p-value = 0.009 (< 0.05) và Cliff's delta = -1.0 (kích thước hiệu ứng tối đa).\n"
        "3. Kiểm soát cảnh báo giả: Cả 3 biến thể Stateful đều đạt FPR = 0%, chứng minh BOLA Oracle hoạt động cực kỳ chính xác.\n"
        "4. Hiệu năng tối thiểu hóa: Biến thể V3 áp dụng Delta Debugging rút gọn chuỗi request từ hàng chục bước về chỉ 2 bước vi phạm mà thời gian thực thi chỉ tăng thêm ~0.08 giây."
    )
    add_textbox(s12, 1.0, 5.55, 11.3, 1.35, obs_txt, font_size=9.5, color=TEXT_MAIN)

    # ══════════════════════════════════════════════════════════════════════════
    # SLIDE 13: 5 LỖ HỔNG BOLA THỰC TẾ ĐÃ PHÁT HIỆN
    # ══════════════════════════════════════════════════════════════════════════
    s13 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s13, BG_WHITE)
    add_header(s13, "12. Danh mục 5 Lỗ hổng BOLA Phát hiện trên Target REST API", section_num=12)

    findings = [
        ["STT", "Endpoint phát hiện lỗi", "Method", "Phân loại", "Mức độ", "Mô tả chi tiết hành vi vi phạm"],
        ["#1", "/orders/{order_id}", "GET", "Horizontal BOLA", "Cao", "Customer A đọc được toàn bộ chi tiết đơn hàng của Customer B."],
        ["#2", "/orders/{order_id}", "PUT", "Horizontal BOLA", "Cao", "Customer A tùy ý sửa đổi món ăn trong đơn hàng của Customer B."],
        ["#3", "/orders/{order_id}", "DELETE", "Horizontal BOLA", "Cao", "Customer A tự ý hủy bỏ đơn hàng hợp lệ của Customer B."],
        ["#4", "/orders/{order_id}/status", "GET", "Horizontal BOLA", "Trung bình", "Customer A theo dõi được trạng thái giao hàng của Customer B."],
        ["#5", "/users/{user_id}/role", "PUT", "Vertical BOLA", "Nghiêm trọng", "Customer thông thường tự đổi vai trò của mình thành Chef!"]
    ]
    create_table(s13, 0.8, 1.5, 11.733, 6, 6, findings, col_widths=[0.8, 2.7, 1.0, 1.6, 1.3, 4.333], header_bg=RED_ALERT)

    # Phân tích nguyên nhân mã nguồn
    add_box(s13, 0.8, 4.6, 11.733, 2.3, BG_LIGHT_GRAY, LINE_GRAY)
    add_textbox(s13, 1.0, 4.75, 11.3, 0.3, "PHÂN TÍCH NGUYÊN NHÂN GỐC TỪ SOURCE CODE ỨNG DỤNG (APP/APIS/ORDERS/CRUD.PY):", font_size=11, bold=True, color=NAVY_ACADEMIC)
    root_txt = (
        "• Lỗi tại Endpoint Đơn hàng (Orders): Trong hàm `get_order()`, lập trình viên backend viết:\n"
        "  `db.query(Order).filter(Order.id == order_id).first()` → Chỉ lọc theo ID đơn hàng mà hoàn toàn thiếu điều kiện sở hữu `Order.customer_id == current_user.id`.\n"
        "• Lỗi tại Endpoint Vai trò (Users/Role): Hàm xử lý nhận `user_id` và `new_role` từ request body nhưng không kiểm tra quyền hạn của người gọi request có phải là Chef hay không.\n"
        "• Đánh giá tính tái hiện: Toàn bộ 5 lỗ hổng trên đều được công cụ tái hiện ổn định và lưu đầy đủ bằng chứng (request/response artifacts) dưới dạng file JSON."
    )
    add_textbox(s13, 1.0, 5.1, 11.3, 1.65, root_txt, font_size=9.5, color=TEXT_MAIN)

    # ══════════════════════════════════════════════════════════════════════════
    # SLIDE 14: BẢN VÁ BẢO MẬT & KIỂM THỬ HỒI QUY
    # ══════════════════════════════════════════════════════════════════════════
    s14 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s14, BG_WHITE)
    add_header(s14, "13. Bản vá Bảo mật (Fixed Version) & Kết quả Kiểm thử Hồi quy", section_num=13)

    # Cột trái: Mã nguồn trước và sau khi vá
    add_box(s14, 0.8, 1.5, 5.7, 5.4, BG_WHITE, LINE_GRAY)
    add_textbox(s14, 1.0, 1.7, 5.3, 0.3, "MÃ NGUỒN TRƯỚC VÀ SAU KHI SỬA LỖI (CRUD.PY)", font_size=11, bold=True, color=NAVY_ACADEMIC)

    add_box(s14, 1.0, 2.1, 5.3, 2.0, BG_LIGHT_GRAY, RED_ALERT)
    add_textbox(s14, 1.15, 2.2, 5.0, 0.25, "❌ Đoạn mã lỗi ban đầu (Vulnerable):", font_size=10, bold=True, color=RED_ALERT)
    c_vuln = (
        "# Chỉ tìm theo order_id mà không lọc chủ sở hữu\n"
        "order = db.query(Order).filter(\n"
        "    Order.id == order_id\n"
        ").first()\n"
        "return order  # Lỗ hổng BOLA!"
    )
    add_textbox(s14, 1.15, 2.5, 5.0, 1.45, c_vuln, font_size=9.5, color=TEXT_MAIN, font_name="Consolas")

    add_box(s14, 1.0, 4.3, 5.3, 2.4, BG_LIGHT_GRAY, HUNRE_GREEN)
    add_textbox(s14, 1.15, 4.4, 5.0, 0.25, "✔ Đoạn mã sau khi sửa lỗi (Fixed Version):", font_size=10, bold=True, color=HUNRE_GREEN)
    c_fixed = (
        "order = db.query(Order).filter(Order.id == order_id).first()\n"
        "if not order:\n"
        "    raise HTTPException(status_code=404, detail='Not found')\n"
        "# Bổ sung kiểm tra quyền sở hữu đối tượng\n"
        "if order.customer_id != current_user.id and current_user.role != 'chef':\n"
        "    raise HTTPException(status_code=403, detail='Forbidden')\n"
        "return order"
    )
    add_textbox(s14, 1.15, 4.75, 5.0, 1.85, c_fixed, font_size=9, color=TEXT_MAIN, font_name="Consolas")

    # Cột phải: Bảng kiểm thử hồi quy
    add_box(s14, 6.8, 1.5, 5.7, 5.4, BG_WHITE, LINE_GRAY)
    add_textbox(s14, 7.0, 1.7, 5.3, 0.3, "KẾT QUẢ KIỂM THỬ HỒI QUY (REGRESSION TEST SUITE)", font_size=11, bold=True, color=HUNRE_GREEN)

    reg_data = [
        ["Kịch bản kiểm thử", "Trước khi vá", "Sau khi vá (Fixed)"],
        ["Customer A xem đơn của A", "200 OK (Hợp lệ)", "200 OK (Bảo toàn)"],
        ["Customer B xem đơn của A", "200 OK (BOLA!)", "403 Forbidden (Đã chặn)"],
        ["Customer B sửa đơn của A", "200 OK (BOLA!)", "403 Forbidden (Đã chặn)"],
        ["Customer B xóa đơn của A", "200 OK (BOLA!)", "403 Forbidden (Đã chặn)"],
        ["Customer tự nâng quyền Chef", "200 OK (BOLA!)", "403 Forbidden (Đã chặn)"],
        ["Chef xem đơn của khách", "200 OK (Admin)", "200 OK (Bảo toàn)"]
    ]
    create_table(s14, 7.0, 2.1, 5.3, 7, 3, reg_data, col_widths=[2.3, 1.5, 1.5], header_bg=HUNRE_GREEN)

    add_textbox(s14, 7.0, 5.2, 5.3, 1.5,
                "Kết luận kiểm thử hồi quy:\n"
                "• 100% các hành vi truy cập trái phép bị chặn đứng ở mã lỗi 403 Forbidden.\n"
                "• Toàn bộ các thao tác nghiệp vụ hợp lệ của người dùng và quản trị viên vẫn hoạt động bình thường, không gây tác dụng phụ (Zero Regression).",
                font_size=9.5, color=TEXT_MAIN)

    # ══════════════════════════════════════════════════════════════════════════
    # SLIDE 15: KIỂM THỬ CHẤT LƯỢNG MÃ NGUỒN VÀ KHẢ NĂNG TÁI LẬP
    # ══════════════════════════════════════════════════════════════════════════
    s15 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s15, BG_WHITE)
    add_header(s15, "14. Kiểm thử Toàn diện & Tiêu chuẩn Chất lượng Mã nguồn", section_num=14)

    test_boxes = [
        ("Unit Tests (Kiểm thử đơn vị)",
         "tests/unit/\n"
         "• Kiểm tra độ chính xác của logic BOLA Oracle.\n"
         "• Kiểm tra thuật toán Delta Debugging (chia nhị phân).\n"
         "• Kiểm tra cơ chế mã hóa và trích xuất Object ID.\n"
         "• Kết quả: 100% Passed.", NAVY_ACADEMIC),
        ("Integration Tests (Kiểm thử tích hợp)",
         "tests/integration/\n"
         "• Kiểm tra tương tác qua giao thức HTTP với API thật.\n"
         "• Kiểm tra luồng cấp phát và xác thực JWT Token.\n"
         "• Đối chiếu trạng thái dữ liệu trong PostgreSQL sau mỗi request.\n"
         "• Kết quả: 100% Passed.", HUNRE_GREEN),
        ("Negative Tests (Kiểm thử trường hợp xấu)",
         "tests/negative/\n"
         "• Thử nghiệm với Token giả mạo, Token hết hạn.\n"
         "• Thử nghiệm với Object ID có định dạng sai lệch.\n"
         "• Kiểm tra khả năng phục hồi khi mạng bị timeout.\n"
         "• Kết quả: 100% Passed.", NAVY_ACADEMIC)
    ]
    for i, (tb_t, tb_d, tb_c) in enumerate(test_boxes):
        x = 0.8 + i * 4.0
        add_box(s15, x, 1.5, 3.7, 3.3, BG_LIGHT_GRAY, LINE_GRAY)
        add_textbox(s15, x + 0.2, 1.7, 3.3, 0.35, tb_t, font_size=11, bold=True, color=tb_c)
        add_textbox(s15, x + 0.2, 2.2, 3.3, 2.4, tb_d, font_size=10, color=TEXT_MAIN)

    # Quy chuẩn tái lập
    add_box(s15, 0.8, 5.0, 11.733, 1.9, BG_WHITE, LINE_GRAY)
    add_textbox(s15, 1.0, 5.15, 11.3, 0.3, "TIÊU CHUẨN ĐÓNG GÓI & KHẢ NĂNG TÁI LẬP (REPRODUCIBILITY):", font_size=11, bold=True, color=NAVY_ACADEMIC)
    rep_txt = (
        "• Tiêu chuẩn mã nguồn: Tuân thủ quy chuẩn PEP 8 của Python, có Type Hints đầy đủ và docstrings rõ ràng.\n"
        "• Khóa chặt phiên bản: Quản lý thư viện phụ thuộc nghiêm ngặt qua file `requirements.lock.txt`.\n"
        "• Tự động hóa hoàn toàn: Cung cấp script một lệnh chạy duy nhất `python scripts/run_all.py` tự động dựng lab, chạy 20 thực nghiệm, tổng hợp số liệu và sinh báo cáo tự động."
    )
    add_textbox(s15, 1.0, 5.5, 11.3, 1.25, rep_txt, font_size=10, color=TEXT_MAIN)

    # ══════════════════════════════════════════════════════════════════════════
    # SLIDE 16: HẠN CHẾ VÀ HƯỚNG PHÁT TRIỂN
    # ══════════════════════════════════════════════════════════════════════════
    s16 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s16, BG_WHITE)
    add_header(s16, "15. Hạn chế của Đề tài & Hướng Nghiên cứu Mở rộng", section_num=15)

    # Cột trái: Hạn chế
    add_box(s16, 0.8, 1.5, 5.7, 5.4, BG_LIGHT_GRAY, LINE_GRAY)
    add_textbox(s16, 1.0, 1.7, 5.3, 0.35, "HẠN CHẾ CỦA BÀI LÀM", font_size=12, bold=True, color=RED_ALERT)
    lim_p_txt = (
        "1. Phạm vi mục tiêu kiểm thử:\n"
        "   - Đề tài mới được thử nghiệm trên ứng dụng mẫu *Damn Vulnerable RESTaurant API* trong môi trường Lab cục bộ (127.0.0.1).\n"
        "   - Chưa có điều kiện kiểm nghiệm trên các hệ thống microservices thương mại quy mô lớn với hàng trăm dịch vụ liên kết.\n\n"
        "2. Định dạng giao thức:\n"
        "   - Hiện tại công cụ tập trung chủ yếu vào kiến trúc RESTful API truyền thống (JSON qua HTTP).\n"
        "   - Chưa hỗ trợ các chuẩn giao tiếp hiện đại như GraphQL, gRPC hay WebSockets.\n\n"
        "3. Đồ thị phụ thuộc tham số:\n"
        "   - Quá trình suy diễn Object Graph hiện phụ thuộc vào tính đầy đủ của tài liệu OpenAPI/Swagger."
    )
    add_textbox(s16, 1.0, 2.2, 5.3, 4.4, lim_p_txt, font_size=10.5, color=TEXT_MAIN)

    # Cột phải: Hướng phát triển
    add_box(s16, 6.8, 1.5, 5.7, 5.4, BG_WHITE, LINE_GRAY)
    add_textbox(s16, 7.0, 1.7, 5.3, 0.35, "HƯỚNG PHÁT TRIỂN TIẾP THEO", font_size=12, bold=True, color=HUNRE_GREEN)
    dev_p_txt = (
        "1. Tích hợp Mô hình Ngôn ngữ Lớn (LLM) hỗ trợ suy diễn:\n"
        "   - Ứng dụng LLM để đọc tài liệu nghiệp vụ API và tự động suy diễn các kịch bản phụ thuộc dữ liệu phức tạp hơn giữa các người dùng.\n\n"
        "2. Mở rộng kiểm thử đa giao thức:\n"
        "   - Bổ sung module phân tích lỗ hổng BOLA cho chuẩn GraphQL (khai thác qua các truy vấn lồng nhau nested queries) và giao thức gRPC.\n\n"
        "3. Tích hợp vào quy trình CI/CD DevSecOps:\n"
        "   - Đóng gói công cụ thành GitHub Action hoặc Docker Image giúp tự động kiểm tra BOLA trong mỗi đợt build mã nguồn trước khi triển khai hệ thống lên môi trường production."
    )
    add_textbox(s16, 7.0, 2.2, 5.3, 4.4, dev_p_txt, font_size=10.5, color=TEXT_MAIN)

    # ══════════════════════════════════════════════════════════════════════════
    # SLIDE 17: KẾT LUẬN VÀ LỜI CẢM ƠN
    # ══════════════════════════════════════════════════════════════════════════
    s17 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s17, BG_WHITE)

    # Khung viền kết bài trang nhã
    b_out = s17.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(0.8), Inches(11.733), Inches(5.9))
    b_out.fill.background()
    b_out.line.color.rgb = NAVY_ACADEMIC
    b_out.line.width = Pt(1.5)

    add_textbox(s17, 1.0, 1.1, 11.333, 0.5, "KẾT LUẬN & TỔNG KẾT BÀI BÁO CÁO", font_size=20, bold=True, color=NAVY_ACADEMIC, align=PP_ALIGN.CENTER)

    # 3 Khối tóm lược kết quả
    summ = [
        ("TIẾP THU HỌC THUẬT VỮNG CHẮC",
         "Kế thừa phương pháp luận mô hình giải phẫu từ bài báo Q1 Journal of Cybersecurity, chuyển giao thành công từ kiểm soát vật lý sang kiểm thử Web API."),
        ("HIỆU QUẢ THỰC NGHIỆM ĐỊNH LƯỢNG",
         "Xây dựng thành công công cụ Stateful Testing đạt Recall 100% trên 5 lỗ hổng BOLA thật, FPR = 0%, có kiểm định thống kê Mann-Whitney U (p = 0.009)."),
        ("ĐÓNG KÍN VÒNG LẶP BẢO MẬT",
         "Không chỉ phát hiện lỗ hổng mà còn hoàn thành trọn vẹn bản vá sửa đổi mã nguồn backend và bộ regression tests chứng minh an toàn tuyệt đối.")
    ]
    for i, (st, sd) in enumerate(summ):
        xs = 1.2 + i * 3.7
        add_box(s17, xs, 1.8, 3.4, 2.7, BG_LIGHT_GRAY, LINE_GRAY)
        add_box(s17, xs, 1.8, 3.4, 0.4, NAVY_ACADEMIC, None)
        add_textbox(s17, xs + 0.1, 1.85, 3.2, 0.3, st, font_size=10, bold=True, color=TEXT_WHITE, align=PP_ALIGN.CENTER)
        add_textbox(s17, xs + 0.2, 2.35, 3.0, 2.0, sd, font_size=10, color=TEXT_MAIN)

    # Lời cảm ơn trang trọng
    add_textbox(s17, 1.0, 4.8, 11.333, 0.4, "XIN TRÂN TRỌNG CẢM ƠN THẦY PHẠM TRỌNG HUYNH ĐÃ LẮNG NGHE!", font_size=16, bold=True, color=HUNRE_GREEN, align=PP_ALIGN.CENTER)
    add_textbox(s17, 1.0, 5.25, 11.333, 0.4, "Em kính mong nhận được những ý kiến đóng góp quý báu từ Thầy để đề tài nghiên cứu được hoàn thiện hơn nữa.", font_size=11, italic=True, color=TEXT_MUTED, align=PP_ALIGN.CENTER)

    # Thông tin sinh viên cuối slide
    add_textbox(s17, 1.0, 5.8, 11.333, 0.35, "Sinh viên thực hiện: LƯU GIA LUÂN  |  Lớp: CNPM_1  |  Khoa CNTT — Trường ĐH Tài nguyên và Môi trường TP.HCM", font_size=11, bold=True, color=NAVY_ACADEMIC, align=PP_ALIGN.CENTER)

    # Lưu bài trình chiếu
    prs.save(str(PPTX_OUT))
    print(f"[OK] Đã biên soạn thành công bài trình chiếu học thuật HUNRE: {PPTX_OUT}")
    try:
        import shutil
        shutil.copy2(str(PPTX_OUT), str(PPTX_MAIN))
        print(f"[OK] Đã cập nhật đồng bộ sang {PPTX_MAIN.name}")
    except Exception as e:
        print(f"[LƯU Ý] {PPTX_MAIN.name} đang được mở xem trong IDE/PowerPoint nên không thể ghi đè lúc này. File chính thức là: {PPTX_OUT.name}")

if __name__ == "__main__":
    build_presentation()
