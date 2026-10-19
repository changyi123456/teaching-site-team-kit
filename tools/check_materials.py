#!/usr/bin/env python3
"""Check official material CSV identifiers and local files; no semantic/license approval."""
import argparse
import csv
import json
import re
from pathlib import Path

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--csv', required=True)
    ap.add_argument('--base', required=True, help='Root for relative filenames in CSV')
    a = ap.parse_args()
    base = Path(a.base).expanduser().resolve()
    required = ['素材 ID','單元 ID','小節 ID','插入位置','類型','檔名','圖題或說明','替代文字或逐字稿檔名','出處','授權','版本','備註']
    errors, warnings = [], []
    with Path(a.csv).open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != required:
            errors.append('Header differs from official 12-column CSV.')
        rows = list(reader)
    seen = set()
    for i, row in enumerate(rows, 2):
        mid = row.get('素材 ID', '').strip()
        m = re.fullmatch(r'(U\d{2})-(S\d{2})-(TXT|IMG|AUD|SPK|VID|WEB|QST|ATT)\d{3}', mid)
        if not m or mid in seen:
            errors.append(f'Row {i}: invalid/duplicate ID {mid}')
        seen.add(mid)
        if m and (row.get('單元 ID') != m[1] or row.get('小節 ID') != f'{m[1]}-{m[2]}' or row.get('類型') != m[3]):
            errors.append(f'Row {i}: unit/section/type does not match ID')
        for field in ['檔名','替代文字或逐字稿檔名']:
            value = row.get(field, '').strip()
            if not value:
                if field == '檔名': warnings.append(f'Row {i}: no local filename; confirm pending item or URL in notes')
                continue
            if re.match(r'^https?://', value):
                warnings.append(f'Row {i}: external URL not verified: {field}')
                continue
            p = (base / value).resolve()
            if base not in p.parents or not p.is_file():
                errors.append(f'Row {i}: missing or out-of-root file {value}')
            if field == '檔名' and m and not p.name.startswith(mid):
                errors.append(f'Row {i}: filename must begin with {mid}')
        for field in ['插入位置','出處','授權','版本']:
            if not row.get(field, '').strip(): warnings.append(f'Row {i}: blank {field}')
    print(json.dumps({'rows': len(rows), 'errors': errors, 'warnings': warnings,
                      'note': 'Does not validate content, insertion-marker coverage, external URLs or actual rights.'}, ensure_ascii=False, indent=2))
    raise SystemExit(bool(errors))

if __name__ == '__main__':
    main()
