import os
import datetime
import pypdf

folder = r"e:\DT069\docs\paper_notes"
for fname in ["tyag008.pdf", "tyag008_VN.pdf"]:
    path = os.path.join(folder, fname)
    if os.path.exists(path):
        stat = os.stat(path)
        c_time = datetime.datetime.fromtimestamp(stat.st_ctime)
        m_time = datetime.datetime.fromtimestamp(stat.st_mtime)
        reader = pypdf.PdfReader(path)
        md = reader.metadata or {}
        print(f"File: {fname}")
        print(f"  Size: {stat.st_size:,} bytes | Pages: {len(reader.pages)}")
        print(f"  FS CreationTime: {c_time} | FS LastWriteTime: {m_time}")
        print(f"  PDF CreationDate: {md.get('/CreationDate')} | ModDate: {md.get('/ModDate')}")
        print(f"  PDF Title: {md.get('/Title')}")

