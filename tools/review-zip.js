/* Read the current package ZIP locally. Imported HTML is data, never executed. */
(()=>{'use strict';
const utf8=new TextDecoder('utf-8',{fatal:true}),hex=b=>Array.from(new Uint8Array(b)).map(v=>v.toString(16).padStart(2,'0')).join('');
async function sha(data){return hex(await crypto.subtle.digest('SHA-256',data));}
const text=b=>utf8.decode(b),safe=n=>typeof n==='string'&&n&&!n.startsWith('/')&&!n.includes('\\')&&!n.split('/').some(x=>x==='..'||x==='.')&&!n.includes(':');
const limits=JSON.parse(document.getElementById('forms-data').textContent).review_zip_limits;
async function unzip(file){
 if(file.size>limits.zip_bytes)throw Error('ZIP 超過 160 MB');
 const bytes=new Uint8Array(await file.arrayBuffer()),v=new DataView(bytes.buffer);let end=-1;
 for(let p=bytes.length-22;p>=Math.max(0,bytes.length-65557);p--)if(v.getUint32(p,true)===0x06054b50&&p+22+v.getUint16(p+20,true)===bytes.length){end=p;break;}
 if(end<0||v.getUint16(end+4,true)||v.getUint16(end+6,true))throw Error('不是支援的單一 ZIP');
 const count=v.getUint16(end+10,true),limit=limits.total_bytes;let p=v.getUint32(end+16,true),total=0;const files=new Map();
 if(!count||count>limits.file_count)throw Error('ZIP 檔案數不符合規格');
 for(let i=0;i<count;i++){
  if(p+46>bytes.length||v.getUint32(p,true)!==0x02014b50)throw Error('ZIP 目錄損壞');
  const flags=v.getUint16(p+8,true),method=v.getUint16(p+10,true),crc=v.getUint32(p+16,true),size=v.getUint32(p+20,true),plain=v.getUint32(p+24,true),nl=v.getUint16(p+28,true),extra=v.getUint16(p+30,true),comment=v.getUint16(p+32,true),offset=v.getUint32(p+42,true);
  const name=text(bytes.slice(p+46,p+46+nl));p+=46+nl+extra+comment;
  if(name.endsWith('/'))continue;
  if(!safe(name)||files.has(name)||flags&1||![0,8].includes(method)||plain>limits.entry_bytes||(total+=plain)>limit)throw Error('ZIP 路徑、壓縮方式或大小不符合規格');
  if(offset+30>bytes.length||v.getUint32(offset,true)!==0x04034b50)throw Error('ZIP 檔頭損壞');
  const start=offset+30+v.getUint16(offset+26,true)+v.getUint16(offset+28,true);if(start+size>bytes.length)throw Error('ZIP 資料不足');
  let out=bytes.slice(start,start+size);
  if(method===8){
   // ZIP raw deflate is wrapped as gzip using the central CRC and original size.
   const trailer=new Uint8Array(8),tv=new DataView(trailer.buffer);tv.setUint32(0,crc,true);tv.setUint32(4,plain,true);
   const stream=new Blob([new Uint8Array([31,139,8,0,0,0,0,0,0,3]),out,trailer]).stream().pipeThrough(new DecompressionStream('gzip')).getReader();let length=0;const chunks=[];
   for(;;){const r=await stream.read();if(r.done)break;length+=r.value.length;if(length>plain){await stream.cancel();throw Error('ZIP 解壓大小不一致');}chunks.push(r.value);}
   out=new Uint8Array(length);let at=0;for(const c of chunks){out.set(c,at);at+=c.length;}
  }
  if(out.length!==plain)throw Error('ZIP 解壓大小不一致');files.set(name,out);
 }
 return files;
}
async function review(file){
 const files=await unzip(file),get=n=>{if(!files.has(n))throw Error('缺少 '+n);return files.get(n);},json=n=>JSON.parse(text(get(n)));
 const integrity=json('完整性清單.json');if(integrity.schema_version!==1||!Array.isArray(integrity.files))throw Error('審核包規格不符');
 const listed=new Set();for(const r of integrity.files){if(!safe(r.path)||listed.has(r.path)||!/^[a-f0-9]{64}$/.test(r.sha256)||await sha(get(r.path))!==r.sha256)throw Error('審核包校驗失敗：'+r.path);listed.add(r.path);}
 if(listed.size!==files.size-1||!listed.has('送審資訊.json')||!listed.has('開始審查.html'))throw Error('審核包檔案清單不一致');
 const manifest=json('送審資訊.json');
 if(manifest.schema_version!==1||!['plan','ui','site'].includes(manifest.stage)||!manifest.submission_id||!manifest.version||!manifest.artifact||!safe(manifest.artifact.entry)||!Array.isArray(manifest.artifact.files)||!Array.isArray(manifest.review_documents)||!Array.isArray(manifest.attachments)||!/^[a-f0-9]{64}$/.test(manifest.artifact.sha256)||!/^[a-f0-9]{64}$/.test(manifest.review_snapshot_sha256))throw Error('送審資訊格式不符');
 const snapshot={};for(const n of [...files.keys()].sort())if(['審查文件/','規劃閱讀副本/','驗證證據/','補充附件/'].some(prefix=>n.startsWith(prefix)))snapshot[n]=await sha(files.get(n));
 const pythonJson='{'+Object.entries(snapshot).map(([k,val])=>JSON.stringify(k)+': '+JSON.stringify(val)).join(', ')+'}';
 if(await sha(new TextEncoder().encode(pythonJson))!==manifest.review_snapshot_sha256)throw Error('審核文件版本指紋不符');
 const parsed=new DOMParser().parseFromString(text(get('開始審查.html')),'text/html'),block=parsed.querySelector('script#submission-data[type="application/json"]');
 if(!block)throw Error('缺少固定版本審查資料');const data=JSON.parse(block.textContent);
 if(JSON.stringify(data.manifest)!==JSON.stringify(manifest)||!Array.isArray(data.documents)||JSON.stringify(data.documents.map(d=>d.path))!==JSON.stringify(manifest.review_documents))throw Error('審查資料與送審版本不符');
 for(const d of data.documents)if(d.text!==text(get(d.path)))throw Error('審查文字與固定附件不一致：'+d.path);
 for(const n of manifest.attachments)get(n);
 if(manifest.stage==='plan'){const plan=await PlanContract.normalize(json('補充附件/A階段整合摘要.json'));if(plan.team_review.status!=='checked'||plan.version!==manifest.version||plan.team_review.content_sha256!==manifest.plan_summary?.content_sha256)throw Error('A 摘要與核對版本不符');}
 return {manifest,documents:data.documents,files,filename:file.name};
}
globalThis.ReviewZip={unzip,review,sha,text,safe};
})();
