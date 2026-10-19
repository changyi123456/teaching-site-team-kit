(()=>{'use strict';const D=window.TemplateData;let theme='forest';try{theme=localStorage.getItem('template-theme')||theme}catch{}if(!D.themes.some(t=>t.id===theme))theme='forest';
const icon=n=>`<i data-lucide="${n}"></i>`;
function apply(id){theme=id;document.documentElement.dataset.theme=id;try{localStorage.setItem('template-theme',id)}catch{}document.querySelectorAll('[data-theme-choice]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.themeChoice===id)));document.querySelectorAll('.preview-link').forEach(a=>a.href=`preview.html?theme=${id}`);document.querySelectorAll('#palette-status').forEach(el=>el.textContent=`目前配色：${D.themes.find(t=>t.id===id).name}`);}
document.getElementById('palettes').innerHTML=D.themes.map((t,i)=>`<button class="palette" type="button" data-theme-choice="${t.id}" aria-pressed="false"><span class="palette-swatches" aria-hidden="true"><span style="background:${t.board}"></span><span style="background:${t.paper}"></span><span style="background:${t.accent}"></span></span><span class="palette-info"><span>0${i+1}　${t.name}</span>${icon('check')}</span></button>`).join('');
document.getElementById('spec-list').innerHTML=D.specs.map(s=>`<article class="spec-row">${icon(s.icon)}<div><h3>${s.name}</h3><code>${s.format}</code><p>${s.provide}</p><p>${s.tip}</p></div></article>`).join('');
document.getElementById('download-list').innerHTML=D.downloads.map(d=>`<a class="download" href="downloads/${encodeURIComponent(d.file)}" download><span class="ext">${d.ext}</span><div><strong>${d.name}</strong><p>${d.desc}</p></div>${icon('download')}</a>`).join('');apply(theme);document.querySelectorAll('details.faq').forEach(d=>d.open=true);lucide.createIcons();
const root=document.getElementById('guide-content'),flow=new PageFlow(root,(i,n)=>{
 document.getElementById('guide-count').textContent=`${i+1} / ${n}`;
 document.getElementById('guide-prev').disabled=i===0;document.getElementById('guide-next').disabled=i===n-1;
 const visible=flow.pages[i],anchor=visible?.querySelector('[data-flow-anchor],[id]');if(anchor){const id=anchor.dataset.flowAnchor||anchor.id;if(document.querySelector(`#guide-jump option[value="${id}"]`))document.getElementById('guide-jump').value=id}
 apply(theme);
});flow.set(root.children);
// Delegation survives repagination and keeps every split section interactive.
document.addEventListener('click',e=>{const color=e.target.closest('[data-theme-choice]');if(color){apply(color.dataset.themeChoice);return}const a=e.target.closest('a[href^="#"]');if(a){e.preventDefault();const id=a.getAttribute('href').slice(1);if(id==='main')flow.show(0);else flow.goTo(id);history.replaceState(null,'','#'+id)}if(e.target.closest('summary'))e.preventDefault()});
document.getElementById('guide-prev').addEventListener('click',()=>flow.step(-1));document.getElementById('guide-next').addEventListener('click',()=>flow.step(1));
document.getElementById('guide-jump').addEventListener('change',e=>{flow.goTo(e.target.value);history.replaceState(null,'','#'+e.target.value)});
window.addEventListener('hashchange',()=>flow.goTo(location.hash.slice(1)));if(location.hash)flow.goTo(location.hash.slice(1));
document.addEventListener('keydown',e=>{if(/INPUT|TEXTAREA|SELECT/.test(e.target.tagName)||e.altKey||e.metaKey||e.ctrlKey)return;if(['ArrowRight','PageDown'].includes(e.key)){e.preventDefault();flow.step(1)}if(['ArrowLeft','PageUp'].includes(e.key)){e.preventDefault();flow.step(-1)}});
let touch=null;root.addEventListener('touchstart',e=>{if(e.touches.length===1&&!e.target.closest('a,button,select,input,textarea'))touch=[e.touches[0].clientX,e.touches[0].clientY]},{passive:true});root.addEventListener('touchend',e=>{if(!touch)return;const dx=e.changedTouches[0].clientX-touch[0],dy=e.changedTouches[0].clientY-touch[1];touch=null;if(Math.abs(dx)>70&&Math.abs(dx)>Math.abs(dy)*1.5)flow.step(dx<0?1:-1)},{passive:true});
window.guideFlow=flow;
})();
