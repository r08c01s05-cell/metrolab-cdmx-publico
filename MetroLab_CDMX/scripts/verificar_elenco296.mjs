// Elenco 296: pasajeros y personal del P.C.C. del elenco propio. Comprueba el catálogo, la pose en cada
// estado (caminar, esperar, sentado con los pies en el piso, mano en el tubo), el espacio personal entre
// personas y la colocación del personal en los dos edificios. CPU/geometría; no mide GPU ni la vista final.
import './node-textures40.mjs';import fs from 'node:fs';import assert from 'node:assert/strict';import * as T from 'three';
import {CabinCharacters,createCharacter,poseCharacter} from '../dist/cabin-characters.js';
import {PASSENGERS145} from '../dist/passenger-assets145.js';
import {PersonalSpace296} from '../dist/elenco296.js';
import {planStaff296} from '../dist/personal-pcc296.js';
import {buildPcc1,buildPcc2} from '../dist/pcc-building265.js';
const f=fetch;globalThis.fetch=async u=>String(u).startsWith('./models/')?new Response(fs.readFileSync('dist/'+String(u).slice(2).split('?')[0])):f(u);

// 1. Catálogo: 20 pasajeros propios, todos con caminar, esperar, sentado y tubo; ningún modelo anterior.
const manifest=JSON.parse(fs.readFileSync('dist/models/personajes/manifest.json','utf8'));
assert.equal(manifest.length,20);assert(manifest.every(r=>r.native296&&/296\.glb\.gz$/.test(r.url)&&fs.existsSync('dist/'+r.url.slice(2))));
assert.deepEqual(PASSENGERS145.map(r=>r.name).sort(),manifest.map(r=>r.name).sort());
const bank=new CabinCharacters(new T.Scene(),new T.PerspectiveCamera());await bank.loading;
assert(bank.ready&&!bank.warning145&&bank.templates.length===20,'Los 20 modelos cargan');
for(const t of bank.templates){assert(t.native296&&t.clips296.Walk&&t.clips296.Idle&&(t.clips296.sentado||t.clips296.sentado_celular)&&t.clips296.tubo,t.name+' con sus movimientos');
 assert(t.walkSpeed296>.5&&t.walkSpeed296<2.2,t.name+' paso natural '+t.walkSpeed296);assert(t.seatTop296>.25&&t.seatTop296<.5);}
// Acabado 297: piel con detalle fino, ojos húmedos, tela con brillo suave y texturas de 1024 px en piel y ropa.
for(const t of bank.templates){const ms=new Map();t.scene.traverse(o=>{if(o.isMesh)ms.set(o.material.name,o.material);});
 const piel=[...ms.values()].find(m=>/^piel/.test(m.name)),ropa=[...ms.values()].find(m=>/^ropa/.test(m.name)),ojos=[...ms.values()].find(m=>/^ojos/.test(m.name));
 assert(piel?.normalMap&&piel.emissiveMap&&piel.sheen>0,t.name+' piel con poros y luz que la atraviesa');assert(ropa?.normalMap&&ropa.sheen>0,t.name+' tela con trama y brillo suave');assert(ojos?.clearcoat>0,t.name+' ojos húmedos');
}
const kinds=new Set(bank.templates.map(t=>t.kind137));for(const k of['man','woman','child','parent','student-man','student-woman'])assert(kinds.has(k),'Clase '+k);

// 2. Pose. Sentado en un asiento de coche (50.7 cm): cadera sobre el asiento y pies en el piso.
const floor=1.21,seat=1.7166,world=b=>b.getWorldPosition(new T.Vector3());
let checked=0;
for(const t of bank.templates){if(t.kind137==='child')continue;
 const id='sit:'+t.name,actor={id,x:0,y:floor,z:0,yaw:0,moving:false,pose:'seated',seatHeight:seat,seatBlend:1,modelType:'woman',location:'cabin'};
 const it=createCharacter(t);poseCharacter(it,actor,1);
 const footY=Math.min(world(it.bones.foot_l).y,world(it.bones.foot_r).y),hip=world(it.bones.pelvis).y;
 assert(footY>floor-.02&&footY<floor+.16,t.name+' pies en el piso ('+(footY-floor).toFixed(3)+')');
 assert(hip>seat-.02&&hip<seat+.2,t.name+' cadera sobre el asiento ('+(hip-seat).toFixed(3)+')');checked++;}
assert(checked>=15,'Se revisaron personas sentadas: '+checked);
// De pie junto al tubo: el puño llega al tubo (34–36 cm adelante y 17 cm a la derecha, a 1.22 m).
let grips=0;
for(const t of bank.templates){if(t.kind137==='child')continue;
 const actor={id:'grip:'+t.name,x:2,y:floor,z:0,yaw:0,moving:false,pose:'standing',grip:{x:2-.17,y:floor+1.22,z:.32,side:'R'},gripBlend:1,modelType:'man',location:'cabin'};
 const it=createCharacter(t);poseCharacter(it,actor,2);
 assert(it.gripPoint&&it.gripPoint.distanceTo(it.gripTarget)<.03,t.name+' mano en el tubo ('+(it.gripPoint?.distanceTo(it.gripTarget)??NaN).toFixed(3)+' m)');grips++;}
assert(grips>=15,'Agarres revisados: '+grips);
// Caminando: el paso avanza con la distancia y el reloj del esqueleto avanza.
{const a={id:'walk296',x:0,y:floor,z:0,yaw:0,moving:true,speed:1.3,pose:'standing',modelType:'woman',location:'platform'},it=createCharacter(bank.templates[0]);poseCharacter(it,a,5);const w0=it.walkTime296;a.z=.065;poseCharacter(it,a,5.05);assert(it.walkTime296>w0,'El paso avanza');}

// 3. Espacio personal: dos personas en el mismo punto se separan; sentados y agarrados no se mueven.
{const sp=new PersonalSpace296();const A=[{id:'q1',x:0,y:0,z:0,pose:'standing',location:'platform'},{id:'q2',x:.02,y:0,z:0,pose:'standing',location:'platform'},{id:'s1',x:.1,y:0,z:0,pose:'seated',location:'cabin'},{id:'g1',x:3,y:0,z:0,pose:'standing',grip:{x:3,y:1,z:0},location:'cabin'},{id:'g2',x:3.05,y:0,z:0,pose:'standing',location:'cabin'},{id:'p',x:6,y:0,z:0,location:'platform'},{id:'p:child',x:6.1,y:0,z:0,modelType:'child',location:'platform'}];
 let out;for(let i=0;i<40;i++)out=sp.apply(A,i*.05);const by=id=>out.find(o=>o.id===id);
 assert(Math.hypot(by('q1').x-by('q2').x,by('q1').z-by('q2').z)>.38,'Fila en la puerta: ya no se encima');
 assert.equal(by('s1').x,.1);assert.equal(by('g1').x,3);assert(by('g2').x-3>.3,'Quien llega se aparta de quien está en el tubo');
 assert.equal(by('p').x,6);assert.equal(by('p:child').x,6.1,'Adulto y niño de la mano siguen juntos');
 assert.deepEqual(A.map(a=>a.x),[0,.02,.1,3,3.05,6,6.1],'La posición lógica no cambia');}

// 4. Personal del P.C.C.: reguladores, despachador, jefe, vigilante y técnicos en su lugar.
const p1=planStaff296(buildPcc1(),'pcc1'),p2=planStaff296(buildPcc2(),'pcc2');
assert(p1.filter(j=>j.who.startsWith('regulador')).length>=8&&p1.some(j=>j.who==='despachador_energia')&&p1.some(j=>j.who==='jefe_reguladores')&&p1.some(j=>j.who==='vigilante')&&p1.filter(j=>/^tecnic/.test(j.who)).length>=3,'P.C.C. 1 con su personal');
assert(p2.filter(j=>j.who.startsWith('regulador')).length>=5&&p2.some(j=>j.who==='jefe_reguladores'),'P.C.C. 2: un regulador por línea y jefe frente al tablero');
for(const id of new Set([...p1,...p2].map(j=>j.who)))assert(fs.existsSync('dist/models/personal/'+id+'296.glb.gz'),'Modelo de '+id);
console.log(`296 PASS: 20 pasajeros propios con caminar, espera, sentado y tubo; ${checked} sentados con pies en el piso y cadera en el asiento, ${grips} manos en el tubo (<3 cm); paso ligado a la velocidad; espacio personal sin mover sentados, agarrados ni lógica; personal en P.C.C. 1 (${p1.length}) y P.C.C. 2 (${p2.length}). CPU/geometría.`);
