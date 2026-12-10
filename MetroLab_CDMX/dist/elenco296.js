// Elenco 296: pasajeros nuevos hechos con MakeHuman (CC0) en Blender, con esqueleto de 63 huesos,
// dedos, párpados, mandíbula y movimientos capturados (CMU) ya retocados: caminar, de pie, sentado,
// agarrado del tubo vertical y con celular. Este módulo prepara cada modelo y lo posa según el estado
// que da la simulación (caminar, esperar, sentarse, agarrarse) sin tocar los módulos protegidos.
import * as THREE from 'three';

const M='./models/personajes/';
// kind137 conserva las clases que ya usa la simulación para elegir modelo.
export const ELENCO296=[
 ['oficinista_hombre','man'],['trabajador_obra','man'],['senor_chamarra','man'],['adulto_mayor','man'],
 ['joven_cuello_alto','man'],['senor_acolchada','man'],['joven_short','man'],
 ['oficinista_mujer','woman'],['senora','woman'],['joven_mujer','woman'],['joven_cuadros','woman'],
 ['chica_sudadera','woman'],['chica_overol','woman'],['chica_vestido','woman'],['senora_falda','woman'],
 ['estudiante_hombre','student-man'],['estudiante_secundaria','student-man'],['estudiante_mujer','student-woman'],
 ['nino','child'],['mama','parent']
].map(([id,kind])=>({name:id+'296',url:M+id+'296.glb.gz',kind137:kind,imported137:true,native296:true}));

// Los huesos del elenco siguen la convención del motor (pelvis, thigh_l…); los módulos anteriores
// esperan otros nombres. Solo se dan alias para lectura (velocidad de paso, contactos).
const ALIAS296={Hips:'pelvis',Spine:'spine_02',Chest:'spine_03',Head:'head',
 UpperLeg_L:'thigh_l',UpperLeg_R:'thigh_r',LowerLeg_L:'calf_l',LowerLeg_R:'calf_r',Foot_L:'foot_l',Foot_R:'foot_r',
 UpperArm_L:'upperarm_l',UpperArm_R:'upperarm_r',LowerArm_L:'lowerarm_l',LowerArm_R:'lowerarm_r',Hand_L:'hand_l',Hand_R:'hand_r'};
export const CHILD_SCALE296=.72; // la simulación reduce a los niños; el modelo ya trae su estatura

const _v=new THREE.Vector3(),_w=new THREE.Vector3(),_q=new THREE.Quaternion(),_p=new THREE.Quaternion();
function hashOf(text){let h=2166136261;for(const c of String(text)){h^=c.charCodeAt(0);h=Math.imul(h,16777619);}return h>>>0;}
const world=(bone,out=new THREE.Vector3())=>bone.getWorldPosition(out);

// Pone el hueso con una orientación de mundo dada, respetando a su padre.
function setWorldQuat(bone,q){bone.parent.getWorldQuaternion(_p);bone.quaternion.copy(_p.invert().multiply(q));bone.updateMatrixWorld(true);}
// Gira el hueso para que la dirección de mundo `from` pase a `to`.
function aim(bone,from,to){
 if(from.lengthSq()<1e-10||to.lengthSq()<1e-10)return;
 _q.setFromUnitVectors(from.clone().normalize(),to.clone().normalize());
 bone.getWorldQuaternion(_p);setWorldQuat(bone,_q.multiply(_p));
}
// Dos huesos (brazo o pierna) hacia un objetivo, conservando el plano de flexión que trae el movimiento.
export function twoBone296(a,b,c,target,hint){
 const A=world(a),B=world(b),C=world(c),l1=A.distanceTo(B),l2=B.distanceTo(C);
 const d=Math.min(target.distanceTo(A),(l1+l2)*.999),u=target.clone().sub(A).normalize();
 const ca=THREE.MathUtils.clamp((l1*l1+d*d-l2*l2)/(2*l1*d),-1,1),ang=Math.acos(ca);
 const pole=(hint||B).clone().sub(A);pole.sub(u.clone().multiplyScalar(pole.dot(u)));
 if(pole.lengthSq()<1e-8)pole.set(0,0,1).sub(u.clone().multiplyScalar(u.z));pole.normalize();
 const B2=A.clone().add(u.clone().multiplyScalar(Math.cos(ang)*l1)).add(pole.multiplyScalar(Math.sin(ang)*l1));
 const T2=A.clone().add(u.clone().multiplyScalar(d));
 aim(a,B.clone().sub(A),B2.clone().sub(A));
 const B3=world(b),C3=world(c);aim(b,C3.clone().sub(B3),T2.clone().sub(B3));
}


// Realismo 297: acabado de materiales. Los modelos traen una textura por pieza; aquí se añade lo que una textura
// sola no da: poros en la piel y algo de luz que la atraviesa, ojos húmedos, tela con trama y brillo suave en los
// bordes, y pelo con brillo menos plástico. Todo es procedural y compartido; no cambia la geometría ni la animación.
const DETAIL297={};
function detailMap297(kind){
 if(DETAIL297[kind])return DETAIL297[kind];
 const N=256,h=new Float32Array(N*N);let seed=kind==='piel'?7:13;const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647;
 const noise=new Float32Array(N*N);for(let i=0;i<noise.length;i++)noise[i]=rnd();
 const at=(x,y)=>noise[((y+N)%N)*N+((x+N)%N)];
 for(let y=0;y<N;y++)for(let x=0;x<N;x++){
  // Suavizado de 3×3 para que el ruido sea fino pero no granulado.
  let v=0;for(let j=-1;j<=1;j++)for(let i=-1;i<=1;i++)v+=at(x+i,y+j)*(i===0&&j===0?2:1);v/=10;
  const g=(cx,cy,f)=>{const X=x/f,Y=y/f,x0=Math.floor(X),y0=Math.floor(Y),fx=X-x0,fy=Y-y0,sm=t=>t*t*(3-2*t),a=at(x0*f%N|0,y0*f%N|0),b=at((x0+1)*f%N|0,y0*f%N|0),c=at(x0*f%N|0,(y0+1)*f%N|0),d=at((x0+1)*f%N|0,(y0+1)*f%N|0);return a+(b-a)*sm(fx)+(c-a)*sm(fy)+(a-b-c+d)*sm(fx)*sm(fy);};
  h[y*N+x]=kind==='piel'?v*.7+g(0,0,16)*.3:(.5+.5*Math.sin(x*Math.PI/2))*(.5+.5*Math.sin(y*Math.PI/2))*.35+v*.15+g(0,0,32)*.9+g(0,0,12)*.4;}
 const d=new Uint8Array(N*N*4),k=kind==='piel'?3.2:4.5;
 for(let y=0;y<N;y++)for(let x=0;x<N;x++){
  const dx=h[y*N+(x+1)%N]-h[y*N+(x+N-1)%N],dy=h[((y+1)%N)*N+x]-h[((y+N-1)%N)*N+x],l=Math.hypot(dx*k,dy*k,1),o=(y*N+x)*4;
  d[o]=Math.round((-dx*k/l*.5+.5)*255);d[o+1]=Math.round((-dy*k/l*.5+.5)*255);d[o+2]=Math.round((1/l*.5+.5)*255);d[o+3]=255;}
 const t=new THREE.DataTexture(d,N,N,THREE.RGBAFormat);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.magFilter=THREE.LinearFilter;t.minFilter=THREE.LinearMipmapLinearFilter;
 t.repeat.set(kind==='piel'?10:8,kind==='piel'?10:8);t.generateMipmaps=true;t.anisotropy=4;t.needsUpdate=true;return DETAIL297[kind]=t;
}
function physical297(m){const p=new THREE.MeshPhysicalMaterial();THREE.MeshStandardMaterial.prototype.copy.call(p,m);p.name=m.name;return p;}
export function finishMaterial297(m){
 if(m.userData?.acabado297)return m;
 let out=m;
 if(/^piel/.test(m.name)){
  out=physical297(m);out.roughness=.78;out.metalness=0;out.envMapIntensity=.18;
  out.normalMap=detailMap297('piel');out.normalScale=new THREE.Vector2(.3,.3);
  // Dispersión bajo la piel, simulada: las sombras no quedan negras sino con el tono de la piel.
  if(m.map){out.emissive=new THREE.Color(0xffffff);out.emissiveMap=m.map;out.emissiveIntensity=.085;}
  out.sheen=.5;out.sheenRoughness=.8;out.sheenColor=new THREE.Color(0xffe4d4); // vello fino
  out.specularIntensity=.3;
 }else if(/^ojos/.test(m.name)){
  out=physical297(m);out.roughness=.22;out.clearcoat=1;out.clearcoatRoughness=.04;out.envMapIntensity=.9;
 }else if(/^ropa/.test(m.name)){
  out=physical297(m);out.roughness=1;out.metalness=0;out.envMapIntensity=.12;out.specularIntensity=.25;
  out.normalMap=detailMap297('tejido');out.normalScale=new THREE.Vector2(.22,.22);
  out.sheen=.35;out.sheenRoughness=.8;out.sheenColor=m.color?m.color.clone().lerp(new THREE.Color(0xffffff),.35):new THREE.Color(0xffffff);
 }else if(/^(pelo|mechones)/.test(m.name)){
  m.roughness=.7;m.metalness=0;m.envMapIntensity=.25;
 }
 out.userData={...(out.userData||{}),acabado297:true};if(out!==m)out.needsUpdate=true;return out;
}

// Mide una vez lo que el modelo necesita para posarse: mano del tubo, altura del asiento del movimiento
// y velocidad natural del paso.
export function prepareNative296(gltf,record){
 const t=gltf;t.native296=true;t.imported137=true;t.kind137=record.kind137;t.student137=/student/.test(record.kind137||'');
 t.carryingInfant138=false;t.name=record.name;
 const done297=new Map(),fin297=m=>{if(!done297.has(m))done297.set(m,finishMaterial297(m));return done297.get(m);};
 t.scene.traverse(o=>{
  if(!o.isMesh)return;o.castShadow=true;o.frustumCulled=false;
  // Los modelos viajan cuantizados (enteros de 16 bits) para pesar menos; la multitud lejana reescribe
  // posiciones ya deformadas en metros, así que en memoria se usan flotantes con los mismos valores.
  for(const name of ['position','normal','uv']){const at=o.geometry.getAttribute(name);if(!at||at.array instanceof Float32Array)continue;
   const f=new Float32Array(at.count*at.itemSize);for(let i=0;i<at.count;i++)for(let c=0;c<at.itemSize;c++)f[i*at.itemSize+c]=at.getComponent(i,c);
   o.geometry.setAttribute(name,new THREE.BufferAttribute(f,at.itemSize));}
  o.material=Array.isArray(o.material)?o.material.map(m=>fin297(m)):fin297(o.material);
  for(const m of Array.isArray(o.material)?o.material:[o.material]){
   if(/^(pelo|mechones)/.test(m.name)){m.alphaTest=/^pelo/.test(m.name)?.3:.4;m.transparent=false;m.depthWrite=true;m.side=THREE.DoubleSide;m.alphaToCoverage=true;m.forceSinglePass=true;}
   if(/^piel/.test(m.name)){m.metalness=0;m.envMapIntensity=.4;}
   if(m.map)m.map.anisotropy=Math.max(4,m.map.anisotropy||1);
  }
 });
 const clips=Object.fromEntries(t.animations.map(a=>[a.name,a]));t.clips296=clips;
 t.walkDuration137=clips.Walk?.duration||1;
 const probe=createNative296(t),{bones,mixer,body}=probe;
 const sample=(clip,time)=>{mixer.stopAllAction();const act=mixer.clipAction(clip);act.reset().play();act.time=time;mixer.update(0);body.updateMatrixWorld(true);};
 const pole=clips.tubo;
 if(pole){sample(pole,pole.duration*.4);t.gripSide296=world(bones.hand_l).y>world(bones.hand_r).y?'l':'r';}
 const seat=clips.sentado||clips.sentado_celular;
 if(seat){sample(seat,seat.duration*.5);const tl=world(bones.thigh_l),tr=world(bones.thigh_r),pv=world(bones.pelvis);
  t.seatTop296=Math.min(tl.y,tr.y)-.095;t.seatPelvis296={x:pv.x,z:pv.z};}
 // Velocidad natural del paso: avance del pie respecto a la cadera en un ciclo.
 if(clips.Walk){let lo=Infinity,hi=-Infinity;for(let i=0;i<24;i++){sample(clips.Walk,i/24*clips.Walk.duration);lo=Math.min(lo,world(bones.foot_l).z-world(bones.pelvis).z);hi=Math.max(hi,world(bones.foot_l).z-world(bones.pelvis).z);}
  t.walkSpeed296=hi-lo>.1?2*(hi-lo)/clips.Walk.duration:1.2;}
 mixer.stopAllAction();
 return t;
}

export function createNative296(template){
 const root=new THREE.Group(),body=template.scene.clone(true);root.add(body);
 // Cada copia tiene su esqueleto: la geometría y los materiales se comparten.
 const map=new Map();(function pair(a,b){map.set(a,b);a.children.forEach((c,i)=>pair(c,b.children[i]));})(template.scene,body);
 const skel=new Map();
 template.scene.traverse(o=>{if(!o.isSkinnedMesh)return;const mesh=map.get(o);let s=skel.get(o.skeleton);
  if(!s){s=o.skeleton.clone();s.bones=o.skeleton.bones.map(b=>map.get(b));skel.set(o.skeleton,s);}
  mesh.skeleton=s;mesh.bind(s,o.bindMatrix);mesh.frustumCulled=false;});
 if(template.kind137==='child')body.scale.setScalar(1/CHILD_SCALE296);
 const bones={};body.traverse(o=>{if(o.isBone)bones[o.name]=o;});
 for(const [alias,name]of Object.entries(ALIAS296))if(bones[name]&&!bones[alias])bones[alias]=bones[name];
 const rest=new Map([...new Set(Object.values(bones))].map(b=>[b,{position:b.position.clone(),quaternion:b.quaternion.clone()}]));
 const mixer=new THREE.AnimationMixer(body),clips=template.clips296||Object.fromEntries(template.animations.map(a=>[a.name,a]));
 const actions=Object.fromEntries(Object.entries(clips).map(([k,c])=>[k,mixer.clipAction(c)]));
 // Los mechones finos solo se ven bien de cerca; en la multitud lejana queda la capa de pelo de abajo.
 const near=[];body.traverse(o=>{if(o.isMesh&&/_mechones/.test(o.name))near.push(o);});
 return {root,body,bones,rest,mixer,actions,idle:clips.Idle,walk:clips.Walk,template,wardrobeMaterials:[],lod119:{near,distant:[],far:null},native296:true};
}


// Vida propia sobre el movimiento capturado (297): respiración, la cabeza que mira alrededor, el peso que pasa de una
// pierna a la otra y, al caminar, el torso que acompaña el paso. Cada persona lleva su propia fase y su propio ritmo.
const _e297=new THREE.Euler(),_q297=new THREE.Quaternion();
function spin297(bone,x,y,z){if(!bone)return;_e297.set(x,y,z);bone.quaternion.multiply(_q297.setFromEuler(_e297));}
export function life297(item,h,time,stand,seated,walk){
 const {bones}=item,p1=(h%628)/100,p2=((h>>>5)%628)/100,p3=((h>>>11)%628)/100,r=.85+((h>>>17)%100)/330;
 const t=time*r;
 if(stand>1e-3){
  const sw=Math.sin(t*.37+p1);
  spin297(bones.pelvis,0,0,.03*sw*stand);spin297(bones.spine_01,0,0,-.018*sw*stand);
  spin297(bones.spine_03,.014*Math.sin(t*1.5+p2)*stand,0,0);
  const look=.30*Math.sin(t*.23+p2)+.14*Math.sin(t*.71+p3);
  spin297(bones.neck_01,.03*Math.sin(t*.41+p3)*stand,look*.4*stand,0);spin297(bones.head,.05*Math.sin(t*.53+p1)*stand,look*.6*stand,.03*Math.sin(t*.29+p2)*stand);
 }
 if(seated>1e-3){
  spin297(bones.spine_03,.012*Math.sin(t*1.4+p2)*seated,0,0);
  spin297(bones.head,.04*Math.sin(t*.5+p1)*seated,.18*Math.sin(t*.19+p2)*seated,0);
 }
 if(walk>1e-3){
  const c=(item.walkTime296/(item.template.walkDuration137||1))*Math.PI*2;
  spin297(bones.spine_02,0,.07*Math.sin(c)*walk,.025*Math.cos(c)*walk);spin297(bones.head,0,-.04*Math.sin(c)*walk,0);
 }
}

// Pesos de cada movimiento a partir del estado del actor; los tiempos van por separado para que el paso
// avance con la distancia recorrida y la espera con el reloj.
export function poseNative296(item,actor,time){
 const {root,body,bones,rest,mixer,actions,template:t}=item;
 for(const [b,r]of rest){b.position.copy(r.position);b.quaternion.copy(r.quaternion);}
 mixer.stopAllAction();
 const fresh=item.poseId116!==actor.id||item.poseTime116===undefined||time<item.poseTime116;
 const dt=fresh?0:Math.min(.1,Math.max(0,time-item.poseTime116));item.poseId116=actor.id;item.poseTime116=time;
 const seated=actor.pose==='seated',moving=Boolean(actor.moving&&!seated);
 item.walkBlend116=fresh?(moving?1:0):THREE.MathUtils.lerp(item.walkBlend116??0,moving?1:0,1-Math.exp(-10*dt));
 const h=hashOf(actor.id);
 // Variedad estable por persona: parte de quienes esperan miran el celular, cada quien a su ritmo.
 const phone=actions.celular&&(h%5)<2,seatClip=actions.sentado_celular&&(h>>>3)%2===0?'sentado_celular':actions.sentado?'sentado':'sentado_celular';
 const gripping=!seated&&!moving&&actor.pose==='standing'&&actor.grip&&actor.modelType!=='child'&&actions.tubo;
 const grip=gripping?(actor.gripBlend??1):0,seatW=seated?(actor.seatBlend??1):0,walk=seated?0:item.walkBlend116;
 const stand=Math.max(0,1-walk)*(1-seatW);
 const speed=Number(actor.speed),rate=Number.isFinite(speed)&&speed>0?THREE.MathUtils.clamp(speed/((t.walkSpeed296||1.2)*(actor.modelType==='child'?CHILD_SCALE296:1)),.55,1.6):1;
 item.walkTime296=fresh||item.walkTime296===undefined?time+(h%997)/997*t.walkDuration137:item.walkTime296+dt*rate;
 const offset=(h%1000)/1000*8;
 const use=(name,w,tm)=>{const a=actions[name];if(!a||w<=1e-4)return;a.reset().setEffectiveWeight(w).play();a.time=tm%a.getClip().duration;};
 use('Walk',walk,item.walkTime296);
 use(phone?'celular':'Idle',stand*(1-grip),time+offset);
 use('tubo',stand*grip,time+offset);
 use(seatClip,seatW,time+offset);
 // Manos y cara (312g): los dedos siempre sueltos y curvados; con el tubo, el puño cerrado en el lado que agarra.
 // El peso es alto a propósito: Idle y Walk también mueven los dedos y el mezclador promedia por pesos.
 {const side=t.gripSide296||'r',other=side==='r'?'l':'r',hold=grip>.02;
  use('dedos_relajados',hold?0:10,0);
  if(hold){use('dedos_poste_'+side,10*grip,0);if(actions.dedos_relajados){const a=actions.dedos_relajados;a.reset().setEffectiveWeight(10).play();a.time=0;}}
  // Una expresión por turno de ~11 s para cada persona, con entrada y salida suaves; no se repite la misma seguida.
  const EXP=['cara_serio','cara_cansado','cara_feliz','cara_sorpresa','cara_triste','cara_hablar'],T=11,slot=Math.floor((time+offset*3)/T),ph=((time+offset*3)/T)%1;
  const hs=hashOf(actor.id+':'+slot);
  if(hs%3===0&&walk<.5){const name=EXP[(hs>>>4)%EXP.length],env=Math.sin(Math.PI*Math.min(1,ph*1.15));use(name,6*env*env,name==='cara_hablar'?time:0);}
 }
 mixer.update(0);mixer.time=time; // el reloj del mezclador avanza aunque cada movimiento lleve su propio tiempo
 life297(item,h,time,stand*(1-grip),seatW,walk);
 body.position.set(0,0,0);
 const k=actor.modelType==='child'?CHILD_SCALE296:1;
 root.position.set(actor.x,actor.y,actor.z);root.rotation.set(0,actor.yaw||0,0);root.scale.setScalar(k);
 if(seatW>0&&t.seatTop296!==undefined){
  // El asiento del coche está más alto que el del movimiento capturado: el cuerpo sube y las piernas
  // se abren para que los pies sigan en el piso. La cadera queda unos 5 cm delante del centro del asiento.
  root.updateMatrixWorld(true);
  const feet=['l','r'].map(s=>world(bones['foot_'+s]));
  const seatRel=((actor.seatHeight??actor.y+.505)-actor.y)/k;
  const lift=(seatRel-t.seatTop296/k)*seatW,back=((t.seatPelvis296?.z||0)-.05)/k*seatW;
  body.position.set(-(t.seatPelvis296?.x||0)/k*seatW,lift,-back);
  root.updateMatrixWorld(true);
  for(const [i,s]of['l','r'].entries()){const knee=world(bones['calf_'+s]);knee.add(_w.set(0,0,.3).applyQuaternion(root.quaternion));twoBone296(bones['thigh_'+s],bones['calf_'+s],bones['foot_'+s],feet[i],knee);}
 }
 if(grip>0)reachPole296(item,actor.grip,grip);else{item.gripPoint=null;item.gripTarget=null;}
 root.updateMatrixWorld(true);
}

// Lleva la mano que agarra el tubo al tubo real del coche: el puño conserva la forma del movimiento y
// gira con el brazo para seguir rodeando el tubo.
const FINGERS296=['index_02','middle_02','ring_02','thumb_02'];
export function reachPole296(item,target,blend=1){
 const {root,bones,template:t}=item,s=t.gripSide296||'r';
 const up=bones['upperarm_'+s],low=bones['lowerarm_'+s],hand=bones['hand_'+s];if(!up||!low||!hand)return;
 root.updateMatrixWorld(true);
 const W=world(hand),S=world(up),G=new THREE.Vector3();
 for(const f of FINGERS296){const b=bones[f+'_'+s];if(b)G.add(world(b,_v));}G.multiplyScalar(1/FINGERS296.length);
 const goal=new THREE.Vector3(target.x,target.y,target.z);
 const a0=Math.atan2(G.x-S.x,G.z-S.z),a1=Math.atan2(goal.x-S.x,goal.z-S.z);
 const yaw=new THREE.Quaternion().setFromAxisAngle(_w.set(0,1,0),(a1-a0)*blend);
 const handQ=hand.getWorldQuaternion(new THREE.Quaternion()),off=G.clone().sub(W);
 const wantG=G.clone().lerp(goal,blend),wrist=wantG.clone().sub(off.clone().applyQuaternion(yaw));
 const elbow=world(low).add(_w.set(0,-.15,0));
 twoBone296(up,low,hand,wrist,elbow);
 setWorldQuat(hand,yaw.multiply(handQ));
 // Punto real del puño después del ajuste (para medir qué tan bien llega al tubo).
 G.set(0,0,0);for(const f of FINGERS296){const b=bones[f+'_'+s];if(b)G.add(world(b,_v));}G.multiplyScalar(1/FINGERS296.length);
 item.gripPoint=G;item.gripTarget=goal;
}

// Espacio personal 296. La simulación de flujos (módulos protegidos) a veces deja a dos personas en el
// mismo punto: la fila que espera en la puerta, quien cruza el andén entre la gente o quien sube y pasa
// por donde otro ya está parado. Aquí solo se corrige lo que se dibuja: cada persona se aparta hasta
// 30 cm de quien invade su espacio, con un deslizamiento suave para que no tiemble. No cambia la
// posición lógica, los asientos, los tubos ni los conteos. Sentados y agarrados al tubo no se mueven;
// un niño y el adulto que lo lleva (id e id:child) pueden ir juntos.
export class PersonalSpace296{
 constructor(){this.offsets=new Map();this.time=undefined;this.stats={pairs:0,fixed:0};}
 radius(a){return a.modelType==='child'?.17:.23;}
 apply(actors,time){
  const dt=this.time===undefined||time<this.time?0:Math.min(.25,time-this.time),first=this.time===undefined;this.time=time;
  const live=new Set(),pts=[],grid=new Map(),C=.5,key=(x,z)=>Math.floor(x/C)+':'+Math.floor(z/C);
  for(const a of actors){if(!a?.id||!Number.isFinite(a.x)||!Number.isFinite(a.z))continue;live.add(a.id);
   const fixed=a.pose==='seated'||(!a.moving&&a.grip);
   const o=this.offsets.get(a.id)||{x:0,z:0},p={a,fixed,w:fixed?0:a.moving?1:.6,x:a.x+(fixed?0:o.x),z:a.z+(fixed?0:o.z),o,grp:(a.location||'')+'|'+(a.carAnchor211?.car??'')+'|'+Math.round(a.y*2)};
   pts.push(p);const k=key(p.x,p.z);if(!grid.has(k))grid.set(k,[]);grid.get(k).push(p);}
  let pairs=0;
  for(let it=0;it<3;it++)for(const p of pts){if(p.fixed)continue;const i=Math.floor(p.x/C),j=Math.floor(p.z/C);
   for(let di=-1;di<=1;di++)for(let dj=-1;dj<=1;dj++)for(const q of grid.get((i+di)+':'+(j+dj))||[]){
    if(q===p||q.grp!==p.grp)continue;const a=p.a.id,b=q.a.id;if(b.startsWith(a+':')||a.startsWith(b+':'))continue;
    let dx=p.x-q.x,dz=p.z-q.z,d=Math.hypot(dx,dz);const R=this.radius(p.a)+this.radius(q.a);if(d>=R)continue;
    if(d<1e-4){const h=(a<b?1:-1);dx=Math.cos(h)*1e-3;dz=Math.sin(h)*1e-3;d=1e-3;}
    const share=q.fixed?1:p.w/(p.w+q.w||1),push=(R-d)*share*.5;p.x+=dx/d*push;p.z+=dz/d*push;if(it===0)pairs++;}}
  const k=first?1:1-Math.exp(-8*dt),out=[];
  for(const p of pts){if(p.fixed){out.push(p.a);this.offsets.delete(p.a.id);continue;}
   let tx=p.x-p.a.x,tz=p.z-p.a.z;const m=Math.hypot(tx,tz);if(m>.3){tx*=.3/m;tz*=.3/m;}
   // Sin conflicto el desplazamiento vuelve a cero poco a poco.
   const o=p.o;o.x+=(tx*.97-o.x)*k;o.z+=(tz*.97-o.z)*k;
   if(Math.abs(o.x)+Math.abs(o.z)<.002){this.offsets.delete(p.a.id);out.push(p.a);continue;}
   this.offsets.set(p.a.id,o);out.push({...p.a,x:p.a.x+o.x,z:p.a.z+o.z,space296:true});}
  for(const id of this.offsets.keys())if(!live.has(id))this.offsets.delete(id);
  this.stats={pairs,shifted:this.offsets.size};
  return out;
 }
}
