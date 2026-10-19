#!/usr/bin/env python3
"""Extract DOCX paragraphs/tables without claiming to read images or equations."""
from pathlib import Path
import argparse,zipfile,xml.etree.ElementTree as ET,json
p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('output');args=p.parse_args()
src=Path(args.source);dest=Path(args.output)
if dest.exists():raise SystemExit('Output already exists. Choose a new filename.')
ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','m':'http://schemas.openxmlformats.org/officeDocument/2006/math'}
result=[]
for file in ([src] if src.is_file() else sorted(src.rglob('*.docx'))):
 if file.name.startswith('~$'):continue
 with zipfile.ZipFile(file) as z:
  root=ET.fromstring(z.read('word/document.xml'));body=root.find('w:body',ns);blocks=[]
  for index,node in enumerate(body):
   tag=node.tag.rsplit('}',1)[-1]
   if tag=='p':blocks.append({'block':index+1,'kind':'paragraph','text':''.join(t.text or '' for t in node.findall('.//w:t',ns))})
   elif tag=='tbl':blocks.append({'block':index+1,'kind':'table','rows':[[''.join(t.text or '' for t in cell.findall('.//w:t',ns)) for cell in row.findall('w:tc',ns)] for row in node.findall('w:tr',ns)]})
  result.append({'file':str(file.name),'blocks':blocks,'embedded_media_count':len([n for n in z.namelist() if n.startswith('word/media/')]),'equation_count':len(root.findall('.//m:oMath',ns)),'limitations':'未抽取圖片、公式語意、文字方塊閱讀順序、註解、頁首頁尾、修訂狀態；需回原檔核對。'})
dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(f'Extracted {len(result)} DOCX files -> {dest}')
