"""
Tạo report/report.pdf từ report/BAO_CAO_DT069.md
Dùng reportlab + font Arial (hỗ trợ tiếng Việt đầy đủ)
Chạy: python scripts/generate_pdf.py
"""
from __future__ import annotations
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
MD_FILE = ROOT / "report" / "BAO_CAO_DT069.md"
PDF_FILE = ROOT / "report" / "report.pdf"

FONT_DIR = pathlib.Path("C:/Windows/Fonts")
FONT_REG   = str(FONT_DIR / "arial.ttf")
FONT_BOLD  = str(FONT_DIR / "arialbd.ttf")
FONT_ITALIC= str(FONT_DIR / "ariali.ttf")


def register_fonts():
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    pdfmetrics.registerFont(TTFont("Arial",       FONT_REG))
    pdfmetrics.registerFont(TTFont("Arial-Bold",  FONT_BOLD))
    pdfmetrics.registerFont(TTFont("Arial-Italic",FONT_ITALIC))


def safe(text: str) -> str:
    """Escape XML chars cho Paragraph."""
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def inline_fmt(text: str) -> str:
    """Chuyển **bold**, *italic*, `code` sang ReportLab XML tags."""
    text = safe(text)
    text = re.sub(r"\*\*(.*?)\*\*", r'<font name="Arial-Bold">\1</font>', text)
    text = re.sub(r"\*(.*?)\*",     r'<font name="Arial-Italic">\1</font>', text)
    text = re.sub(r"`(.*?)`",       r'<font name="Courier">\1</font>', text)
    text = re.sub(r"\[([^\]]+)\]\([^\)]+\)", r"\1", text)  # strip links
    return text


def md_to_story(text: str):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.lib import colors
    from reportlab.platypus import Paragraph, Spacer, HRFlowable, Table, TableStyle
    from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY

    W = A4[0] - 40 * mm   # usable width

    def sty(name, **kw) -> ParagraphStyle:
        defaults = dict(fontName="Arial", fontSize=10, leading=14,
                        spaceAfter=3, spaceBefore=0, leftIndent=0)
        defaults.update(kw)
        return ParagraphStyle(name, **defaults)

    S = {
        "h1":  sty("H1", fontName="Arial-Bold", fontSize=17, spaceAfter=8, spaceBefore=14,
                   textColor=colors.HexColor("#1a237e")),
        "h2":  sty("H2", fontName="Arial-Bold", fontSize=14, spaceAfter=6, spaceBefore=10,
                   textColor=colors.HexColor("#283593")),
        "h3":  sty("H3", fontName="Arial-Bold", fontSize=12, spaceAfter=4, spaceBefore=8,
                   textColor=colors.HexColor("#37474f")),
        "h4":  sty("H4", fontName="Arial-Bold", fontSize=11, spaceAfter=3, spaceBefore=6,
                   textColor=colors.HexColor("#546e7a")),
        "body":sty("body", alignment=TA_JUSTIFY, spaceAfter=5, leading=15),
        "code":sty("code", fontName="Courier", fontSize=8, leading=11, spaceAfter=4,
                   backColor=colors.HexColor("#f5f5f5"), leftIndent=10, rightIndent=10),
        "quote":sty("quote", fontName="Arial-Italic", fontSize=9, leading=12,
                    leftIndent=12, textColor=colors.HexColor("#555")),
        "bul": sty("bul",  leftIndent=14, firstLineIndent=0, spaceAfter=2, leading=13),
        "bul2":sty("bul2", leftIndent=28, firstLineIndent=0, spaceAfter=2, leading=12, fontSize=9),
        "num": sty("num",  leftIndent=14, firstLineIndent=0, spaceAfter=2, leading=13),
    }

    story = []
    raw_lines = text.split("\n")
    in_code = False
    code_buf: list[str] = []
    i = 0

    while i < len(raw_lines):
        line = raw_lines[i]

        # ── code fence ─────────────────────────────────────────────────────────
        if line.startswith("```"):
            if not in_code:
                in_code = True
                code_buf = []
            else:
                in_code = False
                joined = "\n".join(code_buf) or " "
                # XML-escape inside code block
                joined = joined.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                for cline in joined.split("\n"):
                    story.append(Paragraph(cline or " ", S["code"]))
                story.append(Spacer(1, 4))
            i += 1
            continue

        if in_code:
            code_buf.append(line)
            i += 1
            continue

        # ── headings ───────────────────────────────────────────────────────────
        if line.startswith("#### "):
            story.append(Paragraph(line[5:].strip(), S["h4"])); i += 1; continue
        if line.startswith("### "):
            story.append(Paragraph(line[4:].strip(), S["h3"])); i += 1; continue
        if line.startswith("## "):
            story.append(Paragraph(line[3:].strip(), S["h2"])); i += 1; continue
        if line.startswith("# "):
            story.append(Paragraph(line[2:].strip(), S["h1"])); i += 1; continue

        # ── HR ─────────────────────────────────────────────────────────────────
        if line.strip() == "---":
            story.append(HRFlowable(width="100%", thickness=0.6,
                                    color=colors.HexColor("#ccc"), spaceAfter=8, spaceBefore=4))
            i += 1; continue

        # ── blockquote ─────────────────────────────────────────────────────────
        if line.startswith("> "):
            content = inline_fmt(line[2:].strip())
            story.append(Paragraph(f"<font name='Arial-Italic'>{content}</font>", S["quote"]))
            i += 1; continue

        # ── table ──────────────────────────────────────────────────────────────
        if line.startswith("|"):
            rows_raw = [line]
            j = i + 1
            while j < len(raw_lines) and raw_lines[j].startswith("|"):
                rows_raw.append(raw_lines[j]); j += 1
            i = j

            parsed = []
            for row in rows_raw:
                cols = [c.strip() for c in row.strip("|").split("|")]
                if all(re.match(r"^[-:]+$", c) for c in cols if c):
                    continue
                parsed.append([re.sub(r"\*\*(.*?)\*\*", r"\1", c) for c in cols])

            if parsed:
                mc = max(len(r) for r in parsed)
                data = [(row + [""] * mc)[:mc] for row in parsed]
                cw  = W / mc
                tbl = Table(data, colWidths=[cw] * mc, repeatRows=1)
                tbl.setStyle(TableStyle([
                    ("BACKGROUND",    (0,0),(-1,0),  colors.HexColor("#e8eaf6")),
                    ("FONTNAME",      (0,0),(-1,0),  "Arial-Bold"),
                    ("FONTNAME",      (0,1),(-1,-1), "Arial"),
                    ("FONTSIZE",      (0,0),(-1,-1), 8),
                    ("LEADING",       (0,0),(-1,-1), 11),
                    ("GRID",          (0,0),(-1,-1), 0.4, colors.HexColor("#bbb")),
                    ("ROWBACKGROUNDS",(0,1),(-1,-1), [colors.white, colors.HexColor("#f9f9f9")]),
                    ("TOPPADDING",    (0,0),(-1,-1), 3),
                    ("BOTTOMPADDING", (0,0),(-1,-1), 3),
                    ("LEFTPADDING",   (0,0),(-1,-1), 5),
                    ("RIGHTPADDING",  (0,0),(-1,-1), 5),
                    ("VALIGN",        (0,0),(-1,-1), "TOP"),
                ]))
                story.append(tbl)
                story.append(Spacer(1, 6))
            continue

        # ── bullet ─────────────────────────────────────────────────────────────
        if re.match(r"^(\s{0,2})[*\-] ", line):
            indent = len(line) - len(line.lstrip())
            content = inline_fmt(re.sub(r"^[\s\-\*]+", "", line).strip())
            st = S["bul2"] if indent >= 4 else S["bul"]
            story.append(Paragraph(f"•  {content}", st))
            i += 1; continue

        # ── numbered list ───────────────────────────────────────────────────────
        m = re.match(r"^(\d+)\. (.+)", line)
        if m:
            content = inline_fmt(m.group(2).strip())
            story.append(Paragraph(f"{m.group(1)}.  {content}", S["num"]))
            i += 1; continue

        # ── blank ───────────────────────────────────────────────────────────────
        if not line.strip():
            story.append(Spacer(1, 4)); i += 1; continue

        # ── paragraph ──────────────────────────────────────────────────────────
        content = inline_fmt(line.strip())
        if content:
            story.append(Paragraph(content, S["body"]))
        i += 1

    return story


def build_pdf(md_path: pathlib.Path, pdf_path: pathlib.Path) -> int:
    from reportlab.lib.pagesizes import A4
    from reportlab.platypus import SimpleDocTemplate
    from reportlab.lib.units import mm
    from pypdf import PdfReader

    register_fonts()
    text = md_path.read_text(encoding="utf-8")

    doc = SimpleDocTemplate(
        str(pdf_path), pagesize=A4,
        rightMargin=20*mm, leftMargin=20*mm,
        topMargin=20*mm, bottomMargin=20*mm,
        title="Báo cáo DT069 — BOLA Stateful Testing",
        author="DT069 Nhóm",
    )
    story = md_to_story(text)
    doc.build(story)

    n = len(PdfReader(str(pdf_path)).pages)
    return n


if __name__ == "__main__":
    print(f"Đọc: {MD_FILE}")
    n = build_pdf(MD_FILE, PDF_FILE)
    print(f"PDF: {PDF_FILE} ({n} trang)")
    if n < 20:
        print(f"[CẢNH BÁO] {n} trang — cần ≥20 trang")
    elif n > 30:
        print(f"[CẢNH BÁO] {n} trang — vượt 30 trang, cân nhắc cắt bớt phụ lục")
    else:
        print(f"[OK] {n} trang, đạt yêu cầu 20–30 trang")
    sys.exit(0)
