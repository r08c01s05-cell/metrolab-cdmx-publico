// Diseño 290 de los Puestos Centrales de Control: ventanales por piso, vestíbulo acristalado, letreros,
// azotea equipada, acabados de piso, luminarias, señalización de seguridad, charolas, tapetes aislantes,
// fosas de aceite, sala de videomuro y un modo de noche. Todo esto es ambientación genérica de edificios
// de este tipo: las fuentes del curso dicen qué equipo hay en cada piso, no cómo están acabados.
import * as THREE from 'three';

export const NOTE290='Ventanales, letreros, acabados de piso, luminarias, señalización, charolas, tapetes aislantes, fosas de aceite, muros cortafuego, aire de precisión, videomuro y equipos de azotea son ambientación genérica de edificios de este tipo. Las fuentes no los describen.';
// Colores de identidad de las líneas que coordina el P.C.C. 1.
export const LINES290=Object.freeze([{id:'1',color:'#f04e98'},{id:'2',color:'#005eb8'},{id:'3',color:'#af9800'},{id:'4',color:'#6bbbae'},{id:'5',color:'#ffd100'},{id:'6',color:'#da291c'}]);
// Acabado de piso por nivel del P.C.C. 1 (índice de FLOORS265).
export const FINISH290=Object.freeze(['epoxy','epoxy','tile','epoxy','epoxy','raised','raised','carpet']);

const has2d=()=>typeof document!=='undefined'&&!!document.createElement;
function rnd(seed){let a=seed>>>0;return()=>{a=(a+0x6D2B79F5)|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};}
const mats=new Map();
function mat(color,o={}){const k=color+JSON.stringify(o);if(!mats.has(k))mats.set(k,new THREE.MeshStandardMaterial({color,roughness:.7,metalness:.1,...o}));return mats.get(k);}
const UB=new THREE.BoxGeometry(1,1,1),UC=new THREE.CylinderGeometry(1,1,1,14),UP=new THREE.PlaneGeometry(1,1),US=new THREE.SphereGeometry(1,12,8);
function piece(g,geo,material,sx,sy,sz,x,y,z,name){const m=new THREE.Mesh(geo,material);m.scale.set(sx,sy,sz);m.position.set(x,y,z);m.name=name;g.add(m);return m;}
function inst(g,geo,material,list,name){if(!list.length)return null;const m=new THREE.InstancedMesh(geo,material,list.length),M=new THREE.Matrix4(),q=new THREE.Quaternion(),e=new THREE.Euler(),p=new THREE.Vector3(),s=new THREE.Vector3();list.forEach((t,i)=>{e.set(t.rx||0,t.ry||0,t.rz||0);M.compose(p.set(t.x,t.y,t.z),q.setFromEuler(e),s.set(t.sx,t.sy,t.sz));m.setMatrixAt(i,M);});m.name=name;g.add(m);return m;}
// Plano horizontal mirando hacia arriba (piso) o hacia abajo (luminaria: no se ve desde arriba).
function flat(g,material,sx,sz,x,y,z,name,down=false){const m=piece(g,UP,material,sx,sz,1,x,y,z,name);m.rotation.x=down?Math.PI/2:-Math.PI/2;return m;}
const texCache=new Map();
function tex(key,w,h,paint,repeat=[1,1]){const k=key+'@'+repeat.join('x');if(texCache.has(k))return texCache.get(k);if(!has2d())return null;const c=document.createElement('canvas');c.width=w;c.height=h;const ctx=c.getContext?.('2d');if(!ctx)return null;paint(ctx,w,h);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(repeat[0],repeat[1]);t.anisotropy=8;texCache.set(k,t);return t;}

// --- Texturas. Cada función recibe un contexto 2D y devuelve qué dibujó, para poder probarla sin navegador. ---
export function paintFloor290(kind,ctx,W=256,H=256){const r=rnd(kind.length*131+kind.charCodeAt(0));const speck=(n,a,lo,hi)=>{for(let i=0;i<n;i++){const v=lo+r()*(hi-lo)|0;ctx.fillStyle=`rgba(${v},${v},${v},${a})`;ctx.fillRect(r()*W,r()*H,1+r()*2,1+r()*2);}};
 if(kind==='epoxy'){ctx.fillStyle='#9ea7a3';ctx.fillRect(0,0,W,H);speck(1800,.18,60,230);for(let i=0;i<5;i++){ctx.fillStyle=`rgba(255,255,255,${.04+r()*.05})`;ctx.beginPath();ctx.ellipse(r()*W,r()*H,20+r()*40,8+r()*20,r()*3,0,7);ctx.fill();}ctx.strokeStyle='rgba(40,48,46,.35)';ctx.lineWidth=1;ctx.strokeRect(.5,.5,W-1,H-1);}
 else if(kind==='raised'||kind==='perforated'){ctx.fillStyle='#c9ccc8';ctx.fillRect(0,0,W,H);speck(900,.12,120,250);const t=W/4;for(let i=0;i<4;i++)for(let j=0;j<4;j++){const x=i*t,y=j*t;ctx.strokeStyle='rgba(60,64,62,.65)';ctx.lineWidth=2;ctx.strokeRect(x+1,y+1,t-2,t-2);ctx.fillStyle='rgba(80,84,82,.6)';for(const[a,b]of[[5,5],[t-8,5],[5,t-8],[t-8,t-8]])ctx.fillRect(x+a,y+b,3,3);
   if(kind==='perforated'){ctx.fillStyle='rgba(40,44,42,.7)';for(let a=10;a<t-8;a+=6)for(let b=10;b<t-8;b+=6){ctx.beginPath();ctx.arc(x+a,y+b,1.6,0,7);ctx.fill();}}}}
 else if(kind==='carpet'){ctx.fillStyle='#5d6873';ctx.fillRect(0,0,W,H);speck(7000,.25,40,170);ctx.strokeStyle='rgba(20,26,30,.4)';ctx.lineWidth=1;for(let k=0;k<=2;k++){ctx.beginPath();ctx.moveTo(k*W/2,0);ctx.lineTo(k*W/2,H);ctx.moveTo(0,k*H/2);ctx.lineTo(W,k*H/2);ctx.stroke();}}
 else if(kind==='tile'){ctx.fillStyle='#d4d2cb';ctx.fillRect(0,0,W,H);speck(1400,.12,110,250);ctx.strokeStyle='rgba(110,108,100,.7)';ctx.lineWidth=2;for(let k=0;k<=4;k++){ctx.beginPath();ctx.moveTo(k*W/4,0);ctx.lineTo(k*W/4,H);ctx.moveTo(0,k*H/4);ctx.lineTo(W,k*H/4);ctx.stroke();}}
 else if(kind==='gravel'){ctx.fillStyle='#6f706b';ctx.fillRect(0,0,W,H);for(let i=0;i<2400;i++){const v=70+r()*150|0;ctx.fillStyle=`rgb(${v},${v-4},${v-10})`;ctx.beginPath();ctx.ellipse(r()*W,r()*H,1+r()*2.5,1+r()*1.8,r()*3,0,7);ctx.fill();}}
 else if(kind==='hatch'){ctx.fillStyle='#f2c200';ctx.fillRect(0,0,W,H);ctx.fillStyle='#1a1a1a';for(let k=-H;k<W;k+=48){ctx.beginPath();ctx.moveTo(k,H);ctx.lineTo(k+24,H);ctx.lineTo(k+24+H,0);ctx.lineTo(k+H,0);ctx.fill();}}
 return kind;}
export const FLOORKINDS290=Object.freeze(['epoxy','raised','perforated','carpet','tile','gravel','hatch']);
// Señal de peligro por alta tensión: triángulo amarillo con rayo, genérico.
export function paintWarning290(ctx,W=128,H=160){ctx.fillStyle='#f4f1e6';ctx.fillRect(0,0,W,H);ctx.strokeStyle='#1a1a1a';ctx.lineWidth=3;ctx.strokeRect(2,2,W-4,H-4);ctx.fillStyle='#1a1a1a';ctx.beginPath();ctx.moveTo(W/2,10);ctx.lineTo(W-12,96);ctx.lineTo(12,96);ctx.closePath();ctx.fill();ctx.fillStyle='#f2c200';ctx.beginPath();ctx.moveTo(W/2,22);ctx.lineTo(W-22,90);ctx.lineTo(22,90);ctx.closePath();ctx.fill();
 ctx.fillStyle='#1a1a1a';ctx.beginPath();ctx.moveTo(W/2+6,36);ctx.lineTo(W/2-10,64);ctx.lineTo(W/2,64);ctx.lineTo(W/2-6,86);ctx.lineTo(W/2+12,56);ctx.lineTo(W/2+2,56);ctx.closePath();ctx.fill();
 ctx.textAlign='center';ctx.textBaseline='middle';ctx.font='800 19px system-ui,sans-serif';ctx.fillText('PELIGRO',W/2,116);ctx.font='700 13px system-ui,sans-serif';ctx.fillText('ALTA TENSIÓN',W/2,138);return['PELIGRO','ALTA TENSIÓN'];}
// Letrero de fachada: letras claras sobre fondo transparente.
export function paintLetters290(ctx,text,W=1024,H=128){ctx.clearRect(0,0,W,H);ctx.fillStyle='#f4f6f5';let px=86;do{ctx.font=`700 ${px}px system-ui,"Segoe UI",sans-serif`;px-=2;}while(ctx.measureText(text).width>W-24&&px>20);ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillText(text,W/2,H/2+4);return text;}
// Tótem de acceso con las líneas que coordina el edificio.
export function paintTotem290(ctx,title,place,lines,W=256,H=640){ctx.fillStyle='#1b2226';ctx.fillRect(0,0,W,H);ctx.fillStyle='#2b343a';ctx.fillRect(0,0,W,10);ctx.fillStyle='#f4f6f5';ctx.textAlign='center';ctx.textBaseline='middle';ctx.font='800 50px system-ui,sans-serif';ctx.fillText(title,W/2,78);ctx.font='500 24px system-ui,sans-serif';ctx.fillStyle='#b9c4c8';ctx.fillText(place,W/2,126);ctx.fillStyle='#3a454b';ctx.fillRect(28,156,W-56,2);
 ctx.font='600 18px system-ui,sans-serif';ctx.fillStyle='#93a2a8';ctx.fillText('LÍNEAS',W/2,190);const step=Math.min(62,(H-250)/Math.max(1,lines.length));lines.forEach((L,k)=>{const y=228+k*step;ctx.fillStyle=L.color;ctx.beginPath();ctx.arc(W/2,y,24,0,7);ctx.fill();ctx.fillStyle=L.id==='5'?'#1b2226':'#ffffff';ctx.font='800 26px system-ui,sans-serif';ctx.fillText(L.id,W/2,y+1);});return lines.length;}
// Videomuro del quinto piso: esquema propio de las líneas 1, 2 y 3, no copia de una pantalla real.
export function paintVideowall290(ctx,W=1024,H=256){ctx.fillStyle='#0a1016';ctx.fillRect(0,0,W,H);ctx.strokeStyle='#18222b';ctx.lineWidth=2;for(let k=1;k<4;k++){ctx.beginPath();ctx.moveTo(k*W/4,0);ctx.lineTo(k*W/4,H);ctx.stroke();}ctx.beginPath();ctx.moveTo(0,H/2);ctx.lineTo(W,H/2);ctx.stroke();
 ctx.fillStyle='#8fa3ad';ctx.font='600 15px system-ui,sans-serif';ctx.textAlign='left';ctx.textBaseline='middle';ctx.fillText('MANDO CENTRALIZADO · LÍNEAS 1, 2 Y 3 · esquema ilustrativo',18,18);
 const r=rnd(290),rows=LINES290.slice(0,3);rows.forEach((L,k)=>{const y=62+k*66,x0=70,x1=W-40,n=14;ctx.fillStyle=L.color;ctx.beginPath();ctx.arc(36,y,15,0,7);ctx.fill();ctx.fillStyle='#ffffff';ctx.font='800 17px system-ui,sans-serif';ctx.textAlign='center';ctx.fillText(L.id,36,y+1);
  for(const dy of[-8,8]){ctx.strokeStyle=L.color;ctx.lineWidth=4;ctx.beginPath();ctx.moveTo(x0,y+dy);ctx.lineTo(x1,y+dy);ctx.stroke();}
  for(let s=0;s<n;s++){const x=x0+(x1-x0)*s/(n-1);ctx.fillStyle='#e9eef0';ctx.fillRect(x-2,y-14,4,28);}
  for(let t=0;t<5;t++){const x=x0+(x1-x0)*r(),dy=t%2?8:-8;ctx.fillStyle='#ffe08a';ctx.fillRect(x-14,y+dy-5,28,10);}});
 ctx.fillStyle='#3fd17f';ctx.font='700 14px monospace';ctx.textAlign='right';ctx.fillText('TRACCIÓN 750 V CD · NORMAL',W-18,H-14);return rows.length;}
// Ventanales de noche: oficinas encendidas al azar. Una semilla por piso.
export function paintGlazing290(ctx,seed,cool=false,W=512,H=64){const r=rnd(seed);ctx.fillStyle='#000000';ctx.fillRect(0,0,W,H);let lit=0;for(let x=0;x<W;x+=16){if(r()<.62){lit++;const g=ctx.createLinearGradient(0,0,0,H);g.addColorStop(0,cool?'#7f9fbf':'#8a6e45');g.addColorStop(.6,cool?'#dcefff':'#ffe2a8');g.addColorStop(1,cool?'#a9c6e6':'#d1a865');ctx.fillStyle=g;ctx.fillRect(x+1,4,14,H-8);}}return lit;}
function paintWash(ctx,W,H){const g=ctx.createRadialGradient(W/2,H,2,W/2,H,H);g.addColorStop(0,'rgba(255,226,170,.85)');g.addColorStop(.45,'rgba(255,214,150,.28)');g.addColorStop(1,'rgba(255,214,150,0)');ctx.fillStyle=g;ctx.fillRect(0,0,W,H);}
// Mismo acomodo de ventanas que la textura «windows» de 266, para encender las de noche.
function paintNightWindows(ctx,W=256){const r=rnd('windows'.length*7919+'w'.charCodeAt(0));for(let i=0;i<1500*5;i++)r();ctx.fillStyle='#000000';ctx.fillRect(0,0,W,W);for(let y=10;y<W;y+=32)for(let x=8;x<W;x+=32){const v=r();if(v>.82||v<.22){ctx.fillStyle=v>.82?'#ffe9b8':'#d8e6ff';ctx.fillRect(x,y,18,20);}}}

function floorMat(kind,sx,sz,tile=2.4){const t=tex('floor-'+kind,256,256,(c,W,H)=>paintFloor290(kind,c,W,H),[Math.max(1,Math.round(sx/tile)),Math.max(1,Math.round(sz/tile))]);return new THREE.MeshStandardMaterial({color:'#ffffff',map:t,roughness:kind==='epoxy'?.32:kind==='carpet'?.95:.6,metalness:kind==='epoxy'?.08:0});}
function signMat(){const t=tex('warning',128,160,paintWarning290);return mat(t?'#ffffff':'#f2c200',{map:t,roughness:.6});}
function night(root){return root.userData.night290??={glow:[],only:[],on:false};}
function glowMat(root,color,day,nightI,o={}){const m=new THREE.MeshStandardMaterial({color,emissive:o.emissive||color,emissiveIntensity:day,roughness:.5,...o});night(root).glow.push({m,day,night:nightI});return m;}

// --- P.C.C. 1: fachada y azotea. S es el lado del edificio; base(i) la cota de cada piso. ---
function facade1(root,{S,base,top}){const shell=root.userData.shell,g=new THREE.Group();g.name='Fachada290';shell.add(g);const N=night(root),fz=S/2+.37;
 // Franja de ventanal en cada piso alto, detrás de la celosía. Vidrio reflejante de día y oficinas encendidas de noche.
 for(let i=2;i<8;i++){const t=tex('glz'+i,512,64,(c,W,H)=>paintGlazing290(c,2900+i*17,i===6,W,H));const m=new THREE.MeshStandardMaterial({color:'#2a4254',metalness:.85,roughness:.12,emissive:'#ffffff',emissiveMap:t,emissiveIntensity:.06});N.glow.push({m,day:.06,night:1.25});
  const y=base(i)+2.15;for(const[sx,sz,x,z]of[[S-1.2,.04,0,fz],[S-1.2,.04,0,-fz],[.04,S-1.2,fz,0],[.04,S-1.2,-fz,0]])piece(g,UB,m,sx,2.3,sz,x,y,z,'G290_ventanal');
  inst(g,UB,mat('#3a3d40',{metalness:.5,roughness:.4}),[[0,fz+.03,S-1,.08],[0,-fz-.03,S-1,.08],[fz+.03,0,.08,S-1],[-fz-.03,0,.08,S-1]].flatMap(([x,z,sx,sz])=>[{x,y:y-1.2,z,sx,sy:.16,sz},{x,y:y+1.2,z,sx,sy:.16,sz}]),'G290_antepecho');}
 // Vestíbulo: muro cortina sobre las puertas, con parteluces y travesaño.
 const lob=glowMat(root,'#2f4a5c',.1,1.4,{emissive:'#ffe6b8',metalness:.7,roughness:.1,transparent:true,opacity:.82});piece(g,UB,lob,10.2,5.2,.05,0,6.1,S/2+.48,'G290_muro_cortina');
 const mul=[];for(let k=0;k<=8;k++)mul.push({x:-5.1+k*10.2/8,y:6.1,z:S/2+.53,sx:.09,sy:5.2,sz:.1});for(const y of[3.55,6.1,8.65])mul.push({x:0,y,z:S/2+.53,sx:10.3,sy:.1,sz:.1});inst(g,UB,mat('#c8ccd0',{metalness:.7,roughness:.3}),mul,'G290_parteluces');
 // Luces en el plafón de la marquesina y letrero de letras sobre ella.
 const dl=[];for(const x of[-4,-1.35,1.35,4])for(const z of[S/2+1.2,S/2+3.4])dl.push({x,y:4.215,z,sx:.45,sy:.45,sz:1,rx:Math.PI/2});inst(g,UP,glowMat(root,'#fff4d6',.9,2.6,{side:THREE.FrontSide}),dl,'G290_luz_marquesina');
 const lt=tex('letters1',1024,128,(c,W,H)=>paintLetters290(c,'PUESTO CENTRAL DE CONTROL 1',W,H));const lm=glowMat(root,lt?'#ffffff':'#f4f6f5',.15,1.6,{map:lt,emissive:'#ffffff',emissiveMap:lt,transparent:true,alphaTest:.3,metalness:.4,roughness:.35});piece(g,UP,lm,10.6,1.33,1,0,5.3,S/2+4.5,'G290_letrero_fachada');
 // Plaza de acceso: jardineras con arbustos, bolardos y tótem con las líneas que coordina.
 const pl=[],sh=[],bo=[];for(const s of[-1,1]){pl.push({x:s*7.2,y:.3,z:S/2+6.5,sx:2.4,sy:.6,sz:5.5});for(let k=0;k<4;k++)sh.push({x:s*7.2+(k%2-.5)*.9,y:.95,z:S/2+4.4+k*1.35,sx:.75,sy:.6,sz:.75});}
 for(let k=0;k<7;k++)bo.push({x:-4.5+k*1.5,y:.45,z:S/2+7.6,sx:.14,sy:.9,sz:.14});inst(g,UB,mat('#a9aca4',{roughness:.9}),pl,'G290_jardinera');inst(g,US,mat('#3d6e38',{roughness:.95}),sh,'G290_arbusto');inst(g,UC,mat('#2b3236',{metalness:.5,roughness:.4}),bo,'G290_bolardo');
 const tt=tex('totem1',256,640,(c,W,H)=>paintTotem290(c,'P.C.C. 1','Buen Tono',LINES290,W,H));piece(g,UB,mat('#1b2226',{metalness:.3,roughness:.5}),1.5,3.6,.4,9.6,1.8,S/2+8.4,'G290_totem');if(tt)piece(g,UP,new THREE.MeshStandardMaterial({map:tt,roughness:.5,emissive:'#ffffff',emissiveMap:tt,emissiveIntensity:.05}),1.4,3.5,1,9.6,1.8,S/2+8.61,'G290_totem_cara');
 // Luz que baña la fachada de noche.
 const wt=tex('wash',64,256,paintWash);if(wt){const wm=new THREE.MeshBasicMaterial({map:wt,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false,color:'#ffffff'});for(const[x,z,ry]of[[-17,S/2+.75,0],[-11,S/2+.75,0],[11,S/2+.75,0],[17,S/2+.75,0],[S/2+.75,-12,Math.PI/2],[S/2+.75,8,Math.PI/2],[-S/2-.75,-12,-Math.PI/2],[-S/2-.75,8,-Math.PI/2]]){const w=piece(g,UP,wm,5,16,1,x,8,z,'G290_bano_luz');w.rotation.y=ry;w.visible=false;N.only.push(w);}}
 const fx=[];for(const x of[-17,-11,11,17])fx.push({x,y:.15,z:S/2+1.1,sx:.6,sy:.3,sz:.4});inst(g,UB,glowMat(root,'#3b4246',0,1.5,{emissive:'#ffd28a'}),fx,'G290_reflector');
 // Azotea: pararrayos, mástil de comunicaciones, tinacos y tragaluz sobre el domo.
 const ar=[];for(const a of[-1,0,1])for(const b of[-1,1]){ar.push({x:a*(S/2-.4),y:top+2.6,z:b*(S/2-.4),sx:.035,sy:2.4,sz:.035});if(a!==0)ar.push({x:b*(S/2-.4),y:top+2.6,z:0,sx:.035,sy:2.4,sz:.035});}inst(g,UC,mat('#c8ccd0',{metalness:.8,roughness:.3}),ar,'G290_pararrayos');
 const mx=17.5,mz=-17.5,mh=9,leg=[],br=[];for(let k=0;k<3;k++){const a=k*Math.PI*2/3;leg.push({x:mx+Math.cos(a)*.55,y:top+mh/2,z:mz+Math.sin(a)*.55,sx:.06,sy:mh,sz:.06});}for(let y=1;y<mh;y+=1.2)for(let k=0;k<3;k++){const a=(k+.5)*Math.PI*2/3;br.push({x:mx+Math.cos(a)*.28,y:top+y,z:mz+Math.sin(a)*.28,sx:.95,sy:.04,sz:.04,ry:-a+Math.PI/2});}
 inst(g,UC,mat('#d9dcd8',{metalness:.7,roughness:.35}),leg,'G290_mastil');inst(g,UB,mat('#d9dcd8',{metalness:.7,roughness:.35}),br,'G290_mastil_celosia');
 for(const[y,ry]of[[top+5.5,.6],[top+7,-2.2]]){const d=piece(g,UC,mat('#eef0ee',{roughness:.5}),.55,.28,.55,mx+Math.cos(ry)*.9,y,mz+Math.sin(ry)*.9,'G290_antena_microondas');d.rotation.set(0,-ry,Math.PI/2);}
 for(let k=0;k<3;k++){const a=k*Math.PI*2/3+.3;const p=piece(g,UB,mat('#eef0ee',{roughness:.5}),.3,1.5,.12,mx+Math.cos(a)*.75,top+mh-.6,mz+Math.sin(a)*.75,'G290_antena_panel');p.rotation.y=-a+Math.PI/2;}
 piece(g,US,glowMat(root,'#c0261d',.6,3,{emissive:'#ff2a1a'}),.16,.16,.16,mx,top+mh+.2,mz,'G290_baliza');
 for(const x of[-17.5,-14.8]){piece(g,UC,mat('#1f2326',{roughness:.55}),1,1.6,1,x,top+1.3,-17.5,'G290_tinaco');piece(g,US,mat('#1f2326',{roughness:.55}),1,.3,1,x,top+2.1,-17.5,'G290_tinaco_tapa');piece(g,UB,mat('#7a7e7a'),2.4,.5,2.4,x,top+.25,-17.5,'G290_base_tinaco');}
 piece(g,UB,mat('#9fd0e8',{transparent:true,opacity:.45,metalness:.6,roughness:.08}),S*.43,.05,S*.38,0,top+1.73,0,'G290_tragaluz');const rib=[];for(let k=0;k<=8;k++)rib.push({x:-S*.215+k*S*.43/8,y:top+1.78,z:0,sx:.12,sy:.1,sz:S*.38});inst(g,UB,mat('#e9ecee',{metalness:.6,roughness:.3}),rib,'G290_tragaluz_nervios');
 return g;}

// --- P.C.C. 1: acabados e instalaciones de cada piso (coordenadas del piso, y=0 en el suelo). ---
function interior1(root,{S,height}){const N=night(root),floors=root.userData.floors,signs=signMat(),yellow=mat('#e8c400',{roughness:.6});let n=0;
 floors.forEach((f,i)=>{const id=f.userData.id,h=height(i)-.35,g=new THREE.Group();g.name='Interior290_'+id;f.add(g);f.userData.interior290=g;const in2=S-1.4;
  const kind=FINISH290[i];flat(g,floorMat(kind,in2,in2,kind==='raised'?2.4:kind==='carpet'?4:3),in2,in2,0,.012,0,'F290_piso_'+kind);n++;
  // Franjas amarillas de circulación en los pisos técnicos.
  if(kind==='epoxy'){const e=S/2-2.6,L=[];for(const s of[-1,1]){L.push({x:0,y:.02,z:s*e,sx:2*e,sy:.01,sz:.12});L.push({x:s*e,y:.02,z:0,sx:.12,sy:.01,sz:2*e});}inst(g,UB,yellow,L,'G290_franja_circulacion');}
  // Luminarias: se ven desde abajo, no tapan la vista desde arriba.
  const L=[],ind=i<=1||i===3;for(let a=-16;a<=16;a+=ind?8:6.4)for(let b=-16;b<=16;b+=ind?5.4:6.4)L.push({x:a,y:h-.04,z:b,sx:ind?2.4:1.2,sy:ind?.28:.6,sz:1,rx:Math.PI/2});inst(g,UP,glowMat(root,'#fffaf0',1.1,1.8),L,'G290_luminaria');
  // Charola perimetral bajo el techo en los pisos eléctricos.
  if(i<=1||i===3||i===5){const e=S/2-1.6,rails=[],rungs=[],y=h-1.05;for(const s of[-1,1]){for(const o of[-.3,.3]){rails.push({x:0,y,z:s*(e+o),sx:2*e,sy:.08,sz:.04});rails.push({x:s*(e+o),y,z:0,sx:.04,sy:.08,sz:2*e});}for(let t=-e;t<=e;t+=.45){rungs.push({x:t,y:y-.03,z:s*e,sx:.04,sy:.03,sz:.6});rungs.push({x:s*e,y:y-.03,z:t,sx:.6,sy:.03,sz:.04});}}const cm=mat('#9aa3a8',{metalness:.7,roughness:.35});inst(g,UB,cm,rails,'G290_charola_rieles');inst(g,UB,cm,rungs,'G290_charola_travesanos');
   const cab=[],col=['#111417','#1f2a30','#2b2f33'];for(const s of[-1,1])for(let k=0;k<3;k++){cab.push({x:0,y:y+.07,z:s*e+(k-1)*.14,sx:2*e,sy:.07,sz:.07});cab.push({x:s*e+(k-1)*.14,y:y+.07,z:0,sx:.07,sy:.07,sz:2*e});}inst(g,UB,mat(col[i%3],{roughness:.8}),cab,'G290_cables_charola');}
  // Extintores con su señal y letreros de salida.
  const ex=[],exs=[],out=[];for(const[x,z,ry]of[[-S/2+.55,6,Math.PI/2],[S/2-.55,6,-Math.PI/2],[12,S/2-.55,Math.PI]]){ex.push({x,y:.75,z,sx:.13,sy:.6,sz:.13});exs.push({x:x+Math.sin(ry)*-.05,y:1.55,z:z+Math.cos(ry)*-.05,sx:.3,sy:.3,sz:.02,ry});}for(const x of[-12,6])out.push({x,y:2.35,z:S/2-.3,sx:.55,sy:.2,sz:.05});
  inst(g,UC,mat('#c0261d',{roughness:.4,metalness:.2}),ex,'G290_extintor');inst(g,UB,mat('#c0261d',{roughness:.6}),exs,'G290_senal_extintor');inst(g,UB,glowMat(root,'#2e9d55',.9,1.6),out,'G290_salida');
  // Señales de peligro en los pisos de alta tensión.
  if(i<=1||i===3){const pos=i===0?[[-14,-S/2+.28,0],[14,-S/2+.28,0],[-.5,-11,Math.PI/2],[.5,-11,-Math.PI/2]]:i===1?[[-15,-S/2+.28,0],[15,-S/2+.28,0],[-8,S/2-.28,Math.PI],[8,S/2-.28,Math.PI]]:[[-10,-S/2+.28,0],[10,-S/2+.28,0],[-10,S/2-.28,Math.PI],[10,S/2-.28,Math.PI]];for(const[x,z,ry]of pos){const s=piece(g,UP,signs,.6,.75,1,x,1.7,z,'G290_senal_peligro');s.rotation.y=ry;}}
  CONTENTS1[id]?.(g,root,{S,h});});
 return n;}
const CONTENTS1={
 pb(g){// Fosa de aceite con grava bajo cada transformador y muro cortafuego entre los de cada lado.
  const gm=floorMat('gravel',7.4,6.4,2),curb=[];for(const[x,z]of[[-15,-12],[-15,2],[15,-12],[15,2],[0,14]]){flat(g,gm,7.4,6.4,x,.03,z+.6,'G290_fosa_aceite');for(const s of[-1,1]){curb.push({x,y:.09,z:z+.6+s*3.2,sx:7.6,sy:.18,sz:.18});curb.push({x:x+s*3.7,y:.09,z:z+.6,sx:.18,sy:.18,sz:6.4});}}
  const hm=floorMat('hatch',1,1,1);inst(g,UB,hm,curb,'G290_bordillo_fosa');for(const s of[-1,1])piece(g,UB,mat('#b9bdb6',{roughness:.9}),8.6,5,.3,s*15.3,2.5,-5,'G290_muro_cortafuego');},
 p2(g){// Tapetes aislantes frente a cada fila de interruptores.
  const mats2=[];for(let r=0;r<8;r++)mats2.push({x:-.05,y:.025,z:-17+r*4.6+.75+.6,sx:32.4,sy:.03,sz:.95});inst(g,UB,mat('#15181a',{roughness:.95}),mats2,'G290_tapete_aislante');},
 p5(g,root,{S}){// Videomuro frente a los pupitres y plafón acústico.
  const vt=tex('videowall',1024,256,paintVideowall290);piece(g,UB,mat('#11171a',{metalness:.4,roughness:.5}),18.6,3.7,.25,-10,2.15,-S/2+.42,'G290_videomuro_marco');
  const vm=glowMat(root,vt?'#ffffff':'#0a1016',.85,1.2,{map:vt,emissive:'#ffffff',emissiveMap:vt,roughness:.25});piece(g,UP,vm,18,3.4,1,-10,2.15,-S/2+.56,'G290_videomuro');
  const seams=[];for(let k=1;k<6;k++)seams.push({x:-19+k*3,y:2.15,z:-S/2+.57,sx:.03,sy:3.4,sz:.01});seams.push({x:-10,y:2.15,z:-S/2+.57,sx:18,sy:.03,sz:.01});inst(g,UB,mat('#05080a'),seams,'G290_videomuro_juntas');}};

// --- P.C.C. 2: acabados por área. Cada área tiene su origen en el centro de su sala. ---
function interior2(root){const [reg,tec,sef]=root.userData.floors,signs=signMat();let n=0;
 {const g=new THREE.Group();g.name='Interior290_regulacion';reg.add(g);const c=new THREE.Mesh(new THREE.CircleGeometry(13.4,64),floorMat('carpet',26.8,26.8,4));c.rotation.x=-Math.PI/2;c.position.y=.125;c.name='F290_piso_carpet';g.add(c);n++;
  const cove=new THREE.Mesh(new THREE.TorusGeometry(7.15,.08,8,64),glowMat(root,'#e6fff6',1,2,{emissive:'#bfffe8'}));cove.rotation.x=Math.PI/2;cove.position.y=8.1;cove.name='G290_luz_perimetral';g.add(cove);}
 {const g=new THREE.Group();g.name='Interior290_tecnico';tec.add(g);flat(g,floorMat('raised',22.6,33,2.4),22.6,33,-.5,.02,0,'F290_piso_raised');flat(g,floorMat('perforated',7.6,4,2.4),7.6,4,-1.9,.026,-2,'G290_pasillo_frio');n++;
  for(const z of[-5,1]){piece(g,UB,mat('#d9dcd8',{roughness:.5}),.9,2.2,2,-9.5,1.1,z,'G290_aire_precision');const gr=[];for(let k=0;k<6;k++)gr.push({x:-9.04,y:.4+k*.3,z,sx:.02,sy:.06,sz:1.7});inst(g,UB,mat('#4b5357'),gr,'G290_aire_rejilla');}
  const cy=[];for(let k=0;k<3;k++)cy.push({x:-11,y:.8,z:-14+k*.7,sx:.25,sy:1.6,sz:.25});inst(g,UC,mat('#c0261d',{roughness:.4,metalness:.2}),cy,'G290_cilindro_supresion');}
 {const g=new THREE.Group();g.name='Interior290_sef';sef.add(g);flat(g,floorMat('epoxy',21.6,33,3),21.6,33,-.15,.02,0,'F290_piso_epoxy');n++;const hm=floorMat('hatch',3.4,3.2,1.2);
  for(const x of[-5,5]){flat(g,hm,3.4,3.2,x,.03,2,'G290_zona_transformador');const s=piece(g,UP,signs,.5,.62,1,x,1.4,3.03,'G290_senal_peligro');s.rotation.y=0;}
  inst(g,UB,mat('#15181a',{roughness:.95}),[{x:-5,y:.03,z:-2.95,sx:3.4,sy:.03,sz:1},{x:5,y:.03,z:-2.95,sx:3.4,sy:.03,sz:1},{x:0,y:.03,z:-7.95,sx:4.4,sy:.03,sz:1}],'G290_tapete_aislante');}
 return n;}

// Aplica el diseño 290 a un edificio ya construido. id: 'pcc1' o 'pcc2'. Devuelve cuántos pisos o áreas recibió.
export function design290(root,id,geo={}){night(root);if(id==='pcc1'){facade1(root,geo);interior1(root,geo);}else interior2(root);root.userData.design290=root.userData.floors.length;return root.userData.design290;}

// Después de vestir el edificio (dress266): enciende de noche las ventanas de los edificios vecinos,
// las luminarias de la calle y los faros de los autos.
export function prepareNight290(root){const N=night(root),seen=new Set(N.glow.map(e=>e.m));root.traverse(o=>{if(!o.isMesh)return;if(/^F290|^G290_(luminaria|luz|bano|letrero|videomuro$|pasillo|zona|fosa|franja|tapete)/.test(o.name)){o.castShadow=false;}const m=o.material;if(seen.has(m))return;
  if(o.userData.kind266==='windows'&&m.map){const rp=m.map.repeat;const t=tex('nightwin',256,256,(c,W)=>paintNightWindows(c,W),[rp.x,rp.y]);if(!t)return;m.emissive=new THREE.Color('#ffffff');m.emissiveMap=t;m.emissiveIntensity=0;m.needsUpdate=true;seen.add(m);N.glow.push({m,day:0,night:1.1});}
  else if(o.name==='E268_light_cabezas'||o.name==='D268_light'){seen.add(m);N.glow.push({m,day:m.emissiveIntensity,night:o.name==='D268_light'?2:3});}});return N.glow.length;}
let skyNight=null;
function nightSky(){if(skyNight||!has2d())return skyNight||new THREE.Color('#0b1420');const c=document.createElement('canvas');c.width=4;c.height=256;const x=c.getContext('2d'),g=x.createLinearGradient(0,0,0,256);g.addColorStop(0,'#050a14');g.addColorStop(.6,'#13233a');g.addColorStop(1,'#2a3446');x.fillStyle=g;x.fillRect(0,0,4,256);skyNight=new THREE.CanvasTexture(c);skyNight.colorSpace=THREE.SRGBColorSpace;return skyNight;}
// Cambia la vista entre día y noche. Devuelve el estado aplicado.
export function setNight290(view,on){const r=view.root,N=r?.userData.night290;if(!N)return false;on=!!on;N.on=on;for(const e of N.glow)e.m.emissiveIntensity=on?e.night:e.day;for(const o of N.only)o.visible=on;
 if(view.scene){view.dayBackground??=view.scene.background;view.scene.background=on?nightSky():view.dayBackground;if(view.scene.fog)view.scene.fog.color.set(on?'#0d1622':'#cfdde4');if('environmentIntensity' in view.scene)view.scene.environmentIntensity=on?.14:.55;}
 if(view.hemi)view.hemi.intensity=on?.22:1.25;if(view.sun){view.sun.intensity=on?.45:3;view.sun.color.set(on?'#9fb4ff':'#fff1d6');}if(view.fill)view.fill.intensity=on?.15:.7;if(view.renderer)view.renderer.toneMappingExposure=on?1.2:.95;return on;}
