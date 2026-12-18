/* Website review for the unchanged A/B/C package and reply contracts. */
(()=>{'use strict';
const $=s=>document.querySelector(s),Z=ReviewZip,labels={plan:'A 規劃審核',ui:'B UI 審核',site:'C 成品審核'};
let stage='ui',current=null,undo=null,sequence=0,urls=[];const cache={};
const status=t=>$('#package-status').textContent=t;
const make=(tag,value)=>{const el=document.createElement(tag);if(value!==undefined)el.textContent=value;return el;};
const PREVIEW_ADAPTER="(()=>{const storage=()=>{const m=new Map();return {getItem:k=>m.has(String(k))?m.get(String(k)):null,setItem:(k,v)=>m.set(String(k),String(v)),removeItem:k=>m.delete(String(k)),clear:()=>m.clear(),key:i=>[...m.keys()][i]??null,get length(){return m.size}}};for(const name of ['localStorage','sessionStorage']){try{void window[name].length}catch{const value=storage();Object.defineProperty(window,name,{get:()=>value})}}for(const name of ['replaceState','pushState']){const fn=history[name].bind(history);history[name]=(...args)=>{try{return fn(...args)}catch{}}}})();";
const mime=n=>/\.png$/i.test(n)?'image/png':/\.jpe?g$/i.test(n)?'image/jpeg':/\.webp$/i.test(n)?'image/webp':/\.gif$/i.test(n)?'image/gif':/\.svg$/i.test(n)?'image/svg+xml':/\.css$/i.test(n)?'text/css':/\.js$/i.test(n)?'text/javascript':/\.html?$/i.test(n)?'text/html':'application/octet-stream';
function blob(bytes,type){const u=URL.createObjectURL(new Blob([bytes],{type}));urls.push(u);return u;}
function dataUrl(value,type){const bytes=typeof value==='string'?new TextEncoder().encode(value):value;let binary='';for(let i=0;i<bytes.length;i+=32768)binary+=String.fromCharCode(...bytes.subarray(i,i+32768));return 'data:'+type+';base64,'+btoa(binary);}
function clearUrls(){urls.forEach(u=>URL.revokeObjectURL(u));urls=[];$('#package-artifact-preview').removeAttribute('srcdoc');}
function key(){const m=current.manifest;return 'teaching-kit:review-reply:'+m.submission_id+':'+m.artifact.sha256+':'+m.review_snapshot_sha256;}
function reply(){const m=current.manifest;return {schema_version:1,submission_id:m.submission_id,stage:m.stage,version:m.version,artifact_sha256:m.artifact.sha256,review_snapshot_sha256:m.review_snapshot_sha256,reviewer:$('#package-reviewer').value.trim(),reviewed_at:$('#package-date').value,decision:$('#package-decision').value,next_action:$('#package-next').checked&&$('#package-decision').value==='approved'&&m.stage!=='site'?(m.stage==='plan'?'start_ui':'start_site'):'none',scope:$('#package-scope').value,comments:$('#package-comments').value,confirmation:''};}
function sync(){const approved=$('#package-decision').value==='approved';$('#package-next-label').hidden=stage==='site';$('#package-next').disabled=!approved;if(!approved)$('#package-next').checked=false;}
function save(){if(!current)return;sync();const d=reply();current.reply=d;try{localStorage.setItem(key(),JSON.stringify(d));}catch{}}
function apply(d){$('#package-reviewer').value=d?.reviewer||'';$('#package-date').value=d?.reviewed_at||'';$('#package-decision').value=d?.decision||'pending';$('#package-scope').value=d?.scope||'';$('#package-comments').value=d?.comments||'';$('#package-next').checked=['start_ui','start_site'].includes(d?.next_action);sync();}
function render(){
 clearUrls();$('#forms-title').textContent=labels[stage];$('#package-focus').textContent=stage==='ui'?'審核重點：課程與教材是否整合；原互動是否融入共用 UI、只留一個助教；有無勾選欄位文字、模型縮小、裁切或無法操作。有問題請退修。':'核對原文、流程名詞、編號、缺漏與來源位置。';$('#package-read').hidden=!current;$('#package-confirm').hidden=!current;$('#clear-package').hidden=!current;$('#undo-package').hidden=!undo;$('#package-meta').textContent=current?current.manifest.submission_id+' ｜ '+current.manifest.stage_label+' ｜ '+current.manifest.version+' ｜ '+current.manifest.submitter:'';
 const docs=$('#package-documents'),evidence=$('#package-evidence');docs.replaceChildren();evidence.replaceChildren();$('#package-artifact-preview').hidden=true;
 if(!current)return;
 for(const d of current.documents){const detail=make('details'),title=make('summary',d.title),pre=make('pre',d.text);pre.className='plan-source-text';detail.append(title,pre);detail.open=!!d.primary||d.title.includes('送審摘要');docs.append(detail);}
 for(const n of current.manifest.attachments){const b=current.files.get(n);if(!b)continue;const row=make('div'),a=make('a',n);a.href=blob(b,mime(n));a.download=n.split('/').pop();row.append(a);if(/\.(png|jpe?g|webp|gif)$/i.test(n)){const img=make('img');img.src=a.href;img.alt=n;img.loading='lazy';row.append(img);}evidence.append(row);}
 $('#package-next-text').textContent=stage==='plan'?'通過後啟動 B UI 製作':'通過後啟動 C 完整網站製作';
 $('#package-artifact-status').textContent=current.paired?'成果 ZIP 版本配對一致。':'尚未匯入成果 ZIP；可先閱讀文件與證據。';
 if(current.paired&&current.artifactFiles&&/\.html?$/i.test(current.manifest.artifact.entry))preview(current.artifactFiles,current.manifest.artifact.entry);
 let old=current.reply;try{if(!old)old=JSON.parse(localStorage.getItem(key())||'null');}catch{}apply(old);
}
function resolve(from,target){try{target=decodeURIComponent(target.split('#')[0].split('?')[0]);}catch{return null;}if(!target||/^(?:[a-z]+:|\/\/)/i.test(target))return null;const parts=target.startsWith('/')?[]:from.split('/').slice(0,-1);for(const p of target.split('/')){if(p==='..'){if(!parts.length)return null;parts.pop();}else if(p&&p!=='.')parts.push(p);}return parts.join('/');}
function preview(files,entry){
 const resources=new Map();for(const [n,b] of files){let value=b;if(/\.html?$/i.test(n)){const nested=new DOMParser().parseFromString(Z.text(b),'text/html'),script=make('script');script.textContent=PREVIEW_ADAPTER;nested.head.prepend(script);value='<!doctype html>'+nested.documentElement.outerHTML;}resources.set(n,dataUrl(value,mime(n)));}
 const code=(source,name)=>source.replace(/(["'])([^"'\r\n]+)\1/g,(all,q,ref)=>{const n=[resolve(entry,ref),resolve(name,ref),ref].find(n=>resources.has(n));return n?q+resources.get(n)+q:all;});
 const css=(source,name)=>source.replace(/url\(\s*(['"]?)([^)'"\s]+)\1\s*\)/g,(all,q,ref)=>{const n=resolve(name,ref);return resources.has(n)?'url("'+resources.get(n)+'")':all;});
 const doc=new DOMParser().parseFromString(Z.text(files.get(entry)),'text/html');doc.querySelectorAll('base,meta[http-equiv]').forEach(el=>el.remove());
 for(const el of doc.querySelectorAll('[src],[href],[poster]'))for(const a of ['src','href','poster']){const ref=el.getAttribute(a);if(!ref)continue;const n=resolve(entry,ref);if(el.tagName==='SCRIPT'&&a==='src'&&files.has(n)){el.removeAttribute('src');el.removeAttribute('defer');el.textContent=code(Z.text(files.get(n)),n).replace(/<\/script/gi,'<\\/script');doc.body.append(el);break;}if(el.tagName==='LINK'&&a==='href'&&files.has(n)&&el.rel==='stylesheet'){const style=make('style');style.textContent=css(Z.text(files.get(n)),n);el.replaceWith(style);break;}if(resources.has(n))el.setAttribute(a,resources.get(n));}
 for(const el of doc.querySelectorAll('style'))el.textContent=css(el.textContent,entry);
 const adapter=make('script');adapter.textContent=PREVIEW_ADAPTER;doc.head.prepend(adapter);
 const csp=make('meta');csp.httpEquiv='Content-Security-Policy';csp.content="default-src 'none'; script-src blob: data: 'unsafe-inline' 'unsafe-eval'; style-src blob: data: 'unsafe-inline'; img-src blob: data:; font-src blob: data:; media-src blob: data:; connect-src 'none'; frame-src blob: data:; form-action 'none'";doc.head.prepend(csp);
 $('#package-artifact-preview').srcdoc='<!doctype html>'+doc.documentElement.outerHTML;$('#package-artifact-preview').hidden=false;
}
$('#import-package-review').addEventListener('change',async e=>{const file=e.target.files[0];e.target.value='';if(!file)return;const token=++sequence,wanted=stage;status('核對審核資料中…');try{const data=await Z.review(file);if(token!==sequence)return;if(data.manifest.stage==='site')throw Error('C 成果直接整包交付，不在本站填審核表');if(data.manifest.stage!==wanted)throw Error('這是 '+labels[data.manifest.stage]+' 的資料，請選對段落');undo=current;current=data;cache[stage]=current;render();status('匯入成功，請查看成果與證據，再填審核結果。');}catch(error){if(token===sequence)status('匯入失敗：'+error.message+'。原資料保留。');}});
$('#package-artifact').addEventListener('change',async e=>{const file=e.target.files[0];e.target.value='';if(!file||!current)return;const token=++sequence,selected=current;$('#package-artifact-status').textContent='核對成果版本中…';try{
 if(file.size!==selected.manifest.artifact.bytes||await Z.sha(await file.arrayBuffer())!==selected.manifest.artifact.sha256)throw Error('成果 ZIP 與本次審核版本不符');
 const files=await Z.unzip(file);if(token!==sequence||current!==selected)return;const records=selected.manifest.artifact.files;if(files.size!==records.length)throw Error('成果檔案清單不符');for(const r of records)if(!files.has(r.path)||files.get(r.path).length!==r.bytes||await Z.sha(files.get(r.path))!==r.sha256)throw Error('成果檔案校驗失敗：'+r.path);
 if(token!==sequence)return;current.paired=true;current.artifactFiles=files;const entry=current.manifest.artifact.entry,html=/\.html?$/i.test(entry);$('#package-artifact-status').textContent=html?'成果 ZIP 版本配對一致。下方為隔離預覽；保存、後台與外部服務須在原成果實測。':'成果 ZIP 版本配對一致，請核對上方規劃文件與來源。';if(html&&files.has(entry))preview(files,entry);
 }catch(error){if(token===sequence){current.paired=false;$('#package-artifact-preview').hidden=true;$('#package-artifact-status').textContent=error.message;}}
});
$('#clear-package').addEventListener('click',()=>{sequence++;undo=current;current=null;cache[stage]=null;render();status('已清除本段資料，可復原。');});
$('#undo-package').addEventListener('click',()=>{if(!undo)return;sequence++;const previous=current;current=undo;undo=previous;cache[stage]=current;render();status('已復原上一步資料。');});
for(const id of ['package-reviewer','package-date','package-decision','package-next','package-scope','package-comments'])$('#'+id).addEventListener('input',save);
$('#export-package-reply').addEventListener('click',()=>{
 if(!current||!$('#package-reply-form').reportValidity())return;sync();const d=reply();
 if(!PlanContract.validDate(d.reviewed_at)){status('請填有效的審核日期。');return;}
 if(d.decision==='approved'&&!current.paired){status('通過前請先匯入配對的成果 ZIP，核對實際成果。');return;}
 if(d.decision==='changes_requested'&&!d.comments.trim()){status('退修請填修改意見。');$('#package-comments').focus();return;}
 save();const a=make('a');a.href=blob(JSON.stringify(d,null,2)+'\n','application/json');a.download=current.manifest.submission_id+'_審核回覆.json';document.body.append(a);a.click();a.remove();status('已下載審核回覆 JSON，請傳回製作團隊，由團隊交回 Cowork。');
});
globalThis.PackageReview={show:next=>{if(!labels[next])return;sequence++;stage=next;current=cache[stage]||null;undo=null;render();status('');}};
})();
