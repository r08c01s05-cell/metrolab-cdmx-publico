import {renderTrainInfo136} from './train-info136.js?v=293';
import {montarGuia296} from './guia-biblioteca296.js?v=296';

export function mountInfoShell139(host,onGuideReady=()=>{}){
 const sections=[['uso','Guía de uso'],['portal','Portal técnico'],['guide','Partes, cálculos y prácticas']];
 host.innerHTML=`
  <nav class="info-tabs139" role="tablist" aria-label="Información del simulador">
   ${sections.map(([id,title])=>`<button type="button" id="info-tab-${id}139" role="tab" aria-controls="info-${id}139">${title}</button>`).join('')}
  </nav>
  <section id="info-uso139" role="tabpanel" aria-labelledby="info-tab-uso139"></section>
  <section id="info-portal139" role="tabpanel" aria-labelledby="info-tab-portal139" hidden>
   <iframe class="info-frame139" title="Portal técnico de material rodante, energía y frenado" sandbox="allow-scripts" referrerpolicy="no-referrer"></iframe>
  </section>
  <section id="info-guide139" role="tabpanel" aria-labelledby="info-tab-guide139" hidden></section>`;

 const tabs=[...host.querySelectorAll('[role=tab]')];
 const panels=[...host.querySelectorAll('[role=tabpanel]')];
 const frame=host.querySelector('iframe');
 let guide;
 montarGuia296(panels[0]);

 function show(index){
  tabs.forEach((tab,i)=>{
   tab.setAttribute('aria-selected',String(i===index));
   tab.tabIndex=i===index?0:-1;
   panels[i].hidden=i!==index;
  });
  if(index===1&&!frame.hasAttribute('src'))frame.src='./technical-portal/index.html?v=296';
  if(index===2&&!guide){guide=renderTrainInfo136(panels[2]);onGuideReady();}
  host.scrollTop=0;
 }
 tabs.forEach((tab,i)=>{
  tab.onclick=()=>show(i);
  tab.onkeydown=event=>{
   if(!['ArrowLeft','ArrowRight','Home','End'].includes(event.key))return;
   event.preventDefault();
   const next=event.key==='Home'?0:event.key==='End'?tabs.length-1:(i+(event.key==='ArrowRight'?1:-1)+tabs.length)%tabs.length;
   show(next);
   tabs[next].focus();
  };
 });
 show(0);
 return {open(part){show(2);if(part)requestAnimationFrame(()=>guide.open(part));}};
}
