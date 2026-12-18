/* Three steps: import the packaged A format, review, export the same format. */
(()=>{'use strict';
const D=JSON.parse(document.getElementById('forms-data').textContent),C=PlanContract,$=s=>document.querySelector(s);
const KEY='teaching-kit:plan-review:'+D.plan_contract_sha256;
let current=null,undo=null,sequence=0,loading=false;
const clone=v=>v?JSON.parse(JSON.stringify(v)):null;
const status=t=>{$('#plan-import-status').textContent=t;};
function save(){try{localStorage.setItem(KEY,JSON.stringify(current));}catch{status('瀏覽器無法暫存，請保留原始 JSON。');}}
function canExport(){return !!current&&!!$('#plan-reviewer').value.trim()&&C.validDate($('#plan-review-date').value)&&$('#plan-reviewed').checked;}
function render(){
 const data=current?.data;$('#plan-review-content').hidden=!data;$('#plan-review-confirm').hidden=!data;
 $('#clear-plan-summary').hidden=!data;$('#undo-plan-clear').hidden=!undo;
 $('#plan-import-meta').textContent=data?current.filename+' ｜ '+data.project+' ｜ '+data.version+' ｜ 整合製作者：'+data.owner:'';
 const list=$('#plan-summary-content');list.replaceChildren();
 if(data){
  $('#plan-clarification-record').textContent=PlanClarification.lines(data.clarification).join('\n');
  for(const [i,f] of C.fields.entries()){const section=document.createElement('section'),h=document.createElement('h3'),p=document.createElement('div');h.textContent=(i+1)+'. '+f.title;p.textContent=data.summary[f.id];p.className='plan-source-text';section.append(h,p);list.append(section);}
  $('#plan-reviewer').value=current.reviewer;$('#plan-review-date').value=current.date;$('#plan-reviewed').checked=current.checked;
 }
 $('#export-plan-confirmed').disabled=!canExport();
}
async function load(){
 if(loading)return;loading=true;
 try{const stored=JSON.parse(localStorage.getItem(KEY)||'null');if(stored){const data=await C.normalize(stored.data);const checked=stored.checked===true&&C.validDate(stored.date)&&!!stored.reviewer?.trim()&&stored.review_hash===await C.hash(data);current={filename:String(stored.filename||C.schema.filename),data,reviewer:typeof stored.reviewer==='string'?stored.reviewer:'',date:typeof stored.date==='string'?stored.date:'',checked,review_hash:checked?stored.review_hash:''};status('已還原本次規格的核對資料。');}}
 catch{status('儲存資料不符合目前封裝包規格，請重新匯入。');}
 render();
}
$('#import-plan-summary').addEventListener('change',async e=>{
 const file=e.target.files[0];e.target.value='';if(!file)return;const token=++sequence;status('檢查格式中…');
 try{
  if(file.size>2*1024*1024)throw Error('檔案需小於 2 MB');
  const data=await C.normalize(JSON.parse((await file.text()).replace(/^\uFEFF/,'')));if(token!==sequence)return;
  undo=clone(current);const r=data.team_review;current={filename:file.name,data,reviewer:r.reviewer,date:r.reviewed_at,checked:r.status==='checked',review_hash:r.content_sha256};
  render();save();status('匯入成功。請核對內容，再完成下方團隊確認。');
 }catch(error){if(token===sequence)status('匯入失敗：'+error.message.replace(/[。\s]+$/,'')+'。原資料保留。');}
});
$('#clear-plan-summary').addEventListener('click',()=>{sequence++;undo=clone(current);current=null;render();save();status('已清除本次 A 摘要，可按復原恢復。');$('#undo-plan-clear').focus();});
$('#undo-plan-clear').addEventListener('click',()=>{if(!undo)return;sequence++;current=undo;undo=null;render();save();status('已復原上一步資料。');});
for(const id of ['plan-reviewer','plan-review-date'])$('#'+id).addEventListener('input',()=>{if(!current)return;sequence++;current.reviewer=$('#plan-reviewer').value;current.date=$('#plan-review-date').value;current.checked=false;current.review_hash='';$('#plan-reviewed').checked=false;$('#export-plan-confirmed').disabled=!canExport();save();});
$('#plan-reviewed').addEventListener('change',async()=>{
 if(!current)return;const token=++sequence;current.checked=$('#plan-reviewed').checked;current.review_hash='';
 if(current.checked)current.review_hash=await C.hash(current.data);if(token!==sequence)return;
 $('#export-plan-confirmed').disabled=!canExport();save();
});
async function exportReview(){
 if(!canExport()){status('請先填核對人、日期，並勾選內容確認。');return;}
 const token=sequence;
 try{
  const data=C.payload(current.data);data.team_review={status:'checked',reviewer:current.reviewer.trim(),reviewed_at:current.date,content_sha256:await C.hash(data)};
  if(token!==sequence)return;
  await C.normalize(data);
  const url=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)+'\n'],{type:'application/json'})),a=document.createElement('a');a.href=url;a.download=C.schema.filename;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);
  status('已下載核對後 JSON。交回 Cowork 產生審核封包。');
 }catch(error){status(error.message);}
}
$('#export-plan-confirmed').addEventListener('click',exportReview);
globalThis.PlanReview={show:()=>{render();load();},exportReview};
PlanReview.show();
})();
