/* A summary viewer only. It never edits, confirms, stores or exports project data. */
(()=>{'use strict';
const C=PlanContract,$=s=>document.querySelector(s);
let current=null,sequence=0;
const status=t=>{$('#plan-import-status').textContent=t;};
function render(){
 const data=current?.data;$('#plan-review-content').hidden=!data;
 $('#clear-plan-summary').hidden=!data;
 $('#plan-import-meta').textContent=data?current.filename+' ｜ '+data.project+' ｜ '+data.version+' ｜ 整合製作者：'+data.owner:'';
 const list=$('#plan-summary-content');list.replaceChildren();
 if(!data)return;
 $('#plan-clarification-record').textContent=PlanClarification.lines(data.clarification).join('\n');
 for(const [i,f] of C.fields.entries()){
  const section=document.createElement('section'),h=document.createElement('h3'),p=document.createElement('div');
  h.textContent=(i+1)+'. '+f.title;p.textContent=data.summary[f.id];p.className='plan-source-text';section.append(h);
  if(f.id===C.schema.pending_field.id){const hint=document.createElement('p');hint.className='small';hint.textContent=f.help;section.append(hint);}
  section.append(p);list.append(section);
 }
}
$('#import-plan-summary').addEventListener('change',async e=>{
 const file=e.target.files[0];e.target.value='';if(!file)return;const token=++sequence;
 current=null;render();status('檢查格式中…');
 try{
  if(file.size>2*1024*1024)throw Error('檔案需小於 2 MB');
  const data=await C.normalize(JSON.parse((await file.text()).replace(/^\uFEFF/,'')));if(token!==sequence)return;
  current={filename:file.name,data};render();status('已載入摘要供查看。格式符合不代表內容已通過審核。');
 }catch(error){if(token===sequence)status('無法查看：'+error.message.replace(/[。\s]+$/,'')+'。請使用本次 A 產出的完整 JSON。');}
});
$('#clear-plan-summary').addEventListener('click',()=>{sequence++;current=null;render();status('已清除查看內容，可重新選取 JSON。');});
globalThis.PlanReview={show:render};
render();
})();
