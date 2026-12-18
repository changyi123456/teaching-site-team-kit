/* Fillable, local-only working documents. No uploads or project approval side effects. */
(()=>{'use strict';
const D=JSON.parse(document.getElementById('forms-data').textContent),$=s=>document.querySelector(s),KEY='teaching-kit:operator-forms:v1';
const checks=D.acceptance,checklist=D.checklist,defs=D.definitions,planSchema=D.plan_summary;
const planFields=[...planSchema.fields,planSchema.pending_field],planContent=new Set(['project','version','owner','clarification_record',...planFields.map(f=>f.id)]);
let active='submission',draft,saveTimer,serial=0,planAction=0,planUndo=null;
const planKeys=['project','version','owner','clarification_record','import_source_json','import_filename',...planFields.map(f=>f.id),'team_confirmed','team_reviewer','team_date','team_content_hash'];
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
   else clean.forms[id][f.id]=text(v,(['clarification_record','import_source_json'].includes(f.id)||planFields.some(x=>x.id===f.id))?2*1024*1024:100000);
  }
 }
 if(!clean.forms.submission.clarification_record){clean.forms.submission.team_confirmed=false;clean.forms.submission.team_content_hash='';}
 if(clean.forms.submission.team_confirmed&&!/^[a-f0-9]{64}$/.test(clean.forms.submission.team_content_hash||''))clean.forms.submission.team_confirmed=false;
 clean.updated_at=typeof input.updated_at==='string'?input.updated_at:null;
 return clean;
}
const status=message=>{for(const selector of ['#form-status','#plan-import-status','#plan-review-status']){const el=$(selector);if(el)el.textContent=message;}};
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
  if(target==='submission'){
   planUndo=null;$('#undo-plan-clear').hidden=true;
   planAction++;
   if(planContent.has(f.id)){
    draft.forms.submission.team_confirmed=false;draft.forms.submission.team_content_hash='';
    const confirmation=$('#fill-submission-team_confirmed');if(confirmation)confirmation.checked=false;
   }
   if(f.id==='team_confirmed')draft.forms.submission.team_content_hash='';
   if(f.id==='stage'){render();document.dispatchEvent(new CustomEvent('submission-stage',{detail:el.value.slice(0,1)}));}
  }
  changed();if(target==='submission'){fitSummary();renderClarification();}});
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
 const def=defs[active],plan=isPlan();$('#form-picker').value=active;$('#form-role').textContent=def.role;$('#form-document-title').textContent=plan?planSchema.title:def.title;
 $('#plan-summary-tools').hidden=!plan;$('#form-choice').hidden=plan;$('#general-form-actions').hidden=plan;$('#general-backup-options').hidden=plan;$('#form-status').hidden=plan;$('#form-role').hidden=plan;$('#plan-clarification').hidden=!plan;renderClarification();
 $('#form-instructions').textContent=plan?'匯入 Cowork 摘要 → 核對內容 → 填核對人與日期 → 下載送審 JSON 交回 Cowork。缺資料可先保留草稿。':'選表單填寫，匯出 Markdown 放入專案 review/。';
 $('#undo-plan-clear').hidden=!planUndo;
 const container=$('#form-fields');container.replaceChildren();
 def.sections.filter(s=>!s.stages||s.stages.includes(draft.forms.submission.stage)).forEach((section,i)=>{const detail=node('details',undefined,'form-section');detail.open=active==='submission'||i===0||active==='acceptance'&&i===1;detail.append(node('summary',section.id+'　'+section.title));const fields=node('div',undefined,'form-fields');
  for(const f of section.fields){
   if(f.type==='hidden'||plan&&f.id==='stage')continue;
   if(f.type==='checkbox'){const label=node('label',undefined,'confirmation');label.append(fieldControl(f,draft.forms[active][f.id]),node('span',f.label));fields.append(label);}
   else if(f.type==='table')fields.append(table(f));
   else if(f.type==='acceptance')fields.append(acceptance());
   else if(f.type==='checklist')fields.append(checklistControl());
   else{const label=makeLabel(f.label,fieldControl(f,draft.forms[active][f.id]));if(f.help&&!plan)label.append(node('small',f.help));fields.append(label);}
  }
  if(plan&&section.id==='團隊核對'){const button=node('button','核對完成，下載送審 JSON','primary');button.id='export-plan-confirmed';button.type='button';button.addEventListener('click',exportPlanSummary);const note=node('p',undefined,'action-status');note.id='plan-review-status';fields.append(button,note);}
  detail.append(fields);container.append(detail);
 });
 if(plan){
  const old=defs.submission.sections.find(s=>s.id==='成果送審紀錄').fields.filter(f=>draft.forms.submission[f.id]);
  if(old.length){const detail=node('details',undefined,'form-section');detail.append(node('summary','舊版紀錄（保留供參考）'));const p=node('div',undefined,'form-fields');for(const f of old)p.append(node('h4',f.label),node('p',draft.forms.submission[f.id]));detail.append(p);container.append(detail);}
 }
 $('#export-form').textContent=plan?'核對完成，下載送審 JSON':'匯出這份表單 Markdown';
 requestAnimationFrame(fitSummary);
}
function currentPlanDraft(){
 const v=draft.forms.submission;let record=null;
 try{record=JSON.parse(v.clarification_record||'null');}catch{}
 const result={schema_version:planSchema.schema_version,kind:planSchema.kind,project:v.project,version:v.version,owner:v.owner,clarification:PlanClarification.adapt(record),summary:Object.fromEntries(planFields.map(f=>[f.id,v[f.id]||'']))};
 const issues=PlanClarification.inspect(result.clarification,result.project,result.version).issues;
 for(const [key,label] of [['project','專案名稱'],['version','提交版本'],['owner','整合製作者']])if(!result[key]?.trim()||/^(?:〔填寫〕|待填|TODO|待補(?:[：:]|$))/.test(result[key].trim()))issues.push(label+'待補');
 for(const f of planFields)if(!result.summary[f.id].trim())issues.push(f.title+'待補');
 result.team_review={status:'pending',reviewer:'',reviewed_at:'',content_sha256:''};
 return {data:result,issues};
}
function renderClarification(){
 if(!isPlan())return;
 const v=draft.forms.submission,{data,issues}=currentPlanDraft(),r=data.clarification;
 const hasDraft=!!(v.project||v.version||v.owner||v.clarification_record||planFields.some(f=>v[f.id]&&v[f.id]!=='無'));
 $('#clear-plan-summary').disabled=!hasDraft;$('#plan-export-draft').disabled=!hasDraft;$('#plan-clarification').hidden=!hasDraft;
 if(!hasDraft){$('#plan-import-meta').textContent='';$('#plan-draft-issues').textContent='';$('#plan-clarification-record').textContent='';return;}
 $('#plan-import-meta').textContent=v.import_filename?'目前檔案：'+v.import_filename+' ｜ '+(v.project||'專案待補')+' ｜ '+(v.version||'版本待補'):'';
 $('#plan-draft-issues').textContent=issues.length?'草稿／待補：'+issues.join('；')+'。可先核對及下載草稿；資料補齊後再正式送審。':'釐清與摘要欄位齊備；請核對原文及團隊核對資料。';
 $('#plan-clarification-title').textContent=issues.length?'已保留匯入的釐清紀錄（草稿／待補）':'已附 grill me 使用者確認：'+r.confirmed_by+'／'+r.confirmed_at+'（請核對原文）';
 $('#plan-clarification-record').textContent=PlanClarification.draftLines(r).join('\n');
}
function fitSummary(){if(!isPlan())return;for(const f of planFields){const el=$('#fill-submission-'+f.id);if(el){el.style.height='auto';el.style.height=Math.min(600,Math.max(130,el.scrollHeight+2))+'px';}}}
window.addEventListener('resize',fitSummary);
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
const planClean=v=>{if(typeof v!=='string')throw Error('摘要欄位必須是文字。');return v.replace(/\r\n?/g,'\n').trim();};
function planPayload(raw){
 if(raw&&raw.forms)throw Error('這是全部表單備份，不是 A階段整合摘要.json；請使用「還原全部表單備份」。');
 if(!raw||raw.schema_version!==planSchema.schema_version||raw.kind!==planSchema.kind)throw Error('請提供新版 A 摘要 JSON；舊摘要須先完成 grill me 逐題釐清與使用者確認，不會自動補成已確認。全部表單備份請用「還原備份」。');
 const data={schema_version:planSchema.schema_version,kind:planSchema.kind};
 for(const k of ['project','version','owner']){data[k]=planClean(raw[k]??'');if(!data[k]||['〔填寫〕','待填','TODO'].includes(data[k])||k==='owner'&&/^待補(?:[：:]|$)/.test(data[k]))throw Error('請提供真實教材名稱、提交版本與整合製作者，不得猜填。');}
 data.clarification=PlanClarification.validate(raw.clarification,data.project,data.version);
 if(!raw.summary||typeof raw.summary!=='object')throw Error('缺少五項整合摘要。');
 data.summary={};for(const f of planFields){let value=planClean(raw.summary[f.id]??'');if(!value||['〔填寫〕','待填','TODO'].includes(value))throw Error('請摘錄原文並附定位；缺少寫待補，不自行補寫：「'+f.title+'」。');data.summary[f.id]=value;}
 return data;
}
async function planHash(data){
 if(!globalThis.crypto?.subtle)throw Error('此瀏覽器無法產生送審指紋；請改用 HTTPS 工作台或支援的離線瀏覽器。');
 return Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(JSON.stringify(data))))).map(b=>b.toString(16).padStart(2,'0')).join('');
}
function planDate(value){if(!/^\d{4}-\d{2}-\d{2}$/.test(value))return false;const d=new Date(value+'T00:00:00Z');return !Number.isNaN(d.getTime())&&d.toISOString().slice(0,10)===value;}
async function planData(requireTeam){
 const v=draft.forms.submission,token=planAction;
 const data=planPayload({schema_version:planSchema.schema_version,kind:planSchema.kind,project:v.project,version:v.version,owner:v.owner,clarification:JSON.parse(v.clarification_record||'null'),summary:Object.fromEntries(planFields.map(f=>[f.id,v[f.id]]))});
 data.team_review={status:'pending',reviewer:'',reviewed_at:'',content_sha256:''};
 if(requireTeam&&!v.team_confirmed)throw Error('請先核對五項內容，填核對人與日期，並勾選團隊核對確認。');
 if(v.team_confirmed){
  const reviewer=planClean(v.team_reviewer||''),when=v.team_date||'';
  if(!reviewer||!planDate(when))throw Error('請填團隊核對人與有效核對日期。');
  const hash=await planHash(planPayload(data));if(token!==planAction)throw Error('摘要剛有變更，請核對目前內容後再下載。');
  if(v.team_content_hash&&v.team_content_hash!==hash){v.team_confirmed=false;v.team_content_hash='';const checkbox=$('#fill-submission-team_confirmed');if(checkbox)checkbox.checked=false;persist();throw Error('摘要與儲存的核對紀錄不符，請重新核對並勾選確認。');}
  data.team_review={status:'checked',reviewer,reviewed_at:when,content_sha256:hash};v.team_content_hash=hash;
 }
 return data;
}
function planMarkdown(data){
 const r=data.team_review,lines=['# '+planSchema.title,'','教材／專案：'+data.project,'提交版本：'+data.version,'整合製作者：'+data.owner,'','本摘要說明整合後的教學與網站規劃；A 階段功能為預計需求。',''];
 lines.push(...PlanClarification.lines(data.clarification));
 planFields.forEach((f,i)=>lines.push('## '+(i+1)+'. '+f.title,'',data.summary[f.id],''));
 lines.push('## 團隊核對','','核對狀態：'+(r.status==='checked'?'已核對，可送審':'待團隊核對'),'核對人／日期：'+(r.status==='checked'?r.reviewer+'／'+r.reviewed_at:'尚未核對'),'','團隊核對僅確認整合摘要，正式規劃核定仍由審核者回覆；不自動啟動 B。','');return lines.join('\n');
}
function draftImport(raw){
 if(raw&&raw.forms)throw Error('這是全部表單備份，請使用「還原全部表單備份」。');
 if(!raw||raw.kind!==planSchema.kind||raw.schema_version!==planSchema.schema_version)throw Error('這不是新版 A 摘要；請由 Cowork 按 A 產出格式交付 schema_version 2 的成果。');
 if(!raw.summary||typeof raw.summary!=='object'||Array.isArray(raw.summary))throw Error('缺少 summary 摘要欄位。');
 const data={schema_version:planSchema.schema_version,kind:planSchema.kind};
 for(const k of ['project','version','owner'])data[k]=planClean(raw[k]??'');
 data.summary={};for(const f of planFields){const value=raw.summary[f.id]??'';if(typeof value!=='string')throw Error('摘要欄位必須是文字：'+f.title);data.summary[f.id]=value;}
 if(/^(?:〔填寫〕|待填|TODO|待補(?:[：:]|$))/.test(data.owner))data.owner='';
 if(!planFields.some(f=>data.summary[f.id])&&!raw.clarification?.questions?.some(q=>q.question||q.answer||q.answer_quote))throw Error('這份是空白格式，尚無實際摘要或問答；請先交 Cowork 填妥。');
 data.clarification=PlanClarification.adapt(raw.clarification||null);
 return data;
}
$('#import-plan-summary').addEventListener('change',async e=>{
 const file=e.target.files[0];e.target.value='';if(!file)return;const token=++planAction;
 status('正在讀取：'+file.name+'…');
 try{
  if(file.size>2*1024*1024)throw Error('摘要 JSON 需小於 2 MB。');
  const source=(await file.text()).replace(/^\uFEFF/,''),raw=JSON.parse(source),data=draftImport(raw),review=raw.team_review||{};
  let checked=false,reviewIssue='';
  if(review.status==='checked'){
   try{checked=!!planClean(review.reviewer||'')&&planDate(review.reviewed_at||'')&&review.content_sha256===await planHash(planPayload(data));}catch{}
   if(!checked)reviewIssue='原核對紀錄不完整或指紋不符，已改為待團隊核對。';
  }
  if(token!==planAction)return;
  const target=draft.forms.submission;
  if(planFields.some(f=>target[f.id]&&target[f.id]!=='無')&&!confirm('要以「'+file.name+'」（'+(data.project||'專案待補')+'／'+(data.version||'版本待補')+'）取代目前 A 摘要嗎？其他表單保留。')){status('已取消匯入，原 A 摘要保留。');return;}
  Object.assign(target,{project:data.project,version:data.version,owner:data.owner,stage:'A 規劃'},data.summary,
   {clarification_record:JSON.stringify(data.clarification),import_source_json:raw.draft===true&&raw.import_source?JSON.stringify(raw.import_source):source,import_filename:file.name,team_confirmed:checked,team_reviewer:checked?review.reviewer:'',team_date:checked?review.reviewed_at:'',team_content_hash:checked?review.content_sha256:''});
  planUndo=null;choose('submission',false);persist();
  const {issues}=currentPlanDraft();status('已匯入「'+file.name+'」。'+(issues.length?'目前為草稿；缺漏已列在下方，可先核對及下載草稿。':'請核對內容，填團隊核對人與日期，再下載送審 JSON。')+reviewIssue);
 }catch(error){status('摘要匯入失敗：'+error.message+' 原 A 摘要保留。');}
});
$('#clear-plan-summary').addEventListener('click',()=>{
 const target=draft.forms.submission;planUndo=Object.fromEntries(planKeys.map(k=>[k,target[k]]));planAction++;
 for(const k of planKeys)target[k]=k==='team_confirmed'?false:'';
 target.stage='A 規劃';render();persist();status('已清除目前 A 摘要與核對紀錄；其他表單保留。可按「復原剛才清除」恢復。');
});
$('#undo-plan-clear').addEventListener('click',()=>{
 if(!planUndo)return;planAction++;Object.assign(draft.forms.submission,planUndo);planUndo=null;render();persist();status('已復原剛才清除的 A 摘要；其他表單保留。');
});
$('#plan-export-draft').addEventListener('click',()=>{
 const {data,issues}=currentPlanDraft();data.draft=true;data.validation_issues=issues;
 // Keep the exact imported record alongside editable canonical fields in a draft.
 if(draft.forms.submission.import_source_json){try{data.import_source=JSON.parse(draft.forms.submission.import_source_json);}catch{data.import_source_text=draft.forms.submission.import_source_json;}}
 download('A階段整合摘要_草稿.json',JSON.stringify(data,null,2)+'\n','application/json');status('已下載 A 摘要草稿；姓名及缺漏保留，團隊核對狀態為待核對。');
});
try{const stored=localStorage.getItem(KEY);draft=stored?normalize(JSON.parse(stored)):initial();if(stored)status('已還原此瀏覽器中的草稿。請核對專案與版本，再繼續填寫。');else status('尚未填寫；輸入後會嘗試自動暫存。');}
catch{draft=initial();status('無法讀取本機草稿；目前為空白表單。若有 JSON 備份可匯入還原。');}
for(const [id,def] of Object.entries(defs)){const option=node('option',def.title);option.value=id;$('#form-picker').append(option);}
$('#form-picker').addEventListener('change',e=>choose(e.target.value,false));
$('#save-forms').addEventListener('click',persist);
async function exportPlanSummary(){try{const data=await planData(true);persist();download(planSchema.filename,JSON.stringify(data,null,2)+'\n','application/json');status('已準備核對後的 A階段整合摘要.json；請交回 Cowork，存入 work/規劃成果，再產生規劃摘要與送審包。');}catch(e){status(e.message);}}
$('#export-form').addEventListener('click',async()=>{
 if(isPlan()){await exportPlanSummary();return;}
 persist();let filename=defs[active].filename;if(active==='reply')filename='審核回覆_'+draft.forms.reply.kind+'.md';download(filename,markdown(),'text/markdown;charset=utf-8');status('已準備 '+filename+' 下載。請將檔案放入專案 review，並交由相應負責人確認。');});
$('#backup-forms').addEventListener('click',()=>{persist();download('團隊表單備份.json',JSON.stringify(draft,null,2),'application/json');status('已準備 JSON 備份下載，包含五份表單；可交接或在本入口還原。');});
$('#import-forms').addEventListener('change',async e=>{const f=e.target.files[0];e.target.value='';if(!f)return;const token=++serial;try{if(f.size>5*1024*1024)throw Error('備份需小於 5 MB');const parsed=normalize(JSON.parse(await f.text()));if(token!==serial)return;if(!confirm('匯入將取代目前這五份表單的草稿。若有未備份資料，請先取消並下載備份。是否繼續？'))return;planAction++;clearTimeout(saveTimer);draft=parsed;render();if(active==='submission')document.dispatchEvent(new CustomEvent('submission-stage',{detail:draft.forms.submission.stage.slice(0,1)}));persist();status('已匯入備份；請核對專案、版本與原審核證據。');}catch(error){status('匯入失敗：'+error.message+'。原本的草稿已保留。');}});
$('#new-forms').addEventListener('click',()=>{if(!confirm('要建立空白草稿嗎？目前五份表單將清空，請先下載 JSON 備份。'))return;serial++;planAction++;clearTimeout(saveTimer);draft=initial();render();if(active==='submission')document.dispatchEvent(new CustomEvent('submission-stage',{detail:'A'}));persist();status('已建立空白草稿；先前下載的 JSON 備份仍可還原。');});
window.addEventListener('hashchange',route);
window.addEventListener('pagehide',()=>{clearTimeout(saveTimer);try{localStorage.setItem(KEY,JSON.stringify(draft));}catch{}});
render();route();
})();
