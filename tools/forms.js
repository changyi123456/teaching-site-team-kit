/* Fillable, local-only working documents. No uploads or project approval side effects. */
(()=>{'use strict';
const D=JSON.parse(document.getElementById('forms-data').textContent),$=s=>document.querySelector(s),KEY='teaching-kit:operator-forms:v1';
const checks=D.acceptance,checklist=D.checklist,defs=D.definitions,planSchema=D.plan_summary;
let active='submission',draft,saveTimer,serial=0;
const isPlan=()=>active==='submission'&&draft.forms.submission.stage==='A 規劃';
function initial(){
 const result={schema_version:1,kit_version:'1.7.3',updated_at:null,forms:{}};
 for(const [id,def] of Object.entries(defs)){
  result.forms[id]={};
  for(const section of def.sections)for(const field of section.fields){
   let v=field.default||'';
   if(field.type==='checkbox')v=false;
   if(field.type==='select')v=field.options[0];
   if(field.type==='table')v=field.rows?field.rows.map(r=>[...r]):[field.columns.map(()=> '')];
   if(field.type==='acceptance')v=Object.fromEntries(checks.map(c=>[c.id,{result:'未測',evidence:''}]));
   if(field.type==='checklist')v=Object.fromEntries(checklist.map((x,i)=>['item'+i,false]));
   result.forms[id][field.id]=v;
  }
 }
 return result;
}
function normalize(input){
 if(!input||input.schema_version!==1||!input.forms||typeof input.forms!=='object'||!Object.keys(defs).some(k=>input.forms[k]))throw Error('不是此工作台的表單備份');
 const clean=initial();
 for(const [id,def] of Object.entries(defs)){
  const source=input.forms[id];if(!source||typeof source!=='object')continue;
  for(const section of def.sections)for(const f of section.fields){
   const v=source[f.id];if(v===undefined)continue;
   const text=(x,max=100000)=>typeof x==='string'?x.slice(0,max):'';
   if(f.type==='checkbox')clean.forms[id][f.id]=v===true;
   else if(f.type==='table'){
    if(!Array.isArray(v)||v.length>250)throw Error('表格資料格式不正確');
    clean.forms[id][f.id]=v.map(r=>{if(!Array.isArray(r))throw Error('表格列格式不正確');return f.columns.map((_,i)=>text(r[i]));});
   }else if(f.type==='select'){if(f.options.includes(v))clean.forms[id][f.id]=v;}
   else if(f.type==='acceptance')for(const c of checks){const x=v?.[c.id];if(x&&['未測','通過','失敗','不適用'].includes(x.result))clean.forms[id][f.id][c.id]={result:x.result,evidence:text(x.evidence)};}
   else if(f.type==='checklist')checklist.forEach((_,i)=>{clean.forms[id][f.id]['item'+i]=v?.['item'+i]===true;});
   else clean.forms[id][f.id]=text(v,f.type==='hidden'?2*1024*1024:100000);
  }
 }
 if(!clean.forms.submission.clarification_record){clean.forms.submission.team_confirmed=false;clean.forms.submission.team_content_hash='';}
 if(clean.forms.submission.team_confirmed&&!/^[a-f0-9]{64}$/.test(clean.forms.submission.team_content_hash||''))clean.forms.submission.team_confirmed=false;
 clean.updated_at=typeof input.updated_at==='string'?input.updated_at:null;
 return clean;
}
const status=message=>{$('#form-status').textContent=message;};
function persist(){
 clearTimeout(saveTimer);draft.updated_at=new Date().toISOString();
 try{localStorage.setItem(KEY,JSON.stringify(draft));status('已暫存在此瀏覽器 · '+new Date().toLocaleTimeString('zh-TW',{hour:'2-digit',minute:'2-digit'})+'。交接前請下載 JSON 備份。');}
 catch{status('目前瀏覽器無法暫存；內容仍在本頁，請先下載 JSON 備份再離開。');}
}
function changed(){status('內容已更新，正在暫存…');clearTimeout(saveTimer);saveTimer=setTimeout(persist,200);}
function node(tag,text,cls){const el=document.createElement(tag);if(text!==undefined)el.textContent=text;if(cls)el.className=cls;return el;}
function setValue(field,value){draft.forms[active][field]=value;changed();}
function makeLabel(label,control){const wrap=node('label',undefined,'fill-field');wrap.append(node('span',label),control);return wrap;}
function fieldControl(f,value){
 const el=document.createElement(f.type==='textarea'?'textarea':f.type==='select'?'select':'input');
 el.id='fill-'+active+'-'+f.id;el.dataset.field=f.id;
 if(el.tagName==='INPUT'){el.type=f.type==='date'?'date':f.type==='checkbox'?'checkbox':'text';el.autocomplete='off';}
 if(el.tagName==='TEXTAREA')el.rows=4;
 if(f.type==='select')for(const choice of f.options){const o=node('option',choice);o.value=choice;el.append(o);}
 if(f.type==='checkbox')el.checked=value===true;else el.value=value||'';const target=active;
 el.addEventListener('input',()=>{draft.forms[target][f.id]=f.type==='checkbox'?el.checked:el.value;
  if(target==='submission'&&f.id==='stage'){render();document.dispatchEvent(new CustomEvent('submission-stage',{detail:el.value.slice(0,1)}));}
  changed();});
 return el;
}
function table(f){
 const wrap=node('div',undefined,'fillable-table'),scroll=node('div',undefined,'table-scroll'),t=node('table');
 t.append(node('caption',f.label));const head=node('thead'),tr=node('tr');f.columns.forEach(x=>tr.append(node('th',x)));tr.append(node('th','列操作'));head.append(tr);t.append(head);const body=node('tbody');t.append(body);scroll.append(t);wrap.append(scroll);
 const target=active;
 function rows(){body.replaceChildren();draft.forms[target][f.id].forEach((row,index)=>{
  const tr=node('tr');f.columns.forEach((col,j)=>{const td=node('td'),input=node('textarea');input.rows=2;input.value=row[j]||'';input.setAttribute('aria-label',f.label+' 第 '+(index+1)+' 列 '+col);input.addEventListener('input',()=>{draft.forms[target][f.id][index][j]=input.value;changed();});td.append(input);tr.append(td);});
  const td=node('td'),remove=node('button','刪除此列','text-button');remove.type='button';remove.setAttribute('aria-label','刪除 '+f.label+' 第 '+(index+1)+' 列');remove.addEventListener('click',()=>{if(row.some(x=>x.trim())&&!confirm('要刪除此列已填的資料嗎？'))return;draft.forms[target][f.id].splice(index,1);rows();changed();});td.append(remove);tr.append(td);body.append(tr);
 });}
 rows();const add=node('button','新增一列','secondary');add.type='button';add.setAttribute('aria-label','新增 '+f.label+' 一列');add.addEventListener('click',()=>{if(draft.forms[target][f.id].length>=250){status('每個表格最多 250 列，請另分附件。');return;}draft.forms[target][f.id].push(f.columns.map(()=>''));rows();changed();body.lastElementChild?.querySelector('textarea')?.focus();});wrap.append(add);return wrap;
}
function acceptance(){
 const wrap=node('div',undefined,'acceptance-items');
 for(const c of checks){const section=node('section',undefined,'check-item');section.append(node('h4',c.id+'｜'+c.title),node('p',c.expected,'small'));
  const select=node('select');select.id='check-'+c.id;select.dataset.check=c.id;for(const r of ['未測','通過','失敗','不適用']){const o=node('option',r);o.value=r;select.append(o);}select.value=draft.forms.acceptance.checks[c.id].result;
  const proof=node('textarea');proof.rows=3;proof.id='proof-'+c.id;proof.value=draft.forms.acceptance.checks[c.id].evidence;proof.placeholder='步驟、實際結果、證據位置、修正；未測或不適用請填理由。';
  select.addEventListener('input',()=>{draft.forms.acceptance.checks[c.id].result=select.value;changed();});proof.addEventListener('input',()=>{draft.forms.acceptance.checks[c.id].evidence=proof.value;changed();});
  section.append(makeLabel('實際結果',select),makeLabel('證據／理由與修正',proof));wrap.append(section);
 }
 return wrap;
}
function checklistControl(){const wrap=node('div',undefined,'editable-checklist');checklist.forEach((text,i)=>{const label=node('label'),input=node('input');input.type='checkbox';input.checked=draft.forms.checklist.items['item'+i];input.addEventListener('input',()=>{draft.forms.checklist.items['item'+i]=input.checked;changed();});label.append(input,node('span',text));wrap.append(label);});return wrap;}
function render(){
 const def=defs[active],plan=isPlan();$('#form-picker').value=active;$('#form-role').textContent=def.role;$('#form-document-title').textContent=def.title;
 $('#a-review').hidden=!plan;
 for(const id of ['form-choice','general-form-actions','general-backup-options','form-status','form-role','form-instructions','form-document-title','form-fields'])$('#'+id).hidden=plan;
 $('#forms-title').textContent=plan?'A 摘要核對':'填寫與匯出';
 if(plan){PlanReview.show();return;}
 const container=$('#form-fields');container.replaceChildren();
 def.sections.filter(x=>!x.stages||x.stages.includes(draft.forms.submission.stage)).forEach((section,i)=>{
  const detail=node('details',undefined,'form-section');detail.open=active==='submission'||i===0||active==='acceptance'&&i===1;detail.append(node('summary',section.id+'　'+section.title));const fields=node('div',undefined,'form-fields');
  for(const f of section.fields){
   if(f.type==='hidden')continue;
   if(f.type==='checkbox'){const label=node('label',undefined,'confirmation');label.append(fieldControl(f,draft.forms[active][f.id]),node('span',f.label));fields.append(label);}
   else if(f.type==='table')fields.append(table(f));
   else if(f.type==='acceptance')fields.append(acceptance());
   else if(f.type==='checklist')fields.append(checklistControl());
   else{const label=makeLabel(f.label,fieldControl(f,draft.forms[active][f.id]));if(f.help)label.append(node('small',f.help));fields.append(label);}
  }
  detail.append(fields);container.append(detail);
 });
 $('#export-form').textContent='匯出這份表單 Markdown';
}
const safeCell=value=>String(value||'〔未填〕').replace(/\|/g,'\\|').replace(/\r?\n/g,'<br>');
function markdown(){
 const def=defs[active],values=draft.forms[active];const lines=['# '+def.title,'',def.role,'','本檔為填寫紀錄；不因匯出自動核定、啟動下一段或發布。',''];
 for(const section of def.sections.filter(s=>!s.stages||s.stages.includes(draft.forms.submission.stage))){lines.push('## '+section.id+' '+section.title,'');for(const f of section.fields){if(f.type==='hidden')continue;const v=values[f.id];
  if(f.type==='table'){lines.push('### '+f.label,'','| '+f.columns.join(' | ')+' |','| '+f.columns.map(()=> '---').join(' | ')+' |');for(const row of v)lines.push('| '+row.map(safeCell).join(' | ')+' |');lines.push('');}
  else if(f.type==='acceptance'){lines.push('| ID | 檢查項目 | 預期 | 實際結果 | 證據／理由與修正 |','|---|---|---|---|---|');for(const c of checks)lines.push('| '+[c.id,c.title,c.expected,v[c.id].result,v[c.id].evidence].map(safeCell).join(' | ')+' |');lines.push('');}
  else if(f.type==='checklist'){checklist.forEach((x,i)=>lines.push('- ['+(v['item'+i]?'x':' ')+'] '+x));lines.push('');}
  else{lines.push('### '+f.label,'',String(v||'〔未填〕'),'');}
 }}
 return lines.join('\n');
}
function download(name,text,type){const url=URL.createObjectURL(new Blob([text],{type})),a=node('a');a.href=url;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);}
function choose(id,scroll=true){if(!defs[id])return;active=id;render();if(id==='submission')document.dispatchEvent(new CustomEvent('submission-stage',{detail:draft.forms.submission.stage.slice(0,1)}));try{history.replaceState(null,'','#form-'+id);}catch{}if(scroll)$('#forms').scrollIntoView({behavior:'auto',block:'start'});}
function route(){if(location.hash==='#forms'){draft.forms.submission.stage='A 規劃';choose('submission');return;}const m=location.hash.match(/^#form-(book|acceptance|checklist|submission|reply)(?:-([ABC]))?$/);if(m){if(m[1]==='submission'&&m[2])draft.forms.submission.stage={A:'A 規劃',B:'B UI',C:'C 完整網站'}[m[2]];choose(m[1]);}}
try{const stored=localStorage.getItem(KEY);draft=stored?normalize(JSON.parse(stored)):initial();if(stored)status('已還原此瀏覽器中的草稿。請核對專案與版本，再繼續填寫。');else status('尚未填寫；輸入後會嘗試自動暫存。');}
catch{draft=initial();status('無法讀取本機草稿；目前為空白表單。若有 JSON 備份可匯入還原。');}
for(const [id,def] of Object.entries(defs)){const option=node('option',def.title);option.value=id;$('#form-picker').append(option);}
$('#form-picker').addEventListener('change',e=>choose(e.target.value,false));
$('#save-forms').addEventListener('click',persist);
$('#export-form').addEventListener('click',async()=>{
 if(isPlan()){await PlanReview.exportReview();return;}
 persist();let filename=defs[active].filename;if(active==='reply')filename='審核回覆_'+draft.forms.reply.kind+'.md';download(filename,markdown(),'text/markdown;charset=utf-8');status('已準備 '+filename+' 下載。請將檔案放入專案 review，並交由相應負責人確認。');});
$('#backup-forms').addEventListener('click',()=>{persist();download('團隊表單備份.json',JSON.stringify(draft,null,2),'application/json');status('已準備 JSON 備份下載，包含五份表單；可交接或在本入口還原。');});
$('#import-forms').addEventListener('change',async e=>{const f=e.target.files[0];e.target.value='';if(!f)return;const token=++serial;try{if(f.size>5*1024*1024)throw Error('備份需小於 5 MB');const parsed=normalize(JSON.parse(await f.text()));if(token!==serial)return;if(!confirm('匯入將取代目前這五份表單的草稿。若有未備份資料，請先取消並下載備份。是否繼續？'))return;clearTimeout(saveTimer);draft=parsed;render();if(active==='submission')document.dispatchEvent(new CustomEvent('submission-stage',{detail:draft.forms.submission.stage.slice(0,1)}));persist();status('已匯入備份；請核對專案、版本與原審核證據。');}catch(error){status('匯入失敗：'+error.message+'。原本的草稿已保留。');}});
$('#new-forms').addEventListener('click',()=>{if(!confirm('要建立空白草稿嗎？目前五份表單將清空，請先下載 JSON 備份。'))return;serial++;clearTimeout(saveTimer);draft=initial();render();if(active==='submission')document.dispatchEvent(new CustomEvent('submission-stage',{detail:'A'}));persist();status('已建立空白草稿；先前下載的 JSON 備份仍可還原。');});
window.addEventListener('hashchange',route);
window.addEventListener('pagehide',()=>{clearTimeout(saveTimer);try{localStorage.setItem(KEY,JSON.stringify(draft));}catch{}});
render();route();
})();
