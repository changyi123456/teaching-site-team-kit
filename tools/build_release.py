#!/usr/bin/env python3
"""Rebuild generated pages and a current, portable working bundle. Does not publish."""
import hashlib
import json
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION = '1.7.11'
PREFIX = '跨科教材網站製作封裝包_v' + VERSION
HISTORY = '07_範例網頁封包/干涉與繞射_原站快照'
SKIP = {'.git', '.DS_Store', '__MACOSX', '__pycache__'}


def included(p):
    rel = p.relative_to(ROOT)
    return p.is_file() and rel.parts[0] != 'downloads' and rel.as_posix() != 'SHA256SUMS.txt' and not any(x in SKIP or x.startswith('~$') for x in rel.parts)


def checksums(records):
    return ''.join(hashlib.sha256(data).hexdigest() + '  ' + name + '\n' for name, data in sorted(records.items()))


def main():
    subprocess.run([sys.executable, str(ROOT / 'tools/sync_plan_contract.py')], check=True)
    subprocess.run([sys.executable, str(ROOT / 'tools/test_plan_gate.py')], check=True)
    subprocess.run([sys.executable, str(ROOT / 'tools/sync_example.py'), '--check'], check=True)
    subprocess.run([sys.executable, str(ROOT / 'tools/render_reading.py')], check=True)
    subprocess.run([sys.executable, str(ROOT / 'tools/test_submission_workflow.py')], check=True)
    for d in sorted((ROOT / '04_Skills').iterdir()):
        if not (d / 'SKILL.md').is_file():
            continue
        with zipfile.ZipFile(ROOT / '04_Skills/安裝用ZIP' / (d.name + '.zip'), 'w', zipfile.ZIP_DEFLATED) as z:
            for p in sorted(d.rglob('*')):
                if included(p):
                    z.write(p, p.relative_to(ROOT / '04_Skills').as_posix())
    (ROOT / 'SHA256SUMS.txt').write_text(checksums({p.relative_to(ROOT).as_posix(): p.read_bytes() for p in ROOT.rglob('*') if included(p)}))
    records = {p.relative_to(ROOT).as_posix(): p.read_bytes() for p in ROOT.rglob('*')
               if included(p) and not p.relative_to(ROOT).as_posix().startswith(HISTORY + '/')}
    for name in ['index.html', '開始使用.html', 'README.md', 'README.html', '團隊操作者手冊.html']:
        records[name] = records[name].replace(('downloads/teaching-site-kit-v' + VERSION + '.zip').encode(),
            ('https://changyi123456.github.io/teaching-site-team-kit/downloads/teaching-site-kit-v' + VERSION + '.zip').encode())
    # Keep historical files in the source repository; make the offline working bundle focus on current input.
    url = 'https://changyi123456.github.io/teaching-site-team-kit/' + HISTORY + '/index.html'
    stub = '<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>十月歷史網站參考</title></head><body><h1>十月歷史網站參考</h1><p>本工作包完整收錄十二月最新範例；十月網站保留為線上歷史參考。</p><p><a href="' + url + '">開啟線上歷史快照（需連線）</a></p><p><a href="../最新範例.html">回最新範例</a></p></body></html>'
    records[HISTORY + '/index.html'] = stub.encode()
    records['07_範例網頁封包/歷史快照外置.json'] = (json.dumps({'reason': '最新工作包完整收錄最新教材；十月網站另作線上參考。', 'url': url, 'source_repository_files': 77,
        'manifest_sha256': hashlib.sha256((ROOT / '07_範例網頁封包/檔案校驗.json').read_bytes()).hexdigest()}, ensure_ascii=False, indent=2) + '\n').encode()
    records['SHA256SUMS.txt'] = checksums(records).encode()
    dest = ROOT / 'downloads' / ('teaching-site-kit-v' + VERSION + '.zip')
    dest.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(dest, 'w', zipfile.ZIP_DEFLATED) as z:
        for name, data in sorted(records.items()):
            z.writestr(PREFIX + '/' + name, data)
    if dest.stat().st_size > 100 * 1024 * 1024:
        raise SystemExit('Bundle exceeds the GitHub per-file size limit.')
    subprocess.run([sys.executable, str(ROOT / 'tools/check_package.py')], check=True)
    with tempfile.TemporaryDirectory(prefix='teaching-kit-release-') as tmp:
        with zipfile.ZipFile(dest) as z:
            if z.testzip():
                raise SystemExit('ZIP integrity failure')
            z.extractall(tmp)
        bundle = Path(tmp) / PREFIX
        subprocess.run([sys.executable, str(bundle / 'tools/check_package.py')], check=True)
        subprocess.run([sys.executable, str(bundle / 'tools/test_plan_gate.py')], check=True)
        subprocess.run([sys.executable, str(bundle / 'tools/test_submission_workflow.py')], check=True)
        for line in (bundle / 'SHA256SUMS.txt').read_text().splitlines():
            sha, name = line.split('  ', 1)
            if hashlib.sha256((bundle / name).read_bytes()).hexdigest() != sha:
                raise SystemExit('Packaged checksum differs: ' + name)
        # Prompts, every Skill (including its install ZIP), and tools must match the website sources byte for byte.
        matched = 0
        for name, content in records.items():
            if name.startswith(('03_AI指令/', '04_Skills/', 'tools/')):
                if (ROOT / name).read_bytes() != (bundle / name).read_bytes():
                    raise SystemExit('Website and download differ: ' + name)
                matched += 1
    print(json.dumps({'zip': str(dest), 'version':VERSION, 'bytes': dest.stat().st_size, 'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(), 'files': len(records), 'website_instruction_files_matched':matched, 'verified_extracted_bundle': True}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
