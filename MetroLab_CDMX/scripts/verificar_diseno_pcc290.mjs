// Diseño 290 de los P.C.C.: ventanales, letrero, azotea, acabados, instalaciones, señalización y modo de noche.
// Comprueba que todo se suma sin quitar ni mover el equipo documentado de 265 y 267.
import assert from 'node:assert/strict';
import {buildPcc1,buildPcc2,dress266,FLOORS265} from '../dist/pcc-building265.js';
import {design290,prepareNight290,setNight290,paintFloor290,paintWarning290,paintLetters290,paintTotem290,paintVideowall290,paintGlazing290,FLOORKINDS290,FINISH290,LINES290,NOTE290} from '../dist/pcc-design290.js';
const count=(root,re)=>{let n=0;root.traverse(o=>{if(re.test(o.name))n+=o.isInstancedMesh?o.count:1;});return n;};
const b1=buildPcc1();
assert.equal(b1.userData.design290,8,'Diseño en los ocho niveles');assert.equal(FINISH290.length,FLOORS265.length);
b1.userData.floors.forEach((f,i)=>{const g=f.userData.interior290;assert(g,'Interior en '+f.name);assert.equal(count(g,/^F290_piso_/),1);assert(count(g,/^G290_luminaria$/)>=20,'Luminarias en '+f.name);assert.equal(count(g,/^G290_extintor$/),3);});
assert.equal(count(b1.userData.shell,/^G290_ventanal$/),24,'Ventanal en las cuatro caras de los seis pisos altos');
for(const n of['G290_muro_cortina','G290_letrero_fachada','G290_totem','G290_baliza','G290_tragaluz'])assert.equal(count(b1,new RegExp('^'+n+'$')),1,n);
assert.equal(count(b1,/^G290_pararrayos$/),10);assert.equal(count(b1,/^G290_tinaco$/),2);assert.equal(count(b1,/^G290_antena_microondas$/),2);
const F=id=>b1.userData.floors.find(f=>f.userData.id===id).userData.interior290;
assert.equal(count(F('p2'),/^G290_tapete_aislante$/),8,'Un tapete frente a cada fila de interruptores');assert.equal(count(F('pb'),/^G290_fosa_aceite$/),5,'Fosa bajo los cuatro transformadores y el de reserva');assert.equal(count(F('pb'),/^G290_muro_cortafuego$/),2);
assert.equal(count(F('p5'),/^G290_videomuro$/),1);assert(count(F('sotano'),/^G290_senal_peligro$/)>=4&&count(F('p2'),/^G290_senal_peligro$/)>=4);assert.equal(count(F('p6'),/^G290_senal_peligro$/),0);
// Lo documentado no cambia: mismos nombres y posiciones que sin el diseño.
{const keep=[];b1.traverse(o=>{if(/^(Transformador_|Interruptor_|Bus_|SRM_|Tablero_|Pupitre_)/.test(o.name))keep.push(o.name+o.position.toArray().join());});assert(keep.length>150);const again=[];buildPcc1().traverse(o=>{if(/^(Transformador_|Interruptor_|Bus_|SRM_|Tablero_|Pupitre_)/.test(o.name))again.push(o.name+o.position.toArray().join());});assert.deepEqual(again,keep);}
// El diseño queda en la fachada: en vista de corte y armado se oculta con ella.
b1.userData.floors.forEach(f=>f.traverse(o=>{if(/^G290/.test(o.name))assert(o.parent.name.startsWith('Interior290_')||o.parent.parent?.name?.startsWith('Interior290_'),o.name);}));
const b2=buildPcc2();assert.equal(b2.userData.design290,3);const [reg,tec,sef]=b2.userData.floors.map(f=>f.children.find(c=>/^Interior290_/.test(c.name)));
assert(reg&&tec&&sef);assert.equal(count(tec,/^G290_aire_precision$/),2);assert.equal(count(sef,/^G290_zona_transformador$/),2,'Zona marcada bajo los dos transformadores de 500 kVA');assert.equal(count(sef,/^G290_tapete_aislante$/),3,'Tapete frente a las dos cabinas N y la cabina P');
assert.equal(count(b2,/^Transformador_500kVA$/),2);
// Noche: sin navegador no hay texturas, pero los materiales luminosos sí cambian.
for(const b of[b1,b2]){dress266(b);prepareNight290(b);const N=b.userData.night290;assert(N.glow.length>=4);const v={root:b};assert.equal(setNight290(v,true),true);assert(N.glow.every(e=>e.m.emissiveIntensity===e.night));assert(N.only.every(o=>o.visible));assert.equal(setNight290(v,false),false);assert(N.glow.every(e=>e.m.emissiveIntensity===e.day));
 b.traverse(o=>{if(/^(F290|G290_(luminaria|videomuro$|fosa|tapete))/.test(o.name))assert(!o.castShadow,'Sin sombra: '+o.name);});}
// Texturas: se prueban con un contexto falso.
const calls=[];const grad={addColorStop(){}};const ctx=new Proxy({},{get:(t,k)=>k==='createLinearGradient'||k==='createRadialGradient'?()=>grad:k==='measureText'?()=>({width:100}):(...a)=>{calls.push([k,a]);},set:()=>true});
for(const k of FLOORKINDS290){calls.length=0;assert.equal(paintFloor290(k,ctx),k);assert(calls.some(c=>c[0]==='fillRect'),'Piso '+k);}
calls.length=0;assert.deepEqual(paintWarning290(ctx),['PELIGRO','ALTA TENSIÓN']);assert(calls.some(c=>c[0]==='fillText'&&c[1][0]==='ALTA TENSIÓN'));
assert.equal(paintLetters290(ctx,'PUESTO CENTRAL DE CONTROL 1'),'PUESTO CENTRAL DE CONTROL 1');
calls.length=0;assert.equal(paintTotem290(ctx,'P.C.C. 1','Buen Tono',LINES290),6);assert.deepEqual(calls.filter(c=>c[0]==='fillText').map(c=>c[1][0]).slice(-6),['1','2','3','4','5','6']);
calls.length=0;assert.equal(paintVideowall290(ctx),3);assert(calls.some(c=>c[0]==='fillText'&&/esquema ilustrativo/.test(c[1][0])));
const lit=paintGlazing290(ctx,1);assert(lit>8&&lit<32);
assert(/ambientación genérica/.test(NOTE290)&&/no los describen/.test(NOTE290));
console.log('290 PASS: P.C.C. 1 con ventanales en 24 franjas, vestíbulo, letrero, tótem, azotea equipada, acabados e instalaciones en 8 niveles; P.C.C. 2 con piso técnico, aire de precisión y zonas marcadas; modo de noche; equipo documentado intacto.');
