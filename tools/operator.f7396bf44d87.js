/* Offline operator entry. It prepares text only; it does not execute or approve a project. */
(()=>{'use strict';
const data=JSON.parse(document.getElementById('operator-data').textContent);
const $=s=>document.querySelector(s), tabs=[...document.querySelectorAll('[data-stage]')];
let stage=/^#[ABC]$/.test(location.hash)?location.hash.slice(1):'A';
let actionSerial=0;
const value=id=>$(id).value.trim();
const set=(node,text)=>{node.textContent=text;};
function bindPaths(source){
 const bindings={'封裝包位置：':value('#kit-path'),'教師教材資料位置：':value('#materials-path'),'專案位置：':value('#project-path')};
 return source.split('\n').map(line=>{
  const key=Object.keys(bindings).find(prefix=>line.startsWith(prefix));
  return key&&bindings[key]?key+bindings[key]:line;
 }).join('\n');
}
function promptText(){return bindPaths(data.stages[stage].prompt);}
function setupText(){return bindPaths(data.setup);}
function packageText(){return bindPaths(data.package_prompt).replaceAll('〔段落〕',stage).replaceAll('〔工具階段〕',data.stages[stage].tool_stage).replaceAll('〔審核入口〕',data.stages[stage].review_url);}
function withContentRule(text){const rule=data.content_use_rule||'';return !rule||text.includes('不得擅自創作、新增、改寫、換詞或補寫')?text:rule+'\n\n'+text;}
function renderPackagePreview(){
 const node=$('#package-preview'),text=packageText(),start=text.indexOf('以下空白區由製作者自行填寫'),marker='【製作者填寫區結束】',end=text.indexOf(marker,start);
 node.replaceChildren();
 if(start<0||end<0){node.textContent=text;return;}
 const highlighted=document.createElement('span');highlighted.className='producer-fill-region';highlighted.textContent=text.slice(start,end+marker.length);
 node.append(document.createTextNode(text.slice(0,start)),highlighted,document.createTextNode(text.slice(end+marker.length)));
}
function updateText(){set($('#action-status'),'');set($('#setup-status'),'');set($('#review-status'),'');$('#setup-preview').value=setupText();renderPackagePreview();$('#prompt-preview').value=promptText();}
function render(changeHash=false){
 actionSerial++;
 const s=data.stages[stage];
 for(const tab of tabs){const selected=tab.dataset.stage===stage;tab.setAttribute('aria-selected',String(selected));tab.tabIndex=selected?0:-1;}
 $('#stage-panel').setAttribute('aria-labelledby','tab-'+stage);
 set($('#stage-boundary'),s.boundary);set($('#stage-title'),stage+' 段｜'+s.title);set($('#stage-description'),s.description);$('#a-required-flow').hidden=stage!=='A';
 set($('#copy-prompt'),'複製 '+stage+' 段完整指令');
 set($('#review-stage'),stage+' '+s.short);
 set($('#copy-package'),stage==='C'?'複製 C 段整包交付指令':'複製 '+stage+' 段打包送審指令');
 document.querySelectorAll('[data-package-stage]').forEach(a=>a.setAttribute('aria-current',a.dataset.packageStage===stage?'page':'false'));
 document.querySelectorAll('[data-package-link]').forEach(a=>{a.href='#submit-'+stage;a.textContent='製作團隊：'+stage+(stage==='C'?' 整包交付 →':' 打包送審 →');});
 document.querySelectorAll('[data-submission-link]').forEach(a=>{a.hidden=stage!=='A';a.href='#form-submission-A';a.textContent='製作團隊：A 摘要查看';});
 const prepare=$('#package-prepare'),handoff=$('#package-handoff');prepare.replaceChildren();handoff.replaceChildren();
 if(stage==='A'){const a=document.createElement('a');a.href='#form-submission-A';set(a,'A 摘要查看');prepare.append('先到',a,'上傳閱讀；有疑問可填在下方打包 Prompt 的選填區。');}
 else set(prepare,stage==='B'?'由 Cowork 完成代表性 UI、自查文件與實測紀錄；網站不重填製作者表單。':'由 Cowork 完成完整網站、素材與全站實測紀錄。');
 if(stage==='C')set(handoff,'將完整網站、必要素材與驗收紀錄整包交給收件者；本網站不另填 C 審核表。');
 else{const b=document.createElement('button');b.type='button';b.className='text-button';b.dataset.shareReviewer=stage;set(b,'複製給審核者的 '+stage+' 審核網址');b.addEventListener('click',copyReviewerLink);handoff.append(stage==='A'?'將「A 規劃成果 ZIP＋A 審核資料 ZIP」交給審核者。':'將「B UI 預覽 ZIP＋B 審核資料 ZIP」交給審核者。',b);}
 const reading=$('#stage-reading');reading.replaceChildren();
 for(const item of s.reading){const li=document.createElement('li'),a=document.createElement('a'),span=document.createElement('span');a.href=item.path;set(a,item.title);set(span,item.note);li.append(a,span);reading.append(li);}
 const output=$('#stage-deliverables');output.replaceChildren();
 for(const item of s.deliverables){const li=document.createElement('li'),strong=document.createElement('strong'),code=document.createElement('code');set(strong,item.title);set(code,item.path);li.append(strong,code);output.append(li);}
 set($('#stage-stop-title'),s.stopTitle);set($('#stage-stop-body'),s.stopBody);
 $('#original-prompt-link').href=s.document;updateText();
 if(changeHash){try{history.replaceState(null,'','#'+stage);}catch{/* Local-file browsers may restrict history replacement. */}showScreen('work');}
}
tabs.forEach((tab,i)=>{
 tab.addEventListener('click',()=>{stage=tab.dataset.stage;render(true);});
 tab.addEventListener('keydown',e=>{let next;
  if(e.key==='ArrowRight')next=(i+1)%tabs.length;else if(e.key==='ArrowLeft')next=(i+tabs.length-1)%tabs.length;else if(e.key==='Home')next=0;else if(e.key==='End')next=tabs.length-1;else return;
  e.preventDefault();stage=tabs[next].dataset.stage;render(true);tabs[next].focus();
 });
});
function showScreen(view){
 document.querySelectorAll('[data-screen]').forEach(el=>{el.hidden=el.dataset.screen!==view;});
 document.querySelectorAll('[data-view]').forEach(el=>{if(el.dataset.view===view)el.setAttribute('aria-current','page');else el.removeAttribute('aria-current');});
}
function route(){
 const hash=location.hash;
 const submission=hash.match(/^#submit-([ABC])$/);
 if(submission){stage=submission[1];render();}
 const selected=hash.match(/^#form-submission-([ABC])$/);
 if(selected){stage=selected[1];render();}
 if(['#delivery','#form-submission-C'].includes(hash)){stage='C';render();}
 else if(['#forms','#form-submission','#review-plan'].includes(hash)){stage='A';render();}
 const isForms=['#forms','#form-submission','#form-submission-A','#form-submission-B','#review-plan'].includes(hash);
 const view=submission?'review':hash==='#form-submission-C'?'delivery':isForms?'forms':hash==='#form-reply'?'reviewer':hash.startsWith('#form-')?'review':['#setup','#resources','#review','#reviewer','#delivery'].includes(hash)?hash.slice(1):'work';
 if(/^#[ABC]$/.test(hash)){stage=hash.slice(1);render();}
 showScreen(view);
 const formal=hash==='#review-plan',reviewStage=formal?'plan':selected&&selected[1]==='B'?'ui':null;
 $('#a-review').hidden=!!reviewStage;$('#package-review').hidden=!reviewStage;
 set($('#forms-role'),reviewStage?'審核者操作':'製作團隊操作');
 set($('#forms-title'),reviewStage?(reviewStage==='plan'?'A 規劃審核':'B UI 審核'):'A 摘要查看');
 if(view==='forms'&&reviewStage){document.querySelectorAll('[data-view]').forEach(a=>{if(a.dataset.view==='reviewer')a.setAttribute('aria-current','page');else a.removeAttribute('aria-current');});}
 else if(view==='forms'){document.querySelector('[data-view="review"]').setAttribute('aria-current','page');}
 if(view==='forms'){if(reviewStage&&globalThis.PackageReview)PackageReview.show(reviewStage);else if(!reviewStage&&globalThis.PlanReview)PlanReview.show();}

}
window.addEventListener('hashchange',route);
['#kit-path','#materials-path','#project-path'].forEach(id=>$(id).addEventListener('input',()=>{actionSerial++;updateText();}));
async function clipboardWrite(text){
 let copied=false;
 try{if(navigator.clipboard&&window.isSecureContext){await navigator.clipboard.writeText(text);copied=true;}}catch{/* Try the local-file fallback. */}
 if(!copied){
  const temp=document.createElement('textarea');temp.value=text;temp.setAttribute('aria-label','暫存複製文字');Object.assign(temp.style,{position:'fixed',left:'-9999px',top:'0'});document.body.append(temp);temp.select();
  try{copied=document.execCommand('copy');}catch{copied=false;}finally{temp.remove();}
 }
 return copied;
}
async function copyReviewerLink(){
 const selected=stage,serial=++actionSerial,copied=await clipboardWrite(data.stages[selected].review_url);
 if(serial!==actionSerial)return;
 set($('#review-status'),copied?'已複製給審核者的 '+selected+' 審核網址，請與兩個 ZIP 一起傳給審核者；製作者在此等待回覆。':'請複製這個網址傳給審核者：'+data.stages[selected].review_url);
}
async function copyText(text,textarea,details,label,statusNode=$('#action-status')){
 text=withContentRule(text);const serial=++actionSerial,copied=await clipboardWrite(text);
 if(serial!==actionSerial)return;
 if(copied){set(statusNode,'已複製'+label+'。'+(label.includes('完整指令')?'請貼到 Cowork 執行；本頁尚未啟動工作。':label.includes('摘要要求')?'請貼到 Cowork；先 grill me 逐題釐清與使用者確認，再整併摘要供團隊查看。':'請填寫真實成果後交給審核者。'));}
 else{details.open=true;textarea.focus();if(typeof textarea.select==='function')textarea.select();else{const range=document.createRange(),selection=window.getSelection();range.selectNodeContents(textarea);selection.removeAllRanges();selection.addRange(range);}set(statusNode,'無法自動複製，已選取'+label+'，請按 Ctrl/Cmd+C 手動複製。');}
}
$('#copy-prompt').addEventListener('click',()=>copyText(promptText(),$('#prompt-preview'),$('#prompt-details'),stage+' 段完整指令'));
$('#download-prompt').addEventListener('click',()=>{
 const blob=new Blob([promptText()],{type:'text/plain;charset=utf-8'}),url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download=stage+'_'+data.stages[stage].title+'_指令.txt';document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);set($('#action-status'),'已準備 '+stage+' 段指令 TXT 下載；請依瀏覽器提示儲存。');
});
$('#copy-package').addEventListener('click',()=>copyText(packageText(),$('#package-preview'),$('#package-details'),stage+' 段打包送審完整指令',$('#review-status')));
$('#use-example').addEventListener('click',()=>{$('#materials-path').value='封裝包內 '+data.example_root;actionSerial++;updateText();});
$('#copy-setup').addEventListener('click',()=>copyText(setupText(),$('#setup-preview'),$('#setup-details'),'首次設定完整指令',$('#setup-status')));
$('#download-setup').addEventListener('click',()=>{const url=URL.createObjectURL(new Blob([setupText()],{type:'text/plain;charset=utf-8'})),a=document.createElement('a');a.href=url;a.download='0_首次設定與Skills就緒.txt';document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);set($('#setup-status'),'已準備首次設定 TXT 下載；請貼到 Cowork 執行。');});
if(location.protocol==='file:'){$('#kit-download').href='https://changyi123456.github.io/teaching-site-team-kit/';$('#kit-download').removeAttribute('download');set($('#kit-download'),'線上版本與下載');}
window.addEventListener('DOMContentLoaded',route);
render();route();
})();
