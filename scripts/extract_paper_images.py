import pypdf
import os
import pathlib

pdf_path = r"e:\DT069\docs\paper_notes\tyag008.pdf"
out_dir = r"e:\DT069\docs\paper_notes\figures"
os.makedirs(out_dir, exist_ok=True)

reader = pypdf.PdfReader(pdf_path)
print(f"Total pages: {len(reader.pages)}")

image_count = 0
for page_num, page in enumerate(reader.pages):
    for img_idx, img_obj in enumerate(page.images):
        ext = img_obj.name.split(".")[-1] if "." in img_obj.name else "png"
        out_name = f"page_{page_num+1:02d}_img_{img_idx+1}_{img_obj.name}"
        out_path = os.path.join(out_dir, out_name)
        with open(out_path, "wb") as f:
            f.write(img_obj.data)
        image_count += 1
        print(f"Extracted: Page {page_num+1}: {out_name} ({len(img_obj.data)} bytes)")

print(f"Total images extracted: {image_count}")

