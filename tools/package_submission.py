#!/usr/bin/env python3
"""Create two independently transferable ZIPs: artifacts + review documents. Standard library only."""
import argparse, hashlib, html, json, os, re, shutil, tempfile, zipfile
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
from verify_submission import verify
from plan_summary import clarification_lines, validate_snapshot, content_hash, FIELDS

TOOLS = Path(__file__).resolve().parent
STAGES = {'plan': ('A', '規劃成果', 'work/規劃成果'), 'ui': ('B', 'UI預覽', 'work/UI預覽'), 'site': ('C', '完整網站', 'site')}
COMMON = ['教學網站規劃與審核書.md', '製作者checklist.md', '製作者送審摘要.md']
UI_REVIEW_NOTE = '送審補充_可選擴充功能.md'
PRODUCER_REVIEW_NOTE = '送審補充_製作者待評估問題.md'
PRODUCER_NOTE_CONTRACT = json.loads((TOOLS/'producer-review-note-contract.json').read_text())
IGNORED = {'.DS_Store', '__MACOSX', '__pycache__', '.git'}
INTERNAL = {'input', 'private', 'review', 'work', 'node_modules', '.codex', '.claude'}
PRIVATE_NAMES = set(COMMON + [UI_REVIEW_NOTE, PRODUCER_REVIEW_NOTE, '一致性與功能驗收表.md', '團隊表單備份.json', '專案狀態.json', '審核回覆.json', 'A階段整合摘要.json', '規劃摘要.md'])
BROWSER_LIMITS = {'zip_bytes':160*1024*1024, 'file_count':5000, 'entry_bytes':64*1024*1024, 'total_bytes':256*1024*1024}
REVIEW_BASE = 'https://changyi123456.github.io/teaching-site-team-kit/開始使用.html'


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


def automatic_identity(project, stage, project_id=None, version=None):
    """Keep technical identifiers internal; A's source JSON is never rewritten here."""
    saved = path_in(project, 'work/送審識別.json')
    metadata = json.loads(saved.read_text()) if saved.is_file() else {}
    plan_path = path_in(project, 'work/規劃成果/A階段整合摘要.json')
    plan = json.loads(plan_path.read_text()) if plan_path.is_file() else {}
    state_path = path_in(project, 'work/專案狀態.json')
    state = json.loads(state_path.read_text()) if state_path.is_file() else {}
    if not project_id:
        name = str(plan.get('project') or state.get('project_name') or project.name)
        label = re.sub(r'[^\w.-]+', '-', name).strip('.-')[:48] or 'project'
        project_id = metadata.get('project_id') or label+'-'+sha(name.encode())[:8]
    if not version:
        if stage == 'plan':
            version = plan.get('version')
            if not version: raise ValueError('A JSON is missing its internal version; regenerate it using the A prompt, not a guessed package version')
        else:
            prefix = 'ui' if stage == 'ui' else 'site'
            numbers = []
            for p in (project/'review/transfers').rglob('交付清單.json'):
                if p.is_symlink(): continue
                old = json.loads(p.read_text())
                match = re.fullmatch(prefix+r'-(\d+)', str(old.get('version','')))
                if old.get('stage') == stage and match: numbers.append(int(match[1]))
            version = prefix+'-'+str(max(numbers, default=0)+1).zfill(3)
    return project_id, version


def check_online_zip(path):
    """The producer must not emit A/B ZIPs that the website cannot unpack."""
    with zipfile.ZipFile(path) as z:
        files = [i for i in z.infolist() if not i.is_dir()]
        if (path.stat().st_size>BROWSER_LIMITS['zip_bytes'] or len(files)>BROWSER_LIMITS['file_count'] or
            sum(i.file_size for i in files)>BROWSER_LIMITS['total_bytes'] or
            any(i.file_size>BROWSER_LIMITS['entry_bytes'] or i.compress_type not in (0,8) for i in files)):
            raise ValueError('A/B ZIP exceeds the website upload contract; reduce attachment sizes before submitting')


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
    ap.add_argument('--project', required=True); ap.add_argument('--project-id', help='Optional legacy override; normally automatic')
    ap.add_argument('--stage', required=True, choices=STAGES); ap.add_argument('--version', help='Optional legacy override; normally automatic')
    ap.add_argument('--submitter', required=True); ap.add_argument('--output', help='Optional new folder; normally project/review/transfers/<stage-version>')
    ap.add_argument('--producer-questions-file', help='Optional UTF-8 file relative to project, inside review; include current producer questions verbatim')
    args = ap.parse_args()
    try:
        project = Path(args.project).expanduser().resolve()
        if not project.is_dir(): raise ValueError('Project folder missing')
        args.project_id, args.version = automatic_identity(project, args.stage, args.project_id, args.version)
        for value in (args.project_id, args.version):
            if not re.fullmatch(r'[\w\-][\w.\-]{0,79}', value) or value in ('.', '..'):
                raise ValueError('Project ID and version must be short filename-safe text, without spaces/slashes')
        if not args.submitter.strip(): raise ValueError('Submitter is required')
        letter, kind, source = STAGES[args.stage]
        sid = args.project_id + '_' + letter + '_' + args.version
        output = Path(args.output).expanduser().absolute() if args.output else path_in(project, 'review/transfers/'+letter+'_'+args.version)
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
                                  '　整合製作者：' + plan_summary['owner']})
            target = '補充附件/A階段整合摘要.json'
            review_content[target] = content['A階段整合摘要.json']; attachments.append(target)
        names = COMMON[:2] if args.stage == 'plan' else COMMON + ['一致性與功能驗收表.md']
        if args.stage=='site': names += ['部署交接說明.md']
        for name in names:
            p = path_in(project, 'review/'+name)
            if not p.is_file() or not p.read_bytes().strip(): raise ValueError('Required review document missing or empty: '+name)
            raw = p.read_bytes(); target = '審查文件/'+name; review_content[target] = raw
            documents.append({'title': name[:-3], 'path': target, 'text': raw.decode('utf-8')})
            if args.stage == 'ui' and name == '製作者送審摘要.md':
                note = path_in(project, 'review/' + UI_REVIEW_NOTE)
                if note.is_file():
                    raw = note.read_bytes()
                    if not raw.strip(): raise ValueError('B reviewer extension note is empty: ' + UI_REVIEW_NOTE)
                    target = '審查文件/' + UI_REVIEW_NOTE
                    review_content[target] = raw
                    documents.append({'title': '公版之外的可選擴充（送審備註）', 'path': target,
                                      'text': raw.decode('utf-8'), 'primary': True})
        if args.producer_questions_file:
            relative = Path(args.producer_questions_file)
            if relative.is_absolute() or len(relative.parts) < 2 or relative.parts[0] != 'review':
                raise ValueError('Producer questions must be a relative file inside project/review')
            note = path_in(project, args.producer_questions_file)
            if not note.resolve().is_relative_to((project / 'review').resolve()):
                raise ValueError('Producer questions must stay inside project/review')
            if not note.is_file(): raise ValueError('Producer review questions file missing')
            raw = note.read_bytes()
            if not raw.strip(): raise ValueError('Producer review questions are empty: ' + PRODUCER_REVIEW_NOTE)
            target = '審查文件/' + PRODUCER_REVIEW_NOTE
            review_content[target] = raw
            title = PRODUCER_NOTE_CONTRACT['a_stage']['display_title'] if args.stage=='plan' else PRODUCER_NOTE_CONTRACT['display_title']
            documents.append({'title': title, 'path': target,
                              'text': raw.decode('utf-8'), 'primary': True})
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
                    'content_sha256': content_hash(plan_summary),
                    'team_review': plan_summary['team_review'], 'note': 'Summary integrity only; viewing is not formal plan approval.'}
            review_content['送審資訊.json'] = json_text(manifest).encode()
            review_content['公開檔案清單.md'] = ('# 本次成果檔案清單\n\n'+ '\n'.join('- '+r['path'] for r in records)+'\n').encode()
            blank = {'schema_version':1, 'submission_id':sid, 'stage':args.stage, 'version':args.version,
                     'artifact_sha256':manifest['artifact']['sha256'], 'review_snapshot_sha256':manifest['review_snapshot_sha256'], 'reviewer':'', 'reviewed_at':'',
                     'decision':'pending', 'next_action':'none', 'scope':'', 'comments':'', 'confirmation':''}
            review_content['審核回覆空白.json'] = json_text(blank).encode()
            template = (TOOLS/'submission-review.tpl').read_text()
            review_content['開始審查.html'] = template.replace('__DATA__', encoded({'manifest':manifest, 'documents':documents})).encode()
            review_content['verify_submission.py'] = (TOOLS/'verify_submission.py').read_bytes()
            review_url = REVIEW_BASE + ('#review-plan' if args.stage=='plan' else '#form-submission-B') if args.stage!='site' else None
            online_steps = f'''A、B 的正式審核在教師網站進行：{review_url}

直接在該入口選取本次「審核資料 ZIP」，再選取配對的「成果 ZIP」，不用解壓縮。
審核者核對內容與實際成果後填通過或退修，下載審核回覆 JSON 傳回製作團隊。
包內「開始審查.html」保留為離線備援，不是另一個必經步驟。
''' if review_url else '''C 直接交付完整網站、素材與驗收紀錄；本網站不另填 C 審核表。
需要本機伺服器或外部服務時，依部署交接說明啟動；未驗收項目如實保留。
'''
            review_content['如何審查.md'] = f'''# 檔案傳遞式審查

本次：{sid}。兩包需一起交給審核者。

{online_steps}

## 離線備援（非網站審核的必要步驟）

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
            if args.stage != 'site':
                check_online_zip(artifact_path); check_online_zip(review_path)
            verified = verify(review_path, artifact_path)
            (staging/'交付清單.json').write_text(json_text({'submission_id':sid, 'stage':args.stage, 'version':args.version,
                'files':[{'name':p.name, 'sha256':sha(p.read_bytes())} for p in [artifact_path,review_path]],
                'review_url':review_url, 'status':'delivered' if args.stage=='site' else 'waiting_review', 'published':False}))
            staging.rename(output)
        identity_file = path_in(project, 'work/送審識別.json')
        identity_file.parent.mkdir(parents=True,exist_ok=True)
        identity_file.write_text(json_text({'project_id':args.project_id}))
        print(json_text({'output':str(output), 'artifact_zip':artifact_name, 'review_zip':review_name,
                         'verified':verified, 'review_url':review_url, 'root_relative_links':roots, 'note':'Transfer both ZIPs. No approval or publication performed.'}))
    except (OSError, ValueError, KeyError, UnicodeError, zipfile.BadZipFile) as e:
        ap.error(str(e))


if __name__ == '__main__': main()
