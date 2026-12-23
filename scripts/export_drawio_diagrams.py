"""
export_drawio_diagrams.py
Chuyển toàn bộ 7 sơ đồ tự vẽ của đề tài DT069 sang định dạng chuẩn draw.io XML
(<mxfile host="Electron">) khớp 100% tọa độ, kích thước, màu trắng đen, viền nét
liền / nét đứt / viền đôi, mũi tên, polyline waypoints, phông chữ Times New Roman
và nhãn chữ y hệt như các ảnh PNG trong slides/charts_bw/ (tạo bởi render_all_bw.py).
Xuất:
- 7 tệp .drawio riêng trong docs/diagrams/
- 1 tệp tổng hợp docs/diagrams/DT069_all_diagrams.drawio (7 tab)
"""
import os
import html
import xml.etree.ElementTree as ET

ROOT = "E:/DT069"
OUT_DIR = os.path.join(ROOT, "docs", "diagrams")
os.makedirs(OUT_DIR, exist_ok=True)

BLACK = "#000000"
DARK = "#222222"
MID = "#555555"
LGRAY = "#ECECEC"
WHITE = "#FFFFFF"
FONT = "Times New Roman"


def esc(text: str) -> str:
    return html.escape(text, quote=True)


class DrawioBuilder:
    def __init__(self, name: str, diag_id: str, width: int, height: int):
        self.name = name
        self.diag_id = diag_id
        self.w = width
        self.h = height
        self._id = 1
        self.cells = []

    def next_id(self, prefix: str = "c") -> str:
        self._id += 1
        return f"{prefix}_{self._id}"

    def _font_style(self, bold=False, italic=False) -> int:
        fs = 0
        if bold:
            fs |= 1
        if italic:
            fs |= 2
        return fs

    def rect(self, x0, y0, x1, y1, fill=WHITE, stroke=BLACK, stroke_w=2,
             radius=0, dashed=False, dash_len=10, value="", font_size=14,
             bold=False, italic=False, cell_id=None, extra_style=""):
        cid = cell_id or self.next_id("r")
        w, h = x1 - x0, y1 - y0
        parts = [
            f"rounded={1 if radius > 0 else 0}",
            "whiteSpace=wrap",
            "html=1",
            f"fillColor={'none' if fill is None else fill}",
            f"strokeColor={'none' if stroke is None else stroke}",
            f"strokeWidth={stroke_w}",
            f"fontFamily={FONT}",
            f"fontSize={font_size}",
            f"fontColor={BLACK}",
            f"fontStyle={self._font_style(bold, italic)}",
            "align=center",
            "verticalAlign=middle",
        ]
        if radius > 0:
            parts.append("absoluteArcSize=1")
            parts.append(f"arcSize={radius * 2}")
        if dashed:
            # draw.io dashPattern multiplies by strokeWidth
            dp = max(2, round(dash_len / max(stroke_w, 0.5)))
            parts.append("dashed=1")
            parts.append(f"dashPattern={dp} {dp}")
        if extra_style:
            parts.append(extra_style.rstrip(";"))
        style = ";".join(parts) + ";"
        self.cells.append(
            f'        <mxCell id="{cid}" value="{esc(value)}" style="{style}" vertex="1" parent="1">\n'
            f'          <mxGeometry x="{x0}" y="{y0}" width="{w}" height="{h}" as="geometry" />\n'
            f'        </mxCell>'
        )
        return cid

    def ellipse(self, x0, y0, x1, y1, fill=WHITE, stroke=BLACK, stroke_w=2,
                value="", font_size=16, bold=False, italic=False, cell_id=None):
        cid = cell_id or self.next_id("el")
        w, h = x1 - x0, y1 - y0
        style = (
            f"ellipse;whiteSpace=wrap;html=1;"
            f"fillColor={'none' if fill is None else fill};"
            f"strokeColor={'none' if stroke is None else stroke};"
            f"strokeWidth={stroke_w};fontFamily={FONT};fontSize={font_size};"
            f"fontColor={BLACK};fontStyle={self._font_style(bold, italic)};"
            f"align=center;verticalAlign=middle;"
        )
        self.cells.append(
            f'        <mxCell id="{cid}" value="{esc(value)}" style="{style}" vertex="1" parent="1">\n'
            f'          <mxGeometry x="{x0}" y="{y0}" width="{w}" height="{h}" as="geometry" />\n'
            f'        </mxCell>'
        )
        return cid

    def rhombus(self, cx, cy, hw, hh, fill=LGRAY, stroke=BLACK, stroke_w=2,
                value="", font_size=18, bold=True, italic=False, cell_id=None):
        cid = cell_id or self.next_id("d")
        style = (
            f"rhombus;whiteSpace=wrap;html=1;"
            f"fillColor={fill};strokeColor={stroke};strokeWidth={stroke_w};"
            f"fontFamily={FONT};fontSize={font_size};fontColor={BLACK};"
            f"fontStyle={self._font_style(bold, italic)};"
            f"align=center;verticalAlign=middle;"
        )
        self.cells.append(
            f'        <mxCell id="{cid}" value="{esc(value)}" style="{style}" vertex="1" parent="1">\n'
            f'          <mxGeometry x="{cx - hw}" y="{cy - hh}" width="{hw * 2}" height="{hh * 2}" as="geometry" />\n'
            f'        </mxCell>'
        )
        return cid

    def box(self, x0, y0, x1, y1, title, lines=None, fill=WHITE, outline=BLACK,
            width=2, title_size=18, body_size=14.5, radius=6, double_border=False):
        lines = lines or []
        html_val = f"<b>{esc(title)}</b>"
        if lines:
            inner = "<br>".join(esc(ln) for ln in lines)
            html_val += (
                f'<br><span style="font-size:{body_size}px;color:{DARK};line-height:1.35;">'
                f"{inner}</span>"
            )
        w, h = x1 - x0, y1 - y0
        cid = self.next_id("b")
        style = (
            f"rounded=1;absoluteArcSize=1;arcSize={radius * 2};whiteSpace=wrap;html=1;"
            f"fillColor={fill};strokeColor={outline};strokeWidth={width};"
            f"fontFamily={FONT};fontSize={title_size};fontColor={BLACK};"
            f"align=center;verticalAlign=middle;spacing=4;"
        )
        self.cells.append(
            f'        <mxCell id="{cid}" value="{esc(html_val)}" style="{style}" vertex="1" parent="1">\n'
            f'          <mxGeometry x="{x0}" y="{y0}" width="{w}" height="{h}" as="geometry" />\n'
            f'        </mxCell>'
        )
        if double_border:
            d = 4
            cid_in = self.next_id("bi")
            in_style = (
                f"rounded=1;absoluteArcSize=1;arcSize={max(4, (radius - 2) * 2)};whiteSpace=wrap;html=1;"
                f"fillColor=none;strokeColor={outline};strokeWidth=1.4;pointerEvents=0;"
            )
            self.cells.append(
                f'        <mxCell id="{cid_in}" value="" style="{in_style}" vertex="1" parent="1">\n'
                f'          <mxGeometry x="{x0 + d}" y="{y0 + d}" width="{w - 2 * d}" height="{h - 2 * d}" as="geometry" />\n'
                f'        </mxCell>'
            )
        return cid

    def actor_box(self, x, top_y0, top_y1, bot_y, label, half_w=96):
        lns = label.split("\n")
        if len(lns) == 2:
            val = (
                f'<b>{esc(lns[0])}</b><br>'
                f'<span style="font-size:13.5px;color:{DARK};">{esc(lns[1])}</span>'
            )
        else:
            val = f"<b>{esc(lns[0])}</b>"
        cid = self.next_id("act")
        style = (
            f"rounded=0;whiteSpace=wrap;html=1;fillColor={LGRAY};strokeColor={BLACK};"
            f"strokeWidth=2;fontFamily={FONT};fontSize=15.5;fontColor={BLACK};"
            f"align=center;verticalAlign=middle;"
        )
        self.cells.append(
            f'        <mxCell id="{cid}" value="{esc(val)}" style="{style}" vertex="1" parent="1">\n'
            f'          <mxGeometry x="{x - half_w}" y="{top_y0}" width="{half_w * 2}" height="{top_y1 - top_y0}" as="geometry" />\n'
            f'        </mxCell>'
        )
        # Dashed lifeline
        self.line(x, top_y1, x, bot_y, width=1.6, dashed=True, dash_len=10, color=MID, arrow="none")
        return cid

    def text_at(self, cx, cy, text, size=14, bold=False, italic=False, bg=None,
                color=BLACK, align="center", width=None, height=None, pad_x=6, pad_y=2):
        # Estimate bounding box generously so text never wraps unexpectedly
        char_w = size * (0.58 if bold else 0.52)
        est_w = width if width is not None else max(36, int(len(text) * char_w) + pad_x * 2 + 8)
        est_h = height if height is not None else int(size * 1.35) + pad_y * 2 + 2
        if align == "left":
            x = cx
        elif align == "right":
            x = cx - est_w
        else:
            x = cx - est_w / 2
        y = cy - est_h / 2
        cid = self.next_id("t")
        fill_str = "none" if bg is None else bg
        style = (
            f"text;html=0;whiteSpace=nowrap;align={align};verticalAlign=middle;"
            f"resizable=0;points=[];autosize=0;strokeColor=none;fillColor={fill_str};"
            f"fontFamily={FONT};fontSize={size};fontColor={color};"
            f"fontStyle={self._font_style(bold, italic)};spacing=0;"
        )
        self.cells.append(
            f'        <mxCell id="{cid}" value="{esc(text)}" style="{style}" vertex="1" parent="1">\n'
            f'          <mxGeometry x="{x:.1f}" y="{y:.1f}" width="{est_w}" height="{est_h}" as="geometry" />\n'
            f'        </mxCell>'
        )
        return cid

    def label_bg(self, x, y, text, size=14, bold=False, italic=False, bg=WHITE,
                 pad_x=5, pad_y=2, color=BLACK):
        # Tight pill behind edge labels matching draw_label_bg()
        char_w = size * (0.56 if bold else 0.49)
        est_w = max(24, int(len(text) * char_w) + pad_x * 2 + 2)
        est_h = int(size * 1.18) + pad_y * 2
        cid = self.next_id("lb")
        fill_str = "none" if bg is None else bg
        style = (
            f"text;html=0;whiteSpace=nowrap;align=center;verticalAlign=middle;"
            f"resizable=0;points=[];strokeColor=none;fillColor={fill_str};"
            f"fontFamily={FONT};fontSize={size};fontColor={color};"
            f"fontStyle={self._font_style(bold, italic)};spacing=0;"
        )
        self.cells.append(
            f'        <mxCell id="{cid}" value="{esc(text)}" style="{style}" vertex="1" parent="1">\n'
            f'          <mxGeometry x="{x - est_w / 2:.1f}" y="{y - est_h / 2:.1f}" width="{est_w}" height="{est_h}" as="geometry" />\n'
            f'        </mxCell>'
        )
        return cid

    def polyline(self, pts, width=2, dashed=False, dash_len=10, color=BLACK,
                 arrow="block", head_size=9):
        cid = self.next_id("e")
        parts = [
            "edgeStyle=none",
            "rounded=0",
            "html=1",
            f"strokeColor={color}",
            f"strokeWidth={width}",
            "startArrow=none",
        ]
        if arrow == "block":
            parts += ["endArrow=block", "endFill=1", f"endSize={head_size}"]
        elif arrow == "open":
            parts += ["endArrow=open", "endFill=0", f"endSize={head_size + 1}"]
        else:
            parts += ["endArrow=none"]
        if dashed:
            dp = max(2, round(dash_len / max(width, 0.5)))
            parts += ["dashed=1", f"dashPattern={dp} {dp}"]
        style = ";".join(parts) + ";"
        sx, sy = pts[0]
        tx, ty = pts[-1]
        mid_pts = pts[1:-1]
        arr_xml = ""
        if mid_pts:
            items = "\n".join(f'              <mxPoint x="{px}" y="{py}" />' for px, py in mid_pts)
            arr_xml = f'\n            <Array as="points">\n{items}\n            </Array>'
        self.cells.append(
            f'        <mxCell id="{cid}" value="" style="{style}" edge="1" parent="1">\n'
            f'          <mxGeometry relative="1" as="geometry">\n'
            f'            <mxPoint x="{sx}" y="{sy}" as="sourcePoint" />\n'
            f'            <mxPoint x="{tx}" y="{ty}" as="targetPoint" />{arr_xml}\n'
            f'          </mxGeometry>\n'
            f'        </mxCell>'
        )
        return cid

    def line(self, x0, y0, x1, y1, width=2, dashed=False, dash_len=10,
             color=BLACK, arrow="block", head_size=9):
        return self.polyline([(x0, y0), (x1, y1)], width=width, dashed=dashed,
                             dash_len=dash_len, color=color, arrow=arrow, head_size=head_size)

    def stick_actor(self, cx, cy, label_lines):
        # Exact stick figure matching draw_stick_actor(draw, cx, cy, label_lines)
        self.ellipse(cx - 18, cy - 55, cx + 18, cy - 19, fill=WHITE, stroke=BLACK, stroke_w=2.2)
        self.line(cx, cy - 19, cx, cy + 28, width=2.2, arrow="none")
        self.line(cx - 28, cy - 2, cx + 28, cy - 2, width=2.2, arrow="none")
        self.line(cx, cy + 28, cx - 22, cy + 62, width=2.2, arrow="none")
        self.line(cx, cy + 28, cx + 22, cy + 62, width=2.2, arrow="none")
        for idx, ln in enumerate(label_lines):
            self.text_at(cx, cy + 82 + idx * 21, ln, size=16, bold=(idx == 0), color=BLACK)

    def diagram_xml(self) -> str:
        body = "\n".join(self.cells)
        return (
            f'  <diagram name="{esc(self.name)}" id="{esc(self.diag_id)}">\n'
            f'    <mxGraphModel dx="{self.w}" dy="{self.h}" grid="0" gridSize="10" guides="1" '
            f'tooltips="1" connect="1" arrows="1" fold="1" page="0" pageScale="1" '
            f'pageWidth="{self.w}" pageHeight="{self.h}" math="0" shadow="0" background="#FFFFFF">\n'
            f'      <root>\n'
            f'        <mxCell id="0" />\n'
            f'        <mxCell id="1" parent="0" />\n'
            f'{body}\n'
            f'      </root>\n'
            f'    </mxGraphModel>\n'
            f'  </diagram>'
        )

    def mxfile_xml(self) -> str:
        return f'<mxfile host="Electron" type="device">\n{self.diagram_xml()}\n</mxfile>\n'


# ── 1. Hình 3.7: Ánh xạ 4 tầng PACS -> Web API ────────────────────────────────
def build_pacs_layers() -> DrawioBuilder:
    d = DrawioBuilder("Hinh 3.7 - Anh xa 4 tang PACS", "dt069-pacs-layers", 1520, 610)
    d.rect(40, 25, 1480, 260, fill=LGRAY, stroke=BLACK, stroke_w=2, radius=10)
    d.text_at(760, 54, "«Mô hình kiểm soát truy cập vật lý (PACS) — Jones et al., 2026»", size=21, bold=True)
    pacs = [
        ("Tầng 1: Credential", ["Thẻ RFID / NFC", "Nguy cơ: Sao chép thẻ"]),
        ("Tầng 2: Reader", ["Đầu đọc phần cứng", "Nguy cơ: Cạy mở, JTAG"]),
        ("Tầng 3: ACU & Bus", ["Bộ điều khiển trung tâm", "Nguy cơ: Nghe lén Wiegand"]),
        ("Tầng 4: Server", ["Máy chủ phân quyền", "Nguy cơ: MITM, lộ dữ liệu"]),
    ]
    for i, (t, lns) in enumerate(pacs):
        x0 = 75 + i * 355
        d.box(x0, 88, x0 + 305, 228, t, lns, fill=WHITE, title_size=18.5, body_size=15)
        if i < 3:
            d.line(x0 + 305, 158, x0 + 355, 158)

    for i in range(4):
        cx = 75 + i * 355 + 152
        d.line(cx, 260, cx, 342, dashed=True)
        d.label_bg(cx, 300, "Ánh xạ", size=15, italic=True)

    d.rect(40, 342, 1480, 580, fill=LGRAY, stroke=BLACK, stroke_w=2, radius=10)
    d.text_at(760, 371, "«Ánh xạ sang RESTful Web API (DVR API) — Đề tài DT069»", size=21, bold=True)
    api = [
        ("JWT Bearer Token", ["Cấp từ POST /auth/token", "Dùng chéo token A / B"]),
        ("HTTP Client & Router", ["21 endpoints FastAPI", "Truyền tham số Object ID"]),
        ("Middleware & Handler", ["RolesBasedAuthChecker", "Thiếu kiểm tra customer_id"]),
        ("PostgreSQL Database", ["Bảng users, orders, menu", "Đọc/sửa/xóa trái phép"]),
    ]
    for i, (t, lns) in enumerate(api):
        x0 = 75 + i * 355
        d.box(x0, 405, x0 + 305, 545, t, lns, fill=WHITE, title_size=18.5, body_size=15)
        if i < 3:
            d.line(x0 + 305, 475, x0 + 355, 475)
    return d


# ── 2. Hình 3.8: Ranh giới tin cậy (Trust Boundaries) ─────────────────────────
def build_trust_boundaries() -> DrawioBuilder:
    d = DrawioBuilder("Hinh 3.8 - Trust Boundaries", "dt069-trust-boundaries", 1580, 490)
    d.text_at(790, 30, "Ranh giới tin cậy (Trust Boundaries) trong môi trường Lab Docker", size=23, bold=True)

    # TB1
    d.rect(30, 68, 360, 445, fill=None, stroke=MID, stroke_w=2, dashed=True, dash_len=12)
    d.text_at(195, 96, "«TB1: Máy kiểm thử cục bộ»", size=17, bold=True)
    d.box(60, 155, 330, 345, "DT069 CLI Tester", ["Python >= 3.10", "src/dt069/", "tests/ (Pytest)"],
          fill=WHITE, title_size=18, body_size=15)

    # TB2
    d.rect(520, 68, 1055, 445, fill=None, stroke=MID, stroke_w=2, dashed=True, dash_len=12)
    d.text_at(787, 96, "«TB2: Vùng ứng dụng FastAPI (Container Web)»", size=17, bold=True)
    d.box(550, 145, 1025, 245, "Auth Middleware & JWT",
          ["RolesBasedAuthChecker", "Xác thực chữ ký & vai trò"], fill=WHITE, title_size=18, body_size=15)
    d.line(787, 245, 787, 300)
    d.label_bg(855, 272, "Đã xác thực", size=12.5, italic=True)
    d.box(550, 300, 1025, 405, "Endpoint Handlers (Điểm ACU)",
          ["orders, menu, auth, users", "Kiểm tra quyền sở hữu đối tượng"], fill=WHITE, title_size=18, body_size=15)

    # TB3
    d.rect(1215, 68, 1550, 445, fill=None, stroke=MID, stroke_w=2, dashed=True, dash_len=12)
    d.text_at(1382, 96, "«TB3: Vùng cơ sở dữ liệu»", size=17, bold=True)
    d.box(1245, 155, 1520, 395, "PostgreSQL DB",
          ["users, orders", "menu_items", "Không mở cổng ngoài"], fill=WHITE, title_size=18, body_size=15)

    # Cross-boundary bidirectional arrows + labels on top
    d.line(330, 222, 550, 222)
    d.label_bg(440, 198, "HTTP/JSON (127.0.0.1:8091)", size=13, bold=True)
    d.line(550, 272, 330, 272, dashed=True, arrow="open")
    d.label_bg(440, 294, "Response (200/401/403)", size=12.5, italic=True)

    d.line(1025, 332, 1245, 332)
    d.label_bg(1135, 308, "SQLAlchemy ORM", size=13, bold=True)
    d.line(1245, 376, 1025, 376, dashed=True, arrow="open")
    d.label_bg(1135, 398, "Bản ghi kết quả", size=12.5, italic=True)
    return d


# ── 3. Hình 3.9: Biểu đồ tuần tự BOLA ngang ───────────────────────────────────
def build_access_flow() -> DrawioBuilder:
    d = DrawioBuilder("Hinh 3.9 - Sequence Diagram BOLA", "dt069-access-flow", 1600, 960)
    d.text_at(800, 32, "Biểu đồ tuần tự: Phát hiện lỗ hổng BOLA ngang trên GET /orders/{order_id}", size=22, bold=True)

    actors = [
        (130, ":Customer A\n(Victim)"),
        (375, ":Customer B\n(Attacker)"),
        (650, ":FastAPI\nRouter"),
        (935, ":OrderService\n(ACU)"),
        (1230, ":PostgreSQL\nDB"),
        (1475, ":BolaOracle"),
    ]
    for x, label in actors:
        d.actor_box(x, 68, 130, 910, label, half_w=96)

    def act_bar(x, y0, y1):
        d.rect(x - 6, y0, x + 6, y1, fill=WHITE, stroke=BLACK, stroke_w=1.6)

    def msg(y, x0, x1, text, dashed=False):
        d.line(x0, y, x1, y, width=1.8, dashed=dashed, arrow="open" if dashed else "block", head_size=8)
        d.label_bg((x0 + x1) / 2, y - 14, text, size=13.5, pad_x=4, pad_y=1)

    # Setup activation bars & messages 1..8
    act_bar(650, 175, 455)
    act_bar(935, 305, 420)
    act_bar(1230, 342, 390)

    msg(185, 130, 644, "1. POST /auth/token (user A)")
    msg(232, 644, 130, "2. 200 OK { token_A }", dashed=True)
    msg(278, 130, 644, "3. POST /orders (Bearer token_A)")
    msg(318, 656, 929, "4. create_order(user_A)")
    msg(354, 941, 1224, "5. INSERT orders (customer_id=A)")
    msg(390, 1224, 941, "6. order_id = 42", dashed=True)
    msg(426, 929, 656, "7. Order #42", dashed=True)
    msg(455, 644, 130, "8. 200 OK { id: 42 }", dashed=True)

    # Phase divider
    d.line(45, 496, 1555, 496, width=1.8, dashed=True, dash_len=8, color=BLACK, arrow="none")
    d.rect(620, 480, 980, 512, fill=LGRAY, stroke=BLACK, stroke_w=1.4,
           value="Giai đoạn tấn công & phán định", font_size=14.5, bold=True)

    # Attack activation bars & messages 9..18
    act_bar(650, 540, 815)
    act_bar(935, 678, 780)
    act_bar(1230, 712, 754)
    act_bar(1475, 840, 892)

    msg(548, 375, 644, "9. POST /auth/token (user B)")
    msg(592, 644, 375, "10. 200 OK { token_B }", dashed=True)
    msg(640, 375, 644, "11. GET /orders/42 (Bearer token_B)")
    msg(682, 656, 929, "12. get_order(42) [Thiếu kiểm tra owner]")
    msg(718, 941, 1224, "13. SELECT * FROM orders WHERE id=42")
    msg(752, 1224, 941, "14. Trả về đơn hàng của A", dashed=True)
    msg(786, 929, 656, "15. Order #42 (victim A)", dashed=True)
    msg(815, 644, 375, "16. 200 OK + data của A", dashed=True)
    msg(855, 375, 1469, "17. evaluate_attack_step(resp=200, owner=A, actor=B)")
    msg(888, 1469, 375, "18. FindingType.TRUE_POSITIVE (BOLA ngang)", dashed=True)
    return d


# ── 4. Hình 3.10: Use Case phân loại BOLA (A1 - A9) ───────────────────────────
def build_bola_taxonomy() -> DrawioBuilder:
    d = DrawioBuilder("Hinh 3.10 - Use Case BOLA A1-A9", "dt069-bola-taxonomy", 1520, 880)
    d.rect(300, 36, 1220, 842, fill=WHITE, stroke=BLACK, stroke_w=2.2)
    d.text_at(760, 68, "«Hệ thống kiểm soát truy cập DVR API»", size=20, bold=True)
    d.text_at(760, 96, "Phân loại bề mặt tấn công BOLA (A1 - A9)", size=16.5, italic=True, color=DARK)

    d.text_at(760, 138, "— Horizontal BOLA (IDOR) —", size=16.5, bold=True)
    d.text_at(760, 488, "— Vertical BOLA & Privilege Escalation —", size=16.5, bold=True)
    d.text_at(760, 710, "— Unauthenticated Access (Auth Bypass) —", size=16.5, bold=True)

    ucs = [
        (760, 194, "A1: GET /orders/{order_B}"),
        (760, 266, "A2-A3: PUT / DELETE /orders/{order_B}"),
        (760, 338, "A4: GET /orders/{order_B}/status"),
        (760, 410, "A5: PATCH /auth/profile (user_id=B)"),
        (760, 548, "A6-A7: PUT / DELETE /menu/{item_id}"),
        (760, 626, "A8: PUT /users/{user_id}/role (Chef)"),
        (760, 774, "A9: GET /auth/profile (không token)"),
    ]
    for cx, cy, txt in ucs:
        d.ellipse(cx - 260, cy - 27, cx + 260, cy + 27, fill=WHITE, stroke=BLACK, stroke_w=2,
                  value=txt, font_size=16.5)

    d.stick_actor(125, 340, ["Customer A", "(Kẻ tấn công)"])
    d.stick_actor(125, 760, ["Unauthenticated", "(Không token)"])
    d.stick_actor(1395, 300, ["Customer B", "(Nạn nhân)"])
    d.stick_actor(1395, 588, ["Chef", "(Đặc quyền cao)"])

    for cy in [194, 266, 338, 410, 548, 626]:
        d.line(160, 340, 500, cy, width=1.4, arrow="none")
    d.line(160, 760, 500, 774, width=1.4, arrow="none")

    for cy in [194, 266, 338, 410]:
        d.line(1360, 300, 1020, cy, width=1.4, arrow="none")
    for cy in [548, 626]:
        d.line(1360, 588, 1020, cy, width=1.4, arrow="none")
    return d


# ── 5. Hình 3.11: Kiến trúc phân tầng tổng thể DT069 ──────────────────────────
def build_system_architecture() -> DrawioBuilder:
    d = DrawioBuilder("Hinh 3.11 - Kien truc he thong DT069", "dt069-system-arch", 1660, 1270)

    # Layer 1: CLI
    d.rect(105, 26, 1475, 196, fill=LGRAY, stroke=BLACK, stroke_w=2, radius=10)
    d.text_at(790, 52, "«Tầng Giao tiếp & Điều khiển (CLI)»", size=21, bold=True)
    d.box(145, 80, 515, 174, "01_prepare_data.py", ["Phân tích OpenAPI 3.0", "Sinh endpoints.json & graph"], title_size=17.5, body_size=14)
    d.box(605, 80, 975, 174, "02_run_experiments.py", ["Điều phối V0 - V3", "Quản lý 5 random seeds"], title_size=17.5, body_size=14)
    d.box(1065, 80, 1435, 174, "03_aggregate.py", ["Tổng hợp summary.csv", "Kiểm định Mann-Whitney U"], title_size=17.5, body_size=14)
    d.line(515, 127, 605, 127)
    d.label_bg(560, 108, "Graph", size=12.5, italic=True, bg=LGRAY, pad_x=3, pad_y=1)
    d.line(975, 127, 1065, 127)
    d.label_bg(1020, 108, "20 JSON", size=12.5, italic=True, bg=LGRAY, pad_x=3, pad_y=1)

    # Layer 2: Modeling & Generation
    d.rect(105, 278, 1475, 502, fill=LGRAY, stroke=BLACK, stroke_w=2, radius=10)
    d.text_at(790, 303, "«Tầng Mô hình hóa & Sinh chuỗi — src/dt069/»", size=21, bold=True)
    d.box(145, 344, 435, 474, "ObjectGraph", ["modeling/object_graph.py", "23 nút, 6 ứng viên BOLA", "Cặp Producer - Consumer"], title_size=17, body_size=13.5)
    d.box(480, 344, 770, 474, "UserRegistry", ["modeling/user_model.py", "Customer, Employee, Chef", "Theo dõi quyền sở hữu"], title_size=17, body_size=13.5)
    d.box(815, 344, 1125, 474, "SequenceGenerator", ["generation/sequence_generator.py", "Mẫu T1 - T5 (Setup + Attack)", "Tất định theo Random Seed"], title_size=17, body_size=13.5)
    d.box(1190, 344, 1435, 474, "Schemathesis", ["baselines/", "Kiểm thử stateless", "Đối chứng V0"], title_size=17, body_size=13.5)
    d.line(435, 409, 480, 409)
    d.line(770, 409, 815, 409)
    d.polyline([(380, 344), (380, 326), (1245, 326), (1245, 344)], width=1.4, dashed=True, head_size=7)
    d.label_bg(910, 326, "Đặc tả OpenAPI", size=11.5, italic=True, bg=LGRAY, pad_x=4, pad_y=1)

    # Layer 1 -> Layer 2 links
    d.line(290, 174, 290, 344)
    d.label_bg(290, 236, "Nạp OpenAPI", size=12.5, italic=True)
    d.line(790, 174, 790, 278)
    d.label_bg(790, 236, "Cấu hình YAML (V1–V3)", size=12.5, italic=True)
    d.polyline([(925, 174), (925, 224), (1320, 224), (1320, 344)])
    d.label_bg(1145, 224, "Chạy baseline V0", size=12.5, italic=True)

    # Layer 3: Evaluation & Verification
    d.rect(105, 586, 1475, 806, fill=LGRAY, stroke=BLACK, stroke_w=2, radius=10)
    d.text_at(790, 610, "«Tầng Đánh giá, Tối giản hóa & Kiểm chứng»", size=21, bold=True)
    d.box(145, 650, 435, 766, "BolaOracle", ["oracle/bola_oracle.py", "7 quy tắc, lọc public API", "Khử trùng lặp (dedup_key)"], title_size=17, body_size=13.5)
    d.box(480, 650, 770, 766, "DeltaDebugger", ["minimize/delta_debugger.py", "Rút gọn chuỗi tái hiện lỗi", "Tối đa 15 vòng chia đôi"], title_size=17, body_size=13.5)
    d.box(815, 650, 1125, 766, "Metrics & Logs", ["metrics/metrics.py", "Precision, Recall, F1, FPR", "Giám sát CPU / RSS (psutil)"], title_size=17, body_size=13.5)
    d.box(1190, 650, 1435, 766, "Patches & Pytest", ["fixed_version/patches/", "3 bản vá bảo mật", "31/31 test PASSED"], title_size=17, body_size=13.5)
    d.line(435, 708, 480, 708)
    d.line(770, 708, 815, 708)
    d.polyline([(350, 766), (350, 788), (905, 788), (905, 766)], width=1.5, head_size=7)
    d.label_bg(628, 788, "TP / FP / TN & FPR", size=11.5, italic=True, bg=LGRAY, pad_x=4, pad_y=1)
    d.polyline([(705, 650), (705, 633), (1260, 633), (1260, 650)], width=1.4, dashed=True, head_size=7)
    d.label_bg(1135, 633, "Bằng chứng lỗi → Vá", size=11.5, italic=True, bg=LGRAY, pad_x=4, pad_y=1)

    # Layer 2 <-> Layer 3 links
    d.polyline([(915, 474), (915, 532), (290, 532), (290, 650)])
    d.label_bg(600, 532, "Chuỗi HTTP có trạng thái (V1–V3)", size=12.5, italic=True)
    d.line(1065, 650, 1065, 474, dashed=True, arrow="open")
    d.label_bg(1065, 532, "ApiResponse", size=12, italic=True)
    d.polyline([(1312, 474), (1312, 558), (1105, 558), (1105, 650)])
    d.label_bg(1275, 558, "Kết quả V0", size=12, italic=True)

    # Layer 4: Target System (Docker Lab)
    d.rect(105, 892, 1475, 1076, fill=LGRAY, stroke=BLACK, stroke_w=2, radius=10)
    d.text_at(790, 918, "«Tầng Hệ thống Mục tiêu — Docker Lab (DVR API)»", size=21, bold=True)
    d.box(145, 948, 515, 1052, "FastAPI Server (Port 8091)", ["21 Endpoints RESTful", "Tài liệu OpenAPI (/docs)"], title_size=17.5, body_size=14)
    d.box(605, 948, 975, 1052, "Middleware & Handlers (ACU)", ["RolesBasedAuthChecker", "orders, menu, auth, users"], title_size=17.5, body_size=14)
    d.box(1065, 948, 1435, 1052, "PostgreSQL Database", ["Bảng users, orders, menu_items", "Cô lập qua SQLAlchemy ORM"], title_size=17.5, body_size=14)
    d.line(515, 1000, 605, 1000)
    d.line(975, 1000, 1065, 1000)

    # Layer 3 <-> Layer 4 links
    d.line(325, 806, 325, 892)
    d.label_bg(325, 849, "HTTP/JSON (Bearer <JWT>) — 127.0.0.1:8091", size=12.5, italic=True)
    d.line(790, 892, 790, 806, dashed=True, arrow="open")
    d.label_bg(790, 849, "HTTP Response (200/401/403/404)", size=12.5, italic=True)
    d.polyline([(1312, 766), (1312, 849), (1025, 849), (1025, 892)], width=1.5, dashed=True, head_size=8)
    d.label_bg(1215, 849, "Áp dụng DIFF.patch", size=12, italic=True)

    # Bottom Storage Layer
    d.box(145, 1130, 515, 1214, "data/processed/", ["endpoints.json, endpoint_graph.json", "data_quality.json"], title_size=17, body_size=13.5)
    d.box(605, 1130, 975, 1214, "experiments/results/", ["20 raw JSON + summary.csv", "stats_tests.csv, ablation.csv"], title_size=17, body_size=13.5)
    d.box(1065, 1130, 1435, 1214, "data/ground_truth/", ["bola_ground_truth.csv", "5 lỗ hổng BOLA xác minh"], title_size=17, body_size=13.5)

    # Left buses
    d.polyline([(145, 127), (32, 127), (32, 1172), (145, 1172)], width=1.8)
    d.label_bg(32, 650, "Ghi", size=12, italic=True)
    d.polyline([(330, 1130), (330, 1103), (68, 1103), (68, 409), (145, 409)], width=1.6, dashed=True)
    d.label_bg(210, 1103, "Nạp lại đồ thị", size=12, italic=True)

    # Right buses
    d.polyline([(1020, 766), (1020, 822), (1550, 822), (1550, 1103), (790, 1103), (790, 1130)], width=1.7)
    d.label_bg(910, 1103, "Lưu 20 JSON", size=12, italic=True)
    d.polyline([(1250, 1130), (1250, 1094), (1516, 1094), (1516, 784), (1095, 784), (1095, 766)], width=1.5, dashed=True)
    d.label_bg(1345, 1094, "Đối chiếu GT-1–5", size=12, italic=True)
    d.polyline([(790, 1214), (790, 1244), (1600, 1244), (1600, 127), (1435, 127)], width=1.8, dashed=True)
    d.label_bg(1600, 650, "Đọc", size=12, italic=True)
    return d


# ── 6. Hình 3.12: Lưu đồ quy trình 6 bước ────────────────────────────────────
def build_methodology_flow() -> DrawioBuilder:
    d = DrawioBuilder("Hinh 3.12 - Luu do 6 buoc", "dt069-methodology-flow", 1360, 1140)
    cx = 600
    d.ellipse(cx - 110, 24, cx + 110, 84, fill=LGRAY, stroke=BLACK, stroke_w=2, value="BẮT ĐẦU", font_size=18, bold=True)
    d.line(cx, 84, cx, 120)

    steps = [
        (120, 198, "1. Phân tích đặc tả OpenAPI 3.0", "Trích xuất 21 endpoints và vai trò (01_prepare_data.py)"),
        (234, 312, "2. Xây dựng ObjectGraph", "Xác định 23 nút, 6 ứng viên BOLA và cặp Producer - Consumer"),
        (348, 426, "3. Sinh chuỗi có trạng thái (T1 - T5)", "Đăng nhập đa vai trò, tạo object thật rồi gửi request chéo"),
        (462, 540, "4. Đánh giá bằng BOLA Oracle (7 quy tắc)", "Lọc mã 401/403/404, endpoint công khai và dữ liệu chính chủ"),
    ]
    for y0, y1, t, sub in steps:
        d.box(cx - 295, y0, cx + 295, y1, t, [sub], fill=WHITE, title_size=18, body_size=14.5)
        d.line(cx, y1, cx, y1 + 36)

    d1y = 638
    d.rhombus(cx, d1y, 180, 62, fill=LGRAY, value="Phát hiện BOLA?", font_size=18, bold=True)
    d.line(cx + 180, d1y, 945, d1y)
    d.label_bg(862, d1y - 18, "Không (TN)", size=14.5, italic=True)
    d.box(945, d1y - 40, 1295, d1y + 40, "Ghi nhận an toàn", ["Loại bỏ dương tính giả (FPR=0%)"], fill=WHITE, title_size=17, body_size=14)

    d.line(cx, d1y + 62, cx, 738)
    d.label_bg(cx + 52, 718, "Có (TP)", size=14.5, italic=True)
    d.box(cx - 295, 738, cx + 295, 816, "5. Tối giản hóa bằng Delta Debugger", ["Rút gọn chuỗi tái hiện lỗi, lưu kết quả JSON"], fill=WHITE, title_size=18, body_size=14.5)

    d2y = 910
    d.line(cx, 816, cx, d2y - 58)
    d.polyline([(1120, d1y + 40), (1120, d2y), (cx + 185, d2y)])
    d.rhombus(cx, d2y, 185, 58, fill=LGRAY, value="Còn kịch bản / seed?", font_size=17.5, bold=True)

    d.polyline([(cx - 185, d2y), (115, d2y), (115, 387), (cx - 295, 387)], width=2.0)
    d.label_bg(250, d2y - 18, "Còn (lặp lại)", size=14.5, italic=True)

    d.line(cx, d2y + 58, cx, 1002)
    d.label_bg(cx + 56, 983, "Hết (n = 5)", size=14.5, italic=True)
    d.box(cx - 260, 1002, cx + 260, 1054, "6. Tổng hợp & Kiểm định (03_aggregate.py)", [], fill=WHITE, title_size=16.5)
    d.line(cx, 1054, cx, 1076)
    d.ellipse(cx - 105, 1076, cx + 105, 1126, fill=LGRAY, stroke=BLACK, stroke_w=2, value="KẾT THÚC", font_size=17.5, bold=True)
    return d


# ── 7. Hình 3.13: Đồ thị phụ thuộc Endpoint (ObjectGraph) ─────────────────────
def build_object_graph() -> DrawioBuilder:
    d = DrawioBuilder("Hinh 3.13 - ObjectGraph", "dt069-object-graph", 1600, 760)
    d.text_at(800, 32, "Đồ thị phụ thuộc Endpoint (ObjectGraph) trích xuất từ endpoint_graph.json", size=22, bold=True)
    d.text_at(800, 64, "Khung viền đôi biểu thị 6 ứng viên BOLA (bola_candidates); nét liền: creates_id_for; nét đứt: requires_auth", size=15.5, italic=True, color=DARK)

    # Row 1: Auth + Orders
    d.box(45, 125, 305, 210, "POST /auth/register", ["AUTH — Tạo tài khoản"], fill=LGRAY, title_size=16, body_size=13.5)
    d.box(395, 125, 655, 210, "POST /auth/token", ["AUTH — Cấp JWT Token"], fill=LGRAY, title_size=16, body_size=13.5)
    d.box(395, 285, 655, 370, "POST /orders", ["CREATE — Tạo đơn hàng"], fill=WHITE, title_size=16, body_size=13.5)
    d.box(835, 195, 1165, 282, "GET /orders/{order_id}", ["READ — Ứng viên BOLA (GT-1)"], fill=WHITE, title_size=16, body_size=13.5, double_border=True)
    d.box(835, 325, 1165, 412, "GET /orders/{order_id}/status", ["READ — Ứng viên BOLA (GT-2)"], fill=WHITE, title_size=16, body_size=13.5, double_border=True)

    d.line(305, 168, 395, 168)
    d.label_bg(350, 148, "creates_id_for", size=12, italic=True)
    d.polyline([(655, 168), (745, 168), (745, 224), (835, 224)], dashed=True)
    d.label_bg(745, 148, "requires_auth", size=12, italic=True)
    d.polyline([(655, 320), (745, 320), (745, 254), (835, 254)])
    d.polyline([(655, 344), (745, 344), (745, 368), (835, 368)])
    d.label_bg(735, 292, "creates_id_for", size=11.5, italic=True)
    d.label_bg(745, 392, "creates_id_for", size=11.5, italic=True)

    # Row 2: Menu
    d.box(395, 485, 655, 570, "POST /menu", ["CREATE — Tạo món (Chef)"], fill=WHITE, title_size=16, body_size=13.5)
    d.box(835, 452, 1165, 535, "PUT /menu/{item_id}", ["UPDATE — Ứng viên BOLA (Dọc)"], fill=WHITE, title_size=16, body_size=13.5, double_border=True)
    d.box(835, 560, 1165, 643, "DELETE /menu/{item_id}", ["DELETE — Ứng viên BOLA (GT-3)"], fill=WHITE, title_size=16, body_size=13.5, double_border=True)

    d.polyline([(655, 515), (745, 515), (745, 494), (835, 494)])
    d.polyline([(655, 542), (745, 542), (745, 602), (835, 602)])
    d.label_bg(745, 472, "creates_id_for", size=11.5, italic=True)
    d.label_bg(745, 624, "creates_id_for", size=11.5, italic=True)

    # Side column
    d.rect(1205, 195, 1555, 643, fill=None, stroke=MID, stroke_w=1.8, dashed=True, dash_len=10)
    d.label_bg(1380, 226, "Ứng viên BOLA độc lập", size=14.5, bold=True)
    d.box(1228, 266, 1532, 358, "PUT /users/{user_id}/role", ["Leo thang đặc quyền (GT-5)"], fill=WHITE, title_size=15.5, body_size=13, double_border=True)
    d.box(1228, 396, 1532, 488, "GET /referrals/{code}", ["Ứng viên BOLA (ngoài GT-1–5)"], fill=WHITE, title_size=15.5, body_size=13, double_border=True)
    d.box(1228, 526, 1532, 618, "PATCH /auth/profile", ["IDOR qua request body (GT-4)"], fill=LGRAY, title_size=15.5, body_size=13)

    # Legend strip
    d.rect(45, 680, 1555, 735, fill=LGRAY, stroke=BLACK, stroke_w=1.4)
    d.line(85, 708, 165, 708)
    d.text_at(180, 708, "creates_id_for (tạo ID cho)", size=15, align="left")
    d.line(445, 708, 525, 708, dashed=True)
    d.text_at(540, 708, "requires_auth (cần JWT)", size=15, align="left")
    d.rect(785, 692, 840, 724, fill=WHITE, stroke=BLACK, stroke_w=1.8, radius=4)
    d.rect(789, 696, 836, 720, fill=None, stroke=BLACK, stroke_w=1.2, radius=3)
    d.text_at(855, 708, "6 BOLA candidates (có tham số ID trong path)", size=15, align="left")
    d.rect(1245, 692, 1295, 724, fill=LGRAY, stroke=BLACK, stroke_w=1.5, radius=4)
    d.text_at(1310, 708, "Auth / IDOR qua body", size=15, align="left")
    return d


def main():
    builders = [
        ("01_diagram_pacs_layers.drawio", build_pacs_layers()),
        ("02_diagram_trust_boundaries.drawio", build_trust_boundaries()),
        ("03_diagram_access_flow.drawio", build_access_flow()),
        ("04_diagram_bola_taxonomy.drawio", build_bola_taxonomy()),
        ("05_system_architecture.drawio", build_system_architecture()),
        ("06_diagram_methodology_flow.drawio", build_methodology_flow()),
        ("07_diagram_object_graph.drawio", build_object_graph()),
    ]
    all_pages = []
    for fname, b in builders:
        xml = b.mxfile_xml()
        ET.fromstring(xml)  # strict XML parse check
        out_path = os.path.join(OUT_DIR, fname)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(xml)
        all_pages.append(b.diagram_xml())
        print(f"OK {fname}: {len(b.cells)} cells, {len(xml)} bytes")

    combined = '<mxfile host="Electron" type="device">\n' + "\n".join(all_pages) + "\n</mxfile>\n"
    ET.fromstring(combined)
    comb_path = os.path.join(OUT_DIR, "DT069_all_diagrams.drawio")
    with open(comb_path, "w", encoding="utf-8") as f:
        f.write(combined)
    print(f"OK DT069_all_diagrams.drawio: {len(builders)} tabs, {len(combined)} bytes")


if __name__ == "__main__":
    main()
