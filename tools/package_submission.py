#!/usr/bin/env python3
"""Create two independently transferable ZIPs: artifacts + review documents. Standard library only."""
import argparse, hashlib, html, json, os, re, shutil, tempfile, zipfile
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
from verify_submission import verify
from plan_summary import clarification_lines, validate_snapshot, FIELDS

TOOLS = Path(__file__).resolve().parent
STAGES = {'plan': ('A', '規劃成果', 'work/規劃成果'), 'ui': ('B', 'UI預覽', 'work/UI預覽'), 'site': ('C', '完整網站', 'site')}
COMMON = ['教學網站規劃與審核書.md', '製作者checklist.md', '製作者送審摘要.md']
IGNORED = {'.DS_Store', '__MACOSX', '__pycache__', '.git'}
INTERNAL = {'input', 'private', 'review', 'work', 'node_modules', '.codex', '.claude'}
PRIVATE_NAMES = set(COMMON + ['一致性與功能驗收表.md', '團隊表單備份.json', '專案狀態.json', '審核回覆.json', 'A階段整合摘要.json', '規劃摘要.md'])


def sha(data): return hashlib.sha256(data).hexdigest()
def json_text(obj): return json.dumps(obj, ensure_ascii=False, indent=2) + '\n'
def encoded(obj): return json.dumps(obj, ensure_ascii=False).replace('<', '\\u003c').replace('>', '\\u003e').replace('&', '\\u0026').replace('\u2028', '\\u2028').replace('\u2029', '\\u2029')


def path_in(project, relative):
    candidate = project / relative
    current = project
    for part in Path(relative).parts:
        current = current / part
        if current.is_symlink(): raise ValueError('Symlinks are not supported: ' + relative)
    resolved = candidate.resolve()
    if not resolved.is_relative_to(project): raise ValueError('Outside project: ' + relative)
    return candidate


def read_tree(base, public=False):
    if not base.is_dir(): raise ValueError('Required folder missing: ' + base.name)
    result = {}
    for folder, dirs, names in os.walk(base, followlinks=False):
        dirs[:] = sorted(d for d in dirs if d not in IGNORED)
        for name in dirs + sorted(names):
            p = Path(folder) / name
            if name in IGNORED: continue
            if p.is_symlink(): raise ValueError('Symlink must be resolved before packaging: ' + str(p.relative_to(base)))
            rel = p.relative_to(base).as_posix()
            if public and (any(x.lower() in INTERNAL for x in p.relative_to(base).parts) or
                           name in PRIVATE_NAMES or name.startswith('.env') or name.startswith('審核回覆') or
                           p.suffix.lower() in {'.pem', '.p12', '.pfx'}):
                raise ValueError('Internal/review file found in public site; relocate it before packaging: ' + rel)
            if p.is_file(): result[rel] = p.read_bytes()
    if not result: raise ValueError('Required folder has no files: ' + base.name)
    return result


class RefParser(HTMLParser):
    def __init__(self): super().__init__(); self.refs = []
    def handle_starttag(self, tag, attrs):
        for k, v in attrs:
            if v and k in ('src', 'href', 'poster'): self.refs.append(v)
            if v and k == 'style': self.refs.extend(re.findall(r'url\([\x22\x27]?([^\)\x22\x27]+)', v))


def check_links(content):
    errors, root_refs = [], []
    for name, data in content.items():
        if name.endswith('.html'):
            parser = RefParser(); parser.feed(data.decode('utf-8', errors='replace')); refs = parser.refs
        elif name.endswith('.css'): refs = re.findall(r'url\([\x22\x27]?([^\)\x22\x27]+)', data.decode('utf-8', errors='replace'))
        else: continue
        for ref in refs:
            parsed = urlsplit(ref.strip())
            if parsed.scheme or parsed.netloc or not parsed.path: continue
            p = unquote(parsed.path)
            if '${' in p: continue
            if p.startswith('/'):
                root_refs.append(name + ' -> ' + ref); target = os.path.normpath(p.lstrip('/'))
            else: target = os.path.normpath(str(Path(name).parent / p))
            target = target.replace(os.sep, '/')
            if target == '..' or target.startswith('../') or target not in content and os.path.normpath(target.rstrip('/')+'/index.html') not in content:
                errors.append(name + ' -> ' + ref)
    if errors: raise ValueError('Missing/outside artifact links: ' + '; '.join(errors[:12]))
    return root_refs


def write_zip(path, content, comment=None):
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        if comment is not None: z.comment = comment.encode('utf-8')
        for name in sorted(content): z.writestr(name, content[name])


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--project', required=True); ap.add_argument('--project-id', required=True)
    ap.add_argument('--stage', required=True, choices=STAGES); ap.add_argument('--version', required=True)
    ap.add_argument('--submitter', required=True); ap.add_argument('--output', required=True)
    args = ap.parse_args()
    try:
        project = Path(args.project).expanduser().resolve()
        if not project.is_dir(): raise ValueError('Project folder missing')
        for value in (args.project_id, args.version):
            if not re.fullmatch(r'[\w\-][\w.\-]{0,79}', value) or value in ('.', '..'):
                raise ValueError('Project ID and version must be short filename-safe text, without spaces/slashes')
        if not args.submitter.strip(): raise ValueError('Submitter is required')
        letter, kind, source = STAGES[args.stage]
        sid = args.project_id + '_' + letter + '_' + args.version
        output = Path(args.output).expanduser().absolute()
        if output.is_symlink() or output.exists(): raise ValueError('Output must be a new folder; do not overwrite a submitted version')
        base = path_in(project, source)
        if output.resolve().is_relative_to(base.resolve()): raise ValueError('Do not place delivery files inside the artifact folder')
        content = read_tree(base, public=args.stage=='site')
        if args.stage == 'plan':
            for n in ['來源盤點.md', '缺口與決策.md', '課程結構.json', '素材清單.csv', '規劃摘要.md']:
                if not content.get(n, b'').strip(): raise ValueError('Planning output missing or empty: ' + n)
            plan_summary = validate_snapshot(base, version=args.version)
            entry = '規劃摘要.md'; roots = []
        else:
            entry = 'preview.html' if args.stage=='ui' and 'preview.html' in content else 'index.html'
            if entry not in content: raise ValueError('Artifact requires ' + entry)
            roots = check_links(content)
        review_content = {}; documents = []; attachments = []
        if args.stage == 'plan':
            target = '審查文件/A階段教材整合摘要.md'
            review_content[target] = content['規劃摘要.md']
            documents.append({'title': 'A 階段：五項整合摘要（先讀）', 'path': target,
                              'text': content['規劃摘要.md'].decode('utf-8'), 'primary': True,
                              'clarification_text':'\n'.join(clarification_lines(plan_summary['clarification'])),
                              'summary_sections': [{'title': f['title'], 'text': plan_summary['summary'][f['id']]} for f in FIELDS],
                              'summary_meta': '教材：' + plan_summary['project'] + '　版本：' + plan_summary['version'] +
                                  '　團隊核對：' + plan_summary['team_review']['reviewer'] + '／' + plan_summary['team_review']['reviewed_at']})
            target = '補充附件/A階段整合摘要.json'
            review_content[target] = content['A階段整合摘要.json']; attachments.append(target)
        names = COMMON[:2] if args.stage == 'plan' else COMMON + ['一致性與功能驗收表.md']
        if args.stage=='site': names += ['部署交接說明.md']
        for name in names:
            p = path_in(project, 'review/'+name)
            if not p.is_file() or not p.read_bytes().strip(): raise ValueError('Required review document missing or empty: '+name)
            raw = p.read_bytes(); target = '審查文件/'+name; review_content[target] = raw
            documents.append({'title': name[:-3], 'path': target, 'text': raw.decode('utf-8')})
        # Planning text is readable in the review entry; the separate artifact ZIP remains authoritative.
        if args.stage=='plan':
            for name, raw in content.items():
                if name.endswith('.md') and name != '規劃摘要.md':
                    target = '規劃閱讀副本/'+name; review_content[target] = raw
                    documents.append({'title':'規劃成果：'+name, 'path':target, 'text':raw.decode('utf-8')})
        else:
            evidence_root = 'work/UI驗證' if args.stage=='ui' else 'work/成品驗證'
            for name, raw in read_tree(path_in(project, evidence_root)).items():
                target = '驗證證據/'+name; review_content[target] = raw; attachments.append(target)
            if args.stage=='ui':
                p = path_in(project, 'work/UI對照與差異.md')
                if not p.is_file() or not p.read_bytes().strip(): raise ValueError('UI difference document missing')
                target = '審查文件/UI對照與差異.md'; review_content[target] = p.read_bytes()
                documents.append({'title':'UI 對照與差異', 'path':target, 'text':p.read_text()})
        for name in ['團隊表單備份.json', '審核意見處理表.md', '審核回覆_規劃.md', '審核回覆_UI.md', '審核回覆_成品.md']:
            p = path_in(project, 'review/'+name)
            if p.is_file():
                target = '補充附件/'+name; review_content[target] = p.read_bytes(); attachments.append(target)
                if name.endswith('.md'): documents.append({'title':name[:-3], 'path':target, 'text':p.read_text()})
        output.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix='.submission-', dir=output.parent) as tmp:
            staging = Path(tmp)
            artifact_name = sid+'_'+kind+'.zip'; artifact_path = staging/artifact_name
            write_zip(artifact_path, content, sid)
            records = [{'path':n, 'bytes':len(b), 'sha256':sha(b)} for n,b in sorted(content.items())]
            manifest = {'schema_version':1, 'submission_id':sid, 'project_name':args.project_id,
                        'stage':args.stage, 'stage_label':letter+' '+kind, 'version':args.version,
                        'submitter':args.submitter.strip(), 'submitted_at':datetime.now(timezone.utc).isoformat(),
                        'review_status':'pending', 'review_snapshot_sha256':sha(json.dumps({n:sha(b) for n,b in sorted(review_content.items())},ensure_ascii=False,sort_keys=True).encode()), 'artifact':{'filename':artifact_name, 'folder':artifact_path.stem,
                        'entry':entry, 'sha256':sha(artifact_path.read_bytes()), 'bytes':artifact_path.stat().st_size, 'files':records},
                        'review_documents':[d['path'] for d in documents], 'attachments':attachments,
                        'root_relative_links':roots,
                        'limits':['File presence and static href/src/poster/CSS url checks only; dynamic JS, actual teaching content and test truth need human review.',
                                  'No approval or publication. JSON forms backup is included only if exported into review.']}
            if args.stage == 'plan':
                manifest['plan_summary'] = {'path': '審查文件/A階段教材整合摘要.md',
                    'content_sha256': plan_summary['team_review']['content_sha256'],
                    'team_review': plan_summary['team_review'], 'note': 'Team content check, not formal plan approval.'}
            review_content['送審資訊.json'] = json_text(manifest).encode()
            review_content['公開檔案清單.md'] = ('# 本次成果檔案清單\n\n'+ '\n'.join('- '+r['path'] for r in records)+'\n').encode()
            blank = {'schema_version':1, 'submission_id':sid, 'stage':args.stage, 'version':args.version,
                     'artifact_sha256':manifest['artifact']['sha256'], 'review_snapshot_sha256':manifest['review_snapshot_sha256'], 'reviewer':'', 'reviewed_at':'',
                     'decision':'pending', 'next_action':'none', 'scope':'', 'comments':'', 'confirmation':''}
            review_content['審核回覆空白.json'] = json_text(blank).encode()
            template = (TOOLS/'submission-review.tpl').read_text()
            review_content['開始審查.html'] = template.replace('__DATA__', encoded({'manifest':manifest, 'documents':documents})).encode()
            review_content['verify_submission.py'] = (TOOLS/'verify_submission.py').read_bytes()
            review_content['如何審查.md'] = f'''# 檔案傳遞式審查

本次：{sid}。兩包需一起交給審核者，分別解壓縮到同一層的同名資料夾。

1. 本審核包資料夾為 {sid}_審核資料；成果包資料夾為 {artifact_path.stem}。
2. 開啟本包的「開始審查.html」，讀文件與證據；可選取成果 ZIP 在本機核對配對。
3. 點「開啟本次成果」。無法點開時，進成果資料夾開 {entry}；需伺服器的功能按部署說明啟動。
4. 填審核回覆，下載 JSON（必要）與 Markdown（閱讀用），把回覆傳回製作者。此頁不自動寄出。
5. 製作者以本包 verify_submission.py 核對 ZIP 與回覆，再核實審核者原文；退修另交新版本，原包保留。

C 成品核定與另行授權發布後，只把完整網站 ZIP 解壓縮後的內容推送到部署來源／公開目錄。index.html 在 ZIP 根目錄，不必手動移除審核資料。不要上傳本審核包。

Python 3 校驗方式（路徑含空白時需引號）：

```text
python3 verify_submission.py --review ../{sid}_審核資料.zip --artifact ../{artifact_name}
```

核對回覆時另加 --reply 回覆.json；發布前核對已通過可再加 --require-approved。校驗只確認完整性與版本，不能驗證審核者身分、學科正確性或授權發布。

兩包自足，不需要原製作者的整份專案；網站外部服務與動態載入仍依部署說明。原生 Python 工具不可用時，可用審核入口配對 ZIP，並由操作者核對回覆編號與版本。
'''.encode()
            integrity = {'schema_version':1, 'files':[{'path':n,'sha256':sha(b)} for n,b in sorted(review_content.items())]}
            review_content['完整性清單.json'] = json_text(integrity).encode()
            review_name = sid+'_審核資料.zip'; review_path = staging/review_name
            write_zip(review_path, review_content)
            verified = verify(review_path, artifact_path)
            (staging/'交付清單.json').write_text(json_text({'submission_id':sid, 'stage':args.stage, 'version':args.version,
                'files':[{'name':p.name, 'sha256':sha(p.read_bytes())} for p in [artifact_path,review_path]],
                'status':'waiting_review', 'published':False}))
            staging.rename(output)
        print(json_text({'output':str(output), 'artifact_zip':artifact_name, 'review_zip':review_name,
                         'verified':verified, 'root_relative_links':roots, 'note':'Transfer both ZIPs. No approval or publication performed.'}))
    except (OSError, ValueError, KeyError, UnicodeError, zipfile.BadZipFile) as e:
        ap.error(str(e))


if __name__ == '__main__': main()
