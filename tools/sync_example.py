#!/usr/bin/env python3
"""Sync the supplied example, preserving original names and bytes; build portable indexes."""
import argparse
import csv
import hashlib
import html
import json
import re
import shutil
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / 'tools/example-config.json').read_text())
BASE = ROOT / CONFIG['root']
META = BASE.parent
NS = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
IGNORED = {'.DS_Store', '__MACOSX', '__pycache__', '.git'}


def files(base):
    result = []
    for p in sorted(base.rglob('*')):
        if any(part in IGNORED or part.startswith('~$') for part in p.relative_to(base).parts):
            continue
        if p.is_symlink():
            raise ValueError('Symbolic links are not supported: ' + str(p))
        if p.is_file():
            result.append(p)
    return result


def record(p):
    return {'path': p.relative_to(BASE).as_posix(), 'bytes': p.stat().st_size,
            'sha256': hashlib.sha256(p.read_bytes()).hexdigest()}


def document(p):
    with zipfile.ZipFile(p) as z:
        tree = ET.fromstring(z.read('word/document.xml'))
        blocks = []
        for i, node in enumerate(tree.find('w:body', NS), 1):
            tag = node.tag.rsplit('}', 1)[-1]
            if tag == 'p':
                blocks.append({'block': i, 'kind': 'paragraph', 'text': text(node)})
            elif tag == 'tbl':
                rows = [[text(cell) for cell in row.findall('w:tc', NS)] for row in node.findall('w:tr', NS)]
                blocks.append({'block': i, 'kind': 'table', 'rows': rows})
        return {'file': p.relative_to(BASE).as_posix(), 'blocks': blocks,
                'embedded_media_count': sum(n.startswith('word/media/') for n in z.namelist()),
                'limitations': '僅抽取正文與表格文字；圖片、公式、版面及授權需回原件核對。'}


def text(node):
    return '\n'.join(''.join(t.text or '' for t in p.findall('.//w:t', NS))
                     for p in node.findall('.//w:p', NS)) if node.tag.endswith('tc') else ''.join(t.text or '' for t in node.findall('.//w:t', NS))


def build_index():
    records = [record(p) for p in files(BASE)]
    paths = {r['path'] for r in records}
    extracted = [document(BASE / d['path']) for d in CONFIG['documents']]
    source = next(d for d in extracted if Path(d['file']).name.startswith('09A_'))
    assets, gaps = [], []
    for block in source['blocks']:
        for row in block.get('rows', []):
            if len(row) < 4 or not re.match(r'^L\d{2}\s', row[0]):
                continue
            refs = re.findall(r'(?:素材|圖像腳本)/[^/\n]*?\.(?:png|jpg|jpeg|svg|html)', row[1])
            resolved = []
            for ref in refs:
                path = '09多模態輔助教材/' + ref
                exists = path in paths
                resolved.append({'path': path, 'exists': exists, 'kind': 'script' if ref.startswith('圖像腳本/') else 'material'})
                if not exists:
                    gaps.append({'document': source['file'], 'source_id': row[0][:3], 'reference': ref,
                                 'status': 'missing', 'note': '來源文件提及，提供資料夾內未見此檔；未以舊版代補。'})
            assets.append({'source_id': row[0][:3], 'type': row[0][4:], 'usage': row[2], 'source_and_rights': row[3], 'files': resolved})
    # Preserve mismatches in the originals; provide explicit, reviewable path resolution.
    aliases = {'04_延伸學習資源.docx': '04_延伸學習資源（新）.docx'}
    names = {}
    for path in paths:
        names.setdefault(Path(path).name, []).append(path)
    refs = []
    for doc in extracted:
        for block in doc['blocks']:
            chunks = [block['text']] if 'text' in block else [cell for row in block['rows'] for cell in row]
            for chunk in chunks:
                # Only explicit attachment names, not generic examples in the AI Ready specification.
                if doc['file'] == 'AI_Ready_Data_資料表.docx':
                    continue
                chunk = re.sub(r'https?://\S+', '', chunk)
                for ref in re.findall(r'(?<![A-Za-z0-9_%])L?\d{2}[AB]?_[^/\s\n；、，：。<>]*?\.(?:docx|png|jpg|svg|html)', chunk):
                    if Path(doc['file']).name.startswith('09A_') and ref.startswith('L'):
                        continue  # Already tracked, with source IDs, in the material rows.
                    matches = names.get(ref, [])
                    alias = aliases.get(ref)
                    if alias:
                        matches = names.get(alias, [])
                    status = 'alias' if alias and matches else 'resolved' if len(matches) == 1 else 'ambiguous' if matches else 'missing'
                    item = {'document': doc['file'], 'block': block['block'], 'reference': ref, 'status': status, 'actual_paths': matches}
                    if item not in refs:
                        refs.append(item)
    for ref in refs:
        if ref['status'] != 'resolved':
            gaps.append(ref)
    duplicates = []
    hashes = {}
    for r in records:
        hashes.setdefault(r['sha256'], []).append(r['path'])
    duplicates = [p for p in hashes.values() if len(p) > 1]
    return {**CONFIG, 'schema_version': 1, 'files': records, 'documents': CONFIG['documents'],
            'assets': assets, 'attachment_references': refs, 'source_gaps': gaps,
            'identical_file_groups': duplicates,
            'note': '原檔名稱與內容保留；AI Ready 表號對照是製作參考，不表示已完成欄位轉換或學科核定。'}, extracted


def write_outputs(index, extracted):
    (META / '範例索引.json').write_text(json.dumps(index, ensure_ascii=False, indent=2) + '\n')
    (META / '範例文字資料.json').write_text(json.dumps(extracted, ensure_ascii=False, indent=2) + '\n')
    with (META / '流水線文件對照.csv').open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['實際相對路徑', '用途', 'AI Ready表號（製作對照）', 'SHA256'])
        hashes = {r['path']: r['sha256'] for r in index['files']}
        for d in CONFIG['documents']:
            w.writerow([d['path'], d['role'], '、'.join(d['ready_tables']), hashes[d['path']]])
    with (META / '來源素材對照.csv').open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(['來源ID', '類型', '實際相對路徑', '檔案狀態', '用途', '來源與授權（原文）'])
        for a in index['assets']:
            for r in a['files']:
                w.writerow([a['source_id'], r['kind'], r['path'], '存在' if r['exists'] else '待補', a['usage'], a['source_and_rights']])
    lines = ['# 最新範例與流水線核對', '', '更新：2026-12-11。以提供的最新資料夾為準；原始文件未改寫。', '',
             f"- {len(CONFIG['documents'])} 份 Word；{len(index['files'])} 個來源檔；L01–L36 共 {len(index['assets'])} 項素材。",
             '- 主入口：[範例檔案與用途](../07_範例網頁封包/最新範例.html)。',
             '- `範例索引.json` 鎖定檔名、路徑、雜湊、素材與缺件；`流水線文件對照.csv` 對應 AI Ready 表號。',
             '- `來源素材對照.csv` 保留 L 編號與原檔名；新專案工程素材 ID 在 A 規劃後另建對照，原檔不改名。',
             '- `AI_Ready_Data_資料表.docx` 是欄位草案，內有數學範例，不當成此物理單元的已填資料。', '', '## 原件內待確認事項', '',
             '| 文件／來源ID | 原引用 | 核對結果 |', '|---|---|---|']
    for g in index['source_gaps']:
        actual = '、'.join(g.get('actual_paths', []))
        result = '路徑對照：' + actual if actual else '提供資料夾未收錄；不產生失效下載連結'
        lines.append('| ' + ' | '.join([g.get('source_id', Path(g['document']).name), g['reference'], result]) + ' |')
    lines += ['', '## 相同內容的重複檔', '']
    lines.extend('- ' + '；'.join(paths) for paths in index['identical_file_groups'])
    lines += ['', '原文的「40檔、36份圖像腳本」是來源敘述；實際交付量以索引為準。獨立互動 HTML 與完整課程網站分開驗收。', '']
    (META / '最新範例說明.md').write_text('\n'.join(lines))
    render_example(index)


def render_example(index):
    dest = ROOT / '07_範例網頁封包/最新範例.html'
    prefix = '../' + CONFIG['root'] + '/'
    esc = html.escape
    def link(path):
        return '<a href="' + esc(prefix + path, quote=True) + '">' + esc(Path(path).name) + '</a>'
    body = '<p class="kicker">最新教學範例 · 2026-12-11</p><h1>光的干涉與繞射</h1><p class="intro">先看教案，再對照文本、學習單與素材。檔名與提供的最新資料一致。</p>'
    body += '<p>課堂主線：Q1 預測 → Q2 觀察 → Q3 初步解釋 → Q4 一維波對照 → Q5 波程差 → Q6 結論 → Q7 查核。繞射與薄膜另作課後自學。</p>'
    body += '<div class="table-scroll"><table><thead><tr><th>實際檔名</th><th>用途</th></tr></thead><tbody>'
    for d in CONFIG['documents']:
        body += '<tr><td>' + link(d['path']) + '</td><td>' + esc(d['role']) + '</td></tr>'
    body += '</tbody></table></div><h2>課堂互動</h2><ul>'
    for a in index['assets']:
        for r in a['files']:
            if r['exists'] and r['kind'] == 'material' and r['path'].endswith('.html'):
                body += '<li>' + a['source_id'] + ' · ' + link(r['path']) + '</li>'
    missing = sum(g.get('status') == 'missing' and g.get('source_id') is not None for g in index['source_gaps'])
    body += '</ul><details><summary>檔案核對與待補</summary><p>09A 引用的 ' + str(missing) + ' 份圖像腳本目前未收錄；原文提及的舊導覽檔也未提供。可使用本頁查看實際檔案。04 的原引用已對照到含「（新）」的實際檔名。</p><p><a href="../06_原始公版與範本/最新範例說明.html">完整核對結果</a> · <a href="../06_原始公版與範本/流水線文件對照.csv">文件對照 CSV</a> · <a href="../06_原始公版與範本/來源素材對照.csv">素材對照 CSV</a></p></details>'
    body += '<details><summary>全部素材 L01–L36</summary>'
    for a in index['assets']:
        body += '<h3>' + a['source_id'] + ' · ' + esc(a['type']) + '</h3><p>' + esc(a['usage']) + '</p><ul>'
        for r in a['files']:
            if r['kind'] != 'material':
                continue
            body += '<li>' + (link(r['path']) if r['exists'] else esc(r['path']) + '（待補）') + '</li>'
        body += '</ul>'
    body += '</details><p><a href="干涉與繞射_原站快照/index.html">十月舊網站：僅供整合方式參考</a></p>'
    dest.write_text('<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>最新範例｜光的干涉與繞射</title><link rel="icon" href="../tools/team-icon.svg" type="image/svg+xml"><link rel="stylesheet" href="../tools/reading.css"></head><body><nav class="top"><a href="../開始使用.html#resources">返回團隊工作台</a><small>最新範例</small></nav><main class="layout"><article>' + body + '</article></main></body></html>')


def check(index, source=None):
    current = [record(p) for p in files(BASE)]
    errors = []
    if current != index['files']:
        errors.append('範例檔案或雜湊改變，請重建範例索引。')
    if source:
        actual = {p.relative_to(source).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in files(source)}
        expected = {r['path']: r['sha256'] for r in current}
        if actual != expected:
            errors.append('與指定最新來源資料夾不同。')
    for d in CONFIG['documents']:
        if not (BASE / d['path']).is_file():
            errors.append('缺少範例文件：' + d['path'])
    if [d['path'] for d in index['documents']] != [d['path'] for d in CONFIG['documents']]:
        errors.append('文件索引與流水線設定不同。')
    print(json.dumps({'source_files': len(current), 'documents': len(CONFIG['documents']), 'material_items': len(index['assets']),
                      'source_gaps': len(index['source_gaps']), 'errors': errors,
                      'note': '來源缺件如實列示；檔案對齊不代表內容、授權或學科核定。'}, ensure_ascii=False, indent=2))
    return bool(errors)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--source', type=Path, help='Latest teacher folder; optional when rebuilding from the bundled copy')
    ap.add_argument('--check', action='store_true', help='Read only: check copied originals, and the supplied folder if given')
    args = ap.parse_args()
    if args.source:
        args.source = args.source.expanduser().resolve()
        if not args.source.is_dir():
            ap.error('Source folder does not exist.')
    if args.check:
        raise SystemExit(check(json.loads((META / '範例索引.json').read_text()), args.source))
    if args.source:
        if args.source == BASE.resolve() or BASE.resolve() in args.source.parents or args.source in BASE.resolve().parents:
            ap.error('Source must be outside the bundled example.')
        incoming = files(args.source)
        if not all((args.source / d['path']).is_file() for d in CONFIG['documents']):
            ap.error('Source is missing configured example documents; update the config deliberately.')
        old = {p.relative_to(BASE) for p in files(BASE)} if BASE.exists() else set()
        new = {p.relative_to(args.source) for p in incoming}
        for p in incoming:
            target = BASE / p.relative_to(args.source)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(p, target)
        for rel in old - new:
            (BASE / rel).unlink()
    index, extracted = build_index()
    write_outputs(index, extracted)
    raise SystemExit(check(index, args.source))


if __name__ == '__main__':
    main()
