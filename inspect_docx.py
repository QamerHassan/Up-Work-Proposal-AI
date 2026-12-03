import zipfile, re
from pathlib import Path
from docx import Document
from docx.oxml.ns import qn

path = Path('output/audit_1_mern_saas.docx')
doc = Document(str(path))

print('=== PARAGRAPH INVENTORY ===')
for i, p in enumerate(doc.paragraphs):
    if p.text.strip():
        bold = p.runs[0].bold if p.runs else False
        style = p.style.name
        print(f'  [{i:03d}] [{style}] bold={bold} | {p.text[:90]}')

print()
print('=== TABLE INVENTORY ===')
for ti, tbl in enumerate(doc.tables):
    print(f'  Table {ti}: {len(tbl.rows)} rows x {len(tbl.columns)} cols')
    for ri, row in enumerate(tbl.rows):
        cells = [c.text.strip()[:40] for c in row.cells]
        non_empty = sum(1 for c in cells if c)
        print(f'    Row {ri}: non-empty={non_empty} | {cells}')

print()
print('=== INLINE SHAPES ===')
print(f'  Count: {len(doc.inline_shapes)}')
for sh in doc.inline_shapes:
    print(f'  Shape type: {sh.type}  width={sh.width}  height={sh.height}')

print()
print('=== MEDIA FILES IN PACKAGE ===')
with zipfile.ZipFile(str(path)) as z:
    for n in z.namelist():
        if 'media' in n or 'rel' in n.lower():
            info = z.getinfo(n)
            print(f'  {n} ({info.file_size} bytes)')

print()
print('=== RELATIONSHIP FILE ===')
with zipfile.ZipFile(str(path)) as z:
    rels = z.read('word/_rels/document.xml.rels').decode('utf-8')
for line in rels.split('>'):
    if 'image' in line.lower() or 'Image' in line:
        print(' ', line.strip()+'>')
