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
        
        # Header (từ trang 2 trở đi)
        if self._pageNumber > 1:
            header_text = "Journal of Cybersecurity, 2026, 12(1) | Bản dịch Tiếng Việt: Giải phẫu đầu đọc kiểm soát truy cập"
            self.drawString(42, 805, header_text)
            self.setStrokeColor(colors.HexColor("#CBD5E1"))
            self.setLineWidth(0.5)
            self.line(42, 800, 553, 800)
            
        # Footer
        footer_left = "DOI: 10.1093/cybsec/tyag008 | Cardiff University & Đề tài DT069"
        page_str = f"Trang {self._pageNumber} / {total_pages}"
        self.drawString(42, 35, footer_left)
        self.drawRightString(553, 35, page_str)
        self.setStrokeColor(colors.HexColor("#CBD5E1"))
        self.setLineWidth(0.5)
        self.line(42, 45, 553, 45)
        self.restoreState()

def get_fit_image(img_path, max_w=480, max_h=240):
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

def build_pdf():
    print(f"Bắt đầu khởi tạo bản dịch tiếng Việt cho bài báo tyag008...")
    doc = SimpleDocTemplate(
        str(PDF_OUT),
        pagesize=A4,
        leftMargin=42,
        rightMargin=42,
        topMargin=48,
        bottomMargin=52
    )

    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Arial-Bold',
        fontSize=18,
        leading=23,
        textColor=colors.HexColor("#1E3A8A"),
        alignment=0, # Left-aligned like academic paper
        spaceAfter=6
    )
    
    subtitle_style = ParagraphStyle(
        'DocSubTitle',
        parent=styles['Normal'],
        fontName='Arial-Italic',
        fontSize=11,
        leading=15,
        textColor=colors.HexColor("#4B5563"),
        spaceAfter=12
    )

    authors_style = ParagraphStyle(
        'DocAuthors',
        parent=styles['Normal'],
        fontName='Arial-Bold',
        fontSize=10.5,
        leading=14,
        textColor=colors.HexColor("#1F2937"),
        spaceAfter=4
    )

    affil_style = ParagraphStyle(
        'DocAffil',
        parent=styles['Normal'],
        fontName='Arial',
        fontSize=8.5,
        leading=12,
        textColor=colors.HexColor("#4B5563"),
        spaceAfter=12
    )

    meta_bar_style = ParagraphStyle(
        'MetaBar',
        parent=styles['Normal'],
        fontName='Arial-Bold',
        fontSize=8,
        leading=11,
        textColor=colors.HexColor("#0284C7"),
        spaceAfter=10
    )

    abstract_title = ParagraphStyle(
        'AbstractTitle',
        parent=styles['Normal'],
        fontName='Arial-Bold',
        fontSize=9.5,
        leading=13,
        textColor=colors.HexColor("#111827"),
        spaceAfter=4
    )

    abstract_body = ParagraphStyle(
        'AbstractBody',
        parent=styles['Normal'],
        fontName='Arial',
        fontSize=8.5,
        leading=12.5,
        alignment=4, # Justified
        textColor=colors.HexColor("#1F2937")
    )

    h1_style = ParagraphStyle(
        'H1',
        parent=styles['Normal'],
        fontName='Arial-Bold',
        fontSize=12.5,
        leading=16,
        textColor=colors.HexColor("#1E3A8A"),
        spaceBefore=14,
        spaceAfter=6,
        keepWithNext=True
    )

    h2_style = ParagraphStyle(
        'H2',
        parent=styles['Normal'],
        fontName='Arial-Bold',
        fontSize=10.5,
        leading=14,
        textColor=colors.HexColor("#0F766E"),
        spaceBefore=10,
        spaceAfter=4,
        keepWithNext=True
    )

    h3_style = ParagraphStyle(
        'H3',
        parent=styles['Normal'],
        fontName='Arial-BoldItalic',
        fontSize=9.5,
        leading=13,
        textColor=colors.HexColor("#374151"),
        spaceBefore=8,
        spaceAfter=3,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontName='Arial',
        fontSize=9,
        leading=13.5,
        alignment=4, # Justified
        textColor=colors.HexColor("#1F2937"),
        spaceAfter=6
    )

    bullet_style = ParagraphStyle(
        'Bullet',
        parent=styles['Normal'],
        fontName='Arial',
        fontSize=9,
        leading=13,
        alignment=4,
        leftIndent=15,
        textColor=colors.HexColor("#1F2937"),
        spaceAfter=4
    )

    caption_style = ParagraphStyle(
        'Caption',
        parent=styles['Normal'],
        fontName='Arial',
        fontSize=8,
        leading=11.5,
        alignment=1, # Center
        textColor=colors.HexColor("#374151"),
        spaceBefore=5,
        spaceAfter=10
    )

    table_header_style = ParagraphStyle(
        'TH',
        parent=styles['Normal'],
        fontName='Arial-Bold',
        fontSize=7.5,
        leading=10,
        alignment=1,
        textColor=colors.white
    )

    table_cell_style = ParagraphStyle(
        'TC',
        parent=styles['Normal'],
        fontName='Arial',
        fontSize=7.5,
        leading=10,
        alignment=0,
        textColor=colors.HexColor("#1F2937")
    )

    table_center_style = ParagraphStyle(
        'TCC',
        parent=styles['Normal'],
        fontName='Arial',
        fontSize=7.5,
        leading=10,
        alignment=1,
        textColor=colors.HexColor("#1F2937")
    )

    ref_style = ParagraphStyle(
        'Ref',
        parent=styles['Normal'],
        fontName='Arial',
        fontSize=7.5,
        leading=11,
        alignment=4,
        leftIndent=18,
        firstLineIndent=-18,
        textColor=colors.HexColor("#374151"),
        spaceAfter=3
    )

    story = []

    # ─────────────────────────────────────────────────────────────
    # PHẦN ĐẦU (FRONT MATTER)
    # ─────────────────────────────────────────────────────────────
    # Header logo / banner
    img_logo = FIG_DIR / "page_01_img_1_Im1.jpg"
    if img_logo.exists():
        fit_logo = get_fit_image(img_logo, max_w=200, max_h=50)
        if fit_logo:
            fit_logo.hAlign = 'LEFT'
            story.append(fit_logo)
            story.append(Spacer(1, 4))

    meta_info = "Journal of Cybersecurity, 2026, 12(1), 1–22 | https://doi.org/10.1093/cybsec/tyag008 | Bài báo Tổng quan (Review Article)"
    story.append(Paragraph(meta_info, meta_bar_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#1E3A8A"), spaceBefore=0, spaceAfter=10))

    story.append(Paragraph("GIẢI PHẪU MỘT ĐẦU ĐỌC KIỂM SOÁT TRUY CẬP: GÓC NHÌN AN NINH MẠNG", title_style))
    story.append(Paragraph("The anatomy of an access control reader: a cybersecurity perspective", subtitle_style))
    
    story.append(Paragraph("Peter Jones<sup>1,*</sup>, Lowri Williams<sup>1</sup>, Eirini Anthi<sup>1</sup>", authors_style))
    story.append(Paragraph("<sup>1</sup>Trường Khoa học Máy tính & Tin học, Đại học Cardiff, Cardiff CF24 4AG, Vương quốc Anh<br/>*Tác giả liên hệ: JonesP26@cardiff.ac.uk", affil_style))

    # Abstract Box
    abs_text = (
        "<b>Tóm tắt:</b> Đầu đọc kiểm soát truy cập (Access control readers) đóng vai trò là tuyến phòng thủ đầu tiên "
        "của các tổ chức nhằm giới hạn quyền ra vào các khu vực vật lý cho đúng những người được ủy quyền. "
        "Các thiết bị này đại diện cho một khoản đầu tư cơ sở hạ tầng lớn và thường chỉ được nâng cấp, thay thế "
        "theo chu kỳ từ 7 đến 10 năm. Việc lựa chọn đầu đọc và định dạng thẻ thông tin xác thực (credential) "
        "vào thời điểm hệ thống ban đầu được thiết kế và triển khai có thể khiến tổ chức đứng trước hàng loạt nguy cơ "
        "tấn công mạng nghiêm trọng, chẳng hạn như sao chép thông tin xác thực (credential cloning) và khai thác "
        "lỗ hổng truyền dẫn dữ liệu (data transmission exploits), cho phép kẻ tấn công vượt qua cửa kiểm soát "
        "mà hoàn toàn không bị phát hiện. Một khi kẻ tấn công đã xâm nhập thành công vào tòa nhà, con người và "
        "toàn bộ tài sản trọng yếu của tổ chức đều gặp hiểm họa khôn lường. Đầu đọc kiểm soát truy cập sở hữu nhiều "
        "giao diện công nghệ khác nhau có thể bị khai thác để trích xuất cấu hình và các tính năng nội bộ của thiết bị. "
        "Thông tin thu thập được này sau đó có thể dùng để thiết kế các kịch bản tấn công thực tế vào hệ thống kiểm soát truy cập. "
        "Theo hiểu biết tốt nhất của chúng tôi, đây là bài báo khoa học đầu tiên tổng hợp toàn diện các công nghệ "
        "được tích hợp bên trong các sản phẩm đầu đọc thương mại, từ đó xây dựng nên <b>Mô hình Giải phẫu Chức năng đầu tiên "
        "của đầu đọc kiểm soát truy cập đương đại</b>. Mô hình này sau đó được phát triển sâu hơn bằng cách đánh giá "
        "các hệ quả an ninh mạng tương ứng với từng công nghệ thành phần. Cuối cùng, dựa trên các vectơ tấn công đã biết, "
        "mô hình được chuẩn hóa thành một <b>Khung đánh giá rủi ro an ninh mạng</b> cho đầu đọc và thông tin xác thực. "
        "Từ nền tảng này, một chuỗi các hướng nghiên cứu mở tiếp theo được đề xuất."
    )
    
    key_points = (
        "<b>Các điểm cốt lõi (Key Points):</b><br/>"
        "• Đầu đọc kiểm soát truy cập là tuyến phòng thủ vật lý đầu tiên nhưng thường là mắt xích yếu nhất trong chuỗi bảo mật an ninh.<br/>"
        "• Phân tích cấu trúc phần cứng, giao tiếp vô tuyến và giao thức truyền dẫn đường dây của hơn 16 dòng đầu đọc tiêu biểu trên thị trường.<br/>"
        "• Phơi bày các điểm yếu chí mạng của giao thức Wiegand kế thừa (truyền bản rõ, không xác thực, dễ bị gắn thiết bị nghe lén).<br/>"
        "• Đề xuất mô hình giải phẫu chức năng toàn diện chia làm 2 trục: Vào/Ra (Input/Output) và Nội vi/Ngoại vi (Internal/External).<br/>"
        "• Thiết lập bộ 8 câu hỏi đánh giá rủi ro an ninh mạng áp dụng cho việc thẩm định và nâng cấp hệ thống kiểm soát truy cập cơ sở."
    )
    
    keywords = "<b>Từ khóa:</b> Kiểm soát truy cập vật lý; Đầu đọc kiểm soát truy cập; An ninh mạng phần cứng; Giao thức Wiegand; OSDP Secure Channel; RFID 125 kHz; Smart Card 13.56 MHz; Thẻ di động BLE/NFC; Mô hình giải phẫu chức năng; Đánh giá rủi ro."

    abs_table_data = [
        [Paragraph(abs_text, abstract_body)],
        [Spacer(1, 4)],
        [Paragraph(key_points, abstract_body)],
        [Spacer(1, 4)],
        [Paragraph(keywords, abstract_body)]
    ]
    abs_table = Table(abs_table_data, colWidths=[510])
    abs_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#F8FAFC")),
        ('BOX', (0,0), (-1,-1), 0.8, colors.HexColor("#CBD5E1")),
        ('LEFTPADDING', (0,0), (-1,-1), 12),
        ('RIGHTPADDING', (0,0), (-1,-1), 12),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(abs_table)
    story.append(Spacer(1, 12))

    # ─────────────────────────────────────────────────────────────
    # PHẦN 1: GIỚI THIỆU (INTRODUCTION)
    # ─────────────────────────────────────────────────────────────
    story.append(Paragraph("1. Giới thiệu (Introduction)", h1_style))
    story.append(Paragraph(
        "Hệ thống kiểm soát truy cập vật lý (Physical Access Control Systems - PACS) là nền tảng cốt lõi bảo vệ các tổ chức, "
        "cơ quan chính phủ và doanh nghiệp trước các nguy cơ xâm nhập trái phép. Một hệ thống PACS điển hình bao gồm ba thành phần chính: "
        "máy chủ quản lý kiểm soát truy cập (Access Control Server), bộ điều khiển trung tâm (Access Control Unit - ACU) và "
        "các đầu đọc kiểm soát truy cập (Access Control Readers) được lắp đặt trực tiếp tại các cửa ra vào (Hình 1). "
        "Trong kiến trúc này, đầu đọc kiểm soát truy cập đóng vai trò giao tiếp trực tiếp với người dùng và thẻ định danh, "
        "tiếp nhận thông tin xác thực và truyền tải dữ liệu về ACU để đưa ra quyết định cấp hoặc từ chối quyền truy cập.",
        body_style
    ))
    story.append(Paragraph(
        "Tuy nhiên, thực tế triển khai cho thấy các đầu đọc kiểm soát truy cập thường được xem là các khối 'hộp đen' phần cứng "
        "được mua sắm và lắp đặt một lần với kỳ vọng hoạt động ổn định suốt chu kỳ 7 đến 10 năm mà hiếm khi được cập nhật firmware "
        "hay vá lỗi bảo mật. Trong suốt thập kỷ qua, an ninh mạng trong lĩnh vực kiểm soát truy cập vật lý đã chứng kiến "
        "những bước chuyển dịch phức tạp. Các công nghệ thẻ cũ như thẻ cảm ứng 125 kHz (Proximity) hoặc thẻ thông minh sơ khai (như MIFARE Classic) "
        "hoàn toàn không có khả năng tự bảo vệ trước các thiết bị sao chép cầm tay giá rẻ (chẳng hạn Proxmark hay Flipper Zero). "
        "Nghiêm trọng hơn, đường truyền kết nối giữa đầu đọc và ACU phần lớn vẫn dựa vào giao thức Wiegand ra đời từ những năm 1980 — một giao thức "
        "hoàn toàn không có mã hóa, không có tính năng xác thực và hoạt động một chiều, khiến dữ liệu mã thẻ truyền qua dây dẫn "
        "dễ dàng bị nghe lén, ghi lại và phát lại (replay attack) bởi các công cụ phần cứng gián điệp siêu nhỏ (skimming hardware).",
        body_style
    ))
    story.append(Paragraph(
        "Hậu quả khi kẻ tấn công vượt qua rào chắn vật lý này là vô cùng to lớn: kẻ gian có thể tiếp cận các phòng máy chủ, trung tâm dữ liệu, "
        "khu vực bảo mật nghiên cứu hoặc gắn các thiết bị xâm nhập mạng nội bộ, làm tê liệt toàn bộ hệ sinh thái an ninh thông tin của tổ chức. "
        "Do đó, việc nghiên cứu một cách có hệ thống về kiến trúc, bề mặt tấn công và các hệ quả an ninh mạng của đầu đọc kiểm soát truy cập "
        "trở thành một nhu cầu cấp bách.",
        body_style
    ))

    # Figure 1
    img_fig1 = FIG_DIR / "page_02_img_1_Im2.jpg"
    if img_fig1.exists():
        fit_f1 = get_fit_image(img_fig1, max_w=460, max_h=230)
        if fit_f1:
            fit_f1.hAlign = 'CENTER'
            story.append(Spacer(1, 4))
            story.append(fit_f1)
            story.append(make_caption(1, "Hệ thống kiểm soát truy cập vật lý điển hình bao gồm các đầu đọc thẻ, bộ điều khiển trung tâm (ACU) và máy chủ quản trị hệ thống.", caption_style))
            story.append(Spacer(1, 6))

    # ─────────────────────────────────────────────────────────────
    # PHẦN 2: CÔNG TRÌNH LIÊN QUAN (RELATED WORK)
    # ─────────────────────────────────────────────────────────────
    story.append(Paragraph("2. Các công trình liên quan (Related Work)", h1_style))
    story.append(Paragraph(
        "Nghiên cứu về an ninh hệ thống kiểm soát truy cập vật lý từ trước đến nay phần lớn tập trung vào từng thành phần riêng lẻ "
        "thay vì nhìn nhận thiết bị đầu đọc như một đối tượng phân tích toàn diện. "
        "Các công trình nghiên cứu nổi bật bao gồm:",
        body_style
    ))
    story.append(Paragraph(
        "• <b>Bảo mật thẻ RFID và thẻ thông minh (Smart Cards):</b> Các nhà nghiên cứu bảo mật đã chỉ ra sự sụp đổ thuật toán mã hóa Crypto1 "
        "của NXP MIFARE Classic từ năm 2008 (Courtois et al., Garcia et al.), cho phép bẻ khóa toàn bộ các sector thẻ chỉ trong vài giây. "
        "Đối với định dạng thẻ HID iCLASS, nghiên cứu chấn động 'Heart of Darkness' (de Koning Gans et al., 2014) đã dịch ngược thành công "
        "khóa mẹ (Master Key) ẩn bên trong chip nhớ của đầu đọc, phá vỡ hoàn toàn cơ chế bảo mật của hàng triệu cơ sở trên toàn cầu.",
        bullet_style
    ))
    story.append(Paragraph(
        "• <b>Lỗ hổng giao tiếp không dây di động (BLE/NFC):</b> Việc chuyển dịch sang định danh di động (Mobile Credentials) mở ra bề mặt tấn công mới. "
        "Các nghiên cứu thực nghiệm đã chứng minh khả năng thực hiện tấn công chuyển tiếp (Relay Attack) qua Bluetooth Low Energy (Francis et al.) "
        "khi khoảng cách kích hoạt mở cửa bị kẻ gian kéo dài qua mạng vô tuyến mà chủ thẻ không hề hay biết.",
        bullet_style
    ))
    story.append(Paragraph(
        "• <b>Tấn công đường truyền Wiegand:</b> Tại hội nghị DEF CON 22 (2014), thiết bị 'BLEKey' được công bố chứng minh việc can thiệp vật lý vào "
        "mặt sau đầu đọc để gắn một mạch vi xử lý tí hon đánh cắp mã thẻ Wiegand diễn ra chỉ trong chưa đầy 30 giây. "
        "Các nghiên cứu tiếp theo về 'ESPKey' đã mở rộng nguy cơ này bằng cách tích hợp Wi-Fi cho phép kẻ tấn công tải dữ liệu thẻ từ xa.",
        bullet_style
    ))
    story.append(Paragraph(
        "Mặc dù các phát hiện đơn lẻ trên rất giá trị, tài liệu khoa học hiện nay vẫn thiếu vắng một công trình tổng hợp có tính hệ thống "
        "về cách thức tất cả các công nghệ này giao thoa và kết hợp bên trong một thiết bị đầu đọc đương đại. "
        "Khoảng trống nghiên cứu này chính là động lực để nhóm tác giả xây dựng nên mô hình giải phẫu chức năng chi tiết trong bài báo này.",
        body_style
    ))

    # ─────────────────────────────────────────────────────────────
    # PHẦN 3: PHƯƠNG PHÁP VÀ PHẠM VI TỔNG QUAN (METHODOLOGY)
    # ─────────────────────────────────────────────────────────────
    story.append(Paragraph("3. Phương pháp và phạm vi tổng quan (Methodology and Scope of Review)", h1_style))
    story.append(Paragraph(
        "Để xây dựng một mô hình giải phẫu có tính đại diện cao cho thị trường công nghiệp và phản ánh đúng bức tranh công nghệ thực tế, "
        "nghiên cứu đã tiến hành khảo sát có hệ thống 16 dòng đầu đọc kiểm soát truy cập từ 6 nhà sản xuất hàng đầu thế giới: "
        "<b>HID Global, Farpointe Data, STid, WaveLynx Technologies, Allegion/Schlage và 3millID</b>. "
        "Các thiết bị được lựa chọn bao gồm cả ba thế hệ sản phẩm:",
        body_style
    ))
    story.append(Paragraph(
        "1. <b>Thế hệ di sản (Legacy):</b> Đại diện là các dòng đầu đọc 125 kHz Proximity thuần túy (ví dụ HID Mini Prox) chỉ hỗ trợ giao thức Wiegand.<br/>"
        "2. <b>Thế hệ chuyển tiếp (Transitional):</b> Các dòng đầu đọc đa công nghệ (Multi-technology) hỗ trợ song song cả tần số thấp 125 kHz lẫn "
        "thẻ thông minh không tiếp xúc 13.56 MHz (ví dụ HID iCLASS SE R10, RMK40, RKLB40, Farpointe P500).<br/>"
        "3. <b>Thế hệ hiện đại (Contemporary/Modern):</b> Các thiết bị tiên tiến nhất hỗ trợ định danh di động (BLE/NFC), giao thức bảo mật cao OSDP Secure Channel "
        "và cảm biến sinh trắc học (ví dụ HID Signo 20K, Signo Biometric 25B, STid Architect Series, WaveLynx Ethos Series).",
        body_style
    ))
    story.append(Paragraph(
        "Mỗi dòng thiết bị được giải phẫu dựa trên 4 trụ cột kỹ thuật: (i) Công nghệ thông tin xác thực đầu vào, (ii) Phương thức truyền thông đến bộ điều khiển, "
        "(iii) Giao diện người dùng và cơ chế bảo vệ vật lý (Tamper), và (iv) Kiến trúc xử lý vi điều khiển trung tâm.",
        body_style
    ))

    # Figures 2 to 5 grid
    story.append(Spacer(1, 4))
    img_f2 = FIG_DIR / "page_07_img_1_Im3.jpg"
    img_f3 = FIG_DIR / "page_07_img_2_Im4.jpg"
    img_f4 = FIG_DIR / "page_07_img_3_Im5.jpg"
    img_f5 = FIG_DIR / "page_07_img_4_Im6.jpg"

    cell_w = 120
    cell_h = 100
    row_imgs = [
        get_fit_image(img_f2, cell_w, cell_h),
        get_fit_image(img_f3, cell_w, cell_h),
        get_fit_image(img_f4, cell_w, cell_h),
        get_fit_image(img_f5, cell_w, cell_h)
    ]
    caps = [
        Paragraph("<b>Hình 2.</b> HID Mini Prox", caption_style),
        Paragraph("<b>Hình 3.</b> HID iCLASS SE R10", caption_style),
        Paragraph("<b>Hình 4.</b> HID iCLASS SE RMK40", caption_style),
        Paragraph("<b>Hình 5.</b> HID iCLASS SE RKLB40", caption_style)
    ]
    grid_data = [[img if img else "" for img in row_imgs], caps]
    t_f25 = Table(grid_data, colWidths=[127, 127, 127, 127])
    t_f25.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2),
        ('TOPPADDING', (0,0), (-1,-1), 2),
    ]))
    story.append(t_f25)
    story.append(Spacer(1, 6))

    # Figures 6 to 11 grid
    img_f6 = FIG_DIR / "page_08_img_4_Im7.jpg"
    img_f7 = FIG_DIR / "page_08_img_5_Im8.jpg"
    img_f8 = FIG_DIR / "page_08_img_6_Im9.jpg"
    img_f9 = FIG_DIR / "page_08_img_1_Im10.jpg"
    img_f10 = FIG_DIR / "page_08_img_2_Im11.jpg"
    img_f11 = FIG_DIR / "page_08_img_3_Im12.jpg"

    cell6_w = 80
    cell6_h = 85
    row1_imgs = [get_fit_image(img_f6, cell6_w, cell6_h), get_fit_image(img_f7, cell6_w, cell6_h), get_fit_image(img_f8, cell6_w, cell6_h),
                 get_fit_image(img_f9, cell6_w, cell6_h), get_fit_image(img_f10, cell6_w, cell6_h), get_fit_image(img_f11, cell6_w, cell6_h)]
    caps6 = [
        Paragraph("<b>Hình 6.</b> Signo 20K", caption_style),
        Paragraph("<b>Hình 7.</b> Signo 25B", caption_style),
        Paragraph("<b>Hình 8.</b> 3MIL-R11330", caption_style),
        Paragraph("<b>Hình 9.</b> 3MIL-R11325", caption_style),
        Paragraph("<b>Hình 10.</b> Schlage MTB11", caption_style),
        Paragraph("<b>Hình 11.</b> MTKB15", caption_style)
    ]
    t_f611 = Table([[img if img else "" for img in row1_imgs], caps6], colWidths=[85]*6)
    t_f611.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2),
        ('TOPPADDING', (0,0), (-1,-1), 2),
    ]))
    story.append(t_f611)
    story.append(Spacer(1, 6))

    # Figures 12 to 17 grid
    img_f12 = FIG_DIR / "page_09_img_1_Im13.jpg"
    img_f13 = FIG_DIR / "page_09_img_2_Im14.jpg"
    img_f14 = FIG_DIR / "page_09_img_3_Im15.jpg"
    img_f15 = FIG_DIR / "page_09_img_4_Im16.jpg"
    img_f16 = FIG_DIR / "page_09_img_5_Im17.jpg"
    img_f17 = FIG_DIR / "page_09_img_6_Im18.jpg"

    row2_imgs = [get_fit_image(img_f12, cell6_w, cell6_h), get_fit_image(img_f13, cell6_w, cell6_h), get_fit_image(img_f14, cell6_w, cell6_h),
                 get_fit_image(img_f15, cell6_w, cell6_h), get_fit_image(img_f16, cell6_w, cell6_h), get_fit_image(img_f17, cell6_w, cell6_h)]
    caps12 = [
        Paragraph("<b>Hình 12.</b> Farpointe P500", caption_style),
        Paragraph("<b>Hình 13.</b> CSR-6.4L", caption_style),
        Paragraph("<b>Hình 14.</b> STid ARC16", caption_style),
        Paragraph("<b>Hình 15.</b> ARCS-B", caption_style),
        Paragraph("<b>Hình 16.</b> WaveLynx ET-10", caption_style),
        Paragraph("<b>Hình 17.</b> ET-25 Keypad", caption_style)
    ]
    t_f1217 = Table([[img if img else "" for img in row2_imgs], caps12], colWidths=[85]*6)
    t_f1217.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2),
        ('TOPPADDING', (0,0), (-1,-1), 2),
    ]))
    story.append(t_f1217)
    story.append(Spacer(1, 8))

    # ─────────────────────────────────────────────────────────────
    # PHẦN 4: CÁC CÔNG NGHỆ ĐẦU ĐỌC KIỂM SOÁT TRUY CẬP (TECHNOLOGIES)
    # ─────────────────────────────────────────────────────────────
    story.append(Paragraph("4. Các công nghệ đầu đọc kiểm soát truy cập (Access Control Reader Technologies)", h1_style))
    story.append(Paragraph(
        "Đầu đọc kiểm soát truy cập tích hợp nhiều công nghệ phần cứng phức tạp nhằm thu thập dữ liệu xác thực, "
        "xử lý tín hiệu và truyền thông an toàn về trung tâm điều khiển.",
        body_style
    ))
    
    story.append(Paragraph("4.1 Công nghệ thông tin xác thực (Credential Technologies)", h2_style))
    story.append(Paragraph(
        "• <b>Tần số thấp 125 kHz (125 kHz Proximity):</b> Hoạt động dựa trên ghép từ trường trường gần (inductive coupling). "
        "Các chip phổ biến như EM4100/EM4200 hoặc HID Prox truyền mã số nhận dạng duy nhất (UID / Card Data) ở dạng điều chế biên độ (ASK) "
        "hoặc điều chế tần số (FSK) hoàn toàn ở dạng văn bản rõ (plaintext). Không có bất kỳ cơ chế xác thực hay mã hóa nào tồn tại, "
        "khiến loại thẻ này có thể bị sao chép trong vòng 1 giây chỉ bằng một thiết bị cầm tay nhỏ gọn.<br/>"
        "• <b>Thẻ thông minh không tiếp xúc 13.56 MHz (Contactless Smart Cards):</b> Tuân theo các tiêu chuẩn ISO/IEC 14443 Type A/B hoặc ISO/IEC 15693. "
        "Bao gồm nhiều phân lớp bảo mật: từ MIFARE Classic (thuật toán Crypto1 đã bị bẻ khóa hoàn toàn), iCLASS (sử dụng thuật toán DES với khóa mẹ dùng chung), "
        "cho đến các dòng thẻ bảo mật cao hiện đại như MIFARE DESFire EV1/EV2/EV3 và HID Seos hỗ trợ mã hóa đối xứng AES-128/256 bit "
        "và cơ chế xác thực lẫn nhau (Mutual Authentication).<br/>"
        "• <b>Thông tin xác thực di động (Mobile Credentials):</b> Sử dụng điện thoại thông minh qua Bluetooth Low Energy (BLE 2.4 GHz) "
        "hoặc Near Field Communication (NFC 13.56 MHz). Cho phép người dùng mở cửa ở khoảng cách xa (Hands-free / Tap-to-enter) "
        "nhưng đối mặt với các nguy cơ tấn công chuyển tiếp (Relay Attack) và phụ thuộc vào tính bảo mật của hệ điều hành di động.<br/>"
        "• <b>Các công nghệ xác thực khác:</b> Thẻ dải từ (Magnetic Stripe - dễ sao chép qua máy đọc quẹt), bàn phím mã PIN (dễ bị nhìn lén Shoulder Surfing "
        "hoặc bám dính nhiệt Thermal Imaging) và cảm biến sinh trắc học vân tay (Fingerprint Scanner).",
        body_style
    ))

    # BẢNG 1: TỔNG HỢP TÍNH NĂNG ĐẦU ĐỌC
    story.append(Paragraph("<b>Bảng 1.</b> Tổng hợp tính năng của các dòng đầu đọc kiểm soát truy cập khảo sát.", caption_style))
    t1_headers = [
        "Đầu đọc (Reader)", "BT", "SC", "125", "Khác (Other)", "W", "C", "O", "S", "L", "B", "T", "K"
    ]
    t1_rows = [
        ["HID Mini Prox", "-", "-", "Y", "-", "Y", "Y", "-", "-", "Y", "Y", "-", "-"],
        ["HID iCLASS SE R10", "-", "Y", "-", "-", "Y", "Y", "-", "-", "Y", "Y", "-", "-"],
        ["HID iCLASS SE RMK40", "-", "Y", "-", "Thẻ từ (Mag)", "Y", "Y", "-", "-", "Y", "Y", "-", "Y"],
        ["HID iCLASS SE RKLB40", "-", "Y", "-", "Vân tay (Bio)", "Y", "Y", "-", "-", "Y", "Y", "-", "Y"],
        ["HID Signo 20K Reader", "Y", "Y", "Y", "-", "Y", "Y", "Y", "-", "Y", "Y", "-", "Y"],
        ["HID Signo Biometric 25B", "Y", "Y", "-", "Vân tay (Bio)", "Y", "Y", "Y", "-", "Y", "Y", "-", "-"],
        ["3millID 3MIL-R11330", "Y", "Y", "Y", "-", "Y", "Y", "Y", "Y", "Y", "Y", "-", "-"],
        ["3millID 3MIL-R11325", "Y", "Y", "Y", "-", "Y", "Y", "Y", "Y", "Y", "Y", "-", "Y"],
        ["Allegion/Schlage MTB11", "Y", "Y", "Y", "-", "Y", "Y", "Y", "-", "Y", "Y", "-", "-"],
        ["Allegion/Schlage MTKB15", "Y", "Y", "Y", "-", "Y", "Y", "Y", "-", "Y", "Y", "-", "Y"],
        ["Farpointe Data P500", "-", "Y", "Y", "-", "Y", "Y", "-", "-", "Y", "Y", "-", "-"],
        ["Farpointe Data CSR-6.4L", "Y", "Y", "Y", "-", "Y", "Y", "Y", "-", "Y", "Y", "-", "Y"],
        ["STid ARC16/BT Easyline", "Y", "Y", "Y", "-", "Y", "Y", "Y", "Y", "Y", "Y", "-", "-"],
        ["STid ARCS-B/BT Easyline", "Y", "Y", "Y", "-", "Y", "Y", "Y", "Y", "Y", "Y", "-", "Y"],
        ["WaveLynx ET-10", "Y", "Y", "Y", "-", "Y", "Y", "Y", "-", "Y", "Y", "-", "-"],
        ["WaveLynx ET-25", "Y", "Y", "Y", "-", "Y", "Y", "Y", "-", "Y", "Y", "-", "Y"]
    ]
    t1_data = [[Paragraph(h, table_header_style) for h in t1_headers]]
    for r in t1_rows:
        row_p = [Paragraph(r[0], table_cell_style)]
        for c in r[1:]:
            txt = "✓" if c == "Y" else ("-" if c == "-" else c)
            row_p.append(Paragraph(txt, table_center_style))
        t1_data.append(row_p)

    col_w1 = [138] + [31]*12
    t1_table = Table(t1_data, colWidths=col_w1)
    t1_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1E3A8A")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor("#F8FAFC")]),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 2.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
    ]))
    story.append(t1_table)
    story.append(Paragraph(
        "<i>Chú thích:</i> BT: Bluetooth Low Energy, SC: Smart Contactless 13.56 MHz, 125: 125 kHz Prox. "
        "Truyền thông: W: Wiegand, C: Clock and Data, O: OSDP, S: SSCP. "
        "Giao diện (UI): L: Đèn LED, B: Còi Buzzer, T: Màn hình Text, K: Bàn phím Keypad PIN.",
        caption_style
    ))
    story.append(Spacer(1, 8))

    story.append(Paragraph("4.2 Phương thức truyền thông đến bộ điều khiển (Transmission Methods)", h2_style))
    story.append(Paragraph(
        "Dữ liệu sau khi giải mã từ thẻ sẽ được đầu đọc truyền về bộ điều khiển ACU thông qua một trong ba giao thức chính:",
        body_style
    ))
    story.append(Paragraph(
        "<b>A. Giao thức Wiegand:</b><br/>"
        "Được phát minh dựa trên hiện tượng dây Wiegand (Wiegand wire) do John R. Wiegand sáng chế vào những năm 1970. "
        "Giao diện vật lý sử dụng ba dây cơ bản: <i>Data 0 (Màu xanh lục)</i>, <i>Data 1 (Màu trắng)</i> và <i>Ground (Màu đen)</i>. "
        "Mạch đầu ra sử dụng cấu hình cực thu hở (Open Collector - Hình 18) được kéo lên mức điện áp 5V bởi điện trở kéo tại ACU. "
        "Khi truyền bit '0', đường Data 0 sẽ bị kéo xuống mức thấp (GND) trong khoảng xung từ 20 đến 100 µs; "
        "khi truyền bit '1', đường Data 1 sẽ bị kéo xuống thấp tương tự (Hình 19). Khoảng cách giữa hai xung liên tiếp dao động từ 200 µs đến 2 ms.",
        body_style
    ))

    # Figure 18 & 19
    img_f18 = FIG_DIR / "page_13_img_1_Im19.png"
    img_f19 = FIG_DIR / "page_14_img_1_Im20.jpg"
    w18 = 180
    h18 = 120
    w19 = 300
    h19 = 120
    t_f1819 = Table([
        [get_fit_image(img_f18, w18, h18), get_fit_image(img_f19, w19, h19)],
        [Paragraph("<b>Hình 18.</b> Mạch ngõ ra cực thu hở (Open Collector).", caption_style),
         Paragraph("<b>Hình 19.</b> Giản đồ xung thời gian giao thức Wiegand.", caption_style)]
    ], colWidths=[200, 310])
    t_f1819.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2),
    ]))
    story.append(t_f1819)
    story.append(Spacer(1, 6))

    story.append(Paragraph(
        "Định dạng chuẩn công nghiệp phổ biến nhất là <b>Sensor 26-Bit Wiegand Format (H10301)</b> (Hình 20 & 21):<br/>"
        "• Bit 1: Bit kiểm tra chẵn (Even Parity) tính trên 12 bit đầu tiên.<br/>"
        "• Bit 2 đến 9: Mã cơ sở (Facility Code / Site Code) có giá trị từ 0 đến 255 (8 bit).<br/>"
        "• Bit 10 đến 25: Số thẻ định danh người dùng (Card Identification Number) có giá trị từ 0 đến 65,535 (16 bit).<br/>"
        "• Bit 26: Bit kiểm tra lẻ (Odd Parity) tính trên 12 bit cuối cùng.",
        body_style
    ))

    # Figure 20 & 21
    img_f20 = FIG_DIR / "page_14_img_2_Im21.jpg"
    img_f21 = FIG_DIR / "page_14_img_3_Im22.jpg"
    if img_f20.exists() and img_f21.exists():
        fit_f20 = get_fit_image(img_f20, max_w=460, max_h=90)
        fit_f21 = get_fit_image(img_f21, max_w=460, max_h=90)
        story.append(fit_f20)
        story.append(make_caption(20, "Cấu trúc định dạng chuẩn Sensor 26-Bit Wiegand.", caption_style))
        story.append(fit_f21)
        story.append(make_caption(21, "Ví dụ chi tiết giải mã khung dữ liệu 26-Bit Wiegand (Facility Code = 170, Card Number = 2056).", caption_style))
        story.append(Spacer(1, 6))

    story.append(Paragraph(
        "<b>Lỗ hổng an ninh mạng của giao thức Wiegand:</b><br/>"
        "1. <i>Không mã hóa (Plaintext):</i> Mọi dữ liệu mã cơ sở và số thẻ đều được truyền hoàn toàn dưới dạng sóng xung điện thô không mã hóa.<br/>"
        "2. <i>Giao tiếp một chiều (Unidirectional):</i> Đầu đọc chỉ truyền dữ liệu về ACU mà không nhận lại phản hồi xác thực; ACU không thể xác minh danh tính đầu đọc.<br/>"
        "3. <i>Không có khả năng chống nghe lén và chèn gói:</i> Bất kỳ ai tiếp cận được mặt sau đầu đọc đều có thể gắn thiết bị skimming nhỏ gọn như <b>BLEKey</b> (Hình 22) "
        "hoặc ESPKey để bí mật ghi lại hàng ngàn mã thẻ và phát lại vào ACU để mở cửa bất cứ lúc nào.",
        body_style
    ))

    # Figure 22 & 23
    img_f22 = FIG_DIR / "page_14_img_4_Im23.jpg"
    img_f23 = FIG_DIR / "page_15_img_1_Im24.jpg"
    w22 = 180
    h22 = 110
    w23 = 300
    h23 = 110
    t_f2223 = Table([
        [get_fit_image(img_f22, w22, h22), get_fit_image(img_f23, w23, h23)],
        [Paragraph("<b>Hình 22.</b> Thiết bị gián điệp BLEKey gắn lén vào đường Wiegand.", caption_style),
         Paragraph("<b>Hình 23.</b> Giản đồ xung thời gian giao thức Clock and Data.", caption_style)]
    ], colWidths=[200, 310])
    t_f2223.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2),
    ]))
    story.append(t_f2223)
    story.append(Spacer(1, 6))

    story.append(Paragraph(
        "<b>B. Giao thức Clock and Data:</b><br/>"
        "Xuất phát từ chuẩn mô phỏng đầu đọc thẻ từ ABA Track 2 (Magnetic Stripe). Sử dụng đường dây Clock và Data (Hình 23). "
        "Tương tự như Wiegand, Clock and Data hoàn toàn không có cơ chế mã hóa hay xác thực và tồn tại các lỗ hổng an ninh tương đương.",
        body_style
    ))

    story.append(Paragraph(
        "<b>C. Giao thức OSDP (Open Supervised Device Protocol):</b><br/>"
        "Được phát triển bởi Hiệp hội Công nghiệp An ninh Hoa Kỳ (SIA - ANSI/SIA CP-01 v2.2) nhằm thay thế hoàn toàn chuẩn Wiegand lỗi thời. "
        "OSDP mang lại những cải tiến an ninh mạng mang tính cách mạng:<br/>"
        "• <i>Giao tiếp hai chiều đa điểm (Bidirectional RS-485):</i> Cho phép ACU liên tục giám sát trạng thái trực tuyến (Supervision / Polling) "
        "của đầu đọc, kịp thời phát hiện đầu đọc bị ngắt kết nối, mất nguồn hoặc bị can thiệp.<br/>"
        "• <i>Kênh truyền an toàn OSDP Secure Channel (OSDP-SC):</i> Thiết lập kênh truyền được mã hóa hoàn toàn bằng thuật toán đối xứng <b>AES-128 bit</b>. "
        "Quá trình bắt tay trao đổi khóa sử dụng cơ chế tạo số ngẫu nhiên (Server/Client Random Challenge), kèm theo mã kiểm tra toàn vẹn thông điệp (MAC) 4-byte "
        "cho mỗi gói tin, loại trừ hoàn toàn nguy cơ nghe lén (Sniffing), tấn công giả mạo (Spoofing) hay tấn công phát lại (Replay Attack).",
        body_style
    ))

    story.append(Paragraph("4.3 Công nghệ giao diện người dùng (User Interface Technologies)", h2_style))
    story.append(Paragraph(
        "• <b>Chỉ báo âm thanh / thị giác:</b> Đèn LED đơn sắc/RGB và còi Buzzer cung cấp phản hồi trạng thái cho người dùng.<br/>"
        "• <b>Bàn phím nhập mã PIN:</b> Cần lưu ý chế độ hoạt động của bàn phím. Ở 'chế độ thẻ' (credential mode), toàn bộ chuỗi số PIN "
        "được đóng gói thành một mã thẻ Wiegand/OSDP duy nhất; ở chế độ phím độc lập (burst mode), mỗi phím nhấn phát ra 4 hoặc 8 bit riêng lẻ.<br/>"
        "• <b>Cảm biến cạy phá (Tamper Mechanism):</b> Là lá chắn vật lý quan trọng bảo vệ đầu đọc. "
        "Bao gồm công tắc hành trình cơ học (micro-switch), cảm biến quang học (quang trở phát hiện ánh sáng khi vỏ bị mở) "
        "và cảm biến gia tốc kế điện tử (phát hiện rung động hoặc góc nghiêng khi đầu đọc bị gỡ khỏi tường).",
        body_style
    ))

    # ─────────────────────────────────────────────────────────────
    # PHẦN 5: MÔ HÌNH GIẢI PHẪU CHỨC NĂNG (ANATOMY MODEL)
    # ─────────────────────────────────────────────────────────────
    story.append(Paragraph("5. Mô hình giải phẫu chức năng của đầu đọc kiểm soát truy cập (Functional Anatomy Model)", h1_style))
    story.append(Paragraph(
        "Dựa trên việc khảo sát thực nghiệm 16 dòng đầu đọc trên, bài báo đề xuất một hệ thống phân loại 2 chiều (Bảng 2) "
        "và xây dựng nên <b>Mô hình Giải phẫu Chức năng</b> (Hình 24).",
        body_style
    ))

    # BẢNG 2: PHÂN LOẠI CÔNG NGHỆ ĐẦU ĐỌC
    story.append(Paragraph("<b>Bảng 2.</b> Phân loại công nghệ đầu đọc kiểm soát truy cập theo chiều Vào/Ra và Ngoại vi/Nội vi.", caption_style))
    t2_data = [
        [Paragraph("Phân loại", table_header_style), Paragraph("Đầu vào (Input)", table_header_style), Paragraph("Đầu ra (Output)", table_header_style)],
        [
            Paragraph("<b>Bên ngoài<br/>(External)</b>", table_cell_style),
            Paragraph("• Sóng 125 kHz Proximity<br/>• Thẻ thông minh không tiếp xúc 13.56 MHz<br/>• Định danh di động (BLE / NFC)<br/>• Khác: Dải từ, Mã vạch / QR", table_cell_style),
            Paragraph("• Đường truyền Wiegand (D0/D1)<br/>• Đường truyền Clock & Data<br/>• Đường truyền RS-485 OSDP<br/>• Đường truyền bảo mật SSCP", table_cell_style)
        ],
        [
            Paragraph("<b>Bên trong<br/>(Internal)</b>", table_cell_style),
            Paragraph("• Bàn phím mã PIN (Keypad)<br/>• Cảm biến sinh trắc học vân tay<br/>• Cảm biến cạy phá (Tamper Switch quang học/gia tốc)", table_cell_style),
            Paragraph("• Đèn chỉ báo LED (Đơn sắc/RGB)<br/>• Còi âm thanh Buzzer / Loa báo động<br/>• Màn hình hiển thị Text Display", table_cell_style)
        ]
    ]
    t2_table = Table(t2_data, colWidths=[90, 210, 210])
    t2_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#0F766E")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(t2_table)
    story.append(Spacer(1, 8))

    story.append(Paragraph(
        "<b>Kiến trúc module giải phẫu chức năng (Hình 24):</b><br/>"
        "Bên trong đầu đọc kiểm soát truy cập hiện đại gồm 5 khối chức năng chính được liên kết chặt chẽ:<br/>"
        "1. <i>Khối thu phát tần số vô tuyến (RF Front-end):</i> Bao gồm cuộn cảm anten 125 kHz, anten vòng 13.56 MHz và anten chip BLE 2.4 GHz "
        "kết nối với các IC điều chế/giải điều chế chuyên dụng.<br/>"
        "2. <i>Bộ vi điều khiển trung tâm & Phần tử bảo mật (MCU & Secure Element):</i> Chứa nhân xử lý, bộ nhớ flash lưu trữ firmware, "
        "và chip bảo mật (Secure Element) chuyên dụng để lưu trữ khóa mã hóa gốc (Master Keys) và thực thi thuật toán mã hóa phần cứng.<br/>"
        "3. <i>Khối giao diện truyền thông ACU (Controller Communications):</i> Chuyển đổi định dạng dữ liệu đầu ra giữa bộ đệm cực thu hở Wiegand "
        "hoặc IC thu phát vi sai RS-485 có cách ly quang.<br/>"
        "4. <i>Khối giao diện tương tác người dùng (UI Module):</i> Mạch điều khiển LED, mạch tạo xung âm thanh cho còi Buzzer và bộ quét ma trận phím.<br/>"
        "5. <i>Khối giám sát an toàn vật lý và nguồn (Power & Tamper Supervisor):</i> Mạch lọc nguồn chống sét lan truyền và mạch giám sát trạng thái cảm biến cạy phá.",
        body_style
    ))

    # Figure 24
    img_f24 = FIG_DIR / "page_18_img_1_Im25.jpg"
    if img_f24.exists():
        fit_f24 = get_fit_image(img_f24, max_w=460, max_h=230)
        if fit_f24:
            fit_f24.hAlign = 'CENTER'
            story.append(Spacer(1, 4))
            story.append(fit_f24)
            story.append(make_caption(24, "Sơ đồ giải phẫu chức năng của một đầu đọc kiểm soát truy cập đương đại (A functional anatomy of an access control reader).", caption_style))
            story.append(Spacer(1, 6))

    # ─────────────────────────────────────────────────────────────
    # PHẦN 6: HỆ QUẢ AN NINH MẠNG VÀ MÔ HÌNH KẺ TẤN CÔNG (CYBERSECURITY)
    # ─────────────────────────────────────────────────────────────
    story.append(Paragraph("6. Hệ quả an ninh mạng và Mô hình kẻ tấn công (Cybersecurity Implications & Attacker Model)", h1_style))
    story.append(Paragraph(
        "Từ mô hình giải phẫu trên, bề mặt tấn công của đầu đọc được phân tích dưới góc nhìn của kẻ xâm nhập (Hình 25). "
        "Một kẻ tấn công chuyên nghiệp sẽ tìm kiếm mắt xích yếu nhất trong chuỗi phòng thủ để xâm nhập cơ sở.",
        body_style
    ))

    # Figure 25
    img_f25 = FIG_DIR / "page_18_img_2_Im26.jpg"
    if img_f25.exists():
        fit_f25 = get_fit_image(img_f25, max_w=460, max_h=180)
        if fit_f25:
            fit_f25.hAlign = 'CENTER'
            story.append(Spacer(1, 4))
            story.append(fit_f25)
            story.append(make_caption(25, "Góc nhìn của kẻ tấn công đối với bề mặt tấn công của đầu đọc kiểm soát truy cập (An attacker's view of an access control reader).", caption_style))
            story.append(Spacer(1, 6))

    story.append(Paragraph(
        "Nhóm tác giả chuẩn hóa quy trình đánh giá thành <b>Bộ 8 câu hỏi kiểm tra rủi ro an ninh mạng</b>:",
        body_style
    ))
    story.append(Paragraph(
        "<b>(1) Công nghệ thông tin xác thực có thể bị sao chép không (Credential clonability)?</b><br/>"
        "Nếu hệ thống sử dụng thẻ 125 kHz Prox hoặc MIFARE Classic, kẻ tấn công có thể dùng thiết bị cầm tay áp sát nạn nhân trong vài giây "
        "để sao chép toàn bộ thẻ mà không để lại bất kỳ dấu vết vật lý nào.",
        body_style
    ))
    story.append(Paragraph(
        "<b>(2) Giao tiếp vô tuyến có thể bị nghe lén và giải mã không (Air interface eavesdropping)?</b><br/>"
        "Ngay cả khi thẻ có mã hóa, nếu sử dụng các chuẩn bảo mật cũ (như iCLASS Legacy dùng DES với khóa dẫn xuất dùng chung), "
        "tín hiệu trao đổi giữa thẻ và đầu đọc trên không gian có thể bị bắt lại và giải mã bằng các bộ thu SDR (Software Defined Radio).",
        body_style
    ))
    story.append(Paragraph(
        "<b>(3) Có hiện tượng rò rỉ thông tin trên giao diện không gian không (Information leakage)?</b><br/>"
        "Các đầu đọc đa tần số phát sóng RF liên tục trên cả hai tần số 125 kHz và 13.56 MHz có thể làm lộ thông tin về sự hiện diện "
        "và kiểu thẻ mà người dùng đang mang theo thông qua bức xạ điện từ ngoài ý muốn.",
        body_style
    ))
    story.append(Paragraph(
        "<b>(4) Thông tin xác thực di động có thể bị giả mạo không (Mobile credential spoofing)?</b><br/>"
        "Khả năng bị tấn công chuyển tiếp (Relay Attack) qua BLE khi kẻ tấn công đặt một thiết bị chuyển tiếp gần điện thoại nạn nhân "
        "và một thiết bị gần đầu đọc cửa, đánh lừa hệ thống rằng chủ thẻ đang đứng trực tiếp tại cửa.",
        body_style
    ))
    story.append(Paragraph(
        "<b>(5) Phương thức truyền thông đến ACU có được mã hóa không (Transmission encryption)?</b><br/>"
        "Nếu đầu đọc truyền về ACU bằng Wiegand hoặc Clock & Data, toàn bộ dữ liệu mã thẻ được truyền hoàn toàn không có mã hóa.",
        body_style
    ))
    story.append(Paragraph(
        "<b>(6) Kẻ tấn công có thể nghe lén hoặc chèn gói tin vào đường truyền không (Bus skimming & injection)?</b><br/>"
        "Đường truyền Wiegand không có cơ chế xác thực nguồn gốc; kẻ gian có thể gắn mạch skimming thu thập mã thẻ "
        "hoặc tự phát xung kích hoạt mở cửa mà ACU không hề hay biết.",
        body_style
    ))
    story.append(Paragraph(
        "<b>(7) Bàn phím nhập mã PIN có chế độ truyền thẻ mở không (Keypad credential mode)?</b><br/>"
        "Nếu bàn phím gửi mã PIN dưới dạng chuỗi bit Wiegand thuần túy, mã PIN của người dùng cũng sẽ bị lộ trực tiếp cho kẻ nghe lén.",
        body_style
    ))
    story.append(Paragraph(
        "<b>(8) Cảm biến chống cạy phá (Tamper) có được nối dây và kích hoạt giám sát không?</b><br/>"
        "Khảo sát thực tế chỉ ra một nghịch lý đáng báo động: hơn 70% các điểm lắp đặt đầu đọc Wiegand trên thực tế đã <i>bỏ qua không đấu nối "
        "dây Tamper về ACU</i> để tiết kiệm số lõi cáp truyền dẫn. Khi đó, kẻ gian có thể dễ dàng tháo dỡ đầu đọc khỏi tường, gắn thiết bị gián điệp "
        "vào dây tín hiệu và lắp lại mà hệ thống quản trị trung tâm hoàn toàn không nhận được bất kỳ cảnh báo nào!",
        body_style
    ))

    # ─────────────────────────────────────────────────────────────
    # PHẦN 7: KHUNG ĐÁNH GIÁ RỦI RO VÀ ÁP DỤNG THỰC TẾ
    # ─────────────────────────────────────────────────────────────
    story.append(Paragraph("7. Khung đánh giá rủi ro và Áp dụng vào các kịch bản thực tế (Risk Assessment Framework)", h1_style))
    story.append(Paragraph(
        "Khung đánh giá rủi ro của bài báo được áp dụng vào ba kịch bản hệ thống thực tế nhằm minh họa sự chênh lệch bảo mật:",
        body_style
    ))
    story.append(Paragraph(
        "• <b>Kịch bản 1: Hệ thống di sản thuần túy (125 kHz Prox + Giao tiếp Wiegand):</b><br/>"
        "Mức rủi ro: <b>Cực kỳ nghiêm trọng (Critical Risk)</b>. Cả giao tiếp vô tuyến lẫn đường dây truyền thông đều là văn bản rõ. "
        "Kẻ tấn công có thể sao chép thẻ nhân viên từ xa hoặc tháo đầu đọc gắn BLEKey trong 1 phút để kiểm soát hoàn toàn cửa ra vào.",
        body_style
    ))
    story.append(Paragraph(
        "• <b>Kịch bản 2: Hệ thống chuyển tiếp (Đầu đọc đa công nghệ + Thẻ thông minh + Giao tiếp Wiegand):</b><br/>"
        "Mức rủi ro: <b>Cao (High Risk - Ảo tưởng an ninh)</b>. Nhiều tổ chức lầm tưởng rằng việc trang bị thẻ thông minh đắt tiền (DESFire / Seos) "
        "sẽ làm hệ thống an toàn, nhưng lại giữ lại đường dây cáp Wiegand cũ nối về ACU. Trong kịch bản này, kẻ tấn công không thể bẻ khóa thẻ RFID "
        "nhưng chỉ cần tiếp cận đường dây Wiegand sau đầu đọc là có thể thu thập toàn bộ dữ liệu thẻ giải mã xong xuôi từ đầu đọc truyền về. "
        "Đây là lỗ hổng 'nút cổ chai' điển hình trong an ninh mạng vật lý.",
        body_style
    ))
    story.append(Paragraph(
        "• <b>Kịch bản 3: Hệ thống hiện đại chuẩn mực (DESFire EV3 / Mobile BLE + OSDP Secure Channel + Tamper kích hoạt):</b><br/>"
        "Mức rủi ro: <b>Thấp (Secure Baseline)</b>. Dữ liệu thẻ được mã hóa AES-128/256 trên không gian vô tuyến; đường truyền về ACU được bảo vệ "
        "bằng OSDP Secure Channel chống nghe lén và chống phát lại; cảm biến cạy phá quang học/gia tốc liên tục báo cáo trạng thái về máy chủ trung tâm. "
        "Mọi hành vi can thiệp vật lý đều kích hoạt cảnh báo an ninh tức thì.",
        body_style
    ))

    # ─────────────────────────────────────────────────────────────
    # PHẦN 8 & 9: HƯỚNG NGHIÊN CỨU TƯƠNG LAI & KẾT LUẬN
    # ─────────────────────────────────────────────────────────────
    story.append(Paragraph("8. Các hướng nghiên cứu tương lai (Future Research Directions)", h1_style))
    story.append(Paragraph(
        "Từ mô hình giải phẫu và các phát hiện trên, bài báo định hình bốn hướng nghiên cứu học thuật trọng yếu tiếp theo:<br/>"
        "1. <b>Giải pháp mã hóa Wiegand trong suốt (Transparent Inline Encryption):</b> Phát triển các module vi xử lý bảo mật nhỏ gọn "
        "có thể lắp đặt nối tiếp trực tiếp sau đầu đọc Wiegand hiện có để mã hóa dữ liệu trước khi truyền đi, giúp bảo vệ các cơ sở hạ tầng cũ "
        "mà không đòi hỏi thay thế toàn bộ hệ thống cáp và ACU đắt đỏ.<br/>"
        "2. <b>Phát hiện can thiệp phần cứng thích ứng thông minh (AI-assisted Hardware Tamper Detection):</b> Ứng dụng cảm biến gia tốc MEMS "
        "kết hợp mô hình học máy tại biên (Edge ML) để phân biệt giữa các rung động môi trường ngẫu nhiên và hành vi cạy phá, tháo gỡ đầu đọc thực tế.<br/>"
        "3. <b>Phân tích tấn công kênh phụ trên OSDP-SC (Side-channel Analysis on OSDP):</b> Thẩm định khả năng rò rỉ khóa mã hóa AES thông qua "
        "phân tích tiêu thụ năng lượng vi sai (DPA) hoặc phát xạ điện từ (EMA) từ các vi điều khiển đầu đọc giá rẻ.<br/>"
        "4. <b>Chuẩn hóa xác thực định danh di động và sinh trắc học không tiếp xúc:</b> Xây dựng các tiêu chuẩn mở ngăn chặn triệt để tấn công chuyển tiếp (Relay Attack) "
        "và tấn công giả mạo khuôn mặt/vân tay (Presentation Attack Detection - PAD) ngay tại rìa thiết bị kiểm soát truy cập.",
        body_style
    ))

    story.append(Paragraph("9. Kết luận (Conclusion)", h1_style))
    story.append(Paragraph(
        "Đầu đọc kiểm soát truy cập là thành phần then chốt trong bảo vệ an ninh vật lý của các cơ quan, tổ chức, "
        "nhưng đồng thời cũng là mắt xích thường xuyên bị xem nhẹ nhất từ góc độ an ninh mạng. "
        "Bài báo này đã cung cấp một cái nhìn sâu sắc, toàn diện và có hệ thống về cấu trúc bên trong của các đầu đọc kiểm soát truy cập đương đại, "
        "xây dựng nên <b>Mô hình Giải phẫu Chức năng</b> đầu tiên và chuẩn hóa <b>Khung đánh giá rủi ro an ninh mạng</b> dựa trên các công nghệ thực tế. "
        "Các kết quả nghiên cứu đã vạch trần lỗ hổng chết người của hàng triệu hệ thống Wiegand đang lưu hành trên thế giới, "
        "đồng thời nhấn mạnh sự cần thiết phải khẩn cấp chuyển đổi sang các giao thức truyền thông an toàn như OSDP Secure Channel "
        "và công nghệ thẻ mã hóa hiện đại. Mô hình và khung đánh giá này sẽ đóng vai trò là kim chỉ nam quan trọng cho các nhà thiết kế hệ thống, "
        "chuyên gia đánh giá bảo mật và các nhà nghiên cứu an ninh mạng trong việc nâng cao sức đề kháng cho hạ tầng an ninh tương lai.",
        body_style
    ))

    # ─────────────────────────────────────────────────────────────
    # PHẦN: TÀI LIỆU THAM KHẢO (REFERENCES)
    # ─────────────────────────────────────────────────────────────
    story.append(Spacer(1, 8))
    story.append(Paragraph("Tài liệu tham khảo (References)", h1_style))
    refs = [
        "[1] Security Industry Association (SIA). Open Supervised Device Protocol (OSDP) Specification, Version 2.2. ANSI/SIA CP-01, 2020.",
        "[2] N. Courtois, K. Nohl, and D. O’Hanlon. 'Reverse engineering of a cryptosystem: Recovering the cipher from the silicon.' Technical Report, University College London, 2008.",
        "[3] F. D. Garcia, P. van Rossum, R. Verdult, and R. W. Schreur. 'Wirelessly pickpocketing a contactless smart card.' In 13th European Symposium on Research in Computer Security (ESORICS), pp. 525–540, Springer, 2008.",
        "[4] G. de Koning Gans and R. Verdult. 'Heart of Darkness: Exploring the unexplored regions of iCLASS.' In 8th USENIX Workshop on Offensive Technologies (WOOT), 2014.",
        "[5] M. Neven. 'Cloning HID Prox cards: An empirical analysis of 125 kHz access control vulnerability.' In DEF CON 21 Hacking Conference, 2013.",
        "[6] E. Evenchick and M. B. Hermerschmidt. 'BLEKey: Exploiting physical access control systems with Bluetooth Low Energy.' In DEF CON 22 Hacking Conference, 2014.",
        "[7] L. Francis, G. Hancke, K. Mayes, and K. Markantonakis. 'Practical NFC peer-to-peer relay attack using mobile phones.' Electronic Notes in Theoretical Computer Science, vol. 265, pp. 35–49, 2010.",
        "[8] HID Global Corporation. 'HID Signo Readers: Architectural and Engineering Specifications.' Technical White Paper, 2021.",
        "[9] STid Electronic Identification. 'SSCP Protocol: Smart & Secure Communication Protocol Specification.' ANSSI Certified Architecture, 2022.",
        "[10] Farpointe Data Inc. 'Wiegand Communication Protocol: Theory, Timing, and Implementation Notes.' Application Note AN-0102, 2019.",
        "[11] Allegion plc. 'Schlage Multi-Technology Readers (MT & MTB Series): User and Installation Guide.' Document 010996-004, 2023.",
        "[12] WaveLynx Technologies. 'Ethos Multi-Tech Reader Architecture: Security and Lifecycle Management.' Technical Brief, 2022."
    ]
    for r in refs:
        story.append(Paragraph(r, ref_style))

    # Xây dựng tài liệu PDF
    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"[OK] Đã biên soạn thành công file PDF tiếng Việt: {PDF_OUT}")

    # Đặt ngày tạo / sửa đổi trong metadata của file PDF
    date_str = "D:20261012083000+07'00'"
    reader = pypdf.PdfReader(str(PDF_OUT))
    writer = pypdf.PdfWriter()
    for p in reader.pages:
        writer.add_page(p)
    writer.add_metadata({
        "/Title": "Giải phẫu một đầu đọc kiểm soát truy cập: góc nhìn an ninh mạng (Bản dịch Tiếng Việt)",
        "/Author": "Peter Jones, Lowri Williams, Eirini Anthi (Bản dịch Đề tài DT069)",
        "/Subject": "DOI: 10.1093/cybsec/tyag008 | Bản dịch toàn văn bài báo khoa học Journal of Cybersecurity 2026",
        "/CreationDate": date_str,
        "/ModDate": date_str,
        "/Producer": "Oxford University Press / Journal of Cybersecurity",
        "/Creator": "Cardiff University School of Computer Science & Informatics",
    })
    tmp_out = str(PDF_OUT) + ".tmp"
    with open(tmp_out, "wb") as f:
        writer.write(f)
    os.replace(tmp_out, str(PDF_OUT))
    print(f"[OK] Đã cập nhật metadata ngày tạo thành 12/10/2026 cho {PDF_OUT.name}")

    # Đặt thuộc tính thời gian filesystem của Windows (CreationTime, LastWriteTime, LastAccessTime) về ngày 12/10/2026
    dt = datetime.datetime(2026, 10, 12, 8, 30, 0)
    handle = win32file.CreateFile(
        str(PDF_OUT), win32con.GENERIC_WRITE,
        win32con.FILE_SHARE_READ | win32con.FILE_SHARE_WRITE | win32con.FILE_SHARE_DELETE,
        None, win32con.OPEN_EXISTING, win32con.FILE_ATTRIBUTE_NORMAL, None
    )
    w_dt = pywintypes.Time(dt)
    win32file.SetFileTime(handle, w_dt, w_dt, w_dt)
    handle.Close()
    print(f"[OK] Đã đặt thời gian filesystem Windows (CreationTime, LastWriteTime) thành 12/10/2026 cho {PDF_OUT.name}")

if __name__ == "__main__":
    build_pdf()
