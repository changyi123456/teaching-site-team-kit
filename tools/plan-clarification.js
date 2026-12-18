/* Shared browser contract for the mandatory A-stage grill me record. */
(()=>{'use strict';
const template=JSON.parse(document.getElementById('forms-data').textContent).plan_summary.output_template.clarification;
const questionFields=Object.keys(template.questions[0]);
const confirmationFields=Object.keys(template).filter(k=>!['skill','status','project','version','questions'].includes(k));
const clean=v=>{if(typeof v!=='string')throw Error('grill me 紀錄須為文字。');return v.replace(/\r\n?/g,'\n').trim();};
// Draft imports accept known field-name variants without inventing missing data.
function adapt(raw){
 if(!raw||typeof raw!=='object'||Array.isArray(raw))return raw;
 const r=JSON.parse(JSON.stringify(raw));
 if(!r.confirmation_quote&&typeof r.confirmation_text==='string')r.confirmation_quote=r.confirmation_text;
 if(Array.isArray(r.questions))r.questions=r.questions.map(q=>{
  if(!q||typeof q!=='object'||Array.isArray(q))return q;
  return {...q,...(!q.source_refs&&typeof q.source_location==='string'?{source_refs:q.source_location}:{}),...(!q.answer_quote&&typeof q.answer==='string'?{answer_quote:q.answer}:{})};
 });
 return r;
}
const present=v=>typeof v==='string'&&!!v.trim()&&!['〔填寫〕','待填','TODO'].includes(v.trim());
function inspect(raw,project,version){
 const r=adapt(raw),issues=[];
 if(!r||typeof r!=='object'||Array.isArray(r))return {record:null,issues:['grill me 逐題釐清與確認紀錄待補']};
 if(r.skill!=='grill-and-plan-zh-tw')issues.push('grill me Skill 依據待補');
 if(r.status!=='confirmed')issues.push('grill me 使用者確認待完成');
 for(const [key,label,expected] of [['project','釐清紀錄專案',project],['version','釐清紀錄版本',version]]){
  if(!present(r[key]))issues.push(label+'待補');else if(r[key]!==expected)issues.push(label+'與本次摘要不符');
 }
 if(!Array.isArray(r.questions)||r.questions.length<1||r.questions.length>100)issues.push('逐題問答需有 1–100 題');
 else{
  const seen=new Set(),labels={id:'編號',question:'問題',source_refs:'來源定位',answer_quote:'回答原文',answer_evidence:'回答證據'};
  r.questions.forEach((q,i)=>{
   for(const key of questionFields)if(!present(q?.[key]))issues.push('問答 '+(i+1)+' 的'+labels[key]+'待補');
   if(present(q?.id)){if(seen.has(q.id))issues.push('問答編號重複：'+q.id);seen.add(q.id);}
   for(const [key,alias] of [['source_refs','source_location'],['answer_quote','answer']])if(present(q?.[key])&&present(q?.[alias])&&q[key]!==q[alias])issues.push('問答 '+(i+1)+' 的 '+key+' 與 '+alias+' 內容不同，請核對原文');
  });
 }
 const names={confirmed_by:'grill me 確認人',confirmed_at:'grill me 確認日期',confirmation_quote:'使用者確認原文',confirmation_evidence:'確認證據位置'};
 for(const key of confirmationFields)if(!present(r[key]))issues.push((names[key]||key)+'待補');
 if(present(r.confirmed_at)){const d=new Date(r.confirmed_at+'T00:00:00Z');if(!/^\d{4}-\d{2}-\d{2}$/.test(r.confirmed_at)||Number.isNaN(d.getTime())||d.toISOString().slice(0,10)!==r.confirmed_at)issues.push('grill me 確認日期須為 YYYY-MM-DD');}
 if(present(r.confirmation_quote)&&present(r.confirmation_text)&&r.confirmation_quote!==r.confirmation_text)issues.push('兩個確認原文欄位內容不同，請核對原文');
 return {record:r,issues};
}
function draftLines(raw){
 const r=adapt(raw),show=v=>present(v)?v:'〔待補〕';
 if(!r)return ['grill me 逐題釐清與確認紀錄：〔待補〕'];
 const out=['## grill me 逐題釐清與使用者確認','','確認人／日期：'+show(r.confirmed_by)+'／'+show(r.confirmed_at),'確認原文：'+show(r.confirmation_quote),'確認證據：'+show(r.confirmation_evidence),''];
 if(present(r.record_file))out.push('原始紀錄檔：'+r.record_file,'');
 if(Array.isArray(r.questions))for(const [i,q] of r.questions.entries())out.push('### '+show(q?.id||String(i+1)),'',...(present(q?.topic)?['主題：'+q.topic]:[]),'問題：'+show(q?.question),'來源：'+show(q?.source_refs),'回答原文：'+show(q?.answer_quote),'回答證據：'+show(q?.answer_evidence),'');
 return out;
}
function validate(raw,project,version){
 const inspection=inspect(raw,project,version);if(inspection.issues.length)throw Error(inspection.issues.join('；'));raw=inspection.record;
 if(!raw||raw.skill!=='grill-and-plan-zh-tw'||raw.status!=='confirmed')throw Error('先用 grill me 逐題釐清並取得使用者確認，才能整併五項摘要；不得代填確認。');
 const r={skill:'grill-and-plan-zh-tw',status:'confirmed'};
 for(const [key,expected] of [['project',project],['version',version]]){r[key]=clean(raw[key]??'');if(r[key]!==expected)throw Error('grill me 釐清紀錄與本次專案／版本不符，請重新核對確認。');}
 if(!Array.isArray(raw.questions)||raw.questions.length<1||raw.questions.length>100)throw Error('grill me 必須附至少一題逐題問答，不能只列 Skill 名稱或已完成。');
 const seen=new Set();r.questions=raw.questions.map(item=>{
  if(!item||typeof item!=='object')throw Error('grill me 問答格式不正確。');
  const q={};for(const key of questionFields){q[key]=clean(item[key]??'');if(!q[key]||['〔填寫〕','待填','TODO'].includes(q[key]))throw Error('A 產出欄位缺少 clarification.questions[].'+key+'；請依 A 產出空白格式整理真實紀錄，不補造回答。');}
  if(seen.has(q.id))throw Error('grill me 問答編號重複。');seen.add(q.id);return q;
 });
 for(const key of confirmationFields){r[key]=clean(raw[key]??'');if(!r[key]||['〔填寫〕','待填','TODO'].includes(r[key]))throw Error('A 產出欄位缺少 clarification.'+key+'；請依真實確認紀錄整理，不得代填。');}
 const d=new Date(r.confirmed_at+'T00:00:00Z');if(!/^\d{4}-\d{2}-\d{2}$/.test(r.confirmed_at)||Number.isNaN(d.getTime())||d.toISOString().slice(0,10)!==r.confirmed_at)throw Error('grill me 確認日期須為 YYYY-MM-DD。');
 return r;
}
function lines(r){
 const out=['## grill me 逐題釐清與使用者確認','','確認人／日期：'+r.confirmed_by+'／'+r.confirmed_at,'確認原文：'+r.confirmation_quote,'確認證據：'+r.confirmation_evidence,''];
 for(const q of r.questions)out.push('### '+q.id,'','問題：'+q.question,'來源：'+q.source_refs,'回答原文：'+q.answer_quote,'回答證據：'+q.answer_evidence,'');
 out.push('此紀錄是摘要整併的前置確認，不代替團隊核對或正式規劃審核。','');return out;
}
globalThis.PlanClarification={validate,lines,adapt,inspect,draftLines};
})();
