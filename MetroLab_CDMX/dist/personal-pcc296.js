// Personal 296 de los Puestos Centrales de Control: reguladores, jefe de reguladores, despachador del
// P.D.C., técnicos y vigilante del elenco propio (MakeHuman CC0, movimientos CMU). Se colocan en los
// pupitres, tableros y gabinetes que ya dibuja pcc-building265 y trabajan en ciclo. Los muebles del
// edificio son ilustrativos (pupitres de consola de 0.95–1 m): quien teclea sentado usa una silla alta
// con aro para los pies. Las cantidades y posiciones son ambientación, no una plantilla real de turno.
import * as THREE from 'three';
import {GLTFLoader} from './vendor/GLTFLoader.js';
import {prepareNative296,createNative296} from './elenco296.js?v=313';

const STAFF_MODELS309=true; // personal con los modelos nuevos (MakeHuman) y movimientos de trabajo propios
const URL296=id=>'./models/personal/'+id+'296.glb.gz';
// Altura del teclado (y) y distancia al frente (z) que usa cada movimiento sentado, medidas al hacer los modelos.
const SEATED296={regulador:{seat:.405,desk:[.644,.390]},reguladora:{seat:.359,desk:[.704,.339]},despachador_energia:{seat:.405,desk:[.644,.390]}};
const WALL296=1.55,PANEL296={apretar:.875,revisar:.53};
const loads=new Map();
async function template(id){
 if(!loads.has(id))loads.set(id,(async()=>{
  const r=await fetch(URL296(id)+'?v=326',{signal:AbortSignal.timeout(45000)});if(!r.ok)throw Error(id+': HTTP '+r.status);
  const bytes=new Uint8Array(await r.arrayBuffer());
  const buf=bytes[0]===0x1f&&bytes[1]===0x8b?await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer():bytes.buffer;
  const g=await new GLTFLoader().parseAsync(buf,'');return prepareNative296(g,{name:id+'296',kind137:'staff'});
 })());
 return loads.get(id);
}
const flat=v=>new THREE.Vector3(v.x,0,v.z);
// Profundidad del mueble en la dirección `n` (en el espacio de su padre).
function halfDepth(o,n){const p=o.geometry?.parameters||{};const q=o.quaternion.clone().invert(),l=n.clone().applyQuaternion(q);return Math.abs(l.x)*(p.width||1)/2+Math.abs(l.z)*(p.depth||1)/2;}
function top(o){return o.position.y+(o.geometry?.parameters?.height||1)/2;}
function chair(parent,pos,yaw,seatY){
 const g=new THREE.Group();g.name='Silla_consola296';g.position.copy(pos);g.rotation.y=yaw;
 const dark=new THREE.MeshStandardMaterial({color:'#2b2f35',roughness:.6}),metal=new THREE.MeshStandardMaterial({color:'#9aa1a8',metalness:.7,roughness:.35});
 const add=(geo,m,y,z=0)=>{const o=new THREE.Mesh(geo,m);o.position.set(0,y,z);o.castShadow=o.receiveShadow=true;g.add(o);return o;};
 add(new THREE.BoxGeometry(.46,.07,.44),dark,seatY-.035,-.02);add(new THREE.BoxGeometry(.44,.5,.06),dark,seatY+.3,-.25);
 add(new THREE.CylinderGeometry(.025,.025,seatY-.1,10),metal,(seatY-.1)/2+.05);
 const ring=add(new THREE.TorusGeometry(.2,.012,6,24),metal,Math.max(.12,seatY-.42));ring.rotation.x=Math.PI/2;
 for(let k=0;k<5;k++){const leg=add(new THREE.BoxGeometry(.04,.03,.3),metal,.05);leg.rotation.y=k*Math.PI*2/5;leg.position.x=Math.sin(k*Math.PI*2/5)*.15;leg.position.z=Math.cos(k*Math.PI*2/5)*.15;}
 parent.add(g);return g;
}

// Planta de cada edificio: qué objeto atiende cada persona y con qué movimiento.
export function planStaff296(root,id){
 const by=n=>{const out=[];root.traverse(o=>{if(o.isMesh&&o.name===n)out.push(o);});return out;},one=n=>by(n)[0];
 const jobs=[];const add=(who,clip,obj,center,how)=>{if(obj)jobs.push({who,clip,obj,center,how});};
 if(id==='pcc1'){
  for(let c=1;c<=4;c++){const ds=by('Pupitre_regulacion_'+c);if(!ds.length)continue;const ctr=ds.reduce((s,o)=>s.add(o.position),new THREE.Vector3()).multiplyScalar(1/ds.length);
   add(c%2?'regulador':'reguladora','teclear_sentado',ds[2],ctr,'seated');add(c%2?'reguladora':'regulador',c===3?'contestar':'teclear_sentado',ds[4],ctr,c===3?'standing':'seated');}
  const pdc=one('Pupitre_PDC'),tab=one('Tablero_distribucion_PDC');
  add('despachador_energia','teclear_sentado',pdc,tab?.position.clone().setZ(tab.position.z+8),'seated');
  add('jefe_reguladores','explicar',tab,tab?.position.clone().setZ(tab.position.z+8),'wall');
  add('vigilante','telefono',one('Videovigilancia_consola'),new THREE.Vector3(12,0,-12),'front');
  const rel=by('Sala_relevadores');add('tecnico_electricista','revisar',rel[Math.min(rel.length-1,14)],new THREE.Vector3(-9,0,0),'panel');
  const tel=by('Telefonia');add('tecnica_telecom','revisar',tel[2],new THREE.Vector3(-12,0,0),'panel');
  const sw=by('Interruptor_15kV_fila4');add('tecnico_electricista','apretar',sw[6],new THREE.Vector3(0,0,-15),'panel');
 }else{
  const ring=new THREE.Vector3(0,0,0);
  for(const L of['1','2','3','4','5','6','7','8','9','A','B','12']){const ds=by('Pupitre_regulador_L'+L);if(ds.length)add(L.charCodeAt(0)%2?'regulador':'reguladora','teclear_sentado',ds[1],ring,'seated-out');}
  const panels=[];root.traverse(o=>{if(o.isMesh&&/^Tablero_control_optico_L/.test(o.name))panels.push(o);});
  if(panels[2])add('jefe_reguladores','explicar',panels[2],ring,'wall');
  add('tecnica_telecom','revisar',by('Gabinete_respaldo_CBTC')[2],new THREE.Vector3(0,0,-2),'panel');
 }
 return jobs;
}

class Staff296{
 constructor(view){this.view=view;this.people=[];this.ready=this.place(view.root,view.id).catch(e=>{console.warn('Personal del P.C.C. no disponible',e);});}
 async place(root,id){
  const jobs=planStaff296(root,id),ids=[...new Set(jobs.map(j=>j.who))];
  const tpl=Object.fromEntries(await Promise.all(ids.map(async i=>[i,await template(i)])));
  if(this.view.root!==root)return;
  let n=0;
  for(const j of jobs){const t=tpl[j.who];if(!t?.clips296?.[j.clip])continue;const it=createNative296(t),o=j.obj,parent=o.parent;
   o.updateMatrix();const D=flat(o.position),toC=flat(j.center||new THREE.Vector3()).sub(D);let nrm=toC.lengthSq()>1e-4?toC.normalize():new THREE.Vector3(0,0,1);
   if(j.how==='seated-out')nrm=flat(j.center).sub(D).normalize(); // anillo: el pupitre mira al centro, la persona entre ambos
   const hd=halfDepth(o,nrm),floorY=o.position.y-(o.geometry?.parameters?.height||1)/2;let dist,lift=0;
   if(/^seated/.test(j.how)){const s=SEATED296[j.who];dist=hd-.12+s.desk[1];lift=Math.max(0,top(o)-s.desk[0]-.02);}
   else if(j.how==='wall')dist=hd+WALL296;else if(j.how==='panel')dist=hd+(PANEL296[j.clip]||.6);else dist=hd+.55;
   const P=D.clone().add(nrm.clone().multiplyScalar(dist)),yaw=Math.atan2(D.x-P.x,D.z-P.z);
   it.root.position.set(P.x,floorY+lift,P.z);it.root.rotation.y=yaw;it.root.name='Personal296_'+j.who;parent.add(it.root);
   if(lift>0)chair(parent,new THREE.Vector3(P.x,floorY,P.z),yaw,SEATED296[j.who].seat+lift);
   const act=it.actions[j.clip];act.play();act.time=(n*2.37)%act.getClip().duration;it.mixer.update(0);
   it.root.traverse(m=>{if(m.isMesh)m.castShadow=true;});this.people.push(it);n++;}
  this.view.root.userData.staff296=this.people.length;
 }
 update(dt){for(const it of this.people)if(it.root.parent?.visible!==false)it.mixer.update(dt);}
}
export function staffPcc296(view){if(!STAFF_MODELS309){view.staff296={people:[],ready:Promise.resolve(),update(){}};globalThis.pccStaff296=view.staff296;return view.staff296;}view.staff296=new Staff296(view);globalThis.pccStaff296=view.staff296;return view.staff296;}
