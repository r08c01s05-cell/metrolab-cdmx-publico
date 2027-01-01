// Catenaria flexible sobre las vías de los trenes con pantógrafo (Líneas A y 12), revisión 351.
// Datos que salen de fuentes públicas: el Metro confirma que la catenaria solo opera en las líneas férreas (12 y A); la Línea 12 se alimenta a
// 1,500 V cc con pantógrafo de zapata de carbón y un rango de trabajo de 4.07 a 4.48 m sobre el riel; la Línea A usa dos hilos de contacto.
// Lo demás (vano, postes, ménsulas, péndolas, descentramiento, altura del sistema) es una aproximación de catenaria flexible simple, no un plano
// del STC: el patio del simulador no reproduce ningún tramo real.
import * as THREE from 'three';
import {mergeGeometries} from './vendor/BufferGeometryUtils.js';

// Hilos de contacto por línea. Línea A: dos, según el Metro. Línea 12: uno, supuesto (no se encontró el dato).
export const CATENARY_LINES351=Object.freeze({A:{wires:2},12:{wires:1}});
export const CATENARY351=Object.freeze({
  contactHeight:4.2,      // m sobre el riel, dentro del rango de trabajo del pantógrafo (4.07 a 4.48 m) y a la altura de la pletina del modelo
  systemHeight:1.2,       // distancia vertical entre sustentador y hilo de contacto en el poste (aproximación)
  span:30,                // m entre postes (aproximación)
  stagger:0.2,            // descentramiento del hilo de contacto en cada poste (aproximación)
  poleOffset:3.2,         // m del eje de la vía al poste; la línea amarilla de seguridad está a 2.4 m
  messengerSag:0.6        // flecha del sustentador a mitad del vano
});

const UP=new THREE.Vector3(0,1,0);
function tube(list,a,b,radius,segments=6){
  const v=new THREE.Vector3().subVectors(b,a),length=v.length();if(length<1e-4)return;
  const g=new THREE.CylinderGeometry(radius,radius,length,segments,1);g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(UP,v.clone().normalize()));
  g.translate((a.x+b.x)/2,(a.y+b.y)/2,(a.z+b.z)/2);list.push(g);
}
function block(list,x,y,z,w,h,d){const g=new THREE.BoxGeometry(w,h,d);g.translate(x,y,z);list.push(g);}
function insulator(list,x,y0,y1,z){
  tube(list,new THREE.Vector3(x,y0,z),new THREE.Vector3(x,y1,z),.018,6);
  const n=4;for(let i=0;i<n;i++){const y=y0+(y1-y0)*(i+.5)/n;const g=new THREE.CylinderGeometry(.075,.075,.03,10,1);g.translate(x,y,z);list.push(g);}
}

/** Catenaria de una vía: postes de acero con ménsula, aisladores, sustentador, péndolas e hilo o hilos de contacto.
 *  `x` es el eje de la vía en el mundo; los hilos corren en z de `zStart` (frente) a `zEnd`. */
export function catenary351({x=0,zStart=34,zEnd=-146,wires=1}={}){
  const C=CATENARY351,group=new THREE.Group();group.name='Catenaria351';group.position.x=x;group.userData.contactWires=wires;
  const steel=[],ins=[],messenger=[],contact=[],dropper=[];
  const count=Math.max(2,Math.round((zStart-zEnd)/C.span)+1),zs=Array.from({length:count},(_,i)=>zStart+(zEnd-zStart)*i/(count-1));
  const top=C.contactHeight+C.systemHeight,armY=top+.5,poleH=armY+.7;
  zs.forEach((z,i)=>{
    const s=i%2?1:-1,px=s*C.poleOffset;
    // poste en I
    block(steel,px,poleH/2,z-.13,.30,poleH,.04);block(steel,px,poleH/2,z+.13,.30,poleH,.04);block(steel,px,poleH/2,z,.04,poleH,.26);
    block(steel,px,.07,z,.7,.14,.7);
    // ménsula: brazo horizontal hasta el eje de la vía, tirante en diagonal y aislador del sustentador
    tube(steel,new THREE.Vector3(px,armY,z),new THREE.Vector3(0,armY,z),.035,8);
    tube(steel,new THREE.Vector3(px,armY-1.0,z),new THREE.Vector3(-s*.3,armY-.02,z),.028,8);
    insulator(ins,0,armY-.5,armY,z);
    block(messenger,0,top,z,.08,.06,.08);
    // brazo de atirantado del hilo de contacto, con su aislador junto al poste
    const offset=(i%2?1:-1)*C.stagger;
    tube(steel,new THREE.Vector3(px-s*.05,C.contactHeight+.32,z),new THREE.Vector3(offset,C.contactHeight+.32,z),.02,6);
    insulator(ins,px-s*.6,C.contactHeight+.32,C.contactHeight+.62,z);
    tube(steel,new THREE.Vector3(offset,C.contactHeight+.32,z),new THREE.Vector3(offset,C.contactHeight+.02,z),.012,5);
  });
  // vanos: sustentador parabólico, hilo de contacto en zigzag y péndolas
  for(let i=0;i<count-1;i++){
    const za=zs[i],zb=zs[i+1],xa=(i%2?1:-1)*C.stagger,xb=((i+1)%2?1:-1)*C.stagger,N=10;
    const mPoint=t=>new THREE.Vector3(0,top-4*C.messengerSag*t*(1-t),za+(zb-za)*t);
    for(let k=0;k<N;k++)tube(messenger,mPoint(k/N),mPoint((k+1)/N),.02,5);
    const cPoint=t=>new THREE.Vector3(xa+(xb-xa)*t,C.contactHeight,za+(zb-za)*t);
    for(let w=0;w<wires;w++){const dx=wires>1?(w-(wires-1)/2)*.05:0;const a=cPoint(0),b=cPoint(1);a.x+=dx;b.x+=dx;tube(contact,a,b,.02,6);}
    const drops=5;for(let k=1;k<=drops;k++){const t=k/(drops+1),c=cPoint(t),m=mPoint(t);c.y+=.02;tube(dropper,c,m,.007,4);}
  }
  const mats=[[steel,{color:'#6f7b80',metalness:.6,roughness:.5,name:'Acero de catenaria351'}],[ins,{color:'#b8a488',metalness:.05,roughness:.35,name:'Aisladores de catenaria351'}],
    [messenger,{color:'#8d9294',metalness:.7,roughness:.45,name:'Sustentador de catenaria351'}],[contact,{color:'#a0673a',metalness:.8,roughness:.38,name:'Hilo de contacto351'}],
    [dropper,{color:'#8d9294',metalness:.7,roughness:.5,name:'Pendolas de catenaria351'}]];
  for(const [list,params] of mats){if(!list.length)continue;const geometry=mergeGeometries(list,false);list.forEach(g=>g.dispose());const mesh=new THREE.Mesh(geometry,new THREE.MeshStandardMaterial({color:params.color,metalness:params.metalness,roughness:params.roughness}));mesh.material.name=params.name;mesh.name=params.name;mesh.userData.catenary351=true;group.add(mesh);}
  return group;
}
