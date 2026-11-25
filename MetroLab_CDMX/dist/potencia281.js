import {location283,symbol283,wave283} from './potencia-graficas283.js?v=286';

const traditional=['M','R','N','N','PR','N','N','R','M'];
const project=['RC','N','N','N','R','N','N','N','RC'];
const roles={
 M:['Motriz con cabina',true,'Combina puesto de conducción y tracción propia.'],
 N:['Motriz sin cabina',true,'Aporta esfuerzo de tracción al convoy.'],
 R:['Remolque sin cabina',false,'Puede alojar equipos auxiliares según el diseño.'],
 PR:['Remolque de pilotaje',false,'Carro central de la formación clásica con equipo de pilotaje automático.'],
 RC:['Remolque con cabina',false,'Aloja el puesto de conducción en esta variante del proyecto.'],
 MC:['Motriz con cabina',true,'Combina puesto de conducción y tracción en esta variante del proyecto.']
};
const operator=['Formación y bogies · Metro','https://www.metro.cdmx.gob.mx/operacion/conformacion-de-un-tren'];
export const fleet281={
 NM79:{name:'NM-79',cars:traditional,motor:'Motor de CC con colector y escobillas',converter:'Chopper de tracción',note:'El estudio del IPN documenta el chopper con tiristores. La electrónica instalada puede variar entre rehabilitaciones.',sources:[operator,['NM-79 · estudio del IPN','https://tesis.ipn.mx/jspui/bitstream/123456789/12397/1/PROPUESTA%20DEL%20MANTENIMIENTO%20DEL%20MODULO%20ONDULADOR%20EMPLEADOS%20EN%20LOS%20CONVOY%20NM%2079%20DE%20STC.pdf']]},
 MP82:{name:'MP-82',cars:traditional,motor:'Motor de CC con colector y escobillas',converter:'Chopper de tracción y frenado',note:'El IPN describe un diseño con SCR capaz de frenado regenerativo y dinámico. El escenario del simulador usa frenado eléctrico reostático para este modelo.',sources:[operator,['MP-82 · chopper documentado, § 2.2.2','https://tesis.ipn.mx/jspui/bitstream/123456789/13861/1/tesis_%20METRO.pdf']]},
 NM22:{name:'NM-22',cars:project,motor:'Motor asíncrono trifásico de jaula',converter:'Inversor VVVF · representación con IGBT',note:'CRRC confirma seis motrices y tres remolques. El anexo de licitación propone dos distribuciones. El selector muestra ambas como referencia de proyecto. El montaje, la cantidad de motores por coche y los módulos de la unidad instalada requieren una ficha específica.',sources:[['Anexo técnico · § 6.d.1','https://metro.cdmx.gob.mx/storage/app/media/Banners/aclaraciones170920/bases/anexo%20I/anexo-i-17-sept.pdf#page=57'],['NM-22 · fabricante','https://www.crrcgc.cc/es/2025-12/01/article_2025120114130814335.html'],['Formación de nueve coches · CRRC','https://crrcgc.cc/eportal/ui?articleKey=337090&columnId=m7123683&pageId=715122']]}
};
const technologies={
 chopper:['Chopper · CC a CC','Conmuta la alimentación para regular la tensión media del motor de CC. El colector y las escobillas conmutan la corriente en el inducido. La gráfica ideal omite pérdidas y transitorios.'],
 vvvf:['VVVF · CC a CA trifásica','Tres ramas de conmutación sintetizan las fases U, V y W. La frecuencia cambia la velocidad del campo giratorio. La gráfica separa las tres referencias fundamentales, desfasadas 120°, de la PWM ilustrativa de una rama.'],
 rectifier:['Rectificación · CA a CC','Un puente trifásico de diodos genera seis pulsos de rizado por ciclo. Dos puentes con desfase de 30° pueden formar una rectificación de doce pulsos. La gráfica muestra en voltios la salida ideal del ejemplo con secundario de 571 V CA. En doce pulsos se comparan los dos puentes y la salida equilibrada.']
};
const devices=[
 ['Diodo','Conduce en un sentido. En un puente rectificador dirige la corriente al bus de CC.'],
 ['SCR','Tiristor disparado por compuerta. Permanece conduciendo hasta que la corriente cae por debajo del umbral de mantenimiento. El chopper histórico necesita un circuito de conmutación.'],
 ['GTO','Tiristor que también admite apagado mediante corriente de compuerta. Se muestra como tecnología de comparación.'],
 ['IGBT','Transistor de potencia gobernado por la tensión de compuerta. En el inversor didáctico hay dos interruptores por fase.'],
 ['Reóstato de frenado','Banco que convierte energía eléctrica en calor cuando el control deriva potencia de frenado hacia las resistencias.'],
 ['Enlace de CC','El condensador del enlace estabiliza la tensión que recibe el inversor. El filtro de entrada reduce perturbaciones y limita la ondulación.']
];

export function bench281(mode,input,pulses=6){
 if(mode==='chopper')return `V media ideal = 750 V × ${input} % = ${(7.5*input).toLocaleString('es-MX',{maximumFractionDigits:1})} V`;
 if(mode==='vvvf')return `Frecuencia fundamental solicitada: ${input} Hz · referencias normalizadas`;
 return `Frecuencia de rizado = ${pulses} × 60 Hz = ${pulses*60} Hz`;
}
const deviceKeys=['diode','scr','gto','igbt','brake','filter'];

export function openPotencia281(){
 const existing=document.getElementById('potencia281');
 if(existing?.open)return;
 const dialog=document.createElement('dialog');
 dialog.id='potencia281';
 dialog.setAttribute('aria-labelledby','potencia281-heading');
 dialog.innerHTML=`
 <header><div><small>TRACCIÓN FERROVIARIA</small><h2 id="potencia281-heading">Electrónica de potencia</h2></div><button type="button" data-close>Volver ×</button></header>
 <section class="potencia281-fleet">
  <nav aria-label="Elegir tren">${Object.entries(fleet281).map(([id,train])=>`<button type="button" data-train="${id}">${train.name}</button>`).join('')}</nav>
  <h3>Formación de nueve coches</h3>
  <label data-layout hidden>Configuración de referencia <select><option value="rc">Cabinas en remolques</option><option value="mc">Cabinas en motrices</option></select></label>
  <div data-formation class="potencia281-formation" aria-label="Coches del convoy"></div>
  <p data-count></p><div class="potencia281-car" aria-live="polite"><strong data-role></strong><p data-car-info></p></div>
  <div data-location283 class="potencia283-location"></div>
  <small>Ubicación relativa de referencia, sin cotas ni posición de montaje confirmada.</small>
  <p data-note></p>
  <button type="button" data-view>Ver captación, motor y convertidor en 3D</button>
  <button type="button" data-gallery="motor">Ver motor GLB despiezable</button>
  <div data-sources class="potencia281-sources"></div>
 </section>
 <div class="potencia281-columns">
  <section class="potencia281-bench">
   <h3>Comparar conversiones</h3>
   <nav aria-label="Tipo de convertidor">${[['chopper','Chopper'],['vvvf','VVVF'],['rectifier','Rectificador']].map(([id,title])=>`<button type="button" data-tech="${id}">${title}</button>`).join('')}</nav>
   <h4 data-tech-name></h4><p data-tech-copy></p>
   <label data-slider><span></span><input type="range"></label>
   <label data-pulses hidden>Puente rectificador <select><option value="6">6 pulsos</option><option value="12">12 pulsos</option></select></label>
   <svg viewBox="0 0 610 184" role="img" aria-label="Forma de onda didáctica" data-plot></svg>
   <p class="potencia283-legend" data-wave-legend></p>
   <output data-measure></output>
   <p><button type="button" data-converter-model>Ver convertidor en 3D</button></p>
  </section>
  <section><h3>Componentes del circuito</h3>
   ${devices.map(([name,description],i)=>`<details><summary>${name}</summary><div class="potencia283-symbol">${symbol283(deviceKeys[i])}</div><p>${description}</p><button type="button" data-gallery="${deviceKeys[i]}">Inspeccionar en 3D</button></details>`).join('')}
   <p><a href="https://www.infineon.com/assets/row/public/documents/24/49/infineon-igw30n60h3-datasheet-en.pdf" target="_blank" rel="noopener noreferrer">IGBT y terminales · Infineon</a></p>
  </section>
 </div>`;
 document.body.append(dialog);
 const q=selector=>dialog.querySelector(selector);
 const rail=q('[data-formation]'), layout=q('[data-layout]'),slider=q('[data-slider]'),input=slider.querySelector('input'),bridge=q('[data-pulses]'),scope=q('[data-plot]');
 let trainId='NM22',index=1,mode='vvvf';
 function cars(){
  return trainId==='NM22'&&layout.querySelector('select').value==='mc'?['MC','R','N','N','R','N','N','R','MC']:fleet281[trainId].cars;
 }
 function showCar(){
  const [role,powered,detail]=roles[cars()[index]];
  const train=fleet281[trainId];
  q('[data-role]').textContent=`Coche ${index+1} · ${role}`;
  const motors=trainId==='NM22'?'': ' Cuatro motores por motriz, dos por bogie, según la formación clásica.';
  q('[data-car-info]').textContent=powered?`${detail} ${train.motor}. ${train.converter}.${motors}`:`${detail} Sin motores de tracción.`;
  q('[data-location283]').innerHTML=location283(powered,['M','RC','MC'].includes(cars()[index]),trainId==='NM22'?'VVVF':'Chopper');
  for(const selector of ['[data-view]','[data-gallery="motor"]'])q(selector).hidden=!powered;
  [...rail.children].forEach((button,i)=>button.setAttribute('aria-pressed',String(i===index)));
 }
 function setupFleet(){
  const train=fleet281[trainId];
  layout.hidden=trainId!=='NM22';
  rail.replaceChildren(...cars().map((role,i)=>{
   const button=document.createElement('button');
   button.type='button';
   button.className=roles[role][1]?'motriz':'remolque';
   button.innerHTML=`<small>${i+1}</small><strong>${role}</strong>`;
   button.setAttribute('aria-label',`Coche ${i+1} · ${roles[role][0]}`);
   button.onclick=()=>{index=i;showCar();};
   return button;
  }));
  dialog.querySelectorAll('[data-train]').forEach(button=>button.setAttribute('aria-pressed',String(button.dataset.train===trainId)));
  q('[data-count]').textContent=trainId==='NM22'?'6 motrices · 3 remolques · distribución de referencia':'6 motrices · 3 remolques · 24 motores de tracción';
  q('[data-note]').textContent=train.note;
  q('[data-sources]').replaceChildren(...train.sources.map(([label,url])=>{
   const link=document.createElement('a');link.textContent=label;link.href=url;link.target='_blank';link.rel='noopener noreferrer';return link;
  }));
  showCar();
 }
 function updateWave(){
  const value=Number(input.value),pulses=Number(bridge.querySelector('select').value);
  const wave=wave283(mode,value,pulses);
  scope.innerHTML=wave.markup;
  q('[data-wave-legend]').replaceChildren(...wave.legend.map(label=>{
   const item=document.createElement('span');item.textContent=label;return item;
  }));
  q('[data-measure]').textContent=bench281(mode,value,pulses);
 }
 function chooseTech(next){
  mode=next;
  const [title,description]=technologies[mode];
  q('[data-tech-name]').textContent=title;
  q('[data-tech-copy]').textContent=description;
  slider.hidden=mode==='rectifier';
  bridge.hidden=mode!=='rectifier';
  slider.querySelector('span').textContent=mode==='chopper'?'Ciclo de trabajo (%)':'Frecuencia fundamental (Hz)';
  input.min=mode==='chopper'?5:1;
  input.max=mode==='chopper'?95:90;
  input.value=mode==='chopper'?45:30;
  dialog.querySelectorAll('[data-tech]').forEach(button=>button.setAttribute('aria-pressed',String(button.dataset.tech===mode)));
  q('[data-converter-model]').textContent=`Ver ${mode==='chopper'?'chopper':mode==='vvvf'?'VVVF':'rectificador'} en 3D`;
  updateWave();
 }
 dialog.querySelectorAll('[data-tech]').forEach(button=>button.onclick=()=>chooseTech(button.dataset.tech));
 dialog.querySelectorAll('[data-train]').forEach(button=>button.onclick=()=>{
  trainId=button.dataset.train;index=trainId==='NM22'?1:0;setupFleet();chooseTech(trainId==='NM22'?'vvvf':'chopper');
 });
 layout.onchange=()=>{index=0;setupFleet();};
 input.oninput=bridge.onchange=updateWave;
 q('[data-close]').onclick=()=>dialog.close();
 q('[data-view]').onclick=()=>document.dispatchEvent(new CustomEvent('metro-energy-open',{detail:{model:trainId}}));
 async function gallery(initial){
  const {openPowerModels282}=await import('./potencia-visor282.js?v=286');
  if(dialog.open&&!document.getElementById('potencia282-modelos'))openPowerModels282(trainId,initial,Number(input.value));
 }
 dialog.querySelectorAll('[data-gallery]').forEach(button=>button.onclick=()=>gallery(button.dataset.gallery));
 q('[data-converter-model]').onclick=()=>gallery(mode==='vvvf'?'inverter':mode==='rectifier'?'rect'+bridge.querySelector('select').value:'chopper');
 dialog.addEventListener('close',()=>dialog.remove(),{once:true});
 setupFleet();chooseTech('vvvf');dialog.showModal();
}
