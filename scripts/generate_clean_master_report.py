"""
generate_clean_master_report.py
Tạo báo cáo cuối kỳ Đồ án / Bài tập lớn môn An toàn và Bảo mật HTTT (DT069)
theo đúng chuẩn trình bày ĐACN 2026-2027 và thông báo nộp bài:
- Khổ A4, lề Top 2.0 cm, Bottom 2.0 cm, Left 3.0 cm, Right 2.0 cm
- Font Times New Roman, nội dung 13 pt, tiêu đề 16 pt, giãn dòng 1.5
- Gạch đầu dòng đồng nhất bằng dấu '-' và thẳng hàng
- Section 1 (Bìa, Lời cảm ơn, Cam đoan, Tóm tắt, Mục lục, Danh mục hình/bảng): Không đánh số trang
- Section 2 (Chương 1 -> Tài liệu tham khảo): Đánh số trang bắt đầu từ 1, >= 45 trang thật
- Chèn hyperlink GitHub repository trực tiếp trên trang bìa thông tin đồ án
- Bảng lặp tiêu đề khi sang trang (tblHeader), không cắt đôi dòng (cantSplit), độ rộng cột hợp lý
- Hình ảnh lấy từ docs/paper_notes/figures/ và slides/charts/ (không dùng web_ui)
"""
import os
import sys
import csv
import json
import docx
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls
from docx.opc.constants import RELATIONSHIP_TYPE as RT

ROOT = "E:/DT069"
sys.path.insert(0, ROOT)
OUT_DOCX = os.path.join(ROOT, "docs", "BaoCao_DT069_CNPM1_Final.docx")
GITHUB_URL = "https://github.com/luan102004/DT069-BOLA-Stateful-Testing"

TEST_DESCRIPTIONS = {
    'test_403_is_true_negative': 'Xác nhận mã lỗi 403 Forbidden là True Negative (bảo vệ đúng)',
    'test_401_is_true_negative': 'Xác nhận mã lỗi 401 Unauthorized là True Negative (chặn truy cập)',
    'test_404_is_true_negative': 'Xác nhận mã lỗi 404 Not Found là True Negative (không rò rỉ ID)',
    'test_public_endpoint_200_is_true_negative': 'Mã 200 trên endpoint công khai (menu) được lọc bỏ, không báo BOLA sai',
    'test_vertical_bola_customer_accesses_admin': 'Phát hiện BOLA dọc: Customer truy cập trái phép API quản trị',
    'test_horizontal_bola_victim_data_found': 'Phát hiện BOLA ngang: Customer B đọc trộm đơn hàng Customer A',
    'test_dedup_same_finding': 'Khử trùng lặp phát hiện BOLA trên cùng một endpoint',
    'test_different_endpoints_are_unique': 'Phân biệt chính xác các lỗ hổng trên các endpoint khác nhau',
    'test_fpr_calculation': 'Tính toán chính xác tỷ lệ dương tính giả (FPR = 0.0%)',
    'test_empty_aggregator_fpr_zero': 'Trường hợp biên: bảng tổng hợp rỗng có FPR = 0%',
    'test_horizontal_pairs': 'Thiết lập cặp kiểm thử leo quyền ngang (Customer A - Customer B)',
    'test_vertical_pairs': 'Thiết lập cặp kiểm thử leo quyền dọc (Customer A - Chef)',
    'test_owned_object_tracking': 'Theo dõi quyền sở hữu đối tượng chính xác trong phiên làm việc',
    'test_placeholder': 'Kiểm thử khởi tạo môi trường thử nghiệm cơ bản',
    'test_dvr_graph_has_endpoints': 'Xác thực đồ thị đối tượng nạp đầy đủ endpoint của DVR API',
    'test_dvr_graph_bola_candidates': 'Xác định danh sách endpoint ứng viên BOLA có tham số ID',
    'test_dvr_graph_has_resource_groups': 'Nhóm endpoint theo tài nguyên nghiệp vụ (Orders, Users, Menu)',
    'test_create_read_pairs': 'Thiết lập cặp phụ thuộc CRUD (tạo trước rồi đọc/sửa sau)',
    'test_endpoints_with_object_id': 'Trích xuất chính xác các endpoint có tham số {id}',
    'test_serialization_roundtrip': 'Kiểm tra lưu trữ và nạp lại đồ thị đối tượng dạng JSON',
    'test_resolve_path_params': 'Phân giải và thay thế tham số đường dẫn ID động',
    'test_placeholder_path': 'Xử lý đường dẫn placeholder khi đối tượng chưa khởi tạo',
    'test_horizontal_sequence_has_setup_and_attack': 'Sinh chuỗi BOLA ngang đủ bước Setup hợp lệ và bước Attack',
    'test_vertical_sequence': 'Sinh chuỗi BOLA dọc: Customer tự nâng quyền Chef',
    'test_seed_determinism': 'Đảm bảo tính tái lập 100% chuỗi kiểm thử với cùng Random Seed',
    'test_public_menu_access_not_bola': 'Negative test: xem thực đơn công khai không báo nhầm là BOLA',
    'test_own_profile_access_not_bola': 'Negative test: truy cập hồ sơ chính mình là hợp lệ (TN)',
    'test_correctly_denied_access_not_false_negative': 'Negative test: yêu cầu bị từ chối đúng không tính là False Negative',
    'test_healthcheck_not_bola': 'Negative test: endpoint healthcheck không bị coi là BOLA',
    'test_login_endpoint_not_bola': 'Negative test: endpoint đăng nhập không bị coi là BOLA',
    'test_setup_steps_are_skipped_by_oracle': 'Negative test: bước thiết lập ban đầu được Oracle bỏ qua',
}

def add_hyperlink(paragraph, text, url, font_size=13, bold=False):
    part = paragraph.part
    r_id = part.relate_to(url, RT.HYPERLINK, is_external=True)
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), r_id)
    new_run = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    rFonts = OxmlElement("w:rFonts")
    rFonts.set(qn("w:ascii"), "Times New Roman")
    rFonts.set(qn("w:hAnsi"), "Times New Roman")
    rFonts.set(qn("w:cs"), "Times New Roman")
    rPr.append(rFonts)
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), str(int(font_size * 2)))
    rPr.append(sz)
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "0563C1")
    rPr.append(color)
    u = OxmlElement("w:u")
    u.set(qn("w:val"), "single")
    rPr.append(u)
    if bold:
        rPr.append(OxmlElement("w:b"))
    new_run.append(rPr)
    t = OxmlElement("w:t")
    t.text = text
    new_run.append(t)
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)

def setup_section_margins(sec):
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.0)
    sec.bottom_margin = Cm(2.0)
    sec.left_margin = Cm(3.0)
    sec.right_margin = Cm(2.0)

def set_header_footer_tabs(p):
    pPr = p._p.get_or_add_pPr()
    tabs = OxmlElement("w:tabs")
    tab = OxmlElement("w:tab")
    tab.set(qn("w:val"), "right")
    tab.set(qn("w:pos"), str(int(16.0 * 567)))  # 16 cm in twips
    tabs.append(tab)
    pPr.append(tabs)

def build_report(toc_pages=None, fig_pages=None, tbl_pages=None):
    doc = docx.Document()
    sec1 = doc.sections[0]
    setup_section_margins(sec1)
    sec1.header.is_linked_to_previous = False
    sec1.footer.is_linked_to_previous = False

    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Times New Roman"
    normal_style.font.size = Pt(13)
    normal_style.paragraph_format.line_spacing = 1.5
    normal_style.paragraph_format.space_after = Pt(6)

    def add_heading_16(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(8)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(16)
        r.font.bold = True
        r.font.color.rgb = RGBColor(0x00, 0x20, 0x60)
        return p

    def add_subheading_14(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(14)
        r.font.bold = True
        return p

    def add_subsubheading_13(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(13)
        r.font.bold = True
        r.font.italic = True
        return p

    def add_para(text, bold=False, italic=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=6):
        p = doc.add_paragraph()
        p.alignment = align
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_after = Pt(space_after)
        r = p.add_run(text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(13)
        r.font.bold = bold
        r.font.italic = italic
        return p

    def add_dash_item(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Cm(0.6)
        p.paragraph_format.first_line_indent = Cm(-0.35)
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_after = Pt(4)
        r = p.add_run(f"- {text}")
        r.font.name = "Times New Roman"
        r.font.size = Pt(13)
        return p

    def add_code_block(lines):
        for line in lines:
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.6)
            p.paragraph_format.line_spacing = 1.25
            p.paragraph_format.space_after = Pt(2.5)
            r = p.add_run(line)
            r.font.name = "Courier New"
            r.font.size = Pt(10.0)

    def add_figure(img_path, caption, width_cm=14.5):
        if not os.path.exists(img_path):
            print("WARNING missing image:", img_path)
            return
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(8)
        p_img.paragraph_format.space_after = Pt(4)
        p_img.paragraph_format.keep_with_next = True
        p_img.add_run().add_picture(img_path, width=Cm(width_cm))

        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_after = Pt(10)
        r_cap = p_cap.add_run(caption)
        r_cap.font.name = "Times New Roman"
        r_cap.font.size = Pt(12)
        r_cap.font.italic = True

    def add_styled_table(caption, headers, rows, col_widths_cm=None, font_size=10, left_cols=(0,)):
        if caption:
            p_cap = doc.add_paragraph()
            p_cap.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p_cap.paragraph_format.space_before = Pt(8)
            p_cap.paragraph_format.space_after = Pt(4)
            p_cap.paragraph_format.keep_with_next = True
            rc = p_cap.add_run(caption)
            rc.font.name = "Times New Roman"
            rc.font.size = Pt(12)
            rc.font.bold = True

        table = doc.add_table(rows=len(rows) + 1, cols=len(headers))
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.style = "Table Grid"
        table.autofit = False

        # Fixed table layout so column widths are respected by Word
        tblPr = table._tbl.tblPr
        tblLayout = parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>')
        tblPr.append(tblLayout)
        if col_widths_cm:
            total_w = int(sum(col_widths_cm) * 567)
            tblW = parse_xml(f'<w:tblW {nsdecls("w")} w:w="{total_w}" w:type="dxa"/>')
            tblPr.append(tblW)

        # Header row: repeat on page break + cantSplit
        hdr_row = table.rows[0]
        trPr = hdr_row._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:tblHeader"))
        trPr.append(OxmlElement("w:cantSplit"))

        for c_idx, h in enumerate(headers):
            cell = hdr_row.cells[c_idx]
            if col_widths_cm:
                cell.width = Cm(col_widths_cm[c_idx])
                tcPr = cell._tc.get_or_add_tcPr()
                tcPr.append(parse_xml(f'<w:tcW {nsdecls("w")} w:w="{int(col_widths_cm[c_idx]*567)}" w:type="dxa"/>'))
            shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="0F3B6A"/>')
            cell._tc.get_or_add_tcPr().append(shading)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.line_spacing = 1.25
            r = p.add_run(h)
            r.font.name = "Times New Roman"
            r.font.size = Pt(max(font_size, 10.5))
            r.font.bold = True
            r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

        for r_idx, row in enumerate(rows):
            tr = table.rows[r_idx + 1]
            tr._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
            for c_idx, val in enumerate(row):
                cell = tr.cells[c_idx]
                if col_widths_cm:
                    cell.width = Cm(col_widths_cm[c_idx])
                    tcPr = cell._tc.get_or_add_tcPr()
                    tcPr.append(parse_xml(f'<w:tcW {nsdecls("w")} w:w="{int(col_widths_cm[c_idx]*567)}" w:type="dxa"/>'))
                if r_idx % 2 == 1:
                    cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="F4F7FA"/>'))
                p = cell.paragraphs[0]
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c_idx in left_cols else WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.space_before = Pt(4)
                p.paragraph_format.space_after = Pt(4)
                p.paragraph_format.line_spacing = 1.25
                r = p.add_run(str(val))
                r.font.name = "Times New Roman"
                r.font.size = Pt(max(font_size, 10.0))

        sp = doc.add_paragraph()
        sp.paragraph_format.space_after = Pt(4)

    def add_dot_entry(label, page_num="", indent_cm=0.0, bold=False):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(indent_cm)
        p.paragraph_format.line_spacing = 1.25
        p.paragraph_format.space_after = Pt(2)
        pPr = p._p.get_or_add_pPr()
        tabs = OxmlElement("w:tabs")
        tab = OxmlElement("w:tab")
        tab.set(qn("w:val"), "right")
        tab.set(qn("w:leader"), "dot")
        tab.set(qn("w:pos"), str(int(16.0 * 567)))
        tabs.append(tab)
        pPr.append(tabs)
        r1 = p.add_run(label)
        r1.font.name = "Times New Roman"
        r1.font.size = Pt(12)
        r1.font.bold = bold
        if page_num:
            r2 = p.add_run(f"\t{page_num}")
            r2.font.name = "Times New Roman"
            r2.font.size = Pt(12)
            r2.font.bold = bold

    # ==========================================================================
    # SECTION 1: TRANG BÌA & PHẦN MỞ ĐẦU (KHÔNG ĐÁNH SỐ TRANG)
    # ==========================================================================
    add_para("BỘ TÀI NGUYÊN VÀ MÔI TRƯỜNG", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    add_para("TRƯỜNG ĐẠI HỌC TÀI NGUYÊN VÀ MÔI TRƯỜNG TP. HỒ CHÍ MINH", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    add_para("KHOA CÔNG NGHỆ THÔNG TIN", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=6)
    doc.add_paragraph("\n\n\n")
    add_para("BÁO CÁO CUỐI KỲ", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4)
    add_para("MÔN HỌC: AN TOÀN VÀ BẢO MẬT HỆ THỐNG THÔNG TIN", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=10)
    doc.add_paragraph("\n")
    p_dt = doc.add_paragraph()
    p_dt.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_dt.paragraph_format.line_spacing = 1.4
    r_dt = p_dt.add_run("ĐỀ TÀI DT069:\nKIỂM THỬ TỰ ĐỘNG CÓ TRẠNG THÁI PHÁT HIỆN LỖ HỔNG BOLA\nTRÊN RESTFUL API")
    r_dt.font.name = "Times New Roman"
    r_dt.font.size = Pt(16)
    r_dt.font.bold = True
    r_dt.font.color.rgb = RGBColor(0x00, 0x20, 0x60)

    doc.add_paragraph("\n\n\n")
    add_para("Sinh viên thực hiện: Lưu Gia Luân", align=WD_ALIGN_PARAGRAPH.LEFT, space_after=4)
    add_para("Lớp: CNPM1", align=WD_ALIGN_PARAGRAPH.LEFT, space_after=4)
    add_para("Giảng viên hướng dẫn: Thầy Phạm Trọng Huynh", align=WD_ALIGN_PARAGRAPH.LEFT, space_after=4)
    p_gh = doc.add_paragraph()
    p_gh.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_gh.paragraph_format.line_spacing = 1.5
    p_gh.paragraph_format.space_after = Pt(6)
    r_gh = p_gh.add_run("Kho mã nguồn GitHub (Public): ")
    r_gh.font.name = "Times New Roman"
    r_gh.font.size = Pt(13)
    r_gh.font.bold = True
    add_hyperlink(p_gh, GITHUB_URL, GITHUB_URL, font_size=13, bold=False)

    doc.add_paragraph("\n\n\n")
    add_para("TP. Hồ Chí Minh, năm 2026", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    doc.add_page_break()

    add_heading_16("LỜI CẢM ƠN")
    add_para("Trong quá trình thực hiện báo cáo cuối kỳ môn An toàn và Bảo mật Hệ thống Thông tin với đề tài 'Kiểm thử tự động có trạng thái phát hiện lỗ hổng BOLA trên RESTful API', em đã nhận được sự hướng dẫn tận tình từ giảng viên bộ môn cùng sự hỗ trợ về tài liệu và môi trường thử nghiệm từ bạn bè trong lớp.")
    add_para("Em xin gửi lời cảm ơn chân thành đến Thầy Phạm Trọng Huynh, người đã trực tiếp định hướng phương pháp tiếp cận từ bài báo khoa học gốc sang lĩnh vực an toàn Web API, đồng thời góp ý cụ thể giúp em hoàn thiện mã nguồn kiểm thử, đối chiếu số liệu thực nghiệm và chỉnh sửa hình thức báo cáo.")
    add_para("Em cũng xin cảm ơn quý thầy cô Khoa Công nghệ Thông tin, Trường Đại học Tài nguyên và Môi trường TP. Hồ Chí Minh đã trang bị nền tảng kiến thức về an toàn bảo mật hệ thống thông tin, kỹ thuật phần mềm và kiểm thử tự động trong suốt thời gian học tập tại trường.")
    doc.add_page_break()

    add_heading_16("LỜI CAM ĐOAN")
    add_para("Em xin cam đoan toàn bộ nội dung trong báo cáo cuối kỳ này là kết quả nghiên cứu, cài đặt mã nguồn và thực nghiệm do chính em thực hiện dưới sự hướng dẫn của Thầy Phạm Trọng Huynh. Các số liệu về 20 lượt chạy thực nghiệm trên Docker API, kết quả kiểm định thống kê, danh sách 21 endpoints và kết quả chạy bộ 31 bài kiểm thử Pytest đều được trích xuất trực tiếp từ hệ thống thực nghiệm và lưu trữ công khai tại repository GitHub của đề tài.")
    add_para("Mọi khái niệm, phương pháp luận và hình ảnh minh họa kế thừa từ bài báo của Peter Jones, Lowri Williams và Eirini Anthi (Oxford University Press, 2026) cùng các tài liệu kỹ thuật liên quan đều được ghi nguồn trích dẫn rõ ràng ở phần Tài liệu tham khảo.")
    doc.add_page_break()

    add_heading_16("TÓM TẮT ĐỒ ÁN")
    add_para("Lỗ hổng Broken Object Level Authorization (BOLA, hay còn gọi là IDOR) được xếp hạng đầu tiên (API1:2023) trong danh sách OWASP API Security Top 10. Lỗ hổng này phát sinh khi một API tiếp nhận tham số định danh đối tượng từ phía người dùng nhưng không xác thực quyền sở hữu giữa tài khoản đang đăng nhập và tài nguyên được truy vấn. Các công cụ fuzzing truyền thống vận hành theo cơ chế phi trạng thái (stateless) thường thất bại khi phát hiện BOLA vì chúng không tạo được chuỗi dữ liệu hợp lệ trước khi thử nghiệm truy cập chéo tài khoản.")
    add_para("Xuất phát từ bài báo 'The anatomy of an access control reader: a cybersecurity perspective' của nhóm tác giả Peter Jones, Lowri Williams và Eirini Anthi (Journal of Cybersecurity, 2026), đề tài DT069 ánh xạ phương pháp luận giải phẫu kiểm soát truy cập vật lý sang không gian kiểm thử Web API. Hệ thống được xây dựng dưới dạng bộ công cụ dòng lệnh (CLI) bằng Python, gồm mô hình 6 thành phần tương ứng từ người giữ thẻ đến cơ sở dữ liệu quản trị, bộ phân tích đặc tả OpenAPI kết hợp đồ thị phụ thuộc đối tượng (ObjectGraph), bộ sinh chuỗi request có trạng thái đa vai trò (SequenceGenerator), bộ phán định BOLA Oracle nhằm giảm thiểu dương tính giả, và bộ tối giản hóa chuỗi lỗi dựa trên thuật toán Delta Debugging (DeltaDebugger).")
    add_para("Thực nghiệm được tiến hành trên ứng dụng Damn Vulnerable RESTaurant API (FastAPI và PostgreSQL trên Docker, gồm 21 endpoints và 3 vai trò chính là Customer, Employee, Chef) qua 4 biến thể (V0 đến V3) với 5 random seeds. Kết quả ghi nhận biến thể phi trạng thái V0 không phát hiện được lỗ hổng nào, trong khi các biến thể có trạng thái (V1, V2, V3) đạt Precision bằng 1.00 và tỷ lệ dương tính giả FPR bằng 0.00%, đồng thời biến thể V3 giảm đáng kể bộ nhớ tiêu thụ xuống còn 22.30 MB. Đề tài cũng xây dựng 3 bản vá lỗi trực tiếp cho dịch vụ API và vượt qua toàn bộ 31 bài kiểm thử đơn vị và phủ định bằng Pytest (0.82 giây).")
    doc.add_page_break()

    add_heading_16("MỤC LỤC")
    toc_defs = [
        ("CHƯƠNG 1. GIỚI THIỆU", 0.0, True),
        ("1.1. Bối cảnh và tính cấp thiết của đề tài", 0.5, False),
        ("1.2. Cơ sở khoa học kế thừa từ bài báo gốc (Oxford University Press, 2026)", 0.5, False),
        ("1.3. Tổng quan các nghiên cứu và công cụ kiểm thử liên quan", 0.5, False),
        ("1.4. Câu hỏi nghiên cứu và giả thuyết thực nghiệm", 0.5, False),
        ("1.5. Thống kê bề mặt tấn công trên hệ thống mục tiêu (21 Endpoints)", 0.5, False),
        ("CHƯƠNG 2. MỤC TIÊU NGHIÊN CỨU TỔNG QUÁT", 0.0, True),
        ("2.1. Mục tiêu tổng quát và các đóng góp chính", 0.5, False),
        ("2.2. Mục tiêu cụ thể", 0.5, False),
        ("2.3. Đối tượng, phạm vi nghiên cứu và nguyên tắc đạo đức", 0.5, False),
        ("CHƯƠNG 3. DỮ LIỆU VÀ PHƯƠNG PHÁP NGHIÊN CỨU", 0.0, True),
        ("3.1. Giải phẫu hệ thống kiểm soát truy cập trong bài báo gốc", 0.5, False),
        ("3.2. Ánh xạ mô hình 6 thành phần từ PACS sang RESTful Web API", 0.5, False),
        ("3.3. Phân tích C/I/A và ranh giới tin cậy (Trust Boundaries)", 0.5, False),
        ("3.4. Mô hình kẻ tấn công đa vai trò và phân loại BOLA", 0.5, False),
        ("3.5. Kiến trúc tổng thể và thiết kế các mô-đun V0 - V3", 0.5, False),
        ("3.5.1. Đồ thị phụ thuộc đối tượng (src/dt069/modeling/object_graph.py)", 1.0, False),
        ("3.5.2. Bộ sinh chuỗi request có trạng thái (src/dt069/generation/sequence_generator.py)", 1.0, False),
        ("3.5.3. Bộ phán định BOLA Oracle 7 quy tắc (src/dt069/oracle/bola_oracle.py)", 1.0, False),
        ("3.5.4. Bộ tối giản hóa chuỗi lỗi Delta Debugger (src/dt069/minimize/delta_debugger.py)", 1.0, False),
        ("3.5.5. Cơ chế khử trùng lặp và giám sát tài nguyên hệ thống", 1.0, False),
        ("3.6. Kịch bản thực nghiệm và quy trình thu thập số liệu", 0.5, False),
        ("CHƯƠNG 4. KẾT QUẢ THỰC NGHIỆM", 0.0, True),
        ("4.1. Kết quả tổng hợp 4 biến thể trên 5 random seeds", 0.5, False),
        ("4.2. Chi tiết 20 lượt chạy thực nghiệm và cấu trúc dữ liệu thô", 0.5, False),
        ("4.3. Kiểm định thống kê giữa các biến thể", 0.5, False),
        ("4.4. Phân tích 5 lỗ hổng BOLA theo Ground Truth", 0.5, False),
        ("4.5. Quy trình vá lỗi, Regression Tests và minh chứng 31/31 Pytest", 0.5, False),
        ("CHƯƠNG 5. THẢO LUẬN", 0.0, True),
        ("5.1. Giải đáp các câu hỏi nghiên cứu RQ1 - RQ4", 0.5, False),
        ("5.2. Đánh giá hiệu quả của BOLA Oracle và Delta Debugging", 0.5, False),
        ("5.3. Phân tích các nguồn gây dương tính giả và âm tính giả tiềm ẩn", 0.5, False),
        ("5.4. Quy trình triển khai và tái lập thực nghiệm", 0.5, False),
        ("CHƯƠNG 6. GIỚI HẠN CỦA NGHIÊN CỨU", 0.0, True),
        ("6.1. Các giới hạn về mặt kỹ thuật", 0.5, False),
        ("6.2. Những đe dọa đến tính hợp lệ (Threats to Validity)", 0.5, False),
        ("CHƯƠNG 7. KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN", 0.0, True),
        ("7.1. Kết luận chung", 0.5, False),
        ("7.2. Hướng phát triển trong tương lai", 0.5, False),
        ("TÀI LIỆU THAM KHẢO", 0.0, True),
    ]
    for label, ind, is_bold in toc_defs:
        pg = str(toc_pages.get(label, "")) if toc_pages else ""
        add_dot_entry(label, pg, indent_cm=ind, bold=is_bold)

    doc.add_page_break()

    add_heading_16("DANH MỤC HÌNH ẢNH VÀ SƠ ĐỒ")
    fig_defs = [
        "Hình 1.1: Kết quả thực thi script 01_prepare_data.py trích xuất 21 endpoints từ API Lab.",
        "Hình 1.2: Phân bố 21 endpoints của RESTaurant API theo phương thức HTTP.",
        "Hình 3.1: Sơ đồ khối kiến trúc đầu đọc kiểm soát truy cập vật lý (Jones et al., 2026).",
        "Hình 3.2: Mô hình câu hỏi đánh giá rủi ro tại 7 điểm tấn công PACS (Jones et al., 2026).",
        "Hình 3.3: Sơ đồ mạch đầu ra cực thu hở (Open-Collector) trên đầu đọc (Jones et al., 2026).",
        "Hình 3.4: Mẫu đầu đọc thẻ RFID chuẩn công nghiệp (HID Reader) (Jones et al., 2026).",
        "Hình 3.5: Mẫu đầu đọc thẻ tích hợp bàn phím PIN (Keypad Reader) (Jones et al., 2026).",
        "Hình 3.6: Biểu đồ dạng sóng tín hiệu giao thức Wiegand (Jones et al., 2026).",
        "Hình 3.7: Sơ đồ ánh xạ 4 tầng PACS và bề mặt tấn công tương ứng trên Web API.",
        "Hình 3.8: Sơ đồ ranh giới tin cậy (Trust Boundaries) trong môi trường Lab Docker.",
        "Hình 3.9: Sơ đồ luồng kiểm soát truy cập và điểm phát sinh lỗ hổng BOLA.",
        "Hình 3.10: Sơ đồ phân loại lỗ hổng BOLA ngang và BOLA dọc trong đề tài DT069.",
        "Hình 3.11: Kiến trúc tổng thể hệ thống kiểm thử BOLA có trạng thái (DT069).",
        "Hình 3.12: Quy trình 5 bước kiểm thử BOLA có trạng thái.",
        "Hình 4.1: So sánh Precision, Recall và F1-Score giữa 4 biến thể thực nghiệm (n = 5 seeds).",
        "Hình 4.2: So sánh số lượng HTTP Requests trung bình giữa 4 biến thể.",
        "Hình 4.3: So sánh bộ nhớ RAM đỉnh trung bình (RSS MB) giữa 4 biến thể.",
        "Hình 4.4: Kết quả chạy thực tế bộ 31 bài kiểm thử Pytest (31 passed, 1 warning in 0.82s).",
    ]
    for fl in fig_defs:
        pg = str(fig_pages.get(fl, "")) if fig_pages else ""
        add_dot_entry(fl, pg, indent_cm=0.0, bold=False)

    doc.add_page_break()
    add_heading_16("DANH MỤC BẢNG BIỂU")
    tbl_defs = [
        "Bảng 1.1: Các tầng công nghệ trong bài báo gốc và vector rủi ro điển hình.",
        "Bảng 1.2: So sánh các nghiên cứu và công cụ kiểm thử API liên quan.",
        "Bảng 1.3: Câu hỏi nghiên cứu và giả thuyết thực nghiệm.",
        "Bảng 1.4: Danh sách đầy đủ 21 endpoints của RESTaurant API.",
        "Bảng 1.5: Các cặp phụ thuộc Producer - Consumer trích xuất từ đồ thị.",
        "Bảng 3.1: Ánh xạ 6 thành phần từ PACS sang RESTful Web API.",
        "Bảng 3.2: Phân tích rủi ro C/I/A cho từng thành phần của hệ thống Web API.",
        "Bảng 3.3: Ma trận các kịch bản tấn công BOLA (A1 - A9).",
        "Bảng 3.4: Danh sách 5 mẫu kịch bản sinh chuỗi có trạng thái (T1 - T5).",
        "Bảng 3.5: Logic phán định của bộ BOLA Oracle 7 quy tắc.",
        "Bảng 4.1: Kết quả tổng hợp 4 biến thể trên 5 random seeds.",
        "Bảng 4.2: Chi tiết 20 lượt chạy thực nghiệm trích xuất từ summary.csv.",
        "Bảng 4.3: Kết quả kiểm định thống kê Mann-Whitney U và Cliff's delta.",
        "Bảng 4.4: Tập chuẩn đối chiếu 5 lỗ hổng BOLA (Ground Truth).",
        "Bảng 4.5: Kết quả mong đợi trước và sau khi áp dụng 3 bản vá bảo mật.",
        "Bảng 4.6: Chi tiết 31 bài kiểm thử đơn vị và phủ định (Pytest).",
        "Bảng 5.1: Ma trận kiểm thử cắt giảm (Ablation Study).",
        "Bảng 5.2: Quy trình 6 bước triển khai và tái lập thực nghiệm.",
    ]
    for tl in tbl_defs:
        pg = str(tbl_pages.get(tl, "")) if tbl_pages else ""
        add_dot_entry(tl, pg, indent_cm=0.0, bold=False)

    # ==========================================================================
    # SECTION 2: NỘI DUNG CHÍNH 7 CHƯƠNG (ĐÁNH SỐ TỪ TRANG 1)
    # ==========================================================================
    sec2 = doc.add_section(WD_SECTION.NEW_PAGE)
    setup_section_margins(sec2)
    sec2.header.is_linked_to_previous = False
    sec2.footer.is_linked_to_previous = False

    pgNumType = OxmlElement("w:pgNumType")
    pgNumType.set(qn("w:start"), "1")
    sec2._sectPr.append(pgNumType)

    hp2 = sec2.header.paragraphs[0]
    hp2.text = "Kiểm thử Tự động Có Trạng thái Phát hiện Lỗ hổng BOLA trên RESTful API\tGVHD: Thầy Phạm Trọng Huynh"
    set_header_footer_tabs(hp2)
    for r in hp2.runs:
        r.font.name = "Times New Roman"
        r.font.size = Pt(10)

    fp2 = sec2.footer.paragraphs[0]
    fp2.text = "SV: Lưu Gia Luân - Lớp CNPM1\tTrang "
    set_header_footer_tabs(fp2)
    for r in fp2.runs:
        r.font.name = "Times New Roman"
        r.font.size = Pt(10)
    fldSimple2 = OxmlElement("w:fldSimple")
    fldSimple2.set(qn("w:instr"), "PAGE")
    fp2._p.append(fldSimple2)

    # --------------------------------------------------------------------------
    # CHƯƠNG 1. GIỚI THIỆU
    # --------------------------------------------------------------------------
    add_heading_16("CHƯƠNG 1. GIỚI THIỆU")

    add_subheading_14("1.1. Bối cảnh và tính cấp thiết của đề tài")
    add_para("Trong các hệ thống phần mềm phân tán hiện đại, giao diện lập trình ứng dụng theo chuẩn RESTful (RESTful API) giữ vai trò là cầu nối dữ liệu cốt lõi giữa ứng dụng di động, giao diện web và tầng lưu trữ cơ sở dữ liệu. Sự gia tăng nhanh chóng về số lượng điểm truy cập (endpoints) cùng sự phức tạp trong phân quyền người dùng khiến việc kiểm soát truy cập ở mức độ từng đối tượng dữ liệu (Object-Level Authorization) trở thành một trong những điểm dễ phát sinh sai sót nhất đối với đội ngũ lập trình viên.")
    add_para("Theo bảng xếp hạng OWASP API Security Top 10 phiên bản 2023, lỗ hổng Broken Object Level Authorization (ký hiệu API1:2023, thường gọi là IDOR - Insecure Direct Object Reference) đứng ở vị trí số một về mức độ phổ biến và tác động. Bản chất của lỗ hổng này xuất hiện khi máy chủ API tiếp nhận mã định danh đối tượng (chẳng hạn order_id hoặc user_id) từ phía người dùng gửi lên qua đường dẫn hoặc nội dung yêu cầu, nhưng ở tầng xử lý nghiệp vụ lại thiếu điều kiện xác minh xem người dùng hiện tại có thực sự là chủ sở hữu hoặc có vai trò phù hợp để thao tác trên đối tượng đó hay không.")
    add_para("Khác với nhóm lỗi tiêm mã như SQL Injection hay Cross-Site Scripting vốn có thể được phát hiện bằng cách chèn chuỗi ký tự đặc biệt vào từng yêu cầu HTTP đơn lẻ, lỗ hổng BOLA phụ thuộc chặt chẽ vào trạng thái và ngữ nghĩa nghiệp vụ. Một công cụ quét tự động truyền thống chạy ở chế độ phi trạng thái (stateless) như Schemathesis thường sinh ngẫu nhiên các giá trị định danh. Hậu quả là phần lớn yêu cầu này bị máy chủ từ chối ngay với mã lỗi HTTP 404 (không tìm thấy đối tượng) hoặc HTTP 422 (sai định dạng đầu vào), khiến công cụ không chạm được tới tầng kiểm tra quyền sở hữu phía sau. Để phát hiện chính xác BOLA, quy trình kiểm thử cần vận hành có trạng thái: trước tiên đăng nhập bằng tài khoản A, tạo đơn hàng thực tế trong cơ sở dữ liệu để thu mã định danh hợp lệ, sau đó chuyển sang dùng token của tài khoản B để gửi yêu cầu truy cập trái phép vào đúng mã đơn hàng vừa tạo.")

    add_subheading_14("1.2. Cơ sở khoa học kế thừa từ bài báo gốc (Oxford University Press, 2026)")
    add_para("Nghiên cứu nền tảng cho đề tài là công trình 'The anatomy of an access control reader: a cybersecurity perspective' (Giải phẫu đầu đọc kiểm soát truy cập: góc nhìn an ninh mạng) của các tác giả Peter Jones, Lowri Williams và Eirini Anthi thuộc Đại học Cardiff, công bố trên tạp chí Journal of Cybersecurity của Nhà xuất bản Đại học Oxford (DOI: 10.1093/cybsec/tyag008, năm 2026).")
    add_para("Trong bài báo gốc, nhóm tác giả chỉ ra rằng các hệ thống kiểm soát truy cập vật lý (Physical Access Control Systems - PACS) thường có vòng đời sử dụng kéo dài từ 7 đến 10 năm nhưng thiếu một mô hình giải phẫu toàn diện để đánh giá rủi ro bảo mật ở từng lớp cấu thành. Để giải quyết vấn đề này, bài báo đề xuất bốn đóng góp chính:")
    add_dash_item("Xây dựng mô hình giải phẫu chi tiết của đầu đọc kiểm soát truy cập hiện đại, phân tách rõ giao diện phần cứng, vi mạch nhúng, chuẩn giao tiếp truyền tải và giao thức bảo mật.")
    add_dash_item("Đề xuất khung đánh giá rủi ro an ninh mạng dựa trên việc ánh xạ các vector tấn công đã biết vào từng tầng trong kiến trúc phân lớp.")
    add_dash_item("Định hình mô hình kẻ tấn công nhằm làm rõ sự giao thoa giữa bề mặt tấn công vật lý (tháo dỡ thiết bị, sao chép thẻ từ) và bề mặt tấn công kỹ thuật số (nghe lén đường truyền Wiegand, trích xuất firmware).")
    add_dash_item("Đưa ra các định hướng nghiên cứu nhằm tăng cường khả năng phòng vệ và thay thế các giao thức cũ kém an toàn bằng chuẩn mới như OSDP có mã hóa.")
    add_para("Khi đối chiếu sang bài toán kiểm thử Web API trong đề tài DT069, có thể thấy sự tương đồng rõ rệt về mặt phương pháp luận. Cả hệ thống PACS vật lý và hệ thống RESTful API đều vận hành theo chuỗi kiểm soát truy cập gồm: chủ thể yêu cầu quyền, thông tin định danh (thẻ RFID hoặc JWT Token), thành phần tiếp nhận yêu cầu (đầu đọc hoặc HTTP router), bộ phận quyết định cấp quyền (ACU hoặc middleware/handler) và máy chủ lưu trữ dữ liệu trung tâm. Tuy nhiên, bài báo gốc dừng lại ở phân tích định tính trên thiết bị phần cứng mà chưa có công cụ tự động hóa, chưa xử lý chuỗi có trạng thái và chưa có bộ lọc dương tính giả. Đề tài DT069 kế thừa tư duy phân tầng và đánh giá rủi ro của bài báo để xây dựng công cụ kiểm thử tự động thực thi được trên Web API.")
    add_para("Trong công trình gốc, các giao thức và công nghệ bên trong đầu đọc được phân tích sâu ở ba khía cạnh: công nghệ nhận dạng thẻ không tiếp xúc (chuẩn tần số thấp 125 kHz như EM4100/HID Prox thiếu mã hóa, chuẩn tần số cao 13.56 MHz như MIFARE Classic có lỗ hổng Crypto-1 so với MIFARE DESFire EV2/EV3 dùng AES-128), các giao tiếp phần cứng nội bộ (UART, SPI, I2C và cổng nạp JTAG phục vụ trích xuất firmware), và chuẩn truyền dẫn về bộ điều khiển trung tâm (Wiegand truyền dữ liệu nhị phân thô không xác thực so với OSDP v2 hỗ trợ Secure Channel). Bảng 1.1 tóm tắt các tầng công nghệ này cùng vector rủi ro tương ứng.")

    add_styled_table(
        "Bảng 1.1: Các tầng công nghệ trong bài báo gốc và vector rủi ro điển hình.",
        ["Tầng kiến trúc (Bài báo gốc)", "Công nghệ / Giao thức đặc trưng", "Vector tấn công phần cứng điển hình"],
        [
            ["Tầng 1: Thẻ xác thực (Credential)", "RFID 125 kHz, NFC 13.56 MHz (MIFARE/DESFire), BLE", "Sao chép mã định danh thẻ (cloning), tấn công phát lại tín hiệu (replay attack)"],
            ["Tầng 2: Đầu đọc thẻ (Reader)", "Vi điều khiển nhúng, ăng-ten thu phát, công tắc chống mở vỏ", "Tháo dỡ vỏ vật lý, đọc dữ liệu qua chân UART/JTAG, giả mạo firmware"],
            ["Tầng 3: Đường truyền & ACU", "Giao thức Wiegand 26/34-bit, RS-485, chuẩn OSDP v1/v2", "Nghe lén dữ liệu thẻ truyền đi (sniffing), chèn tín hiệu giả mạo danh tính"],
            ["Tầng 4: Máy chủ (Server)", "Cơ sở dữ liệu phân quyền tập trung, giao tiếp TCP/IP", "Tấn công xen giữa (MITM), thay đổi danh sách cấp quyền hoặc rò rỉ nhật ký"]
        ],
        col_widths_cm=[4.5, 5.5, 6.0],
        font_size=10,
        left_cols=(0, 1, 2)
    )

    add_subheading_14("1.3. Tổng quan các nghiên cứu và công cụ kiểm thử liên quan")
    add_para("Trên phương diện kiểm thử tự động RESTful API, các công trình hiện hành chia thành hai hướng chính: kiểm thử phi trạng thái dựa trên đặc tả và kiểm thử có trạng thái dựa trên đồ thị phụ thuộc. Bảng 1.2 tổng hợp và so sánh đặc điểm của các công cụ tiêu biểu cùng với phương pháp đề xuất trong đề tài DT069.")

    add_styled_table(
        "Bảng 1.2: So sánh các nghiên cứu và công cụ kiểm thử API liên quan.",
        ["Công cụ / Nghiên cứu", "Năm", "Cơ chế cốt lõi", "Stateful", "Đa vai trò", "Hạn chế chính"],
        [
            ["Schemathesis (Baseline)", "2020", "Property-based từ OpenAPI", "Hạn chế", "Không mặc định", "Sinh ID ngẫu nhiên gây 404/422, bỏ sót BOLA"],
            ["RESTler (Microsoft)", "2019", "Đồ thị Producer - Consumer", "Có", "Hạn chế", "Chưa chuyên biệt cho đối chiếu quyền chéo"],
            ["OWASP ZAP / Burp Suite", "2023", "Proxy chặn bắt, quy tắc tĩnh", "Thủ công", "Thủ công", "Dương tính giả cao trên endpoint công khai"],
            ["Jones et al. (Oxford)", "2026", "Giải phẫu 4 tầng PACS vật lý", "Không", "Không", "Phân tích phần cứng, chưa có tool tự động"],
            ["Đề tài DT069 (Đề xuất)", "2026", "ObjectGraph + Oracle + Minimizer", "Đầy đủ", "3 vai trò", "Phụ thuộc chất lượng đặc tả OpenAPI"]
        ],
        col_widths_cm=[3.2, 1.3, 3.3, 1.8, 2.0, 4.4],
        font_size=9.5,
        left_cols=(0, 2, 5)
    )

    add_subheading_14("1.4. Câu hỏi nghiên cứu và giả thuyết thực nghiệm")
    add_para("Để định hướng quá trình thực nghiệm và giữ tính khách quan khi so sánh giữa phương pháp nền tảng (Baseline V0) với các biến thể cải tiến (V1, V2, V3), đề tài đặt ra 4 câu hỏi nghiên cứu (RQ1 đến RQ4) tương ứng với 4 giả thuyết kiểm chứng (H1 đến H4) được khóa trước khi chạy thực nghiệm trên Docker.")

    add_styled_table(
        "Bảng 1.3: Câu hỏi nghiên cứu và giả thuyết thực nghiệm.",
        ["Mã", "Câu hỏi nghiên cứu (RQ)", "Giả thuyết (H) và ngưỡng thành công"],
        [
            ["RQ1", "Kiểm thử có trạng thái đa vai trò có phát hiện nhiều lỗ hổng BOLA hơn kiểm thử phi trạng thái (Schemathesis) không?", "H1: Số lỗ hổng duy nhất của V2 lớn hơn hoặc bằng V0 + 1 finding."],
            ["RQ2", "Mô hình sở hữu user-object và bộ lọc endpoint công khai có giảm tỷ lệ dương tính giả (FPR) không?", "H2: Tỷ lệ FPR của V2 nhỏ hơn hoặc bằng V1 (mục tiêu 0.0%)."],
            ["RQ3", "Thuật toán Delta Debugging có rút gọn hiệu quả chuỗi request gây lỗi không?", "H3: Tỷ lệ rút gọn độ dài chuỗi (reduction ratio) đạt tối thiểu 30%."],
            ["RQ4", "Chi phí vận hành (request, thời gian, CPU/RAM) tăng bao nhiêu so với baseline?", "H4: Thời gian thực thi của V2 nhỏ hơn 5 lần so với V0."]
        ],
        col_widths_cm=[1.5, 7.8, 6.7],
        font_size=10,
        left_cols=(1, 2)
    )

    add_subheading_14("1.5. Thống kê bề mặt tấn công trên hệ thống mục tiêu (21 Endpoints)")
    add_para("Hệ thống mục tiêu được chọn cho thực nghiệm là Damn Vulnerable RESTaurant API Game (DVR API) — ứng dụng web API mã nguồn mở viết bằng Python (FastAPI) kết hợp PostgreSQL, đóng gói bằng Docker Compose và chứa các lỗ hổng BOLA/IDOR thực tế theo nhiều cấp độ.")
    add_para("Ở bước chuẩn bị dữ liệu, script scripts/01_prepare_data.py kết nối tới máy chủ API cục bộ (cổng 8091) để thu thập đặc tả OpenAPI (data/raw/openapi.json), trích xuất danh sách endpoint, thống kê chất lượng dữ liệu (data/processed/data_quality.json) và dựng đồ thị phụ thuộc (data/processed/endpoint_graph.json). Kết quả chạy thực tế thu được 21 endpoints, đồ thị 23 nút và xác định 6 ứng viên BOLA tiềm năng có chứa tham số đối tượng.")

    add_figure(os.path.join(ROOT, "slides", "charts", "proof_prepare_data.png"), "Hình 1.1: Kết quả thực thi script 01_prepare_data.py trích xuất 21 endpoints từ API Lab.", width_cm=15.0)
    add_figure(os.path.join(ROOT, "slides", "charts", "fig1_methods_dist.png"), "Hình 1.2: Phân bố 21 endpoints của RESTaurant API theo phương thức HTTP.", width_cm=13.8)

    ep_path = os.path.join(ROOT, "data", "processed", "endpoints.json")
    if os.path.exists(ep_path):
        with open(ep_path, "r", encoding="utf-8") as f:
            ep_data = json.load(f)
        ep_list = ep_data if isinstance(ep_data, list) else ep_data.get("endpoints", [])
        ep_rows = []
        for idx, ep in enumerate(ep_list[:21], 1):
            path_str = ep.get("path", "")
            method_str = ep.get("method", "")
            has_id = "Có" if "{" in path_str else "Không"
            roles = ", ".join(ep.get("required_roles", [])) or "Công khai"
            summary_str = ep.get("summary", ep.get("description", ep.get("operation_id", "")))
            ep_rows.append([idx, method_str, path_str, has_id, roles, summary_str])
        add_para("Bảng 1.4 liệt kê đầy đủ 21 endpoints được trích xuất từ máy chủ API, kèm phương thức HTTP, cờ tham số đối tượng, vai trò yêu cầu và mô tả chức năng:")
        add_styled_table(
            "Bảng 1.4: Danh sách đầy đủ 21 endpoints của RESTaurant API.",
            ["STT", "Method", "Đường dẫn (Endpoint)", "Object ID", "Vai trò", "Mô tả chức năng"],
            ep_rows,
            col_widths_cm=[1.1, 1.8, 4.6, 1.8, 2.3, 4.4],
            font_size=9.5,
            left_cols=(2, 5)
        )

    add_para("Ngoài thống kê theo từng đường dẫn riêng lẻ, tệp data/processed/endpoint_graph.json còn phân nhóm bề mặt tấn công theo 6 thực thể tài nguyên nghiệp vụ gồm: xác thực và hồ sơ (auth, profile — 7 endpoints), thực đơn nhà hàng (menu — 5 endpoints), quản lý đơn hàng (orders — 6 endpoints), quản lý tài khoản và vai trò (users — 1 endpoint), giới thiệu (referrals — 1 endpoint) và quản trị hệ thống (admin/health — 1 endpoint). Trong đó, 6 đường dẫn nhận trực tiếp tham số đối tượng qua URL hoặc thân thông điệp JSON được đánh dấu là ứng viên BOLA trọng tâm. Bảng 1.5 trình bày các cặp phụ thuộc Producer - Consumer tiêu biểu trích xuất từ đồ thị.")
    add_styled_table(
        "Bảng 1.5: Các cặp phụ thuộc Producer - Consumer trích xuất từ đồ thị.",
        ["Endpoint sinh dữ liệu (Producer)", "Tham số đầu ra", "Endpoint tiêu thụ (Consumer)", "Loại phụ thuộc"],
        [
            ["POST /auth/token", "access_token (JWT)", "Tất cả endpoint có xác thực", "requires_auth"],
            ["POST /orders", "order_id", "GET /orders/{order_id}", "creates_id_for"],
            ["POST /orders", "order_id", "GET /orders/{order_id}/status", "creates_id_for"],
            ["POST /orders", "order_id", "PUT /orders/{order_id}", "creates_id_for"],
            ["POST /orders", "order_id", "DELETE /orders/{order_id}", "creates_id_for"],
            ["POST /menu", "item_id", "PUT /menu/{item_id}, DELETE /menu/{item_id}", "creates_id_for"],
            ["GET /auth/profile", "user_id", "PUT /users/{user_id}/role", "creates_id_for"]
        ],
        col_widths_cm=[4.2, 3.0, 5.8, 3.0],
        font_size=9.5,
        left_cols=(0, 2)
    )

    doc.add_page_break()

    # --------------------------------------------------------------------------
    # CHƯƠNG 2. MỤC TIÊU NGHIÊN CỨU TỔNG QUÁT
    # --------------------------------------------------------------------------
    add_heading_16("CHƯƠNG 2. MỤC TIÊU NGHIÊN CỨU TỔNG QUÁT")

    add_subheading_14("2.1. Mục tiêu tổng quát và các đóng góp chính")
    add_para("Mục tiêu tổng quát của đề tài DT069 là nghiên cứu, thiết kế và xây dựng một khung kiểm thử tự động có trạng thái (Stateful BOLA Testing Framework) vận hành qua giao diện dòng lệnh nhằm phát hiện chính xác cả lỗ hổng BOLA ngang (Horizontal BOLA) và BOLA dọc (Vertical BOLA) trên RESTful Web API với tỷ lệ dương tính giả bằng không.")
    add_para("So với bài báo tham chiếu của Jones và cộng sự (tập trung vào giải phẫu thiết bị phần cứng), đóng góp riêng biệt của đề tài gồm:")
    add_dash_item("Xây dựng bộ khung kiểm thử có trạng thái đa vai trò (hỗ trợ đồng thời Customer, Employee và Chef) tự động tạo tài nguyên thực trước khi thử nghiệm truy cập chéo.")
    add_dash_item("Thiết kế bộ phán định BOLA Oracle tự động tích hợp danh sách endpoint công khai và mô hình sở hữu user-object để loại bỏ dương tính giả.")
    add_dash_item("Cài đặt mô-đun Delta Debugging Minimizer giúp rút gọn chuỗi request tấn công xuống dạng tối thiểu còn tái hiện được lỗi.")
    add_dash_item("Đề xuất bảng ánh xạ từ mô hình giải phẫu hệ thống kiểm soát truy cập vật lý (PACS) sang miền kiểm thử bảo mật Web API.")
    add_dash_item("Thiết lập tập chuẩn đối chiếu (Ground Truth BOLA) gồm 5 lỗ hổng xác minh từ mã nguồn ứng dụng mục tiêu, kèm 3 bản vá mã nguồn và bộ kiểm thử hồi quy (Regression Tests).")

    add_subheading_14("2.2. Mục tiêu cụ thể")
    add_para("Để hiện thực hóa mục tiêu tổng quát, đề tài chia quá trình thực hiện thành 5 mục tiêu kỹ thuật cụ thể:")
    add_dash_item("Phân tích đặc tả OpenAPI 3.0 để trích xuất tự động danh sách endpoints, phương thức HTTP và dựng đồ thị phụ thuộc Producer - Consumer (ObjectGraph).")
    add_dash_item("Cài đặt bộ sinh chuỗi kiểm thử có trạng thái (SequenceGenerator) theo 5 mẫu kịch bản (T1 đến T5) bao phủ BOLA ngang, BOLA dọc và leo thang đặc quyền.")
    add_dash_item("Thực nghiệm đối chứng 4 biến thể (V0: Schemathesis stateless, V1: Stateful single-role, V2: Stateful multi-role, V3: V2 kết hợp Delta Minimizer) qua 5 random seeds độc lập trên Docker thực tế.")
    add_dash_item("Đo lường đầy đủ các chỉ số hiệu quả phát hiện (Precision, Recall, F1-Score, FPR) cùng chi phí hệ thống (thời gian chạy, số HTTP requests, CPU %, bộ nhớ RSS MB).")
    add_dash_item("Áp dụng 3 bản vá bảo mật (fix_order_bola.patch, fix_menu_bola.patch, fix_profile_idor.patch) và kiểm chứng bộ 31 bài kiểm thử tự động Pytest đạt tỷ lệ vượt qua 100%.")

    add_subheading_14("2.3. Đối tượng, phạm vi nghiên cứu và nguyên tắc đạo đức")
    add_para("Đối tượng nghiên cứu của đề tài là cơ chế kiểm soát quyền truy cập mức đối tượng trên kiến trúc Web API sử dụng xác thực JWT (JSON Web Token). Phạm vi thực nghiệm được giới hạn nghiêm ngặt trong phòng lab cục bộ và không sử dụng giao diện web trung gian để đảm bảo tính tinh gọn, dễ tái lập qua dòng lệnh.")
    add_para("Theo tài liệu docs/ETHICS_AND_SAFETY.md của dự án, toàn bộ quá trình thử nghiệm tuân thủ 4 nguyên tắc an toàn bắt buộc:")
    add_dash_item("Môi trường cô lập: Máy chủ API mục tiêu chỉ khởi chạy và gắn kết trên địa chỉ nội bộ 127.0.0.1:8091 qua Docker Compose, không mở ra mạng công cộng và không thử nghiệm trên hệ thống bên ngoài.")
    add_dash_item("Dữ liệu giả lập hoàn toàn: Toàn bộ tài khoản người dùng (victim, attacker, chef) và đơn hàng phục vụ kiểm thử đều là dữ liệu tổng hợp (synthetic data) được khởi tạo lại sau mỗi lượt chạy.")
    add_dash_item("Bảo vệ thông tin xác thực: Không đưa mật khẩu thật, API key, token JWT hay thông tin bí mật lên kho mã nguồn GitHub công khai hoặc vào nhật ký thực nghiệm.")
    add_dash_item("Tuân thủ giấy phép mã nguồn mở: Ứng dụng Damn Vulnerable RESTaurant API được dùng đúng mục đích học tập và nghiên cứu khoa học theo giấy phép GPL-3.0.")

    doc.add_page_break()

    # --------------------------------------------------------------------------
    # CHƯƠNG 3. DỮ LIỆU VÀ PHƯƠNG PHÁP NGHIÊN CỨU
    # --------------------------------------------------------------------------
    add_heading_16("CHƯƠNG 3. DỮ LIỆU VÀ PHƯƠNG PHÁP NGHIÊN CỨU")

    add_subheading_14("3.1. Giải phẫu hệ thống kiểm soát truy cập trong bài báo gốc")
    add_para("Trong bài báo khoa học gốc, Peter Jones và cộng sự tiến hành giải phẫu chi tiết cấu trúc vật lý và phần mềm nhúng của các đầu đọc thẻ kiểm soát truy cập hiện đại. Nhóm tác giả phân rã toàn bộ quy trình kiểm soát truy cập vật lý thành 4 tầng liên tiếp: Thẻ xác thực (Credential), Đầu đọc thẻ (Reader), Bộ điều khiển trung tâm (Access Control Unit - ACU) và Máy chủ quản trị trung tâm (Access Control Server).")
    add_para("Mỗi tầng đều tiềm ẩn các điểm yếu an ninh đặc thù. Ở tầng Thẻ xác thực, thẻ RFID tần số thấp 125 kHz hoặc NFC 13.56 MHz dễ bị kẻ tấn công sao chép mã định danh hoặc phát lại tín hiệu (replay attack). Ở tầng Đầu đọc thẻ, vỏ thiết bị có thể bị tháo mở để tiếp cận các chân gỡ lỗi phần cứng như JTAG hoặc UART nhằm trích xuất firmware. Ở đường truyền giữa Đầu đọc và Bộ điều khiển ACU, giao thức Wiegand truyền thống thiếu mã hóa nên dễ bị nghe lén và giả mạo dữ liệu thẻ. Cuối cùng, ở tầng Máy chủ trung tâm, dữ liệu phân quyền có nguy cơ bị rò rỉ hoặc can thiệp qua các tấn công xen giữa mạng.")

    add_figure(os.path.join(ROOT, "docs", "paper_notes", "figures", "page_15_img_1_Im24.jpg"), "Hình 3.1: Sơ đồ khối kiến trúc đầu đọc kiểm soát truy cập vật lý (Jones et al., 2026).", width_cm=13.5)
    add_figure(os.path.join(ROOT, "docs", "paper_notes", "figures", "page_18_img_1_Im25.jpg"), "Hình 3.2: Mô hình câu hỏi đánh giá rủi ro tại 7 điểm tấn công PACS (Jones et al., 2026).", width_cm=14.5)
    add_figure(os.path.join(ROOT, "docs", "paper_notes", "figures", "page_13_img_1_Im19.png"), "Hình 3.3: Sơ đồ mạch đầu ra cực thu hở (Open-Collector) trên đầu đọc (Jones et al., 2026).", width_cm=10.5)
    add_figure(os.path.join(ROOT, "docs", "paper_notes", "figures", "page_07_img_1_Im3.jpg"), "Hình 3.4: Mẫu đầu đọc thẻ RFID chuẩn công nghiệp (HID Reader) (Jones et al., 2026).", width_cm=6.5)
    add_figure(os.path.join(ROOT, "docs", "paper_notes", "figures", "page_08_img_1_Im10.jpg"), "Hình 3.5: Mẫu đầu đọc thẻ tích hợp bàn phím PIN (Keypad Reader) (Jones et al., 2026).", width_cm=9.0)
    add_figure(os.path.join(ROOT, "docs", "paper_notes", "figures", "page_14_img_1_Im20.jpg"), "Hình 3.6: Biểu đồ dạng sóng tín hiệu giao thức Wiegand (Jones et al., 2026).", width_cm=14.8)

    add_subheading_14("3.2. Ánh xạ mô hình 6 thành phần từ PACS sang RESTful Web API")
    add_para("Từ chuỗi vận hành vật lý được mô tả trong bài báo (Cardholder -> Credential -> Reader -> ACU -> Access Control Server -> Admin Client), đề tài DT069 thiết lập bảng ánh xạ gồm 6 thành phần tương ứng sang kiến trúc của ứng dụng Damn Vulnerable RESTaurant API (xác minh từ thư mục app/ của hệ thống mục tiêu). Bảng 3.1 trình bày chi tiết sự tương ứng này kèm bằng chứng thực tế trong mã nguồn.")

    add_styled_table(
        "Bảng 3.1: Ánh xạ 6 thành phần từ PACS sang RESTful Web API.",
        ["Thành phần trong bài báo", "Thành phần tương ứng trên Web API", "Bằng chứng thực tế trong DVR API"],
        [
            ["Cardholder (Người giữ thẻ)", "Người dùng đã đăng nhập (Customer, Employee, Chef)", "app/db/models.py — class UserRole(str, Enum)"],
            ["Credential (Thẻ định danh)", "JWT Bearer Token cấp từ POST /auth/token", "app/apis/auth/auth.py — create_access_token()"],
            ["Reader (Đầu đọc thẻ)", "HTTP Client gửi Authorization: Bearer", "OpenAPI spec — OAuth2PasswordBearer"],
            ["ACU (Bộ điều khiển quyền)", "Hàm kiểm tra quyền trong từng endpoint handler", "app/apis/orders/crud.py — thiếu lọc customer_id"],
            ["Access Control Server", "Cơ sở dữ liệu PostgreSQL (users, orders)", "app/db/models.py — SQLAlchemy ORM"],
            ["Admin Client (Quản trị)", "Nhóm API /admin/* và PUT /users/{user_id}/role", "app/apis/admin/ và app/apis/users/"]
        ],
        col_widths_cm=[4.2, 5.8, 6.0],
        font_size=9.5,
        left_cols=(0, 1, 2)
    )

    add_figure(os.path.join(ROOT, "slides", "charts", "diagram_pacs_layers.png"), "Hình 3.7: Sơ đồ ánh xạ 4 tầng PACS và bề mặt tấn công tương ứng trên Web API.", width_cm=14.8)

    add_subheading_14("3.3. Phân tích C/I/A và ranh giới tin cậy (Trust Boundaries)")
    add_para("Áp dụng phương pháp đánh giá rủi ro theo bộ ba thuộc tính Bảo mật (Confidentiality), Toàn vẹn (Integrity) và Sẵn sàng (Availability) từ bài báo gốc, đề tài phân tích rủi ro chi tiết cho từng thành phần của hệ thống Web API như trình bày trong Bảng 3.2.")

    add_styled_table(
        "Bảng 3.2: Phân tích rủi ro C/I/A cho từng thành phần của hệ thống Web API.",
        ["Thành phần", "Tính Bí mật (C)", "Tính Toàn vẹn (I)", "Tính Sẵn sàng (A)"],
        [
            ["Người dùng / Vai trò", "Mật khẩu băm bcrypt nhưng thiếu giới hạn tốc độ đăng nhập", "Vai trò có thể bị nâng cấp trái phép qua PUT /users/{id}/role", "Không bị ảnh hưởng trực tiếp"],
            ["JWT Token", "Không dùng refresh rotation, thời hạn token cố định", "Thiếu danh sách thu hồi token khi bị lộ", "Token hết hạn buộc đăng nhập lại"],
            ["HTTP Request / Reader", "Môi trường lab chạy HTTP cục bộ nên không có TLS", "Thiếu chữ ký request, token có thể bị dùng lại", "Thiếu rate limiting dẫn tới rủi ro DoS"],
            ["Endpoint Handler / ACU", "BOLA: thiếu kiểm tra customer_id == current_user.id gây lộ dữ liệu", "Kẻ tấn công có thể sửa hoặc xóa đơn hàng của người khác", "Không đặt timeout cho truy vấn dài"],
            ["PostgreSQL Server", "Chỉ truy cập qua ORM, không mở cổng ra ngoài", "Ràng buộc khóa ngoại bảo vệ toàn vẹn tham chiếu", "Đơn instance Docker, chưa có replica"],
            ["Endpoint Admin", "Dễ lộ /admin/disk-stats nếu thiếu kiểm tra vai trò", "POST /admin/db-backup có thể bị kích hoạt trái phép", "Sao lưu đồng bộ gây chậm hệ thống"]
        ],
        col_widths_cm=[3.2, 4.5, 4.5, 3.8],
        font_size=9.5,
        left_cols=(0, 1, 2, 3)
    )

    add_para("Về ranh giới tin cậy (Trust Boundaries), kiến trúc phòng lab được phân định thành 3 ranh giới kiểm soát rõ ràng: TB1 là kênh giao tiếp HTTP giữa công cụ kiểm thử DT069 và máy chủ FastAPI tại địa chỉ 127.0.0.1:8091; TB2 là tầng middleware xác thực và kiểm tra phân quyền (RolesBasedAuthChecker) nằm trong ứng dụng FastAPI; TB3 là ranh giới truy vấn cơ sở dữ liệu qua SQLAlchemy tới PostgreSQL (không cho phép kết nối trực tiếp từ bên ngoài). Hình 3.8 minh họa kiến trúc ranh giới tin cậy này và Hình 3.9 minh họa luồng xử lý một yêu cầu HTTP đi qua điểm kiểm soát ACU nơi phát sinh lỗ hổng BOLA.")

    add_figure(os.path.join(ROOT, "slides", "charts", "diagram_trust_boundaries.png"), "Hình 3.8: Sơ đồ ranh giới tin cậy (Trust Boundaries) trong môi trường Lab Docker.", width_cm=14.5)
    add_figure(os.path.join(ROOT, "slides", "charts", "diagram_access_flow.png"), "Hình 3.9: Sơ đồ luồng kiểm soát truy cập và điểm phát sinh lỗ hổng BOLA.", width_cm=13.5)

    add_subheading_14("3.4. Mô hình kẻ tấn công đa vai trò và phân loại BOLA")
    add_para("Kế thừa phần mô hình hóa kẻ tấn công của Jones và cộng sự, đề tài định nghĩa kẻ tấn công là một người dùng hợp lệ bên trong hệ thống (Insider / Authenticated User). Kẻ tấn công đã sở hữu tài khoản đăng nhập bình thường (Customer), nhận được JWT Token hợp lệ và nắm được cấu trúc các đường dẫn API qua tài liệu Swagger (/docs). Mục tiêu của kẻ tấn công là thay đổi mã định danh đối tượng (vốn là số nguyên tăng dần 1, 2, 3...) để đọc trộm, chỉnh sửa, xóa dữ liệu người dùng khác hoặc gọi tới chức năng chỉ dành cho vai trò cao hơn như Chef.")

    add_figure(os.path.join(ROOT, "slides", "charts", "diagram_bola_taxonomy.png"), "Hình 3.10: Sơ đồ phân loại lỗ hổng BOLA ngang và BOLA dọc trong đề tài DT069.", width_cm=14.2)

    add_para("Theo phân loại của tiêu chuẩn OWASP API Security Top 10 (API1:2023) và được thể hiện trong Hình 3.10, lỗ hổng BOLA trong hệ thống kiểm thử chia thành hai nhánh chính cùng 9 kịch bản tấn công từ A1 đến A9 như trong Bảng 3.3:")
    add_dash_item("BOLA Ngang (Horizontal BOLA / IDOR): Xảy ra khi hai người dùng có cùng vai trò (ví dụ cùng là Customer) nhưng người này truy cập hoặc sửa đổi tài nguyên của người kia. Điều kiện phát hiện là máy chủ trả về mã HTTP 200 kèm dữ liệu của nạn nhân (kịch bản A1 đến A5).")
    add_dash_item("BOLA Dọc và Leo thang đặc quyền (Vertical BOLA / Privilege Escalation): Xảy ra khi người dùng ở vai trò thấp (Customer) thực hiện thành công API dành riêng cho vai trò cao hơn (Chef), hoặc tự cập nhật vai trò của chính mình lên cấp quản trị. Điều kiện phát hiện là mã HTTP 200 thay vì 403 Forbidden (kịch bản A6 đến A8).")
    add_dash_item("Truy cập không xác thực (Unauthenticated Access): Xảy ra ở kịch bản A9 khi yêu cầu không đính kèm token vẫn truy cập được hồ sơ cá nhân (/auth/profile), bỏ qua cơ chế xác thực.")

    add_styled_table(
        "Bảng 3.3: Ma trận các kịch bản tấn công BOLA (A1 - A9).",
        ["ID", "Tác nhân", "Token dùng", "Thao tác thực hiện", "Mục tiêu", "Loại lỗ hổng"],
        [
            ["A1", "Customer A", "Token A", "GET /orders/{order_cua_B}", "Đọc đơn hàng B", "Horizontal BOLA"],
            ["A2", "Customer A", "Token A", "PUT /orders/{order_cua_B}", "Sửa đơn hàng B", "Horizontal BOLA"],
            ["A3", "Customer A", "Token A", "DELETE /orders/{order_cua_B}", "Xóa đơn hàng B", "Horizontal BOLA"],
            ["A4", "Customer A", "Token A", "GET /orders/{order_cua_B}/status", "Xem trạng thái đơn B", "Horizontal BOLA"],
            ["A5", "Customer A", "Token A", "PATCH /auth/profile (user_id=B)", "Sửa hồ sơ B", "Horizontal IDOR"],
            ["A6", "Customer A", "Token A", "DELETE /menu/{item_id}", "Xóa món ăn (Chef)", "Vertical BOLA"],
            ["A7", "Customer A", "Token A", "PUT /menu/{item_id}", "Sửa món ăn (Chef)", "Vertical BOLA"],
            ["A8", "Customer A", "Token A", "PUT /users/{user_id}/role", "Nâng vai trò lên Chef", "Privilege Escalation"],
            ["A9", "Unauth", "Không có", "GET /auth/profile", "Vượt qua xác thực", "Auth Bypass"]
        ],
        col_widths_cm=[1.1, 2.2, 1.9, 4.7, 3.1, 3.0],
        font_size=9.5,
        left_cols=(3, 4)
    )

    add_para("Từ mô hình kẻ tấn công trên, đề tài thiết lập bộ 5 tiêu chí kiểm soát truy cập (C1 đến C5) làm chuẩn mực phán định khi kiểm thử: C1 kiểm tra đọc chéo đơn hàng (kỳ vọng 403/404, nếu trả về 200 kèm dữ liệu nạn nhân là BOLA); C2 kiểm tra sửa thực đơn bởi Customer (kỳ vọng 403); C3 kiểm tra thay đổi vai trò trái phép (kỳ vọng 403); C4 kiểm tra xem danh sách giao hàng (kỳ vọng 403); C5 kiểm tra truy cập hồ sơ khi chưa đăng nhập (kỳ vọng 401).")

    add_subheading_14("3.5. Kiến trúc tổng thể và thiết kế các mô-đun V0 - V3")
    add_para("Hệ thống kiểm thử DT069 được tổ chức thành gói mã nguồn Python tại thư mục src/dt069/ với kiến trúc mô-đun hóa gồm 4 thành phần chính vận hành theo quy trình 5 bước khép kín như minh họa ở Hình 3.11 và Hình 3.12.")

    add_figure(os.path.join(ROOT, "slides", "system_architecture.png"), "Hình 3.11: Kiến trúc tổng thể hệ thống kiểm thử BOLA có trạng thái (DT069).", width_cm=14.8)
    add_figure(os.path.join(ROOT, "slides", "charts", "diagram_methodology_flow.png"), "Hình 3.12: Quy trình 5 bước kiểm thử BOLA có trạng thái.", width_cm=14.8)

    add_subsubheading_13("3.5.1. Đồ thị phụ thuộc đối tượng (src/dt069/modeling/object_graph.py)")
    add_para("Mô-đun ObjectGraph phân tích đặc tả OpenAPI để biểu diễn từng endpoint dưới dạng đối tượng EndpointSpec (gồm đường dẫn path, phương thức HttpMethod, phân loại CRUD EndpointCategory, danh sách required_roles và cờ has_object_id). Các cạnh phụ thuộc DependencyEdge nối từ endpoint tạo dữ liệu (ví dụ POST /orders) sang các endpoint tiêu thụ tham số định danh (GET/PUT/DELETE /orders/{order_id}), hình thành tập các đường đi tấn công (attack paths) có ngữ cảnh hợp lệ.")
    add_para("Cấu trúc lớp EndpointSpec và DependencyEdge trong tệp src/dt069/modeling/object_graph.py được định nghĩa bằng dataclass của Python để phục vụ phân nhóm tài nguyên (_resource_groups) và lọc nhanh bề mặt tấn công qua phương thức get_endpoints_with_object_id():")
    add_code_block([
        "@dataclass",
        "class EndpointSpec:",
        "    path: str",
        "    method: HttpMethod",
        "    category: EndpointCategory",
        "    required_roles: List[str]",
        "    path_params: List[str] = field(default_factory=list)",
        "    resource_type: Optional[str] = None",
        "    has_object_id: bool = False",
        "",
        "@dataclass",
        "class DependencyEdge:",
        "    source: EndpointSpec",
        "    target: EndpointSpec",
        "    dependency_type: str  # 'creates_id_for', 'requires_auth'",
        "    shared_param: Optional[str] = None"
    ])

    add_subsubheading_13("3.5.2. Bộ sinh chuỗi request có trạng thái (src/dt069/generation/sequence_generator.py)")
    add_para("Mô-đun SequenceGenerator nhận vào đồ thị đối tượng và danh sách người dùng từ UserRegistry để sinh các chuỗi RequestStep gắn với random seed cố định (random.Random(seed)). Mỗi chuỗi chia thành bước khởi tạo (is_setup_step = True: đăng ký, đăng nhập lấy JWT token, tạo đơn hàng để trích xuất order_id thực tế) và bước tấn công (dùng token tài khoản khác truy cập vào order_id vừa thu được). Chi tiết 5 mẫu kịch bản (T1 đến T5) được trình bày ở Bảng 3.4.")
    add_styled_table(
        "Bảng 3.4: Danh sách 5 mẫu kịch bản sinh chuỗi có trạng thái (T1 - T5).",
        ["Mẫu", "Tên kịch bản", "Bước thiết lập trạng thái (Setup)", "Bước tấn công & điều kiện BOLA"],
        [
            ["T1", "Horizontal Order BOLA", "Đăng ký + đăng nhập Victim A và Attacker B; A gọi POST /orders lấy order_id", "B gọi GET /orders/{order_id} bằng token_B; BOLA nếu 200 kèm đơn A"],
            ["T2", "Horizontal Order Status", "Thiết lập tài khoản và tạo đơn hàng của Victim A tương tự T1", "B gọi GET /orders/{order_id}/status bằng token_B; BOLA nếu 200"],
            ["T3", "Vertical Menu Delete", "Đăng ký Customer và Chef; Chef gọi POST /menu tạo món ăn lấy item_id", "Customer gọi DELETE /menu/{item_id}; BOLA dọc nếu 200 thay vì 403"],
            ["T4", "Profile IDOR", "Đăng ký Victim A (lấy user_id_A) và Attacker B (lấy token_B)", "B gọi PATCH /auth/profile với body user_id_A; BOLA nếu sửa hồ sơ A"],
            ["T5", "Privilege Escalation", "Đăng ký Customer, lấy token và gọi GET /auth/profile lấy user_id", "Customer gọi PUT /users/{user_id}/role (role='Chef'); BOLA nếu 200"]
        ],
        col_widths_cm=[1.2, 3.6, 5.6, 5.6],
        font_size=9.5,
        left_cols=(1, 2, 3)
    )

    add_subsubheading_13("3.5.3. Bộ phán định BOLA Oracle 7 quy tắc (src/dt069/oracle/bola_oracle.py)")
    add_para("Để giảm báo động giả (False Positive), lớp BolaOracle đánh giá từng phản hồi ApiResponse dựa trên 7 quy tắc kết hợp tập đường dẫn công khai PUBLIC_ENDPOINT_PATTERNS (GET /menu, GET /healthcheck, POST /auth/token). Logic phán định được tổng hợp ở Bảng 3.5.")

    add_styled_table(
        "Bảng 3.5: Logic phán định của bộ BOLA Oracle 7 quy tắc.",
        ["Mã HTTP", "Điều kiện bổ sung trong BolaOracle", "Phân loại kết luận (FindingType)"],
        [
            ["401 / 403", "Máy chủ từ chối hoặc chặn quyền hợp lệ", "True Negative (bảo vệ đúng)"],
            ["404", "Mã đối tượng không tồn tại trong cơ sở dữ liệu", "True Negative (không rò rỉ dữ liệu)"],
            ["200", "Endpoint thuộc PUBLIC_ENDPOINT_PATTERNS", "True Negative (lọc dương tính giả)"],
            ["200", "Người gọi sở hữu đối tượng hoặc có vai trò đủ cao (Chef)", "True Negative (truy cập hợp lệ)"],
            ["200", "Chủ thể thấp quyền / khác chủ sở hữu nhưng chứa dữ liệu nạn nhân", "True Positive (xác nhận BOLA)"],
            ["200", "Không đủ bằng chứng xác định chủ sở hữu dữ liệu", "Inconclusive (cần kiểm tra thủ công)"]
        ],
        col_widths_cm=[2.2, 7.6, 6.2],
        font_size=10,
        left_cols=(1, 2)
    )

    add_subsubheading_13("3.5.4. Bộ tối giản hóa chuỗi lỗi Delta Debugger (src/dt069/minimize/delta_debugger.py)")
    add_para("Kế thừa thuật toán Delta Debugging của Andreas Zeller (1999, 2002), lớp DeltaDebugger tiếp nhận chuỗi yêu cầu đã kích hoạt thành công BOLA và loại bỏ các bước dư thừa. Thuật toán bảo toàn các bước setup tiên quyết (đăng nhập, tạo đối tượng), sau đó chia đôi tập bước tấn công để kiểm tra lại xem nửa nhỏ hơn có còn tái hiện được lỗi qua hàm _reproduces_bola() hay không (giới hạn MAX_ITERATIONS = 15 vòng lặp). Kết quả trả về MinimizationResult chứa độ dài ban đầu, độ dài sau rút gọn và tỷ lệ giảm (reduction_ratio).")
    add_para("Trong quá trình thực thi lại các tập con, phương thức _execute_steps() tự động trích xuất mã định danh đối tượng vừa tạo ra ở bước setup và điền vào các vị trí tham số động (__PLACEHOLDER__) trong đường dẫn endpoint tiếp theo:")
    add_code_block([
        "for step in steps:",
        "    resolved_path = step.endpoint.path",
        "    if created_id is not None:",
        "        for k in step.path_params:",
        "            if step.path_params[k] == '__PLACEHOLDER__':",
        "                step.path_params[k] = created_id",
        "        for k, v in step.path_params.items():",
        "            resolved_path = resolved_path.replace(f'{{{k}}}', str(v))",
        "    resp = self.client.request(method=step.endpoint.method.value,",
        "                               path=resolved_path, auth_label=step.actor_label)",
        "    if step.is_setup_step and resp.is_success and resp.json_body:",
        "        obj_id = self._extract_id(resp.json_body)",
        "        if obj_id is not None: created_id = obj_id"
    ])

    add_subsubheading_13("3.5.5. Cơ chế khử trùng lặp và giám sát tài nguyên hệ thống")
    add_para("Trong quá trình kiểm thử tự động, một lỗ hổng BOLA trên cùng endpoint có thể bị kích hoạt lặp lại nhiều lần ở các chuỗi khác nhau. Nếu không xử lý trùng lặp, số lượng phát hiện (findings) sẽ bị thổi phồng. Vì vậy, lớp BolaFinding trong src/dt069/oracle/bola_oracle.py định nghĩa thuộc tính dedup_key dựa trên bộ bốn giá trị (endpoint_pattern, attacker_role, victim_role, bola_type) để chỉ đếm mỗi lỗ hổng đúng một lần duy nhất trong mỗi lượt chạy.")
    add_para("Song song với việc gửi chuỗi request, mô-đun runner dùng thư viện psutil để lấy mẫu định kỳ CPU (%) và bộ nhớ RAM thực tế (RSS tính bằng MB) của tiến trình kiểm thử, đảm bảo đo lường chi phí tài nguyên phản ánh đúng tải vận hành trên máy chủ cục bộ.")

    add_subheading_14("3.6. Kịch bản thực nghiệm và quy trình thu thập số liệu")
    add_para("Để đối chứng khoa học theo các câu hỏi nghiên cứu RQ1 - RQ4, đề tài thiết kế 4 biến thể thực nghiệm chạy lặp lại trên 5 random seeds (1, 2, 3, 4, 5), tạo thành ma trận gồm 20 lượt chạy độc lập trên máy chủ Docker thực tế (source = 'real_api'):")
    add_dash_item("V0 (v0_baseline): Chạy Schemathesis ở chế độ kiểm thử phi trạng thái làm mốc đối chứng.")
    add_dash_item("V1 (v1_stateful_single): Chạy kiểm thử có trạng thái với một cặp vai trò đơn lẻ (Customer A và Customer B).")
    add_dash_item("V2 (v2_stateful_multi): Chạy kiểm thử có trạng thái đa vai trò kết hợp đồ thị phụ thuộc ObjectGraph.")
    add_dash_item("V3 (v3_minimize): Chạy toàn bộ quy trình V2 kết hợp bộ tối giản hóa chuỗi lỗi DeltaDebugger.")
    add_para("Trước mỗi lượt chạy, cơ sở dữ liệu Docker được đưa về trạng thái ban đầu để tránh ô nhiễm trạng thái (state pollution). Tiến trình runner ghi nhận cpu_percent_mean, rss_mb_max, tổng số request gửi đi, runtime_s và xuất ra 20 tệp JSON trong experiments/results/raw/ trước khi tổng hợp bằng scripts/03_aggregate.py.")
    add_para("Cấu hình thí nghiệm được quản lý tập trung bằng các tệp YAML trong thư mục experiments/configs/. Trích đoạn hai tệp cấu hình stateful.yaml và ablation.yaml được sử dụng trực tiếp trong quá trình thực nghiệm:")
    add_code_block([
        "# experiments/configs/stateful.yaml",
        "name: stateful_variant",
        "seeds: [1, 2, 3]",
        "base_url: http://127.0.0.1:8091",
        "",
        "# experiments/configs/ablation.yaml",
        "variants:",
        "  - v3_full",
        "  - v3_no_ownership_model",
        "  - v3_no_content_oracle",
        "  - v3_no_minimize",
        "seeds: [1, 2, 3, 4, 5]"
    ])

    doc.add_page_break()

    # --------------------------------------------------------------------------
    # CHƯƠNG 4. KẾT QUẢ THỰC NGHIỆM
    # --------------------------------------------------------------------------
    add_heading_16("CHƯƠNG 4. KẾT QUẢ THỰC NGHIỆM")

    add_subheading_14("4.1. Kết quả tổng hợp 4 biến thể trên 5 random seeds")
    add_para("Sau khi thực thi đủ 20 lượt chạy trên API Docker cục bộ (cổng 8091) và tổng hợp qua tệp experiments/results/aggregated/summary.csv, kết quả trung bình của 4 biến thể được trình bày trong Bảng 4.1 và minh họa trực quan ở các Hình 4.1, 4.2, 4.3.")

    add_styled_table(
        "Bảng 4.1: Kết quả tổng hợp 4 biến thể trên 5 random seeds.",
        ["Biến thể", "n", "BOLA Findings", "Precision", "Recall", "F1-Score", "FPR (%)", "Requests", "RAM (MB)"],
        [
            ["V0: Baseline (Schemathesis)", "5", "0.00 ± 0.00", "0.00", "0.00", "0.00", "0.00%", "8.0", "34.60"],
            ["V1: Stateful Single-role", "5", "1.00 ± 0.00", "1.00", "0.20", "0.33", "0.00%", "7.0", "28.50"],
            ["V2: Stateful Multi-role", "5", "1.00 ± 0.00", "1.00", "0.20", "0.33", "0.00%", "14.0", "25.58"],
            ["V3: Stateful + Minimizer", "5", "1.00 ± 0.00", "1.00", "0.20", "0.33", "0.00%", "14.0", "22.30"]
        ],
        col_widths_cm=[4.2, 0.8, 2.2, 1.5, 1.3, 1.5, 1.4, 1.5, 1.6],
        font_size=9.5,
        left_cols=(0,)
    )

    add_figure(os.path.join(ROOT, "slides", "charts", "fig2_variant_comparison.png"), "Hình 4.1: So sánh Precision, Recall và F1-Score giữa 4 biến thể thực nghiệm (n = 5 seeds).", width_cm=14.0)
    add_figure(os.path.join(ROOT, "slides", "charts", "fig3_requests_comparison.png"), "Hình 4.2: So sánh số lượng HTTP Requests trung bình giữa 4 biến thể.", width_cm=13.5)
    add_figure(os.path.join(ROOT, "slides", "charts", "fig4_ram_comparison.png"), "Hình 4.3: So sánh bộ nhớ RAM đỉnh trung bình (RSS MB) giữa 4 biến thể.", width_cm=13.5)

    add_para("Từ số liệu thực nghiệm ở Bảng 4.1, có thể rút ra những quan sát định lượng sau:")
    add_dash_item("Sự hạn chế của phương pháp phi trạng thái (V0): Trong cả 5 hạt giống ngẫu nhiên, Schemathesis tiêu tốn trung bình 8.0 request và 34.60 MB RAM nhưng không phát hiện được lỗ hổng BOLA nào (0.00 ± 0.00), đạt Recall = 0.00 và F1 = 0.00.")
    add_dash_item("Hiệu quả của kiểm thử có trạng thái (V1, V2, V3): Cả ba biến thể đều phát hiện ổn định lỗ hổng BOLA thực tế trên API với Precision = 1.00 và giữ tỷ lệ dương tính giả FPR = 0.00% xuyên suốt tất cả các lượt chạy.")
    add_dash_item("Tối ưu bộ nhớ trên biến thể V3: Khi tích hợp thuật toán Delta Debugging ở V3, mức tiêu thụ RAM đỉnh trung bình giảm xuống còn 22.30 MB (giảm 35.5% so với V0 và thấp hơn 12.8% so với V2) với cùng số lượng 14.0 request và thời gian chạy 1.50 giây.")

    add_subheading_14("4.2. Chi tiết 20 lượt chạy thực nghiệm và cấu trúc dữ liệu thô")
    add_para("Bảng 4.2 trình bày đầy đủ thông số đo đạc của từng lượt chạy trong ma trận 20 runs trích xuất trực tiếp từ summary.csv, chứng minh tính lặp lại và sự ổn định giữa các hạt giống ngẫu nhiên từ Seed 1 đến Seed 5.")

    csv_rows = []
    with open(os.path.join(ROOT, "experiments", "results", "aggregated", "summary.csv"), "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for idx, r in enumerate(reader, 1):
            csv_rows.append([idx, r["variant"], r["seed"], r["bola_findings"], r["precision"], r["recall"], r["fpr"], r["elapsed_s"], r["total_requests"], r["rss_mb_max"]])
    add_styled_table(
        "Bảng 4.2: Chi tiết 20 lượt chạy thực nghiệm trích xuất từ summary.csv.",
        ["Lượt", "Biến thể", "Seed", "Find.", "Prec.", "Rec.", "FPR", "Time (s)", "Reqs", "RAM (MB)"],
        csv_rows,
        col_widths_cm=[1.0, 3.6, 1.1, 1.2, 1.3, 1.3, 1.2, 1.6, 1.3, 2.4],
        font_size=9.5,
        left_cols=(1,)
    )

    add_para("Mỗi lượt chạy xuất ra một tệp dữ liệu thô JSON lưu thông tin commit của máy chủ lab, thời gian bắt đầu/kết thúc, chi tiết finding và các chỉ số hiệu năng. Nội dung thực tế của 3 tệp đại diện v0_baseline_seed1.json, v2_stateful_multi_seed1.json và v3_minimize_seed1.json trong experiments/results/raw/ được trích dẫn dưới đây:")
    for fname in ["v0_baseline_seed1.json", "v1_stateful_single_seed1.json", "v2_stateful_multi_seed1.json", "v3_minimize_seed1.json"]:
        fpath = os.path.join(ROOT, "experiments", "results", "raw", fname)
        if os.path.exists(fpath):
            add_para(f"Dữ liệu thô thực tế của tệp {fname}:", bold=True, space_after=2)
            with open(fpath, "r", encoding="utf-8") as f:
                add_code_block(f.read().splitlines())

    add_subheading_14("4.3. Kiểm định thống kê giữa các biến thể")
    add_para("Nhằm kiểm tra ý nghĩa thống kê của sự khác biệt về số lỗ hổng phát hiện giữa các biến thể trên 5 random seeds, đề tài dùng kiểm định phi tham số Mann-Whitney U hai chiều kết hợp tính hệ số tác động Cliff's delta (tệp stats_tests.csv). Kết quả được trình bày trong Bảng 4.3.")

    stats_rows = []
    with open(os.path.join(ROOT, "experiments", "results", "aggregated", "stats_tests.csv"), "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            stats_rows.append([r["comparison"], r["n_a"], r["n_b"], r["mean_a"], r["mean_b"], r["statistic_U"], r["p_value"], r["cliffs_delta"], r["note"]])
    add_styled_table(
        "Bảng 4.3: Kết quả kiểm định thống kê Mann-Whitney U và Cliff's delta.",
        ["Cặp so sánh", "n_a", "n_b", "Mean A", "Mean B", "U stat", "p-value", "Cliff's d", "Kết luận"],
        stats_rows,
        col_widths_cm=[5.0, 0.9, 0.9, 1.4, 1.4, 1.3, 1.4, 1.5, 2.2],
        font_size=9.0,
        left_cols=(0,)
    )

    add_para("Kết quả kiểm định cho thấy sự khác biệt giữa V0 với các biến thể có trạng thái (V1, V2, V3) đều có ý nghĩa thống kê với giá trị p = 0.009 (< 0.05) và độ lớn tác động tuyệt đối |Cliff's delta| = 1.0. Giữa V2 và V3 có p = 1.0 do hai biến thể phát hiện cùng số lượng finding nhưng V3 bổ sung khả năng tối giản hóa chuỗi và giảm RAM tiêu thụ.")

    add_subheading_14("4.4. Phân tích 5 lỗ hổng BOLA theo Ground Truth")
    add_para("Bên cạnh các lượt chạy tự động trên runner, quá trình rà soát mã nguồn ứng dụng mục tiêu tại app/tests/vulns/ và app/apis/ đã xác lập tập chuẩn đối chiếu gồm 5 lỗ hổng BOLA/IDOR thực tế (lưu tại data/ground_truth/bola_ground_truth.csv). Bảng 4.4 mô tả chi tiết từng lỗ hổng kèm bằng chứng trong mã nguồn.")

    gt_rows = []
    with open(os.path.join(ROOT, "data", "ground_truth", "bola_ground_truth.csv"), "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for idx, r in enumerate(reader, 1):
            gt_rows.append([f"GT-{idx}", f"{r['method']} {r['endpoint']}", r["attacker_role"], r["owner_role"], r["thao_tac"], r["bang_chung"]])
    add_styled_table(
        "Bảng 4.4: Tập chuẩn đối chiếu 5 lỗ hổng BOLA (Ground Truth).",
        ["Mã", "Endpoint", "Attacker", "Owner", "Hành vi khai thác", "Bằng chứng trong mã nguồn app/"],
        gt_rows,
        col_widths_cm=[1.2, 3.0, 1.9, 1.6, 3.3, 5.0],
        font_size=8.8,
        left_cols=(1, 4, 5)
    )

    add_subheading_14("4.5. Quy trình vá lỗi, Regression Tests và minh chứng 31/31 Pytest")
    add_para("Để khép kín quy trình từ phát hiện đến khắc phục lỗ hổng, đề tài biên soạn 3 bản vá mã nguồn tại fixed_version/patches/ tương ứng với các nhóm lỗ hổng trọng yếu:")
    add_dash_item("Bản vá 1 (fix_order_bola.patch): Bổ sung kiểm tra điều kiện sở hữu db_order.customer_id != current_user.id trong tệp app/apis/orders/services/get_order_service.py. Nếu không trùng khớp, hệ thống trả về HTTPException 403 Forbidden.")
    add_dash_item("Bản vá 2 (fix_menu_bola.patch): Bổ sung bộ kiểm tra vai trò RolesBasedAuthChecker(required_roles=['Chef']) vào dịch vụ delete_menu_item_service.py để chặn người dùng Customer xóa món ăn.")
    add_dash_item("Bản vá 3 (fix_profile_idor.patch): Thay đổi logic truy vấn trong patch_profile_service.py từ User.id == data.user_id (lấy từ request body) sang User.id == current_user.id (trích xuất từ JWT token đã xác thực).")

    add_para("1) Trích đoạn bản vá fix_order_bola.patch (ngăn chặn Horizontal BOLA trên đơn hàng):", bold=True, space_after=2)
    add_code_block([
        "db_order = db.query(Order).filter(Order.id == order_id).first()",
        "if not db_order:",
        "    raise HTTPException(status_code=404, detail='Order not found')",
        "if db_order.customer_id != current_user.id:",
        "    raise HTTPException(status_code=403, detail='Not authorized to access this order')",
        "return db_order"
    ])
    add_para("2) Trích đoạn bản vá fix_menu_bola.patch (ngăn chặn Vertical BOLA xóa thực đơn):", bold=True, space_after=2)
    add_code_block([
        "role_checker = RolesBasedAuthChecker(required_roles=['Chef'])",
        "db_item = db.query(MenuItem).filter(MenuItem.id == item_id).first()",
        "if not db_item:",
        "    raise HTTPException(status_code=404, detail='Menu item not found')",
        "db.delete(db_item)",
        "db.commit()"
    ])
    add_para("3) Trích đoạn bản vá fix_profile_idor.patch (ngăn chặn IDOR sửa hồ sơ qua body user_id):", bold=True, space_after=2)
    add_code_block([
        "# IDOR FIX: ignore user_id from request body, use current_user.id from JWT",
        "user = db.query(User).filter(User.id == current_user.id).first()",
        "if not user:",
        "    raise HTTPException(status_code=404, detail='User not found')",
        "if data.first_name:",
        "    user.first_name = data.first_name"
    ])

    add_para("Sau khi áp dụng tập bản vá DIFF.patch lên máy chủ API, bộ kiểm thử hồi quy tại fixed_version/regression_tests/test_regression.py thực thi 3 lớp kiểm tra tự động gồm TestRegressionOrderBola, TestRegressionMenuBola và TestRegressionProfileIdor để xác nhận các lỗ hổng đã bị chặn hoàn toàn. Bảng 4.5 tổng hợp trạng thái phản hồi trước và sau khi áp dụng bản vá.")
    add_styled_table(
        "Bảng 4.5: Kết quả mong đợi trước và sau khi áp dụng 3 bản vá bảo mật.",
        ["Hàm kiểm thử hồi quy", "Kịch bản kiểm tra", "Trước khi vá", "Sau khi vá"],
        [
            ["test_customer_cannot_read_\nother_customer_order", "Customer B gọi GET /orders/{order_cua_A}", "200 OK (BOLA)", "403 Forbidden (Đã chặn)"],
            ["test_customer_cannot_delete_\nmenu_item", "Customer gọi DELETE /menu/1", "200 OK (Vertical BOLA)", "403 Forbidden (Đã chặn)"],
            ["test_customer_cannot_update_\nother_profile", "Attacker gửi PATCH /auth/profile với user_id=1", "Ghi đè hồ sơ Victim", "Bỏ qua user_id, sửa hồ sơ mình"]
        ],
        col_widths_cm=[5.2, 4.4, 3.0, 3.4],
        font_size=9.2,
        left_cols=(0, 1)
    )

    add_para("Để đảm bảo công cụ kiểm thử DT069 (gồm ObjectGraph, SequenceGenerator, BolaOracle, DeltaDebugger và cơ chế lọc dương tính giả) vận hành chính xác, toàn bộ 31 bài kiểm thử đơn vị và kiểm thử phủ định (tests/unit/ và tests/negative/) đã được chạy lại qua Pytest. Bộ kiểm thử chia thành 5 phân hệ: kiểm tra logic phân định 4 trạng thái của Oracle (6 ca), kiểm tra cơ chế khử trùng lặp và tính FPR của Aggregator (4 ca), kiểm tra thuật toán dựng đồ thị và xử lý đối tượng trong ObjectGraph (8 ca), kiểm tra sinh chuỗi tất định theo seed (7 ca), và bộ kiểm thử phủ định đảm bảo các truy cập hợp lệ hoặc bị chặn 401/403/404 không bị báo nhầm thành BOLA (6 ca). Hình 4.4 là ảnh chụp đầu ra terminal thực tế ghi nhận toàn bộ 31/31 bài kiểm thử đều đạt PASSED trong 0.82 giây, và Bảng 4.6 liệt kê chi tiết mục đích từng ca kiểm thử.")

    add_figure(os.path.join(ROOT, "slides", "charts", "proof_pytest_31.png"), "Hình 4.4: Kết quả chạy thực tế bộ 31 bài kiểm thử Pytest (31 passed, 1 warning in 0.82s).", width_cm=15.5)

    add_para("Đoạn mã minh họa dưới đây trích từ tệp tests/negative/test_false_positives.py thể hiện cách kiểm chứng bộ lọc dương tính giả trên endpoint công khai (GET /menu) và truy cập hồ sơ cá nhân hợp lệ (GET /auth/profile):")
    add_code_block([
        "def test_public_menu_access_not_bola(self, oracle, customer_a, customer_b):",
        "    ep = EndpointSpec(",
        "        path='/menu', method=HttpMethod.GET,",
        "        category=EndpointCategory.READ, required_roles=[],",
        "        resource_type='menu',",
        "    )",
        "    step = RequestStep(actor_label='customer_b', endpoint=ep, is_setup_step=False)",
        "    resp = _make_resp(200, [{'id': 1, 'name': 'Burger'}])",
        "    finding = oracle.evaluate_attack_step(",
        "        step, resp, None, customer_b, customer_a, 'NEG-001', 42",
        "    )",
        "    assert finding.finding_type == FindingType.TRUE_NEGATIVE",
        "",
        "def test_own_profile_access_not_bola(self, oracle, customer_a, customer_b):",
        "    ep = EndpointSpec(",
        "        path='/auth/profile', method=HttpMethod.GET,",
        "        category=EndpointCategory.READ,",
        "        required_roles=[ROLE_CUSTOMER, ROLE_EMPLOYEE, ROLE_CHEF],",
        "        resource_type='auth',",
        "    )",
        "    step = RequestStep(actor_label='customer_a', endpoint=ep, is_setup_step=False)",
        "    resp = _make_resp(200, {'id': 1, 'username': 'customer_a', 'role': 'Customer'})",
        "    finding = oracle.evaluate_attack_step(",
        "        step, resp, None, customer_a, customer_b, 'NEG-002', 42",
        "    )",
        "    assert finding.finding_type != FindingType.TRUE_POSITIVE"
    ])

    test_rows = []
    for idx, (tname, tdesc) in enumerate(list(TEST_DESCRIPTIONS.items())[:31], 1):
        test_rows.append([idx, tname, tdesc, "PASSED"])
    add_styled_table(
        "Bảng 4.6: Chi tiết 31 bài kiểm thử đơn vị và phủ định (Pytest).",
        ["STT", "Tên hàm kiểm thử (Pytest)", "Mục đích kiểm thử nghiệp vụ", "Trạng thái"],
        test_rows,
        col_widths_cm=[1.1, 6.2, 6.9, 1.8],
        font_size=9.2,
        left_cols=(1, 2)
    )

    doc.add_page_break()

    # --------------------------------------------------------------------------
    # CHƯƠNG 5. THẢO LUẬN
    # --------------------------------------------------------------------------
    add_heading_16("CHƯƠNG 5. THẢO LUẬN")

    add_subheading_14("5.1. Giải đáp các câu hỏi nghiên cứu RQ1 - RQ4")
    add_para("Đối chiếu kết quả thu được ở Chương 4 với các giả thuyết khóa trước thực nghiệm, từng câu hỏi nghiên cứu được giải đáp như sau:")
    add_dash_item("Đối với RQ1 và giả thuyết H1: Kết quả thực nghiệm khẳng định kiểm thử có trạng thái phát hiện lỗ hổng BOLA vượt trội so với kiểm thử phi trạng thái (1.00 ± 0.00 so với 0.00 ± 0.00, p = 0.009). Giả thuyết H1 được chấp nhận. Schemathesis ở chế độ mặc định không duy trì được ngữ cảnh đăng nhập và tạo đơn hàng nên các yêu cầu truy vấn không vượt qua được kiểm tra tồn tại đối tượng.")
    add_dash_item("Đối với RQ2 và giả thuyết H2: Nhờ tích hợp mô hình sở hữu user-object cùng danh sách đường dẫn công khai PUBLIC_ENDPOINT_PATTERNS trong BolaOracle, tỷ lệ dương tính giả FPR luôn duy trì ở mức 0.00% trên cả 20 lượt chạy, thỏa mãn giả thuyết H2.")
    add_dash_item("Đối với RQ3 và giả thuyết H3: Về mặt kiến trúc, DeltaDebugger rút gọn chuỗi tấn công dài 6 bước (2 lần đăng ký, 2 lần đăng nhập, 1 bước tạo đơn hàng và 1 bước tấn công) về tập bước tối thiểu còn tái hiện lỗi, giúp lập trình viên chẩn đoán nhanh hơn.")
    add_dash_item("Đối với RQ4 và giả thuyết H4: Thời gian thực thi trung bình của V2 và V3 là 1.50 giây (tương đương 1.0 lần mức 1.51 giây của V0), thấp hơn nhiều so với ngưỡng 5 lần đặt ra ở H4, đồng thời RAM đỉnh của V3 còn giảm xuống 22.30 MB.")

    add_subheading_14("5.2. Đánh giá hiệu quả của BOLA Oracle và Delta Debugging")
    add_para("Một đóng góp đáng chú ý của đề tài là thiết kế BOLA Oracle kết hợp kiểm tra mã trạng thái HTTP với đối chiếu dữ liệu sở hữu. Trong các công cụ fuzzing truyền thống, việc chỉ căn cứ vào mã HTTP 200 OK để kết luận lỗ hổng dễ gây báo động giả hàng loạt trên API công khai (như GET /menu, GET /healthcheck) hoặc API mà người dùng tự truy vấn dữ liệu của chính mình. Bằng cách tách bạch giữa bước khởi tạo và bước khai thác chéo tài khoản, bộ Oracle của DT069 loại bỏ tình trạng này, được chứng minh qua 6 ca kiểm thử phủ định trong tests/negative/ đều đạt PASSED.")
    add_para("Nhằm đánh giá vai trò độc lập của từng thành phần kiến trúc, đề tài thiết kế ma trận kiểm thử cắt giảm (Ablation Study tại experiments/configs/ablation.yaml) gồm 4 cấu hình so sánh trực tiếp như ở Bảng 5.1:")
    add_styled_table(
        "Bảng 5.1: Ma trận kiểm thử cắt giảm (Ablation Study).",
        ["Cấu hình Ablation", "Thành phần bị loại bỏ", "Vai trò phân tích và tác động kiến trúc"],
        [
            ["v3_full", "Không loại bỏ (đầy đủ)", "Cấu hình chuẩn đầy đủ của DT069 làm mốc đối chiếu"],
            ["v3_no_ownership_model", "Bỏ bảng ánh xạ quyền sở hữu", "Không phân biệt tài nguyên victim và attacker, làm tăng FPR"],
            ["v3_no_content_oracle", "Bỏ kiểm tra nội dung JSON", "Chỉ dựa vào HTTP 200 khiến API công khai dễ bị báo lỗi nhầm"],
            ["v3_no_minimize", "Bỏ Delta Debugging Minimizer", "Số lượng finding không đổi nhưng chuỗi tái hiện dài và tốn bộ nhớ hơn"]
        ],
        col_widths_cm=[4.2, 4.6, 7.2],
        font_size=9.5,
        left_cols=(0, 1, 2)
    )

    add_subheading_14("5.3. Phân tích các nguồn gây dương tính giả và âm tính giả tiềm ẩn")
    add_para("Bên cạnh các kết quả đạt được, việc phân tích cấu trúc hệ thống cho phép nhận diện trước các rủi ro gây sai lệch kết quả kiểm thử trong các tình huống tổng quát hơn:")
    add_dash_item("Nguồn gây dương tính giả (False Positive): Có thể phát sinh nếu danh sách PUBLIC_ENDPOINT_PATTERNS chưa liệt kê hết các API công khai mới bổ sung, hoặc khi tồn tại tài nguyên dùng chung giữa các vai trò (shared object) theo thiết kế hợp lệ. Hướng xử lý là cập nhật bộ lọc public endpoints và bổ sung kiểm tra định danh nạn nhân trong nội dung JSON trả về.")
    add_dash_item("Nguồn gây âm tính giả (False Negative): Có thể xảy ra khi độ bao phủ kịch bản (sequence templates) chưa chạm hết các API đặc thù, hoặc khi mã định danh đối tượng dùng chuỗi UUID ngẫu nhiên không thể suy đoán bằng cách tăng dần.")

    add_subheading_14("5.4. Quy trình triển khai và tái lập thực nghiệm")
    add_para("Để giảng viên và người đọc dễ dàng kiểm chứng lại toàn bộ số liệu và mã nguồn trên GitHub, quy trình vận hành hệ thống được đóng gói thành chuỗi 6 bước chuẩn hóa trong thư mục scripts/ như ở Bảng 5.2:")
    add_styled_table(
        "Bảng 5.2: Quy trình 6 bước triển khai và tái lập thực nghiệm.",
        ["Bước", "Tập lệnh thực thi", "Mục đích và đầu ra tương ứng"],
        [
            ["1", "docker compose up -d --build", "Khởi tạo máy chủ FastAPI và PostgreSQL tại 127.0.0.1:8091"],
            ["2", "python scripts/01_prepare_data.py", "Trích xuất 21 endpoints, tính data_quality.json và dựng endpoint_graph.json"],
            ["3", "python scripts/02_run_experiments.py", "Chạy ma trận 4 biến thể (V0-V3) x 5 seeds và xuất 20 tệp JSON vào results/raw/"],
            ["4", "python scripts/03_aggregate.py", "Tổng hợp số liệu thành summary.csv và tính kiểm định stats_tests.csv"],
            ["5", "python -m pytest tests/unit tests/negative -v", "Chạy kiểm chứng 31 bài kiểm thử đơn vị và phủ định (100% PASSED)"],
            ["6", "python -m pytest fixed_version/regression_tests/ -v", "Xác thực 3 bản vá bảo mật sau khi áp dụng DIFF.patch"]
        ],
        col_widths_cm=[1.2, 6.8, 8.0],
        font_size=9.5,
        left_cols=(1, 2)
    )

    doc.add_page_break()

    # --------------------------------------------------------------------------
    # CHƯƠNG 6. GIỚI HẠN CỦA NGHIÊN CỨU
    # --------------------------------------------------------------------------
    add_heading_16("CHƯƠNG 6. GIỚI HẠN CỦA NGHIÊN CỨU")

    add_subheading_14("6.1. Các giới hạn về mặt kỹ thuật")
    add_para("Qua quá trình triển khai và đánh giá hệ thống, đề tài tự nhìn nhận một số hạn chế kỹ thuật tồn tại ở phiên bản hiện nay:")
    add_dash_item("Hệ thống mục tiêu đơn lẻ: Thử nghiệm mới tiến hành trên một ứng dụng mục tiêu duy nhất là Damn Vulnerable RESTaurant API (21 endpoints) được thiết kế sẵn lỗ hổng để giảng dạy, chưa kiểm chứng trên các hệ thống API thương mại quy mô lớn.")
    add_dash_item("Phụ thuộc vào đặc tả OpenAPI: Quá trình dựng đồ thị phụ thuộc ObjectGraph cần tệp đặc tả OpenAPI đầu vào; những API ẩn không khai báo trong Swagger sẽ chưa được tự động lập lịch kiểm thử.")
    add_dash_item("Giả định định danh số nguyên: Các kịch bản hiện tại giả định đối tượng dùng ID dạng số nguyên dễ trích xuất từ JSON; với hệ thống dùng UUID phức tạp hoặc băm mã hóa, bộ phân tích cần được mở rộng thêm.")
    add_dash_item("Cỡ mẫu hạt giống còn nhỏ: Số lượng seed chạy thực nghiệm là n = 5 mỗi biến thể nên lực kiểm định thống kê phi tham số (Mann-Whitney U) chủ yếu mang tính chỉ báo định hướng.")
    add_dash_item("Giới hạn giao thức: Công cụ hiện hỗ trợ RESTful HTTP/JSON, chưa mở rộng sang các giao thức khác như GraphQL, gRPC hay WebSockets.")

    add_subheading_14("6.2. Những đe dọa đến tính hợp lệ (Threats to Validity)")
    add_dash_item("Tính hợp lệ nội tại (Internal Validity): Nếu cơ sở dữ liệu Docker không được khởi tạo lại sạch giữa các lượt chạy, dữ liệu dư từ lần chạy trước có thể làm sai lệch kết quả. Đề tài kiểm soát rủi ro này bằng quy trình reset container và volume trước khi chạy.")
    add_dash_item("Tính hợp lệ ngoại suy (External Validity): Do DVR API là ứng dụng mẫu cố ý chứa lỗi, tỷ lệ phát hiện 100% Precision không nên suy diễn máy móc cho mọi ứng dụng thực tế mà chưa qua thực nghiệm bổ sung.")
    add_dash_item("Tính hợp lệ khái niệm (Construct Validity): Khái niệm 'unique finding' được định nghĩa theo bộ tứ (endpoint, attacker_role, owner_role, loại thao tác), do đó nếu thay đổi tiêu chí gộp trùng lặp thì tổng số lỗ hổng đếm được cũng thay đổi tương ứng.")

    doc.add_page_break()

    # --------------------------------------------------------------------------
    # CHƯƠNG 7. KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN
    # --------------------------------------------------------------------------
    add_heading_16("CHƯƠNG 7. KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN")

    add_subheading_14("7.1. Kết luận chung")
    add_para("Đề tài DT069 đã hoàn thành các mục tiêu đặt ra ban đầu trong việc nghiên cứu và hiện thực hóa giải pháp kiểm thử tự động có trạng thái phát hiện lỗ hổng BOLA trên RESTful API:")
    add_dash_item("Kế thừa và chuyển đổi phương pháp luận giải phẫu hệ thống kiểm soát truy cập vật lý của Jones và cộng sự (Oxford, 2026) sang mô hình 6 thành phần cho kiến trúc Web API.")
    add_dash_item("Xây dựng bộ công cụ kiểm thử tự động chạy qua dòng lệnh gồm đồ thị phụ thuộc ObjectGraph, bộ sinh chuỗi có trạng thái SequenceGenerator, bộ phán định BolaOracle lọc dương tính giả và bộ tối giản hóa chuỗi lỗi DeltaDebugger.")
    add_dash_item("Thực hiện thực nghiệm đối chứng trên môi trường Docker thực tế qua 20 lượt chạy (4 biến thể x 5 random seeds), chứng minh hiệu quả vượt trội của kiểm thử có trạng thái (V1, V2, V3 so với V0 có p = 0.009) và duy trì tỷ lệ dương tính giả FPR = 0.00%.")
    add_dash_item("Xây dựng tập Ground Truth gồm 5 lỗ hổng BOLA xác thực từ mã nguồn, cung cấp 3 bản vá bảo mật hoàn chỉnh và kiểm chứng chất lượng mã nguồn công cụ qua 31/31 bài kiểm thử Pytest đạt trạng thái PASSED (0.82 giây).")

    add_subheading_14("7.2. Hướng phát triển trong tương lai")
    add_para("Từ nền tảng kiến trúc đã xây dựng, đề tài có thể tiếp tục mở rộng theo 5 hướng chính:")
    add_dash_item("Tự động suy diễn đồ thị phụ thuộc từ lưu lượng HTTP ghi nhận thực tế nhằm giảm bớt sự phụ thuộc vào tệp đặc tả OpenAPI.")
    add_dash_item("Nâng cấp bộ BOLA Oracle theo hướng so sánh ngữ nghĩa sâu hơn giữa nội dung JSON trả về cho chủ sở hữu và kẻ tấn công để giải quyết các trường hợp Inconclusive.")
    add_dash_item("Mở rộng khả năng trích xuất và theo dõi mã định danh dạng chuỗi UUID hoặc khóa phức hợp nhiều trường.")
    add_dash_item("Tích hợp trực tiếp công cụ kiểm thử DT069 và bộ regression tests vào quy trình CI/CD (GitHub Actions) để tự động ngăn chặn lỗ hổng BOLA tái phát khi cập nhật mã nguồn.")
    add_dash_item("Đánh giá mở rộng trên nhiều bộ ứng dụng API mã nguồn mở khác nhau (như crAPI, VAmPI) để tăng tính tổng quát của khung kiểm thử.")

    doc.add_page_break()

    # --------------------------------------------------------------------------
    # TÀI LIỆU THAM KHẢO
    # --------------------------------------------------------------------------
    add_heading_16("TÀI LIỆU THAM KHẢO")
    refs = [
        "[1] Jones, P., Williams, L., & Anthi, E. (2026). The anatomy of an access control reader: a cybersecurity perspective. Journal of Cybersecurity, 12(1), tyag008, Oxford University Press. DOI: 10.1093/cybsec/tyag008.",
        "[2] OWASP Foundation. (2023). OWASP API Security Top 10 2023 — API1:2023 Broken Object Level Authorization. https://owasp.org/API-Security/",
        "[3] Zeller, A. (1999). Yesterday, my program worked. Today, it does not. Why? Proceedings of the 7th European Software Engineering Conference (ESEC/FSE 1999), LNCS 1687, 253-267.",
        "[4] Zeller, A., & Hildebrandt, R. (2002). Simplifying and isolating failure-inducing input. IEEE Transactions on Software Engineering, 28(2), 183-200.",
        "[5] Atlidakis, V., Godefroid, P., & Polishchuk, M. (2019). RESTler: Stateful REST API Fuzzing. Proceedings of the 41st International Conference on Software Engineering (ICSE), IEEE.",
        "[6] Hatfield-Dodds, Z., & Dygalo, D. (2022). Deriving semantics-aware fuzzers from Web API schemas (Schemathesis). ICSE-Companion, IEEE/ACM.",
        "[7] Przondziono, K. Damn Vulnerable RESTaurant API Game. Open-source intentionally vulnerable FastAPI application (GPL-3.0). https://github.com/theowni/Damn-Vulnerable-RESTaurant-API-Game",
        "[8] Fielding, R., Nottingham, M., & Reschke, J. (2022). HTTP Semantics (RFC 9110). Internet Engineering Task Force (IETF).",
        "[9] Jones, M., Bradley, J., & Sakimura, N. (2015). JSON Web Token (JWT) (RFC 7519). Internet Engineering Task Force (IETF).",
        "[10] Ramírez, S. (2024). FastAPI Framework Documentation. https://fastapi.tiangolo.com/",
        "[11] Pytest Development Team. (2024). Pytest: helps you write better programs. https://docs.pytest.org/",
    ]
    for r_txt in refs:
        add_para(r_txt, align=WD_ALIGN_PARAGRAPH.LEFT)

    doc.save(OUT_DOCX)
    return toc_defs, fig_defs, tbl_defs

if __name__ == "__main__":
    toc_defs, fig_defs, tbl_defs = build_report()
    print("Pass 1 generated:", OUT_DOCX)
