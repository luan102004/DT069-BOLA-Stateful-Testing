with open("E:/DT069/scripts/generate_final_7sec_report.py", "r", encoding="utf-8") as f:
    c = f.read()

c = c.replace("BaoCao_DT069_Chuan7Muc_45Plus.docx", "BaoCao_DT069_ChuanChinh_45Plus.docx")
c = c.replace("BaoCao_DT069_HoanChinh_45Plus.docx", "BaoCao_DT069_ChuanChinh_45Plus.docx")

old_block = '''    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line or line.startswith("```") or line.startswith("---"):
            i += 1
            continue'''

new_block = '''    i = 0
    ascii_markers = ("├─", "└─", "▼", "↓", "↑", "──▶", "───", "[Thẻ xác thực]", "[DT069 Tester]", "[FastAPI", "[Endpoint", "[PostgreSQL", "Bước 1:", "Bước 2:", "Bước 3:", "Bước 4:", "Bước 5:")
    while i < len(lines):
        line = lines[i].strip()
        if not line or line.startswith("```") or line.startswith("---") or line.startswith("> "):
            i += 1
            continue
        if any(m in line for m in ascii_markers) or line == "|" or line == "BOLA":
            i += 1
            continue'''

assert old_block in c, "old_block not found"
c = c.replace(old_block, new_block)

with open("E:/DT069/scripts/generate_final_7sec_report.py", "w", encoding="utf-8") as f:
    f.write(c)
print("Patched successfully.")
