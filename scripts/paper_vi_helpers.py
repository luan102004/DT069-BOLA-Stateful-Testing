import os
import pathlib
from PIL import Image as PILImage
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as RLImage, KeepTogether, PageBreak, HRFlowable
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
import pypdf
import datetime
import win32file, win32con, pywintypes

ROOT = pathlib.Path(r"e:\DT069")
FIG_DIR = ROOT / "docs" / "paper_notes" / "figures"
PDF_OUT = ROOT / "docs" / "paper_notes" / "tyag008_VN.pdf"

# Đăng ký fonts hệ thống Windows hỗ trợ tiếng Việt đầy đủ
pdfmetrics.registerFont(TTFont("Arial", r"C:\Windows\Fonts\arial.ttf"))
pdfmetrics.registerFont(TTFont("Arial-Bold", r"C:\Windows\Fonts\arialbd.ttf"))
pdfmetrics.registerFont(TTFont("Arial-Italic", r"C:\Windows\Fonts\ariali.ttf"))
pdfmetrics.registerFont(TTFont("Arial-BoldItalic", r"C:\Windows\Fonts\arialbi.ttf"))

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_header_footer(num_pages)
            super().showPage()
        super().save()

    def draw_header_footer(self, total_pages):
        self.saveState()
        self.setFont("Arial", 8)
        self.setFillColor(colors.HexColor("#4B5563"))
        
        # Header (chỉ vẽ từ trang 2)
        if self._pageNumber > 1:
            header_text = "Journal of Cybersecurity, 2026, 12(1) | Bản dịch Tiếng Việt: Giải phẫu đầu đọc kiểm soát truy cập"
            self.drawString(42, 805, header_text)
            self.setStrokeColor(colors.HexColor("#CBD5E1"))
            self.setLineWidth(0.5)
            self.line(42, 800, 553, 800)
            
        # Footer
        footer_left = "DOI: 10.1093/cybsec/tyag008 | Đại học Cardiff & Nhóm nghiên cứu DT069"
        page_str = f"Trang {self._pageNumber} / {total_pages}"
        self.drawString(42, 35, footer_left)
        self.drawRightString(553, 35, page_str)
        self.setStrokeColor(colors.HexColor("#CBD5E1"))
        self.setLineWidth(0.5)
        self.line(42, 45, 553, 45)
        self.restoreState()

def get_fit_image(img_path, max_w=480, max_h=260):
    if not os.path.exists(img_path):
        return None
    with PILImage.open(img_path) as img:
        w, h = img.size
    aspect = h / w
    target_w = min(w, max_w)
    target_h = target_w * aspect
    if target_h > max_h:
        target_h = max_h
        target_w = target_h / aspect
    return RLImage(str(img_path), width=target_w, height=target_h)

def make_caption(fig_num, text, style):
    return Paragraph(f"<b>Hình {fig_num}.</b> {text}", style)

print("Helper definitions loaded successfully.")

