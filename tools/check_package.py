#!/usr/bin/env python3
"""Read-only checks: original hashes, file links, skill packages and ZIP safety."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import json,hashlib,zipfile,re,sys,csv
root=Path(__file__).resolve().parents[1];errors=[];stats={}
class Links(HTMLParser):
 def __init__(self):super().__init__();self.links=[]
 def handle_starttag(self,tag,attrs):
  for k,v in attrs:
   if k in ('src','href','poster') and v:self.links.append(v)
files=list(root.rglob('*'));stats['files']=sum(p.is_file() for p in files)
manifest=json.loads((root/'07_範例網頁封包/檔案校驗.json').read_text())
base=root/'07_範例網頁封包/干涉與繞射_原站快照'
archived=root/'07_範例網頁封包/歷史快照外置.json'
if archived.exists():
 info=json.loads(archived.read_text())
 if info.get('manifest_sha256')!=hashlib.sha256((root/'07_範例網頁封包/檔案校驗.json').read_bytes()).hexdigest() or not (base/'index.html').is_file():errors.append('Historical reference metadata mismatch')
 stats['historical_snapshot']='Online reference; omitted from latest working bundle'
else:
 for r in manifest:
  p=base/r['path']
  if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest()!=r['sha256']:errors.append('Original hash mismatch: '+r['path'])
stats['original_files']=len(manifest);stats['docx_templates']=len(list((root/'06_原始公版與範本').rglob('*.docx')))
for r in json.loads((root/'06_原始公版與範本/舊版公版參考/公版來源清單.json').read_text()):
 p=root/'06_原始公版與範本/舊版公版參考'/r['path']
 if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=r['sha256']:errors.append('DOCX hash mismatch: '+r['path'])
from sync_example import BASE, CONFIG, files as example_files, record, build_index
example=json.loads((root/'06_原始公版與範本/範例索引.json').read_text())
if [record(p) for p in example_files(BASE)]!=example['files']:errors.append('Latest example file/hash mismatch')
rebuilt,extracted=build_index()
if rebuilt!=example:errors.append('Latest example index is stale; run tools/sync_example.py')
if json.loads((root/'06_原始公版與範本/範例文字資料.json').read_text())!=extracted:errors.append('Latest example text extraction is stale')
stats['latest_example_files']=len(example['files']);stats['latest_example_docx']=len(CONFIG['documents'])
stats['latest_material_items']=len(example['assets']);stats['source_gaps_reported']=len(example['source_gaps'])
with (root/'06_原始公版與範本/流水線文件對照.csv').open(encoding='utf-8-sig',newline='') as f:
 rows=list(csv.DictReader(f))
hashes={r['path']:r['sha256'] for r in example['files']}
expected=[{'實際相對路徑':d['path'],'用途':d['role'],'AI Ready表號（製作對照）':'、'.join(d['ready_tables']),'SHA256':hashes[d['path']]} for d in CONFIG['documents']]
if rows!=expected:errors.append('Pipeline document CSV differs from canonical example index')
with (root/'06_原始公版與範本/來源素材對照.csv').open(encoding='utf-8-sig',newline='') as f:
 rows=list(csv.DictReader(f))
expected=[{'來源ID':a['source_id'],'類型':r['kind'],'實際相對路徑':r['path'],'檔案狀態':'存在' if r['exists'] else '待補','用途':a['usage'],'來源與授權（原文）':a['source_and_rights']} for a in example['assets'] for r in a['files']]
if rows!=expected:errors.append('Source material CSV differs from canonical example index')
portal=(root/'index.html').read_text()
if portal!=(root/'開始使用.html').read_text():errors.append('The two operator entry pages differ')
embedded=re.search(r'<script id="operator-data" type="application/json">(.*?)</script>',portal,re.S)
if not embedded:errors.append('No operator data')
else:
 data=json.loads(embedded[1])
 from build_release import VERSION
 if data.get('version')!=VERSION or 'teaching-site-kit-v'+VERSION+'.zip' not in portal:errors.append('Download/page release version differs')
 if '整包下載待同步' in portal:errors.append('Stale pending-download notice')
 for stage in 'ABC':
  prompt=(root/'03_AI指令'/(data['stages'][stage]['file']+'.txt')).read_text()
  if data['stages'][stage]['prompt']!=prompt:errors.append('Stale embedded prompt: '+stage)
 if data.get('package_prompt')!=(root/'03_AI指令/13_打包送審與接收回覆.txt').read_text():errors.append('Stale embedded packing prompt')
 if data['stages']['A'].get('package_prompt')!=(root/'03_AI指令/A_打包送審.txt').read_text():errors.append('Stale A manual-report packing prompt')
 from package_submission import STAGES, BROWSER_LIMITS
 for key,(letter,_,_) in STAGES.items():
  if data['stages'][letter].get('tool_stage')!=key:errors.append('Packing stage mapping differs: '+letter)
 for forbidden in ['送審專案代號：','送審版本：','確認網頁表單已匯出','--require-reviewed']:
  if forbidden in data['package_prompt']:errors.append('Outdated packing instruction: '+forbidden)
 for required in ['製作團隊：送審','審核者：審核','id="reviewer"','data-package-stage="A"','data-package-stage="B"']:
  if required not in portal:errors.append('Missing role/packing entry: '+required)

rule=(root/'00_內容使用與網站製作限制.txt').read_text()
if data.get('content_use_rule')!=rule:errors.append('Stale content-use rule on workbench')
for stage in 'ABC':
 if rule.strip() not in data['stages'][stage]['prompt']:errors.append('Missing content-use rule: '+stage)
for skill in (root/'04_Skills').glob('*/SKILL.md'):
 if '不得擅自創作、新增、改寫、換詞或補寫' not in skill.read_text():errors.append('Missing content-use rule in skill: '+skill.parent.name)
if not (root/'10_新專案工作區/00_內容使用與網站製作限制.txt').is_file():errors.append('Missing content-use rule in project scaffold')

for name in ['A_一鍵規劃','A_打包送審','B_一鍵UI製作','C_一鍵完整網站','0_首次設定與Skills就緒','13_打包送審與接收回覆']:
 txt=(root/'03_AI指令'/(name+'.txt')).read_text().strip()
 md=(root/'03_AI指令'/(name+'.md')).read_text()
 if txt not in md:errors.append('TXT and Markdown prompt differ: '+name)
for d in CONFIG['documents']:
 if 'href="'+example['root']+'/'+d['path']+'"' not in portal:errors.append('Missing exact example download on operator page: '+d['path'])
from plan_summary import SCHEMA, FIELDS
form_definitions=json.loads((root/'tools/form-definitions.json').read_text())
form_fields=[f for s in form_definitions['submission']['sections'] for f in s['fields']]
for field in FIELDS:
 matches=[f for f in form_fields if f['id']==field['id']]
 if len(matches)!=1 or matches[0]['label']!=field['title'] or matches[0].get('help')!=field['help']:errors.append('A summary form contract differs: '+field['id'])
embedded_forms=re.search(r'<script id="forms-data" type="application/json">(.*?)</script>',portal,re.S)
if not embedded_forms:errors.append('No embedded form definitions')
else:
 form_data=json.loads(embedded_forms[1])
 if form_data.get('review_zip_limits')!=BROWSER_LIMITS:errors.append('Browser/producer ZIP limits differ')
 if form_data.get('plan_summary')!=SCHEMA or form_data.get('plan_contract_sha256')!=hashlib.sha256((root/'tools/plan-summary-schema.json').read_bytes()).hexdigest():errors.append('Stale A summary schema or fingerprint')
 if any(x in portal for x in ['id="form-picker"','id="form-fields"','id="export-form"','id="import-forms"','id="copy-submission"','id="plan-reviewer"','id="plan-review-date"','id="plan-reviewed"','id="export-plan-confirmed"']):errors.append('Obsolete editable/confirmation controls remain on workbench')
 ids=re.findall(r'\bid="([^"]+)"',portal)
 if len(ids)!=len(set(ids)):errors.append('Duplicate element IDs on workbench')
scaffold=json.loads((root/'10_新專案工作區/work/規劃成果/A階段整合摘要.json').read_text())
if json.loads((root/'10_新專案工作區/work/專案狀態.json').read_text()).get('package_version')!=VERSION:errors.append('Scaffold package version differs from release')
if scaffold.get('kind')!=SCHEMA['kind'] or set(scaffold.get('summary',{}))!={f['id'] for f in FIELDS} or scaffold.get('team_review',{}).get('status')!='pending':errors.append('A summary scaffold differs from current contract')
if scaffold!=SCHEMA['output_template']:errors.append('A scaffold differs from canonical output template')
from sync_plan_contract import audit as audit_plan_contract
errors.extend(audit_plan_contract(root))
stats['a_summary_fields']=len(SCHEMA['fields'])
if len(SCHEMA['fields'])!=5:errors.append('A summary must contain exactly five core fields')
template=root/'05_共用網站母版'
official=json.loads((template/'公版來源版本.json').read_text())
for r in official['files']:
 raw=template/'正式公版_原始快照'/r['path']
 if not raw.is_file() or hashlib.sha256(raw.read_bytes()).hexdigest()!=r['sha256']:errors.append('Official template hash mismatch: '+r['path'])
# Pin the reviewed working copy separately from its immutable source snapshot.
working=official.get('working_files',[])
actual={p.relative_to(template/'site').as_posix() for p in (template/'site').rglob('*') if p.is_file() and p.name!='.DS_Store'}
if not working or actual!={r['path'] for r in working}:errors.append('Working template inventory mismatch')
for r in working:
 p=template/'site'/r['path']
 if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=r['sha256']:errors.append('Working template hash mismatch: '+r['path'])
contract=json.loads((template/official['ui_contract_file']).read_text())
if contract['ui_contract_id']!=official.get('ui_contract_id') or contract['source_template_id']!=official['template_id']:errors.append('UI contract/source version mismatch')
preview=(template/'site/preview.html').read_text()
if 'data-ui-contract="'+contract['ui_contract_id']+'"' not in preview:errors.append('Missing UI contract on template')
for zone in ['navigation','textbook','assistant']:
 if preview.count('data-layout-zone="'+zone+'"')!=1:errors.append('Missing/duplicate layout zone: '+zone)
if state_contract:=json.loads((root/'10_新專案工作區/work/專案狀態.json').read_text()).get('ui_contract_id'):
 if state_contract!=contract['ui_contract_id']:errors.append('Scaffold UI contract mismatch')
else:errors.append('Missing scaffold UI contract')
for stage in 'BC':
 if contract['ui_contract_id'] not in data['stages'][stage]['prompt']:errors.append('Missing UI contract in prompt: '+stage)
stats['ui_contract']=contract['ui_contract_id']
stats['working_template_files']=len(working)
stats['official_template_files']=len(official['files'])
with zipfile.ZipFile(template/'正式公版_原始快照/downloads/交付資料夾範本.zip') as z:
 for n in z.namelist():
  if n.endswith('/'):continue
  p=root/'12_教師素材交付包'/n
  if not p.is_file() or p.read_bytes()!=z.read(n):errors.append('Material delivery pack mismatch: '+n)
checked=0
for p in files:
 if not p.is_file():continue
 if p.suffix=='.html':
  parser=Links();parser.feed(p.read_text(errors='replace'));refs=parser.links
 elif p.suffix=='.css':refs=re.findall(r'url\([\x22\x27]?([^\)\x22\x27]+)',p.read_text(errors='replace'))
 elif p.suffix=='.md' and '正式公版_原始快照' not in p.parts and '07_範例網頁封包' not in p.parts:
  refs=re.findall(r'\]\(([^)]+)\)',p.read_text(errors='replace'))
 else:continue
 for ref in refs:
  u=urlsplit(ref)
  if u.scheme or u.netloc or not u.path:continue
  if '${' in u.path:continue
  target=(p.parent/unquote(u.path)).resolve();checked+=1
  if not target.exists():errors.append(f'Missing link {p.relative_to(root)} -> {ref}')
stats['local_file_links_checked']=checked
skills=[]
for d in (root/'04_Skills').iterdir():
 if not (d/'SKILL.md').is_file():continue
 text=(d/'SKILL.md').read_text();fm=re.match(r'^---\n(.*?)\n---',text,re.S)
 if not fm:errors.append('No frontmatter: '+d.name);continue
 name=re.search(r'^name: (.+)$',fm[1],re.M);desc=re.search(r'^description: (.+)$',fm[1],re.M)
 if not name or name[1]!=d.name:errors.append('Skill name mismatch: '+d.name)
 if not desc or len(desc[1])>200:errors.append('Claude description missing or >200 characters: '+d.name)
 for ref in re.findall(r'\]\(([^)]+\.md)\)',text):
  if not urlsplit(ref).scheme and not (d/ref).exists():errors.append('Missing skill reference: '+d.name+'/'+ref)
 zpath=root/'04_Skills/安裝用ZIP'/f'{d.name}.zip'
 with zipfile.ZipFile(zpath) as z:
  if z.testzip():errors.append('Bad ZIP: '+zpath.name)
  if f'{d.name}/SKILL.md' not in z.namelist():errors.append('Wrong ZIP root: '+d.name)
  for n in z.namelist():
   if '..' in Path(n).parts or Path(n).is_absolute() or n.startswith('__MACOSX'):errors.append('Unsafe ZIP entry: '+n)
   p=root/'04_Skills'/n
   if not p.exists() or p.read_bytes()!=z.read(n):errors.append('Skill ZIP content mismatch: '+n)
 skills.append(d.name)
from package_submission import UI_REVIEW_NOTE, PRODUCER_REVIEW_NOTE
note_contract=json.loads((root/'tools/b-review-note-contract.json').read_text())
if note_contract.get('optional_source')!='review/'+UI_REVIEW_NOTE or note_contract.get('review_path')!='審查文件/'+UI_REVIEW_NOTE:errors.append('B reviewer note path differs from packaging tool')
for name in note_contract['rule_documents']:
 if UI_REVIEW_NOTE not in (root/name).read_text():errors.append('B reviewer-note rule missing: '+name)
stats['b_reviewer_note_rule_documents']=len(note_contract['rule_documents'])
note_contract=json.loads((root/'tools/producer-review-note-contract.json').read_text())
if note_contract.get('optional_source')!='review/'+PRODUCER_REVIEW_NOTE or note_contract.get('review_path')!='審查文件/'+PRODUCER_REVIEW_NOTE:errors.append('Producer reviewer note path differs from packaging tool')
for name in note_contract['rule_documents']:
 if PRODUCER_REVIEW_NOTE not in (root/name).read_text():errors.append('Producer reviewer-note rule missing: '+name)
stats['producer_reviewer_note_rule_documents']=len(note_contract['rule_documents'])
from check_content_policy import audit
policy=audit(root);stats['content_policy_instruction_files']=policy['instruction_files_checked'];errors.extend(policy['errors'])
stats['skills']=skills;stats['errors']=errors
print(json.dumps(stats,ensure_ascii=False,indent=2));sys.exit(bool(errors))
