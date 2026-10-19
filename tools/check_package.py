#!/usr/bin/env python3
"""Read-only checks: original hashes, file links, skill packages and ZIP safety."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import json,hashlib,zipfile,re,sys
root=Path(__file__).resolve().parents[1];errors=[];stats={}
class Links(HTMLParser):
 def __init__(self):super().__init__();self.links=[]
 def handle_starttag(self,tag,attrs):
  for k,v in attrs:
   if k in ('src','href','poster') and v:self.links.append(v)
files=list(root.rglob('*'));stats['files']=sum(p.is_file() for p in files)
manifest=json.loads((root/'07_範例網頁封包/檔案校驗.json').read_text())
base=root/'07_範例網頁封包/干涉與繞射_原站快照'
for r in manifest:
 p=base/r['path']
 if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest()!=r['sha256']:errors.append('Original hash mismatch: '+r['path'])
stats['original_files']=len(manifest);stats['docx_templates']=len(list((root/'06_原始公版與範本').rglob('*.docx')))
for r in json.loads((root/'06_原始公版與範本/公版來源清單.json').read_text()):
 p=root/'06_原始公版與範本'/r['path']
 if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=r['sha256']:errors.append('DOCX hash mismatch: '+r['path'])
template=root/'05_共用網站母版'
official=json.loads((template/'公版來源版本.json').read_text())
for r in official['files']:
 raw=template/'正式公版_原始快照'/r['path'];work=template/'site'/r['path']
 if not raw.is_file() or hashlib.sha256(raw.read_bytes()).hexdigest()!=r['sha256']:errors.append('Official template hash mismatch: '+r['path'])
 expected=raw.read_bytes()
 if r['path'] in ['index.html','preview.html']:
  expected=re.sub(r'<script\b[^>]*src="https://static\.cloudflareinsights\.com/[^>]*>\s*</script>','',expected.decode()).encode()
 if not work.is_file() or work.read_bytes()!=expected:errors.append('Unexpected working template change: '+r['path'])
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
stats['skills']=skills;stats['errors']=errors
print(json.dumps(stats,ensure_ascii=False,indent=2));sys.exit(bool(errors))
