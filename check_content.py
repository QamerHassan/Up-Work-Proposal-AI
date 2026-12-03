from pathlib import Path
from docx import Document

path = Path('output/audit_1_mern_saas.docx')
doc = Document(str(path))

all_text = []
for p in doc.paragraphs:
    if p.text.strip():
        all_text.append(p.text.strip())
for tbl in doc.tables:
    for row in tbl.rows:
        for cell in row.cells:
            if cell.text.strip():
                all_text.append(cell.text.strip())

full = chr(10).join(all_text)

# Check specific content issues the user raised
print('=== FULL DOCUMENT TEXT ===')
for i, line in enumerate(all_text):
    print(f'[{i:02d}] {line[:120]}')

print()
print('=== CHECKING SPECIFIC ISSUES ===')
import re

# Tech stack repetition
stack_mentions = len(re.findall(r'AWS.*?Docker.*?GitHub Actions|Docker.*?GitHub Actions.*?AWS', full, re.IGNORECASE))
print(f'Stack repetition pattern count: {stack_mentions}')

# JWT RBAC repetition
jwt_count = len(re.findall(r'JWT', full))
rbac_count = len(re.findall(r'RBAC', full, re.IGNORECASE))
print(f'JWT mentions: {jwt_count}')
print(f'RBAC mentions: {rbac_count}')

# Strict Tech Constraints
if 'Strict Tech Constraints' in full:
    print('FOUND: Strict Tech Constraints phrase')

# localhost or blob URLs
if 'localhost' in full or 'blob:' in full.lower():
    print('FOUND: localhost or blob URL in text')
    for line in all_text:
        if 'localhost' in line or 'blob:' in line.lower():
            print(f'  >> {line[:100]}')
else:
    print('CLEAN: No localhost/blob URLs in text')

# file:/// references
if 'file:///' in full:
    print('FOUND: file:/// reference in text')
    for line in all_text:
        if 'file:///' in line:
            print(f'  >> {line[:100]}')
else:
    print('CLEAN: No file:/// references')

# Deployment section content
print()
print('=== DEPLOYMENT SECTION ===')
for line in all_text:
    if 'containerization' in line.lower() or 'deployment' in line.lower():
        print(f'  {line[:120]}')

print()
print('=== ASSUMPTIONS SECTION ===')
in_assumptions = False
for line in all_text:
    if 'assumption' in line.lower():
        in_assumptions = True
    if in_assumptions:
        print(f'  {line[:120]}')
