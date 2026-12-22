import pypdf
import os
import shutil

pdf_path = r"e:\DT069\docs\paper_notes\tyag008.pdf"
backup_path = r"e:\DT069\docs\paper_notes\tyag008_original_backup.pdf"

if not os.path.exists(backup_path):
    shutil.copy2(pdf_path, backup_path)
    print("Backed up tyag008.pdf")

reader = pypdf.PdfReader(pdf_path)
writer = pypdf.PdfWriter()
for page in reader.pages:
    writer.add_page(page)

date_str = "D:20261012080000+07'00'"
md = dict(reader.metadata) if reader.metadata else {}
md["/CreationDate"] = date_str
md["/ModDate"] = date_str
writer.add_metadata(md)

temp_path = pdf_path + ".tmp"
with open(temp_path, "wb") as f:
    writer.write(f)

shutil.move(temp_path, pdf_path)
print("Updated PDF internal metadata to 2026-10-12 successfully!")

