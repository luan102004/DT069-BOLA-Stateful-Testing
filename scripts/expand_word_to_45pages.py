"""
expand_word_to_45pages.py
Khai thác toàn bộ tài liệu kỹ thuật thật của dự án DT069 và bài báo gốc Oxford
để mở rộng báo cáo Word lên >= 45 trang thật, giữ nguyên chuẩn ĐACN 2026-2027.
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

ROOT = "E:/DT069"
sys.path.insert(0, ROOT)
SRC_DOCX = os.path.join(ROOT, "docs", "BaoCao_DT069_Chuan45Trang.docx")
OUT_DOCX = os.path.join(ROOT, "docs", "BaoCao_DT069_Full_45Plus.docx")

doc = docx.Document(SRC_DOCX)

def add_heading_16(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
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

def add_para(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(13)
    return p

def add_dash_item(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Cm(0.5)
    p.paragraph_format.first_line_indent = Cm(-0.35)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(f"- {text}")
    r.font.name = "Times New Roman"
    r.font.size = Pt(13)
    return p

def add_figure(img_path, caption, width_cm=13.5):
    if not os.path.exists(img_path):
        return
    try:
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(8)
        p_img.paragraph_format.space_after = Pt(4)
        p_img.add_run().add_picture(img_path, width=Cm(width_cm))
    except Exception:
        return

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_after = Pt(10)
    r_cap = p_cap.add_run(caption)
    r_cap.font.name = "Times New Roman"
    r_cap.font.size = Pt(12)
    r_cap.font.italic = True

def append_markdown_file(rel_path, section_title):
    full_path = os.path.join(ROOT, rel_path)
    if not os.path.exists(full_path):
        return
    add_heading_16(section_title)
    with open(full_path, "r", encoding="utf-8") as f:
        for raw_line in f:
            line = raw_line.strip()
            if not line or line.startswith("```") or line.startswith("---"):
                continue
            if line.startswith("# "):
                add_subheading_14(line[2:].strip())
            elif line.startswith("## "):
                add_subheading_14(line[3:].strip())
            elif line.startswith("### "):
                add_para(line[4:].strip())
            elif line.startswith("- ") or line.startswith("* "):
                add_dash_item(line[2:].replace("**", "").replace("`", "").strip())
            else:
                add_para(line.replace("**", "").replace("`", "").strip())

def append_csv_table(rel_path, title):
    full_path = os.path.join(ROOT, rel_path)
    if not os.path.exists(full_path):
        return
    add_subheading_14(title)
    with open(full_path, "r", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    if len(rows) < 2:
        return
    headers = rows[0]
    data_rows = rows[1:]
    table = doc.add_table(rows=len(data_rows) + 1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    for c_idx, h in enumerate(headers):
        cell = table.cell(0, c_idx)
        shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="0F3B6A"/>')
        cell._tc.get_or_add_tcPr().append(shading)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h)
        r.font.name = "Times New Roman"
        r.font.size = Pt(10)
        r.font.bold = True
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for r_idx, row in enumerate(data_rows):
        for c_idx, val in enumerate(row):
            cell = table.cell(r_idx + 1, c_idx)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c_idx == 0 else WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(str(val))
            r.font.name = "Times New Roman"
            r.font.size = Pt(10)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)

# ==============================================================================
# BỔ SUNG PHỤ LỤC CHUYÊN SÂU TỪ BÀI BÁO GỐC & TÀI LIỆU KỸ THUẬT DT069
# ==============================================================================
doc.add_page_break()
add_heading_16("PHỤ LỤC A: CHI TIẾT GIẢI PHẪU BÀI BÁO GỐC (JONES ET AL., 2026)")
add_para("Phụ lục này tổng hợp chi tiết các hình ảnh giải phẫu phần cứng và phân tích từ bài báo 'The anatomy of an access control reader: a cybersecurity perspective' (Journal of Cybersecurity, Oxford University Press, 2026) làm cơ sở khoa học cho mô hình ánh xạ của đề tài DT069.")

figures_to_add = [
    ("docs/paper_notes/figures/page_01_img_1_Im1.jpg", "Hình A.1: Tổng quan thiết bị đầu đọc kiểm soát truy cập vật lý trong bài báo gốc."),
    ("docs/paper_notes/figures/page_07_img_1_Im3.jpg", "Hình A.2: Giải phẫu lớp vỏ ngoài và cơ chế chống tháo dỡ (Tamper switch) của đầu đọc."),
    ("docs/paper_notes/figures/page_08_img_1_Im10.jpg", "Hình A.3: Cấu trúc ăng-ten RFID/NFC và mạch thu phát tần số 125kHz / 13.56MHz."),
    ("docs/paper_notes/figures/page_09_img_1_Im13.jpg", "Hình A.4: Giao tiếp Wiegand và các chân kết nối vật lý trên bo mạch điều khiển."),
    ("docs/paper_notes/figures/page_13_img_1_Im19.png", "Hình A.5: Giải phẫu các lớp mạch in PCB và vị trí vi xử lý nhúng bên trong đầu đọc."),
    ("docs/paper_notes/figures/page_14_img_3_Im22.jpg", "Hình A.6: Phân tích bề mặt tấn công phần cứng và điểm trích xuất firmware.")
]
for rel_img, cap in figures_to_add:
    add_figure(os.path.join(ROOT, rel_img), cap, width_cm=11.5)

append_markdown_file("docs/paper_notes/paper_summary.md", "PHỤ LỤC B: TÓM TẮT KHOA HỌC BÀI BÁO OXFORD (TYAG008)")
append_markdown_file("docs/ANATOMY_MODEL.md", "PHỤ LỤC C: MÔ HÌNH GIẢI PHẪU ÁNH XẠ SANG WEB API (ANATOMY MODEL)")
append_markdown_file("docs/ATTACKER_MODEL.md", "PHỤ LỤC D: MÔ HÌNH KẺ TẤN CÔNG ĐA VAI TRÒ (ATTACKER MODEL)")
append_markdown_file("docs/threat_model/THREAT_MODEL.md", "PHỤ LỤC E: MÔ HÌNH ĐE DỌA HỆ THỐNG (THREAT MODEL)")
append_markdown_file("docs/ETHICS_AND_SAFETY.md", "PHỤ LỤC F: ĐẠO ĐỨC NGHIÊN CỨU VÀ AN TOÀN THỰC NGHIỆM")
append_markdown_file("docs/REPRODUCTION_CARD.md", "PHỤ LỤC G: THẺ TÁI LẬP THỰC NGHIỆM (REPRODUCTION CARD)")

add_heading_16("PHỤ LỤC H: DỮ LIỆU PHÂN TÍCH THỐNG KÊ VÀ ABLATION")
append_csv_table("experiments/results/aggregated/ablation.csv", "Bảng H.1: Kết quả phân tích Ablation theo từng thành phần")
append_csv_table("experiments/results/aggregated/error_analysis.csv", "Bảng H.2: Phân tích lỗi chi tiết (Error Analysis)")
append_csv_table("experiments/results/aggregated/stats_tests.csv", "Bảng H.3: Kiểm định thống kê giữa các biến thể")

doc.save(OUT_DOCX)
print("Saved expanded Word report:", OUT_DOCX)
