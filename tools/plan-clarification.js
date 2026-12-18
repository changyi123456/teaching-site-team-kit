/* Shared browser contract for the mandatory A-stage grill me record. */
(()=>{'use strict';
const template=JSON.parse(document.getElementById('forms-data').textContent).plan_summary.output_template.clarification;
const questionFields=Object.keys(template.questions[0]);
const confirmationFields=Object.keys(template).filter(k=>!['skill','status','project','version','questions'].includes(k));
const clean=v=>{if(typeof v!=='string')throw Error('grill me 紀錄須為文字。');return v.replace(/\r\n?/g,'\n').trim();};
function validate(raw,project,version){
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
globalThis.PlanClarification={validate,lines};
})();
