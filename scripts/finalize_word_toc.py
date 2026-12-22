"""
finalize_word_toc.py
Dùng Microsoft Word COM để đọc đúng số trang của từng mục, hình ảnh, bảng biểu
trong Section 2 (đánh số từ trang 1), sau đó ghi lại BaoCao_DT069_CNPM1_Final.docx
với Mục lục, Danh mục hình ảnh và Danh mục bảng biểu chính xác 100%.
"""
import os
import sys
import win32com.client

ROOT = "E:/DT069"
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import generate_clean_master_report as gen

DOCX_PATH = os.path.abspath(gen.OUT_DOCX)

def collect_pages(path):
    word = win32com.client.Dispatch("Word.Application")
    word.Visible = False
    try:
        doc = word.Documents.Open(path)
        doc.Repaginate()
        sec2_start = doc.Sections(2).Range.Start

        toc_map = {}
        fig_map = {}
        tbl_map = {}

        # Read paragraphs only in Section 2
        for p in doc.Paragraphs:
            if p.Range.Start < sec2_start:
                continue
            txt = p.Range.Text.strip()
            if not txt:
                continue
            adj_page = p.Range.Information(1)  # wdActiveEndAdjustedPageNumber
            if txt.startswith("CHƯƠNG ") or txt == "TÀI LIỆU THAM KHẢO" or (txt[0].isdigit() and ". " in txt[:10]):
                toc_map[txt] = adj_page
            elif txt.startswith("Hình "):
                fig_map[txt] = adj_page
            elif txt.startswith("Bảng "):
                tbl_map[txt] = adj_page

        total_pages = doc.ComputeStatistics(2)
        sec1_end = doc.Sections(1).Range.Information(3)
        doc.Close(False)
        return toc_map, fig_map, tbl_map, total_pages, sec1_end
    finally:
        word.Quit()

if __name__ == "__main__":
    toc_defs, fig_defs, tbl_defs = gen.build_report()
    toc_map, fig_map, tbl_map, total, sec1_end = collect_pages(DOCX_PATH)
    print(f"Pass 1: total={total}, sec1_end={sec1_end}, sec2_pages={total - sec1_end}")
    print(f"Found {len(toc_map)} headings, {len(fig_map)} figures, {len(tbl_map)} tables")

    # Pass 2: rebuild with exact page numbers
    gen.build_report(toc_pages=toc_map, fig_pages=fig_map, tbl_pages=tbl_map)
    toc_map2, fig_map2, tbl_map2, total2, sec1_end2 = collect_pages(DOCX_PATH)
    print(f"Pass 2: total={total2}, sec1_end={sec1_end2}, sec2_pages={total2 - sec1_end2}")
    print("Missing TOC entries:", [l for l, _, _ in toc_defs if l not in toc_map2])
    print("Missing Fig entries:", [l for l in fig_defs if l not in fig_map2])
    print("Missing Tbl entries:", [l for l in tbl_defs if l not in tbl_map2])
