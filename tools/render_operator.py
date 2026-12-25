#!/usr/bin/env python3
"""Build the offline operator entry from the canonical A/B/C text prompts."""
from pathlib import Path
import json,hashlib, html
from package_submission import BROWSER_LIMITS, STAGES, REVIEW_BASE
from build_release import VERSION

root=Path(__file__).resolve().parents[1]
def link(title,path,note):return {'title':title,'path':path,'note':note}
def delivery(title,path):return {'title':title,'path':path}
stages={
 'A':{
  'short':'規劃','title':'教材與網站規劃','file':'A_一鍵規劃','boundary':'可直接開始｜收到部分公版也能先盤點',
  'description':'先 grill me 逐題釐清並等使用者確認，再依原文整併五項摘要。',
  'reading':[
   link('grill me 必經釐清步驟','03_AI指令/02_grill-me釐清.html','每次一題、等待回答，取得使用者明確確認。'),
   link('原公版對照與資料缺口','01_講解與流程/03_公版對照與資料缺口.html','先整合教師已交的內容，不重填整套表。'),
   link('教師需要補交什麼','12_教師素材交付包/README.html','核心文本、答案規準、真實素材與來源。'),
   link('R01–R10 空白審核書','02_審核與清單/教學網站規劃與審核書.html','A 先填規劃；UI 畫面與成品測試留後段。')],
  'deliverables':[
   delivery('五項整合摘要：查看後打包送審','work/規劃成果/A階段整合摘要.json、規劃摘要.md'),
   delivery('來源、缺口、素材與課程結構','work/規劃成果/'),
   delivery('同一份規劃與審核書','review/教學網站規劃與審核書.md'),
   delivery('自查與規劃版本','review/製作者checklist.md、review/submissions/')],
  'state':'waiting_plan_review','stopTitle':'A 完成後：停下，送規劃審核',
  'stopBody':'釐清未確認就停下；確認後才能整併摘要，再供團隊查看與正式審核。'},
 'B':{
  'short':'UI','title':'正式公版 UI 預覽','file':'B_一鍵UI製作','boundary':'開始條件｜A 通過回覆 JSON 與原兩個 ZIP 核對一致，且負責人明確啟動 B',
  'description':'把正文、圖片、題目與原互動整合成一個代表性小節，實測後送審。',
  'reading':[
   link('操作正式 UI 公版','05_共用網站母版/site/preview.html','課程分組導覽＋中央整合教材＋單一助教；原互動融入共用介面。'),
   link('版面與系統一致性','01_講解與流程/05_版面與系統一致性.html','知道哪些固定、哪些可調整。'),
   link('UI／功能驗收表空白範本','02_審核與清單/一致性與功能驗收表.html','本段只記代表性預覽的實測範圍。')],
  'deliverables':[
   delivery('可操作的代表性 UI 預覽','work/UI預覽/'),
   delivery('UI 差異、裝置畫面與實測','work/UI對照與差異.md、work/UI驗證/'),
   delivery('審核書、預覽驗收表與送審摘要','review/教學網站規劃與審核書.md、review/一致性與功能驗收表.md、review/製作者送審摘要.md')],
  'state':'waiting_ui_review','stopTitle':'B 完成後：停下，送 UI 審核',
  'stopBody':'交預覽與實測紀錄；有可選擴充備註須隨審核 ZIP 直接可讀。核定後，再啟動 C。'},
 'C':{
  'short':'完整網站','title':'完整網站製作與驗收','file':'C_一鍵完整網站','boundary':'開始條件｜A、B 通過回覆 JSON 各與原兩個 ZIP 核對一致，且負責人明確啟動 C',
  'description':'依核定 UI 完成所有章節與功能，實測後交付網站。',
  'reading':[
   link('一致性與功能驗收表','02_審核與清單/一致性與功能驗收表.html','製作者記真實結果，未測如實標明。'),
   link('製作者交付 checklist','02_審核與清單/製作者checklist.html','逐項核對內容、功能、公開範圍與版本。'),
   link('成品送審摘要','02_審核與清單/製作者送審摘要.html','整理成果、證據、待補與請求決策。')],
  'deliverables':[
   delivery('完整、可部署的教材網站','site/'),
   delivery('驗收結果與真實操作證據','review/一致性與功能驗收表.md、work/成品驗證/'),
   delivery('同份審核書、送審摘要及成品指紋','review/教學網站規劃與審核書.md、review/製作者送審摘要.md、review/submissions/')],
  'state':'waiting_site_review','stopTitle':'C 完成後：整包交付完整網站',
  'stopBody':'完整網頁、素材與驗收紀錄整包交給審核者；本網站不另填 C 審核表。'}
}
for letter,s in stages.items():
 s['tool_stage']=next(key for key,value in STAGES.items() if value[0]==letter)
 s['review_url']=REVIEW_BASE+('#review-plan' if letter=='A' else '#form-submission-B') if letter!='C' else 'C 直接交付完整網站、素材與驗收紀錄整包，不另填網站審核表'
 s['prompt']=(root/'03_AI指令'/(s['file']+'.txt')).read_text()
 if letter=='A':s['package_prompt']=(root/'03_AI指令/A_打包送審.txt').read_text()
 s['document']='03_AI指令/'+s['file']+'.html'
 s['deliverables'].append(delivery('配對的成果 ZIP＋審核 ZIP','review/transfers/本段版本/'))
def encode(value):
 return json.dumps(value,ensure_ascii=False).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026').replace('\u2028','\\u2028').replace('\u2029','\\u2029')
checks=[]
for line in (root/'02_審核與清單/一致性與功能驗收表.md').read_text().splitlines():
 cells=[x.strip() for x in line.strip('|').split('|')]
 if len(cells)>=4 and __import__('re').fullmatch(r'(?:UI|D|M|F|P|R)\d+',cells[0]):
  checks.append(dict(id=cells[0],title=cells[1],expected=cells[2]))
checklist=[line[6:] for line in (root/'02_審核與清單/製作者checklist.md').read_text().splitlines() if line.startswith('- [ ] ')]
assert len(checks)==16 and len(checklist)>=15
forms={'review_zip_limits':BROWSER_LIMITS,'plan_contract_sha256':hashlib.sha256((root/'tools/plan-summary-schema.json').read_bytes()).hexdigest(),'plan_summary':json.loads((root/'tools/plan-summary-schema.json').read_text())}
template=(root/'tools/operator-workbench.tpl').read_text().replace('__KIT_VERSION__',VERSION)
assert template.count('__OPERATOR_DATA__')==template.count('__FORMS_DATA__')==1
example=json.loads((root/'06_原始公版與範本/範例索引.json').read_text())
example_links='<ul>'+''.join('<li><a href="'+html.escape(example['root']+'/'+d['path'],quote=True)+'">'+html.escape(Path(d['path']).name)+'</a><small>'+html.escape(d['role'])+'</small></li>' for d in example['documents'])+'</ul>'
result=template.replace('__EXAMPLE_LINKS__',example_links).replace('__OPERATOR_DATA__',encode({'version':VERSION,'content_use_rule':(root/'00_內容使用與網站製作限制.txt').read_text(),'example_root':example['root'],'stages':stages,'setup':(root/'03_AI指令/0_首次設定與Skills就緒.txt').read_text(),'package_prompt':(root/'03_AI指令/13_打包送審與接收回覆.txt').read_text()})).replace('__FORMS_DATA__',encode(forms))
# Immutable asset names prevent an old validator being mixed with a new page.
current_assets=set()
for name in ['operator.css','operator.js','plan-clarification.js','plan-contract.js','plan-review.js','review-zip.js','package-review.js']:
 source=root/'tools'/name;digest=hashlib.sha256(source.read_bytes()).hexdigest()[:12]
 target=source.with_name(source.stem+'.'+digest+source.suffix);target.write_bytes(source.read_bytes())
 current_assets.add(target.name)
 result=__import__('re').sub(r'tools/'+__import__('re').escape(name)+r'\?v=[^\"]+', 'tools/'+target.name,result)
for old in (root/'tools').iterdir():
 if __import__('re').fullmatch(r'.+\.[a-f0-9]{12}\.(?:js|css)',old.name) and old.name not in current_assets:old.unlink()
(root/'開始使用.html').write_text(result,encoding='utf-8')
(root/'index.html').write_text(result,encoding='utf-8')
print('Built offline operator entry: 3 canonical prompts, A/B/C online review, no legacy form dropdown')
