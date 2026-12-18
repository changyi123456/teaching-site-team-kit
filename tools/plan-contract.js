/* A input/output is defined solely by the packaged schema, with no field aliases. */
(()=>{'use strict';
const schema=JSON.parse(document.getElementById('forms-data').textContent).plan_summary;
const fields=[...schema.fields,schema.pending_field];
const clean=(v,path)=>{if(typeof v!=='string')throw Error(path+' 必須是文字');return v.replace(/\r\n?/g,'\n').trim();};
function payload(raw){
 if(!raw||typeof raw!=='object'||Array.isArray(raw)||raw.schema_version!==schema.schema_version||raw.kind!==schema.kind)throw Error('請使用最新封裝包 A 產出的 schema_version '+schema.schema_version+' JSON');
 const data={schema_version:schema.schema_version,kind:schema.kind};
 for(const k of ['project','version','owner']){data[k]=clean(raw[k]??'',k);if(!data[k]||['〔填寫〕','待填','TODO'].includes(data[k])||k==='owner'&&data[k].startsWith('待補：')||k==='owner'&&data[k].startsWith('待補:'))throw Error('缺少有效欄位：'+k);}
 data.clarification=PlanClarification.validate(raw.clarification,data.project,data.version);
 if(!raw.summary||typeof raw.summary!=='object'||Array.isArray(raw.summary))throw Error('缺少 summary');
 data.summary={};for(const f of fields){data.summary[f.id]=clean(raw.summary[f.id]??'','summary.'+f.id);if(!data.summary[f.id]||['〔填寫〕','待填','TODO'].includes(data.summary[f.id]))throw Error('缺少有效欄位：summary.'+f.id);}
 return data;
}
async function hash(raw){
 if(!globalThis.crypto?.subtle)throw Error('請使用 HTTPS 或本機預覽頁面');
 return Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(JSON.stringify(payload(raw)))))).map(b=>b.toString(16).padStart(2,'0')).join('');
}
function validDate(v){if(typeof v!=='string'||!/^\d{4}-\d{2}-\d{2}$/.test(v))return false;const d=new Date(v+'T00:00:00Z');return !Number.isNaN(d.getTime())&&d.toISOString().slice(0,10)===v;}
async function normalize(raw){
 const data=payload(raw),r=raw.team_review??{};
 if(!r||typeof r!=='object'||Array.isArray(r)||!['pending','checked'].includes(r.status??'pending'))throw Error('team_review.status 必須是 pending 或 checked');
 data.team_review={status:'pending',reviewer:'',reviewed_at:'',content_sha256:''};
 if(r.status==='checked'){
  const who=clean(r.reviewer??'','team_review.reviewer'),when=clean(r.reviewed_at??'','team_review.reviewed_at');
  if(!who||!validDate(when))throw Error('已核對 JSON 缺少核對人或有效日期');
  if(r.content_sha256!==await hash(data))throw Error('內容與核對指紋不符，請重新核對正確版本');
  data.team_review={status:'checked',reviewer:who,reviewed_at:when,content_sha256:r.content_sha256};
 }
 return data;
}
globalThis.PlanContract={schema,fields,payload,normalize,hash,validDate};
})();
