import * as T from 'three';
import {OrbitControls} from './vendor/OrbitControls.js';
import {GLTFLoader} from './vendor/GLTFLoader.js';
import {installFx312} from './visual-effects312.js?v=312';
import {buildPower282} from './cofre-traccion282.js?v=286';
import {wave283,symbol283} from './potencia-graficas283.js?v=286';

export function openPowerModels282(train,initial,initialValue){
 const catalog=[
  ['motor','Motor del '+train],['chopper','Cofre chopper'],['inverter','Cofre VVVF'],
  ['rect6','Puente de 6 pulsos'],['rect12','Dos puentes · 12 pulsos'],['rectifierGLB','Rectificador de subestación · GLB'],
  ['diode','Diodo'],['scr','Tiristor SCR'],['gto','Tiristor GTO'],
  ['igbt','Módulo IGBT'],['brake','Banco reostático'],['filter','Filtro y enlace de CC']
 ];
 const dialog=document.createElement('dialog');
 dialog.id='potencia282-modelos';
 dialog.setAttribute('aria-label','Modelos 3D de electrónica de potencia');
 dialog.innerHTML=`<header><h2>Equipos de potencia en 3D</h2><button type="button" data-close>Volver ×</button></header>
  <section><label>Equipo <select>${catalog.map(([id,label])=>`<option value="${id}">${label}</option>`).join('')}</select></label>
   <label data-explode>Separación de piezas <input type="range" min="0" max="1" step=".01" value="0"></label>
   <div class="potencia282-stage"><canvas aria-label="Vista 3D del equipo"></canvas></div>
   <p role="status"></p><p>Arrastra para girar y usa la rueda para acercarte.</p>
   <div class="potencia283-symbol" data-symbol hidden></div>
   <section class="potencia283-converter" data-operation hidden>
    <h3>Forma de onda del equipo</h3>
    <label data-wave-control><span></span><input type="range"></label>
    <svg viewBox="0 0 610 184" role="img" aria-label="Señales de funcionamiento ilustrativas" data-wave></svg>
    <p class="potencia283-legend" data-wave-legend></p><output data-wave-value></output>
   </section>
  </section>`;
 document.body.append(dialog);
 dialog.showModal();
 const close=dialog.querySelector('[data-close]'),status=dialog.querySelector('[role="status"]'),canvas=dialog.querySelector('canvas');
 close.onclick=()=>dialog.close();
 let renderer;
 try{renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:true});}
 catch{status.textContent='La vista 3D requiere WebGL. Vuelve a abrir el visor si el navegador libera recursos.';dialog.addEventListener('close',()=>dialog.remove(),{once:true});return;}
 renderer.setPixelRatio(Math.min(devicePixelRatio,1.6));
 renderer.toneMapping=T.ACESFilmicToneMapping;installFx312(renderer,{radius:.3});
 const scene=new T.Scene(),camera=new T.PerspectiveCamera(40,1,.001,100),controls=new OrbitControls(camera,canvas);
 scene.add(new T.HemisphereLight('#eaf5ff','#8e7f66',2.3));
 const light=new T.DirectionalLight('#fff1db',3.1);light.position.set(2,4,3);scene.add(light);
 const select=dialog.querySelector('select'),slider=dialog.querySelector('input');
 const operation=dialog.querySelector('[data-operation]'),waveControl=dialog.querySelector('[data-wave-control]');
 const waveInput=waveControl.querySelector('input'),symbol=dialog.querySelector('[data-symbol]');
 const values={chopper:initial==='chopper'?initialValue:45,vvvf:initial==='inverter'?initialValue:30};
 function renderOperation(reset=false){
  const key=select.value,mode={chopper:'chopper',inverter:'vvvf',rect6:'rectifier',rect12:'rectifier'}[key];
  symbol.hidden=!['diode','scr','gto','igbt','filter','brake'].includes(key);
  symbol.innerHTML=symbol.hidden?'':symbol283(key);
  operation.hidden=!mode;
  if(!mode)return;
  waveControl.hidden=mode==='rectifier';
  if(reset&&mode!=='rectifier'){
   waveControl.querySelector('span').textContent=mode==='chopper'?'Ciclo de trabajo (%)':'Frecuencia fundamental (Hz)';
   waveInput.min=mode==='chopper'?5:1;
   waveInput.max=mode==='chopper'?95:90;
   waveInput.value=values[mode]??(mode==='chopper'?45:30);
  }
  const value=Number(waveInput.value),pulses=key==='rect12'?12:6;
  if(mode!=='rectifier')values[mode]=value;
  const wave=wave283(mode,value,pulses);
  operation.querySelector('[data-wave]').innerHTML=wave.markup;
  operation.querySelector('[data-wave-legend]').replaceChildren(...wave.legend.map(label=>{
   const item=document.createElement('span');item.textContent=label;return item;
  }));
  operation.querySelector('[data-wave-value]').textContent=mode==='chopper'
   ? `Tensión media ideal: ${(7.5*value).toFixed(1)} V`
   : mode==='vvvf'?`Frecuencia fundamental: ${value} Hz`:`Rizado: ${pulses*60} Hz para una red de 60 Hz`;
 }
 let model, generation=0;
 const draw=()=>renderer.render(scene,camera);
 function resize(){
  const {width,height}=canvas.getBoundingClientRect();
  if(!width||!height)return;
  renderer.setSize(width,height,false);camera.aspect=width/height;camera.updateProjectionMatrix();draw();
 }
 const observer=new ResizeObserver(resize);observer.observe(canvas);
 controls.addEventListener('change',draw);
 const dispose=model=>{
  model.root.removeFromParent();
  const assets=new Set();
  model.root.traverse(o=>{if(o.geometry)assets.add(o.geometry);for(const m of [o.material].flat().filter(Boolean)){
   assets.add(m);for(const value of Object.values(m))if(value?.isTexture)assets.add(value);
  }});
  assets.forEach(asset=>asset.dispose());
 };
 async function show(){
  const token=++generation,key=select.value;
  renderOperation(true);
  status.textContent='Cargando el equipo…';
  let next;
  try{
   if(key==='motor'||key==='rectifierGLB'){
    const asset=key==='motor'?`Motor_${train}_referencia94.glb.gz`:'revision142/subestacion142.glb.gz';
    const url=new URL(`models/${asset}`,import.meta.url);
    const response=await fetch(url);
    if(!response.ok)throw Error(response.status);
    const bytes=await new Response(response.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
    const root=(await new GLTFLoader().parseAsync(bytes,new URL('.',url).href)).scene;
    const parts=[];
    if(key==='motor')root.traverse(o=>{if(o.userData.motorExplode90)parts.push([o,o.position.clone(),new T.Vector3(...o.userData.motorExplode90)]);});
    else{
     const rectifier=root.getObjectByName('rectifier');
     if(!rectifier)throw Error('El GLB no contiene el rectificador');
     root.updateMatrixWorld(true);
     const assembly=new T.Group();
     assembly.attach(rectifier);
     root.traverse(o=>{o.visible=false;});
     root.visible=true;
     root.add(assembly);
    }
    next={root,explode(amount){for(const [o,start,offset] of parts)o.position.copy(start).addScaledVector(offset,amount);}};
   }else next=buildPower282(key);
   if(token!==generation){dispose(next);return;}
   if(model)dispose(model);
   model=next;scene.add(model.root);slider.value=0;
   model.explode(1);
   model.root.updateMatrixWorld(true);
   const bounds=new T.Box3();
   model.root.traverseVisible(o=>{if(o.isMesh){o.geometry.computeBoundingBox();bounds.union(o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld));}});
   const center=bounds.getCenter(new T.Vector3());
   const size=bounds.getSize(new T.Vector3());
   model.explode(0);
   controls.target.copy(center);
   camera.position.copy(center).addScaledVector(new T.Vector3(1,.8,1.45),Math.max(size.x,size.y,size.z,.2)*1.13);
   controls.update();draw();
   slider.disabled=key==='rectifierGLB';
   status.textContent=key==='motor'?'GLB del catálogo del simulador. Las dimensiones del motor son de referencia.':key==='rectifierGLB'?'Conjunto del GLB existente de la subestación. Para separar los puentes, elige una de las maquetas de 6 o 12 pulsos.':'Modelo didáctico en 3D. Montaje y dimensiones ilustrativos.';
  }catch(error){if(token===generation)status.textContent='No se pudo cargar el equipo seleccionado.';console.error(error);}
 }
 slider.oninput=()=>{model?.explode(Number(slider.value));draw();};
 waveInput.oninput=()=>renderOperation();
 select.onchange=show;
 if(catalog.some(([id])=>id===initial))select.value=initial;
 dialog.addEventListener('close',()=>{
  ++generation;observer.disconnect();controls.dispose();if(model)dispose(model);renderer.dispose();dialog.remove();
 },{once:true});
 resize();void show();
}
