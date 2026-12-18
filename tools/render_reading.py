#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Render this kit's Markdown subset to portable, offline HTML. No dependencies."""
from pathlib import Path
import re,html,os,subprocess,sys
root=Path(__file__).resolve().parents[1]
folders=['01_講解與流程','02_審核與清單','03_AI指令','09_示範走讀','11_驗證與交付']
docs=[root/'06_原始公版與範本/最新範例說明.md',root/'06_原始公版與範本/README.md',root/'13_送審與分離交付/README.md',root/'團隊操作者手冊.md',root/'一鍵啟動指令.md',root/'12_教師素材交付包/README.md',root/'README.md',root/'來源與使用說明.md',root/'04_Skills/安裝與使用.md',root/'05_共用網站母版/README.md',root/'05_共用網站母版/資料規格.md',root/'07_範例網頁封包/README.md',root/'07_範例網頁封包/外部網址盤點.md',root/'tools/README.md']
for folder in folders:docs.extend(sorted((root/folder).glob('*.md')))
rendered={p.resolve() for p in docs if p.exists()}
def rel(p,base):return Path(os.path.relpath(p,base)).as_posix()
def inline(s,source):
 tokens=[]
 def protect(v):tokens.append(v);return f'ZZTOKEN{len(tokens)-1}ZZ'
 s=re.sub(r'`([^`]+)`',lambda m:protect('<code>'+html.escape(m[1])+'</code>'),s)
 def link(m):
  target=m[2];actual=(source.parent/target).resolve()
  if actual in rendered:target=target[:-3]+'.html'
  return protect('<a href="'+html.escape(target,quote=True)+'">'+html.escape(m[1])+'</a>')
 s=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',link,s);s=html.escape(s)
 s=re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',s)
 for i,v in enumerate(tokens):s=s.replace(f'ZZTOKEN{i}ZZ',v)
 return s
copyjs="""<script>document.querySelectorAll('.copy').forEach(b=>b.addEventListener('click',async()=>{const t=b.nextElementSibling.innerText;try{if(navigator.clipboard&&window.isSecureContext){await navigator.clipboard.writeText(t)}else{const a=document.createElement('textarea');a.value=t;document.body.append(a);a.select();if(!document.execCommand('copy'))throw Error();a.remove()}b.textContent='已複製'}catch{b.textContent='請選取下方文字手動複製'}}));</script>"""
def shell(title,body,base):
 css=rel(root/'tools/reading.css',base);home=rel(root/'開始使用.html',base)
 return '<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+html.escape(title)+'｜教材網站製作封裝包</title><link rel="icon" href="'+rel(root/'tools/team-icon.svg',base)+'" type="image/svg+xml"><link rel="stylesheet" href="'+css+'"></head><body><nav class="top"><a href="'+home+'">教材網站製作封裝包</a><small>Cowork · 跨科共用 · v1.7.0</small></nav><main class="layout">'+body+'</main>'+copyjs+'</body></html>'
def markdown(text,source):
 lines=text.splitlines();out=[];i=0
 while i<len(lines):
  s=lines[i]
  if not s.strip():i+=1;continue
  if s.startswith('```'):
   code=[];i+=1
   while i<len(lines) and not lines[i].startswith('```'):code.append(lines[i]);i+=1
   out.append('<button class="copy" type="button">複製這段指令</button><pre><code>'+html.escape('\n'.join(code))+'</code></pre>');i+=1;continue
  if s.startswith('|') and i+1<len(lines) and re.match(r'^\|[\s:|\-]+$',lines[i+1]):
   rows=[s];i+=2
   while i<len(lines) and lines[i].startswith('|'):rows.append(lines[i]);i+=1
   out.append('<div class="table-scroll"><table>')
   for n,row in enumerate(rows):
    tag='th' if n==0 else 'td';out.append('<tr>'+''.join('<'+tag+'>'+inline(cell.strip(),source)+'</'+tag+'>' for cell in row.strip('|').split('|'))+'</tr>')
   out.append('</table></div>');continue
  m=re.match(r'^(#{1,6})\s+(.+)',s)
  if m:out.append(f'<h{len(m[1])}>'+inline(m[2],source)+f'</h{len(m[1])}>');i+=1;continue
  if re.match(r'^[-*] |^\d+\. ',s):
   ordered=bool(re.match(r'^\d+\. ',s));tag='ol' if ordered else 'ul';out.append('<'+tag+'>')
   while i<len(lines) and re.match(r'^[-*] |^\d+\. ',lines[i]):
    item=re.sub(r'^([-*]|\d+\.)\s+','',lines[i]);item=item.replace('[ ]','☐').replace('[x]','☑');out.append('<li>'+inline(item,source)+'</li>');i+=1
   out.append('</'+tag+'>');continue
  para=[s];i+=1
  while i<len(lines) and lines[i].strip() and not re.match(r'^(#|\||```|[-*] |\d+\. )',lines[i]):para.append(lines[i]);i+=1
  out.append('<p>'+inline('\n'.join(para),source).replace('\n','<br>')+'</p>')
 return ''.join(out)
for p in docs:
 if not p.exists():continue
 text=p.read_text();title=next((l[2:] for l in text.splitlines() if l.startswith('# ')),p.stem)
 body='<div class="docmeta">'+html.escape(p.relative_to(root).as_posix())+' · <a href="'+p.name+'">原始 Markdown</a></div><article>'+markdown(text,p)+'</article>'
 p.with_suffix('.html').write_text(shell(title,body,p.parent),encoding='utf-8')
# 圖表總覽
body='<p class="kicker">流程與整體架構</p><h1>從教材資料，到可審核的網站。</h1><p class="intro">SVG 可直接閱讀、列印；Mermaid 原始碼可再編輯。</p>'
for p in sorted((root/'08_流程與架構圖').glob('*.svg')):
 body+='<section class="diagram"><h2>'+html.escape(p.stem)+'</h2><p><a href="'+p.with_suffix('.mmd').name+'">Mermaid 原始碼</a> · <a href="'+p.name+'">SVG 原圖</a></p><img src="'+p.name+'" alt="'+html.escape(p.stem)+'"></section>'
(root/'08_流程與架構圖/圖表總覽.html').write_text(shell('流程與架構圖',body,root/'08_流程與架構圖'))
# 入口與可搜尋閱讀目錄
body="""<p class="kicker">教材網站製作封裝包 · 2026.12</p><h1>把手邊教材，做成一致的學習網站。</h1><p class="intro">A 先 grill me 逐題釐清並取得使用者確認，再整併五項摘要；B 套正式公版做 UI，C 完成全站與驗收。每次只啟動一段，完成即停；核定後再由你啟動下一段。</p><div class="entry-links"><a href="03_AI指令/A_一鍵規劃.html">A｜一鍵規劃</a><a class="secondary" href="03_AI指令/B_一鍵UI製作.html">B｜一鍵 UI</a><a class="secondary" href="03_AI指令/C_一鍵完整網站.html">C｜一鍵完整網站</a><a class="secondary" href="一鍵啟動指令.html">三段操作說明</a><a class="secondary" href="05_共用網站母版/site/preview.html">查看正式公版</a></div><p class="notice">A 完成 → 審規劃；B 完成 → 審 UI；C 完成 → 驗收成品。三段不自動連跑，C 不包含發布。</p><p><a href="08_流程與架構圖/圖表總覽.html">查看完整流程與架構圖</a> · <a href="11_驗證與交付/驗證紀錄.html">查看實際驗證與限制</a></p><label for="search">尋找文件或階段指令</label><p><input id="search" type="search" placeholder="例如：審核、發布、grill、手機"></p><div class="sections">"""
groups=[('講解與操作',[p for p in docs if p.parent.name=='01_講解與流程']),('審核與清單',[p for p in docs if p.parent.name=='02_審核與清單']),('各階段 AI 指令',[p for p in docs if p.parent.name=='03_AI指令']),('範例、母版與交付',[p for p in docs if p.parent.name not in folders[:3] and p.exists()])]
for name,ps in groups:
 body+='<section class="group"><h2>'+name+'</h2><ul>'
 for p in ps:
  title=next((l[2:] for l in p.read_text().splitlines() if l.startswith('# ')),p.stem)
  body+='<li data-document="'+html.escape(p.stem+title,quote=True)+'"><a href="'+rel(p.with_suffix('.html'),root)+'">'+html.escape(p.stem if p.parent.name=='03_AI指令' else title)+'</a></li>'
 body+='</ul></section>'
body+="""</div><p class="note-status" id="search-status" role="status"></p><div class="footer"><p>原始公版：06_原始公版與範本 · Skills 安裝 ZIP：04_Skills/安裝用ZIP · 新專案起點：10_新專案工作區</p><p>閱讀版由 Markdown 重建；修改文件後可請 agent 執行 tools/render_reading.py。</p></div><script>const q=document.getElementById('search');q.addEventListener('input',()=>{let n=0;document.querySelectorAll('[data-document]').forEach(e=>{e.hidden=!e.dataset.document.toLowerCase().includes(q.value.trim().toLowerCase());if(!e.hidden)n++});document.getElementById('search-status').textContent=q.value?'找到 '+n+' 份文件':'';});</script>"""
(root/'文件總覽.html').write_text(shell('文件總覽',body,root),encoding='utf-8')
print(f'Rendered {len(rendered)} Markdown files, portal and diagrams')

# Existing form links now lead to the editable workbench, including file:// use.
for name,form in {'教學網站規劃與審核書':'book','一致性與功能驗收表':'acceptance','製作者checklist':'checklist','製作者送審摘要':'submission','審核回覆格式':'reply'}.items():
 target='../開始使用.html#form-'+form
 body='<meta http-equiv="refresh" content="0;url='+target+'"><h1>'+name+'：可填寫版本</h1><p><a href="'+target+'">開啟表單，直接填寫並匯出</a></p><p><a href="'+name+'.md">原始 Markdown 範本</a></p>'
 (root/'02_審核與清單'/(name+'.html')).write_text(shell(name,body,root/'02_審核與清單'),encoding='utf-8')
subprocess.run([sys.executable,str(root/'tools/render_operator.py')],check=True)
