// Edificios de los Puestos Centrales de Control 265. Apartado nuevo del menú: se elige P.C.C. 1 o
// P.C.C. 2 y se recorre el edificio por fuera y piso por piso. La distribución por pisos y las listas
// de equipo salen de las diapositivas «Edificio del P.C.C. 1» del material del curso (METRO 7EM1).
// Las medidas y el acomodo dentro de cada piso son ilustrativos: el material da listas, no planos.
import * as THREE from 'three';
import {installFx312} from './visual-effects312.js?v=312';
import {design290,prepareNight290,setNight290,NOTE290} from './pcc-design290.js?v=290';
import {staffPcc296} from './personal-pcc296.js?v=314';
export const SOURCE265='Material del curso de Tracción Eléctrica, presentación METRO 7EM1: «Edificio del P.C.C. 1», subestación Buen Tono de 85/15 kV y diagrama unifilar de la subestación de alumbrado y fuerza del P.C.C. 2.';
export const ASSUMED265=Object.freeze({side:44,basement:5,ground:7,storey:4.2,note:'Las medidas del edificio y la posición de cada equipo dentro de su piso son ilustrativas. El material dice qué hay en cada piso, no dónde va cada cosa. Sí documenta que en el sótano el lado norte es de 85 kV y el sur de servicios, y que las subestaciones A y B están en lados opuestos.'});
// Pisos del P.C.C. 1, de abajo hacia arriba, tal como los rotulan las diapositivas.
export const FLOORS265=Object.freeze([
 {id:'sotano',name:'Sótano',slide:'Seccionador rotativo medio. Acometidas Jamaica y Nonoalco.',items:['Lado norte: acometidas en 85 kV','Transformadores de potencial y de corriente','Interruptores de 85 kV Oerlikon','Seccionador rotativo medio (S.R.M.)','Cuchillas de tierra','Tanques de CO2 para extinción de incendio','Buses de 85 kV','Lado sur: tanques y consolas de bombeo de aceite de los cables de 85 kV','Equipo de protección catódica','Botella de nitrógeno','Equipo de control de cárcamos de las galerías de cables','Galerías de cables de 15 kV'],text:'Aquí llega la energía de la compañía de luz en 85 kV: el cable de Jamaica alimenta la subestación del lado A y el de Nonoalco la del lado B. El S.R.M. está en el muro que divide las dos cámaras de buses y permite alimentar los cuatro transformadores con un solo cable.'},
 {id:'pb',name:'Planta baja',slide:'Local de transformadores TA1, TA2, TB1, TB2 y transformador de reserva.',items:['Seccionadores Soulé de 85 kV (SA1, SA2, SB1, SB2)','Transformadores de potencia de 38.5 MVA, 85/15 kV','Transformador de reserva','Bobinas de punto neutro','Grúa viajera con capacidad de 80 toneladas'],text:'Los transformadores bajan la tensión de 85 kV a 15 kV. Sus barras alimentadoras suben desde aquí hasta la sala de interruptores del segundo piso.'},
 {id:'p1',name:'Primer piso',slide:'Lockers.',items:['Lockers','Galería de cables de 15 kV y de control'],text:'Por la galería pasan los cables de 15 kV y los de control hacia las líneas.'},
 {id:'p2',name:'Segundo piso',slide:'Disyuntores de alta tensión de las subestaciones de rectificación.',items:['Salas de interruptores de 15 kV: llegadas, enlaces, buses de alumbrado y de tracción, y salidas','Cuatro buses de tracción','Dos buses de alumbrado'],text:'De cada interruptor de esta sala sale el cable de 15 kV de una subestación de rectificación. Para reponer una S.R. primero se conecta aquí su interruptor al bus y después se cierra desde el P.D.C.'},
 {id:'p3',name:'Tercer piso',slide:'Bodegas de permanencias.',items:['Bodegas de permanencias','Cableado de control','Grupo volante','Baterías'],text:'Piso de apoyo: bodegas, el cableado de control que sube a los pisos de mando y el respaldo de energía.'},
 {id:'p4',name:'Cuarto piso',slide:'Mando centralizado.',items:['Sala de relevadores','Cargadores y rectificadores','Banco de baterías','Telefonía','Programa General de Tráfico'],text:'Aquí están los relevadores del mando centralizado y los equipos que los mantienen alimentados.'},
 {id:'p5',name:'Quinto piso',slide:'Puesto Central de Control. Gerencias y subgerencias de líneas 1, 2 y 3.',items:['Puesto Central de Control','Puesto de Despacho de Carga (P.D.C.) y su tablero de distribución','Gerencias y subgerencias de líneas 1, 2 y 3'],text:'Desde este piso se coordinan los trenes y se telemanda la energía: el regulador del P.D.C. opera los interruptores y las S.R. desde el tablero de distribución.'},
 {id:'p6',name:'Sexto piso',slide:'Oficinas, videovigilancia, BINOI.',items:['Oficinas','Videovigilancia','BINOI','Simulador','Conmutador general'],text:'El material nombra el BINOI sin desarrollar la sigla.'}]);
export const BUILDINGS265=Object.freeze([
 {id:'pcc1',name:'P.C.C. 1',place:'Buen Tono',lines:'Líneas 1, 2, 3, 4, 5 y 6',text:'El «cerebro»: coordina y controla los movimientos de personal, trenes y equipos de las líneas 1 a 6. Recibe la energía de la CFE en 85 kV y la distribuye en 15 kV a las líneas 1, 2 y 3.'},
 {id:'pcc2',name:'P.C.C. 2',place:'Sede del Metro, Delicias 67',lines:'Líneas 7, 8, 9 y B; la infografía añade la 12',text:'Supervisa las líneas que no dependen del P.C.C. 1. Tiene la sala de regulación con un tablero de control óptico por línea, el cuarto técnico con los gabinetes de respaldo de telecomunicaciones y CBTC de la Nueva Línea 1, y su subestación de alumbrado y fuerza.'}]);
export function floorBase265(i){const A=ASSUMED265;return i===0?-A.basement:i===1?0:A.ground+(i-2)*A.storey;}
export function floorHeight265(i){const A=ASSUMED265;return i===0?A.basement:i===1?A.ground:A.storey;}

const mats=new Map();
function mat(color,o={}){const k=color+JSON.stringify(o);if(!mats.has(k))mats.set(k,new THREE.MeshStandardMaterial({color,roughness:.75,metalness:.1,...o}));return mats.get(k);}
function box(g,w,h,d,color,x,y,z,name,o){const m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),mat(color,o));m.position.set(x,y+h/2,z);if(name)m.name=name;g.add(m);return m;}
function cyl(g,r,h,color,x,y,z,name,rot){const m=new THREE.Mesh(new THREE.CylinderGeometry(r,r,h,18),mat(color));m.position.set(x,y+(rot?r:h/2),z);if(rot==='x')m.rotation.z=Math.PI/2;if(rot==='z')m.rotation.x=Math.PI/2;if(name)m.name=name;g.add(m);return m;}
function label(g,text,x,y,z,scale=1){let tex=null;if(typeof document!=='undefined'&&document.createElement){const c=document.createElement('canvas'),ctx=c.getContext?.('2d');if(ctx){c.width=512;c.height=96;ctx.fillStyle='#0d1a20e6';ctx.fillRect(0,0,512,96);ctx.strokeStyle='#79dbc1';ctx.lineWidth=4;ctx.strokeRect(2,2,508,92);ctx.fillStyle='#f2f6f4';let px=34;do{ctx.font=`600 ${px}px system-ui,sans-serif`;px-=2;}while(ctx.measureText(text).width>490&&px>14);ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillText(text,256,50);tex=new THREE.CanvasTexture(c);tex.colorSpace=THREE.SRGBColorSpace;}}
 const s=new THREE.Sprite(new THREE.SpriteMaterial({map:tex,color:tex?0xffffff:0x79dbc1,depthTest:false,transparent:true}));s.scale.set(10.5*scale,1.97*scale,1);s.position.set(x,y,z);s.name='Rotulo:'+text;s.renderOrder=5;g.add(s);return s;}
function rows(g,nx,nz,w,h,d,color,x0,z0,dx,dz,y,name){for(let i=0;i<nx;i++)for(let j=0;j<nz;j++)box(g,w,h,d,color,x0+i*dx,y,z0+j*dz,name);}

// Contenido de cada piso. y=0 es el suelo del piso.
const CONTENT={
 sotano(g){const S=ASSUMED265.side/2;box(g,.4,4.2,S,'#8a9296',0,0,-S/2,'Muro_divisor_buses');cyl(g,1.1,.5,'#d8a13a',0,2,-S/2,'SRM_seccionador_rotativo_medio','z');label(g,'S.R.M.',0,5.2,-S/2);
  for(const[s,n,src]of[[-1,'A','Jamaica'],[1,'B','Nonoalco']]){const x=s*14;
   for(let k=0;k<3;k++){cyl(g,.35,2.6,'#c9b79a',x+s*4+(k-1)*1.1,0,-19,`Mufa_llegada_${n}`);cyl(g,.3,1.5,'#6f8c9c',x+(k-1)*1.1,0,-19,`TP_${n}`);cyl(g,.3,1.2,'#9c6f8c',x-s*4+(k-1)*1.1,0,-19,`TC_${n}`);}
   box(g,1.2,1.6,.5,'#b04a3a',x+s*6.5,0,-16.5,`Cuchilla_tierra_${n}`);label(g,`Acometida ${src} · lado ${n}`,x,4.4,-19);
   box(g,3.2,1,1.6,'#5a6a72',x,0,-13,`Interruptor_Oerlikon_${n}`);for(let k=0;k<3;k++)cyl(g,.4,2.4,'#aab4b8',x+(k-1)*1.1,1,-13,`Oerlikon_polo_${n}`);label(g,`Interruptor Oerlikon 85 kV · ${n}`,x,4.6,-13);
   for(let k=0;k<3;k++)box(g,12,.18,.18,'#d8a13a',x-s*1,3+k*.45,-7-k*.6,`Bus_85kV_${n}`);label(g,`Buses de 85 kV · ${n}`,x,5.2,-7);
   for(let k=0;k<4;k++)cyl(g,.28,1.7,'#c0392b',s*(20.5),0,-18+k*.9,`Tanque_CO2_${n}`);}
  label(g,'Tanques de CO2',20.5,2.6,-16.5,.7);label(g,'LADO NORTE · 85 kV',0,6.6,-21,1.2);label(g,'LADO SUR · servicios',0,6.6,21,1.2);
  for(const s of[-1,1]){cyl(g,1,3,'#7d8a70',s*15,0,15,'Tanque_aceite_cables_85kV','x');box(g,1.6,1.5,.8,'#4d5d66',s*15,0,18,'Consola_bombeo_aceite');}label(g,'Bombeo de aceite · cables de 85 kV',-15,3.4,15,.9);
  box(g,1.2,2,.7,'#667a52',-5,0,19,'Proteccion_catodica');label(g,'Protección catódica',-5,3,19,.7);cyl(g,.25,1.6,'#3d5a80',-1.5,0,19,'Botella_nitrogeno');label(g,'Nitrógeno',-1.5,2.4,19,.5);
  box(g,1.6,2,.7,'#52667a',4,0,19,'Control_carcamos');label(g,'Control de cárcamos',4,3,19,.7);
  for(let k=0;k<4;k++)box(g,.9,.25,16,'#3a3f42',-9+k*6,2.2,9,'Galeria_cables_15kV');label(g,'Galerías de cables de 15 kV',0,3.6,8);},
 pb(g){for(const[n,x,z]of[['TA1',-15,-12],['TA2',-15,2],['TB1',15,-12],['TB2',15,2],['Reserva',0,14]]){box(g,5,3.4,3.4,'#5c6b73',x,0,z,`Transformador_${n}`);rows(g,5,1,.5,2.6,.3,'#8c979c',x-2,z+2,1,0,.4,`Radiador_${n}`);for(let k=0;k<3;k++)cyl(g,.22,1.4,'#c9b79a',x+(k-1)*1.2,3.4,z,`Boquilla_${n}`);label(g,n==='Reserva'?'Transformador de reserva':`${n} · 38.5 MVA · 85/15 kV`,x,6.2,z);}
  for(const[s,n]of[[-1,'A'],[1,'B']]){box(g,9,.3,5,'#2f3a40',s*15,0,-19.2,`Camara_Soule_${n}`,{transparent:true,opacity:.6});for(let k=1;k<=2;k++){box(g,2.2,2.2,1,'#b0762c',s*15+(k-1.5)*4,0,-19.4,`Seccionador_Soule_S${n}${k}`);}label(g,`Seccionadores Soulé S${n}1 y S${n}2`,s*15,3.6,-19.4);cyl(g,.7,1.6,'#7b6aa8',s*7,0,-5,`Bobina_punto_neutro_${n}1`);cyl(g,.7,1.6,'#7b6aa8',s*7,0,3,`Bobina_punto_neutro_${n}2`);}
  label(g,'Bobinas de punto neutro',0,3,-1,.8);
  const h=ASSUMED265.ground-1;for(const s of[-1,1])box(g,.5,.5,40,'#d8c23a',s*20.5,h,0,'Riel_grua_viajera');box(g,41,.9,1.4,'#d8c23a',0,h-.2,6,'Puente_grua_viajera_80t');box(g,1.6,1,1.6,'#3a3f42',4,h-1.3,6,'Polipasto_grua');label(g,'Grúa viajera · 80 toneladas',4,h+1.2,6);},
 p1(g){rows(g,8,2,3,2,.6,'#5d7482',-17.5,-17,5,3,0,'Lockers');label(g,'Lockers',0,3.4,-16);for(let k=0;k<5;k++)box(g,1,.2,26,'#3a3f42',-12+k*6,.6,6,'Galeria_cables_15kV_y_control');label(g,'Galería de cables de 15 kV y de control',0,2.6,6);},
 p2(g){for(let r=0;r<8;r++)rows(g,14,1,1.9,2.3,1.5,'#2e9d55',-15,-17+r*4.6,2.3,0,0,`Interruptor_15kV_fila${r+1}`);for(let k=0;k<4;k++)box(g,34,.2,.3,'#ff7a2f',0,3,-18+k*1.2,`Bus_traccion_${k+1}`);for(let k=0;k<2;k++)box(g,34,.2,.3,'#e8d44d',0,3,14+k*1.2,`Bus_alumbrado_${k+1}`);
  label(g,'Salas de interruptores de 15 kV',0,4.6,0,1.2);label(g,'Cuatro buses de tracción',-8,4,-17,.8);label(g,'Dos buses de alumbrado',-8,4,15,.8);},
 p3(g){rows(g,5,3,5,2.6,1.2,'#8a7a5c',-16,-17,8,4,0,'Bodega_permanencias');label(g,'Bodegas de permanencias',0,3.8,-13);rows(g,6,1,.7,2.2,8,'#3a3f42',-12,6,2.2,0,0,'Cableado_control');label(g,'Cableado de control',-7,3.4,6,.8);
  box(g,3,.5,2,'#4d5d66',8,0,6,'Grupo_volante_base');cyl(g,.7,1.6,'#5c6b73',7.2,.5,6,'Grupo_volante_motor','x');cyl(g,1.1,.5,'#b0762c',9,.5,6,'Grupo_volante_volante','x');label(g,'Grupo volante',8,3.6,6,.7);rows(g,4,2,1.6,1.2,.7,'#2c3e50',12,12,2,1.4,0,'Baterias');label(g,'Baterías',15,2.6,13,.6);},
 p4(g){for(let r=0;r<5;r++)rows(g,12,1,1.1,2.3,.6,'#4d5d66',-17,-18+r*3.2,1.4,0,0,'Sala_relevadores');label(g,'Sala de relevadores',-9,3.6,-12);rows(g,5,1,1.5,2.1,.9,'#7a6a3a',4,-17,2,0,0,'Cargador_rectificador');label(g,'Cargadores y rectificadores',9,3.4,-17,.8);rows(g,6,3,1.5,1.1,.7,'#2c3e50',4,-10,2,1.4,0,'Banco_baterias');label(g,'Banco de baterías',9,2.4,-9,.7);
  rows(g,6,1,.9,2.1,.8,'#3d5a80',-16,8,1.5,0,0,'Telefonia');label(g,'Telefonía',-12,3.2,8,.6);box(g,7,.9,3,'#8a7a5c',9,0,10,'Programa_general_trafico');rows(g,3,1,1.4,.8,.1,'#1c2b33',7,10,2,0,.9,'Pantalla_programa_trafico');label(g,'Programa General de Tráfico',9,3,10,.9);},
 p5(g){for(let c=0;c<4;c++){const cx=-9+(c%2)*10,cz=-11+Math.floor(c/2)*9;for(let k=0;k<7;k++){const a=Math.PI*(.15+.7*k/6);const m=box(g,1.5,1,.9,'#e5e08a',cx+Math.cos(a)*3.2,0,cz-Math.sin(a)*3.2+2,`Pupitre_regulacion_${c+1}`);m.rotation.y=a-Math.PI/2;}}label(g,'Puesto Central de Control',-4,3.4,-8,1.1);
  box(g,16,2.6,.5,'#33474f',9,0,-20.5,'Tablero_distribucion_PDC');rows(g,10,2,.9,.5,.08,'#79dbc1',2.2,-20.2,1.5,0,1,'Platina_PDC');box(g,5,.9,1.6,'#e5e08a',9,0,-16.5,'Pupitre_PDC');label(g,'P.D.C. · tablero de distribución',9,4,-20,1);
  for(let k=0;k<3;k++){box(g,10,2.4,.2,'#aab4b8',-14+k*12,0,10,`Oficina_gerencia_L${k+1}`,{transparent:true,opacity:.55});box(g,3,.8,1.4,'#8a7a5c',-14+k*12,0,15,`Escritorio_gerencia_L${k+1}`);label(g,`Gerencia y subgerencia · Línea ${k+1}`,-14+k*12,3.4,13,.8);}},
 p6(g){rows(g,5,3,2.4,.8,1.2,'#8a7a5c',-17,-17,4,3.4,0,'Oficinas');label(g,'Oficinas',-9,2.6,-14,.8);box(g,10,2.4,.3,'#1c2b33',12,0,-20.5,'Videovigilancia_muro');rows(g,5,2,1.7,.9,.08,'#39a7ff',8.4,-20.2,1.8,0,.3,'Videovigilancia_pantalla');box(g,8,.9,1.4,'#8a7a5c',12,0,-17,'Videovigilancia_consola');label(g,'Videovigilancia',12,3.6,-19,.8);
  box(g,9,2.4,.2,'#aab4b8',-13,0,4,'BINOI',{transparent:true,opacity:.55});rows(g,3,1,2,.8,1.2,'#8a7a5c',-16,7,3,0,0,'BINOI_puesto');label(g,'BINOI',-13,3.4,6,.6);
  box(g,4.5,2.4,2.6,'#ff7a2f',10,0,6,'Simulador');box(g,2,.9,1.4,'#8a7a5c',10,0,10,'Simulador_instructor');label(g,'Simulador',10,3.6,6,.7);rows(g,4,1,.9,2.1,.8,'#3d5a80',-2,16,1.5,0,0,'Conmutador_general');label(g,'Conmutador general',0,3.2,16,.7);}};

export function buildPcc1(){const A=ASSUMED265,S=A.side,root=new THREE.Group();root.name='Edificio_PCC1';const floors=[];
 FLOORS265.forEach((f,i)=>{const g=new THREE.Group();g.name='Piso_'+f.id;g.position.y=floorBase265(i);g.userData={index:i,id:f.id,base:floorBase265(i)};box(g,S,.35,S,i===0?'#4b5357':'#6b7377',0,-.35,0,'Losa_'+f.id);const h=floorHeight265(i);
  const walls=new THREE.Group();walls.name='Muros_'+f.id;for(const[w,d,x,z]of[[S,.25,0,-S/2],[S,.25,0,S/2],[.25,S,-S/2,0],[.25,S,S/2,0]])box(walls,w,h-.35,d,'#cfd8dc',x,0,z,null,{transparent:true,opacity:.16,depthWrite:false});g.add(walls);
  for(let k=0;k<7;k++)box(g,2,.3,.75,'#8c979c',-S/2+3.4,k*(h/7),S/2-5.8+k*.75,'Escalera_'+f.id);
  const c=new THREE.Group();c.name='Equipo_'+f.id;CONTENT[f.id](c);g.add(c);g.userData.content=c;root.add(g);floors.push(g);});
 // Fachada: volumen oscuro con celosía vertical, azotea roja con domo blanco y pórtico de estructura blanca al frente.
 const shell=new THREE.Group();shell.name='Fachada';const top=floorBase265(7)+A.storey,H=top;
 for(const[w,d,x,z]of[[S+.6,.3,0,-S/2-.2],[.3,S+.6,-S/2-.2,0],[.3,S+.6,S/2+.2,0]])box(shell,w,H,d,'#2b2a2c',x,0,z,'Fachada_muro');
 for(const s of[-1,1])box(shell,S/2-5,H,.3,'#2b2a2c',s*(S/4+2.6),0,S/2+.2,'Fachada_frente');box(shell,10.4,H-9,.3,'#1d1c1e',0,9,S/2+.2,'Fachada_frente_alto');box(shell,10.4,9,.2,'#3a3f42',0,0,S/2+.1,'Acceso_principal');
 const fin=new THREE.InstancedMesh(new THREE.BoxGeometry(.18,H,.35),mat('#3b3a3d'),4*44),M=new THREE.Matrix4();let n=0;for(let k=0;k<44;k++){const t=-S/2+.5+k*(S-1)/43;for(const[x,z]of[[t,-S/2-.5],[t,S/2+.5],[-S/2-.5,t],[S/2+.5,t]]){if(z===S/2+.5&&Math.abs(x)<5.4)continue;M.makeTranslation(x,H/2,z);fin.setMatrixAt(n++,M);}}fin.count=n;fin.name='Celosia_vertical';shell.add(fin);
 box(shell,S+.6,.5,S+.6,'#a3262e',0,top,0,'Azotea_roja');box(shell,S*.45,1.2,S*.4,'#f2f2f0',0,top+.5,0,'Domo_blanco');
 const steel='#e9ecee',pz=S/2+4;for(const s of[-1,1]){for(const dx of[0,3])for(const dz of[0,3])box(shell,.35,H+1,.35,steel,s*(9.5+dx),0,pz+dz-1.5,'Portico_columna');for(let y=3;y<H;y+=3.4){box(shell,3.4,.25,.25,steel,s*11,y,pz-1.5,'Portico_travesano');box(shell,3.4,.25,.25,steel,s*11,y,pz+1.5,'Portico_travesano');const d=box(shell,4.6,.2,.2,steel,s*11,y-1.7,pz+1.5,'Portico_diagonal');d.rotation.z=s*.82;}}
 for(const y of[H-1,H-4.5])box(shell,26,.4,.4,steel,0,y,pz,'Portico_viga');for(let k=0;k<8;k++){const d=box(shell,4.4,.2,.2,steel,-10.5+k*3,H-3,pz,'Portico_celosia');d.rotation.z=k%2?.9:-.9;}
 box(shell,6,3,.25,'#16181a',0,H-10,S/2+.5,'Placa_PCC1');label(shell,'P.C.C. 1 · Buen Tono',0,H-8.5,S/2+1.2,1.6);root.add(shell);
 box(root,S*2.4,.2,S*2.4,'#59636a',0,-.22,0,'Terreno').userData.ground=true;
 root.userData={floors,shell};detail268(root);structure268(root);surroundings268(root,S,S,7);const gr=root.getObjectByName('Terreno');gr.scale.set(3.6,1,3.6);design290(root,'pcc1',{S,base:floorBase265,height:floorHeight265,top});return root;}

// --- P.C.C. 2 (267). Fuentes: infografía «Metro CDMX PCC2» que aportó el usuario, boletín del Metro sobre la
// supervisión del cuarto técnico (julio de 2024) y el diagrama unifilar del material del curso.
export const SOURCES267=Object.freeze({infografia:'Infografía «Metro CDMX · PCC2» aportada por el usuario',boletin:'Boletín del Metro sobre la supervisión del P.C.C. 2 (recorrido de julio de 2024)',curso:'Material del curso, presentación METRO 7EM1: diagrama unifilar de la subestación de alumbrado y fuerza del P.C.C. 2',prensa:'Reportaje de Chilango sobre el Puesto Central de Control'});
export const PCC2_LINES267=Object.freeze([{id:'7',name:'Línea 7',route:'Mixcoac - El Rosario',color:'#e87722'},{id:'8',name:'Línea 8',route:'Garibaldi - Constitución de 1917',color:'#009a44'},{id:'9',name:'Línea 9',route:'Tacubaya - Pantitlán',color:'#5b3a29'},{id:'B',name:'Línea B',route:'Buenavista - Ciudad Azteca',color:'#8a8d8f'},{id:'12',name:'Línea 12',route:'Tláhuac - Mixcoac',color:'#b99e51',onlyInfographic:true}]);
export const TCO_PARTS267=Object.freeze(['Reloj madre','Indicador de retrasos','Control de tráfico','Número de tren','Estación','Alimentación de tracción']);
export const AREAS267=Object.freeze([
 {id:'regulacion',name:'Sala de regulación',slide:'Un puesto por línea, con su tablero de control óptico.',items:['Líneas 7, 8, 9 y B (infografía y prensa); la infografía añade la Línea 12','Tablero de control óptico: '+TCO_PARTS267.join(', ').toLowerCase(),'Hora pico de 6:00 a 10:00: en la Línea 8 circulan 24 trenes y se mueven unos 300 usuarios por minuto (infografía)','Cada regulador tiene un tablero para cortar corriente, computadoras, teléfono y monitor con imágenes de los andenes (prensa)'],text:'El tablero de control óptico muestra la línea completa. Arriba va el reloj madre y el indicador de retrasos; al centro, el control de tráfico con cada estación y el número de cada tren; abajo, la alimentación de tracción. La sala se dibuja circular porque así aparece en la foto de la infografía.'},
 {id:'tecnico',name:'Cuarto técnico',slide:'Gabinetes de respaldo de telecomunicaciones y de CBTC.',items:['Gabinetes de respaldo de telecomunicaciones','Gabinetes de respaldo del Control de Trenes Basado en Comunicaciones (CBTC)','Interconectado con la Nueva Línea 1','Sistema redundante: respalda las comunicaciones del nuevo P.C.C. 1','En la fecha del boletín funcionaba para el tramo Pantitlán - Isabel la Católica'],text:'Si el equipo principal de la Nueva Línea 1 falla, estos gabinetes mantienen las telecomunicaciones y el control de trenes. Según el boletín, se enlazan por la galería subterránea de cables. El material no dice cuántos gabinetes son; los que se dibujan son ilustrativos.'},
 {id:'sef',name:'Subestación de alumbrado y fuerza',slide:'Diagrama unifilar del material del curso.',items:['Dos transformadores de 500 kVA','Alimentación en 15 kV desde el P.C.C. 1: circuitos AA 109 y AB 109','Dos cabinas «N» y una cabina «P»'],text:'Da la energía del propio edificio. Llega por dos circuitos distintos del P.C.C. 1 para que la falla de uno no lo deje sin alimentación.'}]);
export const PCC2_NOTES267=Object.freeze(['Ubicación: el boletín del Metro lo sitúa en la sede de Delicias 67. La infografía dice Talleres de Zaragoza; se toma el dato del boletín.','La infografía menciona trenes de 750 V modelos NM16 «Toro» y NM22 «Dragón»; no se pudo confirmar en qué líneas del P.C.C. 2 circulan.','El edificio no está descrito en ninguna fuente: se dibuja como un volumen sin pisos y las tres áreas van una junto a otra.']);
// Textura del tablero de control óptico: esquema propio, no copia de un tablero real.
export function paintTco267(ctx,line,W=1024,H=384){ctx.fillStyle='#17110d';ctx.fillRect(0,0,W,H);ctx.fillStyle='#2a1f18';ctx.fillRect(0,0,W,6);ctx.fillRect(0,H-6,W,6);
 ctx.fillStyle='#0b0b0b';ctx.fillRect(W/2-90,14,180,46);ctx.fillStyle='#ff3b30';ctx.font='700 34px monospace';ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillText('07:42:15',W/2,38);
 ctx.fillStyle=line.color;ctx.fillRect(24,16,150,40);ctx.fillStyle='#ffffff';ctx.font='700 26px system-ui,sans-serif';ctx.fillText(line.name,99,37);
 ctx.fillStyle='#ffd27a';ctx.font='600 18px system-ui,sans-serif';ctx.fillText('RETRASOS',W-110,26);ctx.fillStyle='#0b0b0b';ctx.fillRect(W-170,38,120,26);ctx.fillStyle='#ff9f0a';ctx.font='700 20px monospace';ctx.fillText('+01:30',W-110,52);
 const n=12,x0=60,x1=W-60;for(const[y,dir]of[[130,1],[190,-1]]){ctx.strokeStyle='#f5a623';ctx.lineWidth=4;ctx.beginPath();ctx.moveTo(x0,y);ctx.lineTo(x1,y);ctx.stroke();for(let k=0;k<n;k++){const x=x0+(x1-x0)*k/(n-1);ctx.fillStyle='#f5a623';ctx.fillRect(x-3,y-9,6,18);if((k*7+(dir>0?1:4))%3===0){ctx.fillStyle='#0b0b0b';ctx.fillRect(x+10,y-13,44,26);ctx.strokeStyle='#ffe08a';ctx.lineWidth=2;ctx.strokeRect(x+10,y-13,44,26);ctx.fillStyle='#ffe08a';ctx.font='700 17px monospace';ctx.fillText(String(11+((k*5+(dir>0?0:3))%24)).padStart(2,'0'),x+32,y+1);}}}
 for(let k=0;k<n;k++){const x=x0+(x1-x0)*k/(n-1);ctx.fillStyle='#d9d2c5';ctx.fillRect(x-22,214,44,8);}
 ctx.strokeStyle='#e8c84a';ctx.lineWidth=3;for(const y of[290,330]){ctx.beginPath();ctx.moveTo(x0,y);ctx.lineTo(x1,y);ctx.stroke();}for(let k=0;k<6;k++){const x=x0+40+(x1-x0-80)*k/5;ctx.beginPath();ctx.moveTo(x,262);ctx.lineTo(x,330);ctx.stroke();ctx.fillStyle=k%4===3?'#ff3b30':'#3fd17f';ctx.beginPath();ctx.arc(x,262,9,0,7);ctx.fill();}
 ctx.fillStyle='#bfb6a8';ctx.font='600 16px system-ui,sans-serif';ctx.textAlign='left';ctx.fillText('CONTROL DE TRÁFICO',x0,96);ctx.fillText('ALIMENTACIÓN DE TRACCIÓN',x0,356);return 6;}
function tcoTexture(line){if(typeof document==='undefined'||!document.createElement)return null;const c=document.createElement('canvas');c.width=1024;c.height=384;const ctx=c.getContext?.('2d');if(!ctx)return null;paintTco267(ctx,line);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t;}
export function buildPcc2(){const root=new THREE.Group();root.name='Edificio_PCC2';const W=78,D=34,shell=new THREE.Group();shell.name='Fachada';box(shell,W,12,D,'#9aa7ad',0,0,0,'Volumen_no_descrito',{transparent:true,opacity:.1,depthWrite:false});label(shell,'P.C.C. 2 · Delicias 67 · edificio no descrito',0,14,0,2);root.add(shell);box(root,W,.3,D,'#6b7377',0,-.3,0,'Losa_pcc2');
 const area=(i,x)=>{const g=new THREE.Group();g.name='Area_'+AREAS267[i].id;g.position.x=x;g.userData={index:i,id:AREAS267[i].id,base:0,center:x};const c=new THREE.Group();c.name='Equipo_'+AREAS267[i].id;g.add(c);g.userData.content=c;root.add(g);return c;};
 // Sala de regulación: circular, un puesto por línea mirando a su tablero.
 {const c=area(0,-22),R=13;const ring=new THREE.Mesh(new THREE.CylinderGeometry(R+.6,R+.6,.12,48),mat('#b9c2bd'));ring.position.y=.06;ring.name='Piso_sala_circular';c.add(ring);const dome=new THREE.Mesh(new THREE.TorusGeometry(R*.55,.35,10,40),mat('#3fa37c'));dome.rotation.x=Math.PI/2;dome.position.y=8.4;dome.name='Plafon_circular';c.add(dome);
  PCC2_LINES267.forEach((L,k)=>{const a=-Math.PI/2+(k-2)*(Math.PI*2/5.6),cx=Math.cos(a),cz=Math.sin(a);const tex=tcoTexture(L),panel=new THREE.Mesh(new THREE.BoxGeometry(10,3.75,.3),new THREE.MeshStandardMaterial({color:tex?'#ffffff':'#17110d',map:tex,emissive:'#ffffff',emissiveMap:tex,emissiveIntensity:tex?.55:0,roughness:.6}));panel.position.set(cx*R,3.4,cz*R);panel.lookAt(0,3.4,0);panel.name='Tablero_control_optico_L'+L.id;c.add(panel);
   const clock=box(c,1.6,.5,.2,'#0b0b0b',cx*(R-.3),5.6,cz*(R-.3),'Reloj_madre_L'+L.id);clock.lookAt(0,5.85,0);
   for(let j=-1;j<=1;j++){const b=a+j*.13,d=box(c,2.2,.95,1,'#c9b48a',Math.cos(b)*(R-5),0,Math.sin(b)*(R-5),'Pupitre_regulador_L'+L.id);d.lookAt(0,.475,0);const mon=box(c,1.3,.8,.08,'#39a7ff',Math.cos(b)*(R-4.6),.95,Math.sin(b)*(R-4.6),'Pantalla_andenes_L'+L.id);mon.lookAt(0,1.35,0);}
   const tag=box(c,2.4,.6,.15,L.color,cx*(R-.25),1.05,cz*(R-.25),'Rotulo_color_L'+L.id);tag.lookAt(0,1.35,0);label(c,L.name+(L.onlyInfographic?' · solo en la infografía':''),cx*(R-1),6.9,cz*(R-1),.9);});
  label(c,'Sala de regulación',0,9.8,0,1.5);}
 // Cuarto técnico: gabinetes de respaldo de telecomunicaciones y CBTC de la Nueva Línea 1.
 {const c=area(1,6);for(let k=0;k<6;k++){box(c,1.1,2.3,1,'#33474f',-5+k*1.25,0,-5,'Gabinete_respaldo_telecom');box(c,1.1,2.3,1,'#4a3f5c',-5+k*1.25,0,1,'Gabinete_respaldo_CBTC');}label(c,'Respaldo de telecomunicaciones',-1.9,3.6,-5,1);label(c,'Respaldo de CBTC · Nueva Línea 1',-1.9,3.6,1,1);
  for(let k=0;k<3;k++)box(c,.9,.18,14,'#3a3f42',-4+k*2.2,2.9,-1,'Charola_cables');box(c,.5,.5,10,'#d8a13a',4.6,.1,6,'Enlace_galeria_subterranea');label(c,'A la galería de cables · enlace con el nuevo P.C.C. 1',4.6,2,10,1);box(c,2.4,.9,1.2,'#c9b48a',3.5,0,-8,'Puesto_supervision');box(c,1.4,.8,.08,'#39a7ff',3.5,.95,-8.2,'Pantalla_supervision');label(c,'Cuarto técnico',0,5.4,-2,1.5);}
 // Subestación de alumbrado y fuerza.
 {const c=area(2,28);
  for(const[sd,cto]of[[-1,'AA 109'],[1,'AB 109']]){const x=sd*5;box(c,.3,.3,9,'#d8a13a',x-2.6,.3,7.5,`Cable_15kV_${cto.replace(' ','_')}`);label(c,`De P.C.C. 1 · circuito ${cto}`,x-2.6,2.2,11,.8);box(c,1.6,2.4,1.6,'#4d5d66',x-2.6,0,2,'Proteccion_transformador');box(c,2.2,2.2,2,'#5c6b73',x,0,2,'Transformador_500kVA');label(c,'Transformador de 500 kVA',x,3.4,2,.8);box(c,1.6,2.4,1.6,'#4d5d66',x+2.5,0,2,'Interruptor_baja_tension');box(c,3,2.2,1,'#3d5a80',x,0,-4,'Cabina_N');label(c,'Cabina «N»',x,3.2,-4,.6);}
  box(c,4,2.2,1,'#7b6aa8',0,0,-9,'Cabina_P');label(c,'Cabina «P»',0,3.2,-9,.6);label(c,'Subestación de alumbrado y fuerza',0,5.4,0,1.3);}
 box(root,150,.2,90,'#59636a',0,-.42,0,'Terreno');const floors=root.children.filter(o=>/^Area_/.test(o.name));root.userData={floors,shell};detail268(root);shell268(root,W,D);surroundings268(root,W,D,23);root.getObjectByName('Terreno').scale.set(2.4,1,3.2);design290(root,'pcc2');return root;}

// --- Acabados 266: texturas procedurales, sombras y contornos. Solo en navegador. ---
const texCache=new Map();
function rnd(seed){let a=seed>>>0;return()=>{a=(a+0x6D2B79F5)|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};}
// Texturas en gris: el color lo pone el material, así una textura sirve para todos los tonos.
export function paint266(kind,ctx,W=256){const r=rnd(kind.length*7919+kind.charCodeAt(0));ctx.fillStyle='#d9d9d9';ctx.fillRect(0,0,W,W);const speck=(n,a,lo=90,hi=255)=>{for(let i=0;i<n;i++){const v=lo+r()*(hi-lo)|0;ctx.fillStyle=`rgba(${v},${v},${v},${a})`;ctx.fillRect(r()*W,r()*W,1+r()*2,1+r()*2);}};
 if(kind==='concrete'){speck(5200,.22);ctx.strokeStyle='rgba(60,60,60,.55)';ctx.lineWidth=2;for(let k=0;k<=2;k++){ctx.beginPath();ctx.moveTo(k*W/2,0);ctx.lineTo(k*W/2,W);ctx.moveTo(0,k*W/2);ctx.lineTo(W,k*W/2);ctx.stroke();}for(let i=0;i<7;i++){ctx.fillStyle=`rgba(40,40,40,${.05+r()*.07})`;ctx.beginPath();ctx.ellipse(r()*W,r()*W,10+r()*30,6+r()*18,r()*3,0,7);ctx.fill();}}
 else if(kind==='asphalt'){ctx.fillStyle='#bdbdbd';ctx.fillRect(0,0,W,W);speck(9000,.35,40,230);}
 else if(kind==='metal'){for(let y=0;y<W;y++){const v=200+r()*45|0;ctx.fillStyle=`rgb(${v},${v},${v})`;ctx.fillRect(0,y,W,1);}speck(500,.12);}
 else if(kind==='cabinet'){for(let y=0;y<W;y++){const v=214+r()*22|0;ctx.fillStyle=`rgb(${v},${v},${v})`;ctx.fillRect(0,y,W,1);}ctx.strokeStyle='rgba(30,30,30,.75)';ctx.lineWidth=3;ctx.strokeRect(8,8,W-16,W-16);ctx.beginPath();ctx.moveTo(W/2,8);ctx.lineTo(W/2,W-8);ctx.stroke();ctx.fillStyle='rgba(25,25,25,.7)';for(let k=0;k<6;k++){ctx.fillRect(24,W-70+k*8,W/2-48,3);ctx.fillRect(W/2+24,W-70+k*8,W/2-48,3);}ctx.fillStyle='rgba(20,20,20,.85)';ctx.fillRect(W/2-14,W/2-18,6,36);ctx.fillRect(W/2+8,W/2-18,6,36);ctx.fillStyle='#ffffff';ctx.fillRect(30,26,W/2-60,22);ctx.fillRect(W/2+30,26,W/2-60,22);for(const[x,c]of[[40,'#6f6f6f'],[60,'#9a9a9a'],[W/2+40,'#6f6f6f']]){ctx.fillStyle=c;ctx.beginPath();ctx.arc(x,66,5,0,7);ctx.fill();}}
 else if(kind==='ribbed'){for(let x=0;x<W;x+=16){const g=ctx.createLinearGradient(x,0,x+16,0);g.addColorStop(0,'#8c8c8c');g.addColorStop(.5,'#f2f2f2');g.addColorStop(1,'#8c8c8c');ctx.fillStyle=g;ctx.fillRect(x,0,16,W);}speck(700,.1);}
 else if(kind==='slats'){for(let x=0;x<W;x+=8){ctx.fillStyle=x%16?'#ffffff':'#7a7a7a';ctx.fillRect(x,0,8,W);}speck(1200,.12);}
 else if(kind==='wood'){for(let y=0;y<W;y++){const v=190+Math.sin(y*.21)*18+r()*24|0;ctx.fillStyle=`rgb(${v},${v},${v})`;ctx.fillRect(0,y,W,1);}}
 else if(kind==='screen'){ctx.fillStyle='#f4f4f4';ctx.fillRect(0,0,W,W);ctx.fillStyle='rgba(20,20,20,.8)';ctx.fillRect(0,0,W,10);ctx.fillRect(0,W-10,W,10);ctx.fillRect(0,0,10,W);ctx.fillRect(W-10,0,10,W);ctx.strokeStyle='rgba(40,40,40,.55)';ctx.lineWidth=3;for(let k=0;k<5;k++){ctx.beginPath();ctx.moveTo(24,40+k*42);for(let x=24;x<W-24;x+=14)ctx.lineTo(x,40+k*42+(r()-.5)*22);ctx.stroke();}}
 else if(kind==='porcelain'){for(let y=0;y<W;y+=32){const g=ctx.createLinearGradient(0,y,0,y+32);g.addColorStop(0,'#ffffff');g.addColorStop(.75,'#b5b5b5');g.addColorStop(1,'#6e6e6e');ctx.fillStyle=g;ctx.fillRect(0,y,W,32);}}
 else if(kind==='windows'){ctx.fillStyle='#e2e2e2';ctx.fillRect(0,0,W,W);speck(1500,.1);for(let y=10;y<W;y+=32)for(let x=8;x<W;x+=32){const v=r();ctx.fillStyle=v>.82?'#fff7d6':v>.4?'#5d6b78':'#3f4a55';ctx.fillRect(x,y,18,20);ctx.fillStyle='rgba(255,255,255,.25)';ctx.fillRect(x,y,18,3);ctx.fillStyle='rgba(60,60,60,.6)';ctx.fillRect(x-2,y+20,22,3);}}
 else if(kind==='leaves'){ctx.fillStyle='#cfcfcf';ctx.fillRect(0,0,W,W);for(let i=0;i<2600;i++){const v=110+r()*145|0;ctx.fillStyle=`rgb(${v},${v},${v})`;ctx.beginPath();ctx.ellipse(r()*W,r()*W,2+r()*4,1+r()*2,r()*3,0,7);ctx.fill();}}
 else if(kind==='pavers'){ctx.fillStyle='#d6d6d6';ctx.fillRect(0,0,W,W);speck(2500,.18);ctx.strokeStyle='rgba(70,70,70,.5)';ctx.lineWidth=1.5;for(let y=0;y<W;y+=32)for(let x=(y/32%2)*32-32;x<W;x+=64)ctx.strokeRect(x,y,64,32);}
 return kind;}
export const KINDS266=Object.freeze(['concrete','asphalt','metal','cabinet','ribbed','slats','wood','screen','porcelain','windows','leaves','pavers']);
// Qué acabado lleva cada pieza, según su nombre.
export function kindOf266(name){if(!name)return null;
 {const m=/^(?:D268|E268)_([a-zA-Z]+)/.exec(name);if(m){const k=m[1];return k==='concrete'||k==='sidewalk'?'concrete':k==='pavers'?'pavers':k==='road'?'asphalt':k==='windows'?'windows':k==='grass'||k==='leaves'?'leaves':k==='bark'||k==='wood'?'wood':k==='metal'?'metal':k==='cabinet'?'cabinet':k==='ribbed'?'ribbed':k==='porcelain'?'porcelain':k==='screen'?'screen':null;}}
 if(/^Losa/.test(name))return'concrete';if(name==='Terreno')return'asphalt';if(/^Fachada|Celosia/.test(name))return'slats';
 if(/Radiador|Bodega|Lockers/.test(name))return'ribbed';if(/Mufa|TP_|TC_|Boquilla|Oerlikon_polo/.test(name))return'porcelain';
 if(/pantalla|Pantalla|Platina/.test(name))return'screen';if(/Escritorio|Programa_general|consola|Oficinas|puesto|instructor|Pupitre/.test(name))return'wood';
 if(/^Tablero_control_optico/.test(name))return null;if(/Gabinete_respaldo/.test(name))return'cabinet';if(/Pupitre_regulador|Puesto_supervision/.test(name))return'wood';if(/Piso_sala|Losa_pcc2/.test(name))return'concrete';if(/Charola|Enlace_galeria|Plafon|Reloj_madre|Rotulo_color/.test(name))return'metal';if(/Interruptor_15kV|relevadores|Cargador|Telefonia|Conmutador|Cabina|Proteccion|Control_carcamos|Tablero|Interruptor_baja|Cableado|Consola_bombeo|Baterias|Banco_baterias|Seccionador_Soule/.test(name))return'cabinet';
 if(/Transformador|Tanque|Bus_|Portico|grua|Grua|Riel|Puente|Galeria|Botella|volante|Bobina|Interruptor_Oerlikon|Cuchilla|SRM|Cable_|Simulador$|Azotea|Domo|Muro_divisor|Escalera|Camara|Acceso|Placa/.test(name))return'metal';return null;}
function texture266(kind,repeat=1){const k=kind+'@'+repeat;if(texCache.has(k))return texCache.get(k);if(typeof document==='undefined'||!document.createElement)return null;const c=document.createElement('canvas');c.width=c.height=256;const ctx=c.getContext?.('2d');if(!ctx)return null;paint266(kind,ctx);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(repeat,repeat);t.anisotropy=8;texCache.set(k,t);return t;}
const dressed=new Map();
// Aplica texturas, sombras y contornos a un edificio ya construido. Devuelve cuántas piezas vistió.
export function dress266(root){let n=0;const edge=new THREE.LineBasicMaterial({color:'#101619',transparent:true,opacity:.38});const add=[];
 root.traverse(o=>{if(!o.isMesh||o.isSprite)return;const kind=kindOf266(o.name),m=o.material,solid=!m.transparent;o.castShadow=solid&&o.name!=='Terreno';o.receiveShadow=solid;if(!kind)return;
  const env=/^E268_/.test(o.name),sc=o.scale,repeat=env&&kind==='windows'?Math.max(1,Math.round(sc.y/9)):env&&(kind==='asphalt'||kind==='pavers'||kind==='concrete')&&!o.isInstancedMesh?Math.max(1,Math.round(Math.max(sc.x,sc.z)/7)):kind==='leaves'?2:kind==='concrete'?6:kind==='asphalt'?14:kind==='slats'&&!o.isInstancedMesh?10:1,tex=texture266(kind,repeat),key=m.uuid+kind+repeat;
  if(!dressed.has(key)){const c=m.clone();c.map=tex;if(tex&&kind!=='slats'&&!/Azotea|Pupitre/.test(o.name))c.color.lerp(new THREE.Color('#ffffff'),.14);c.roughness=kind==='metal'||kind==='porcelain'?.42:kind==='screen'?.25:kind==='cabinet'?.55:.9;c.metalness=kind==='metal'?.55:kind==='cabinet'||kind==='ribbed'?.3:.05;if(tex&&kind!=='screen'&&kind!=='porcelain'){c.bumpMap=tex;c.bumpScale=kind==='asphalt'?.25:kind==='concrete'||kind==='pavers'||kind==='leaves'?.8:kind==='ribbed'||kind==='slats'?1.4:.5;}if(kind==='windows'){c.roughness=.5;c.metalness=.15;}if(kind==='screen'){c.emissive=c.color.clone();c.emissiveMap=tex;c.emissiveIntensity=.55;}dressed.set(key,c);}
  o.material=dressed.get(key);o.userData.kind266=kind;n++;
  if(solid&&!o.isInstancedMesh&&!/^Losa|Terreno|Fachada|Portico|Escalera|Platina|pantalla|^D268|^E268/.test(o.name))add.push(o);});
 for(const o of add){const l=new THREE.LineSegments(new THREE.EdgesGeometry(o.geometry,30),edge);l.name='Contorno266';l.raycast=()=>{};o.add(l);}
 root.userData.dressed266=n;return n;}
function sky266(){if(typeof document==='undefined')return new THREE.Color('#8fa3ae');const c=document.createElement('canvas');c.width=4;c.height=256;const x=c.getContext('2d'),g=x.createLinearGradient(0,0,0,256);g.addColorStop(0,'#5f8fb8');g.addColorStop(.55,'#b9d0de');g.addColorStop(1,'#e6ebe8');x.fillStyle=g;x.fillRect(0,0,4,256);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;return t;}

// --- Realismo 268: entorno urbano, estructura del edificio y detalle de los equipos. ---
// El entorno (calles, banquetas, árboles, edificios vecinos) es ambientación: no reproduce las
// manzanas reales de Buen Tono ni de Delicias. El detalle de los equipos es genérico de su tipo.
const UB=new THREE.BoxGeometry(1,1,1),UC=new THREE.CylinderGeometry(1,1,1,16),US=new THREE.IcosahedronGeometry(1,1);
function kid(parent,geo,color,sx,sy,sz,x,y,z,kind,o){const m=new THREE.Mesh(geo,mat(color,o));m.scale.set(sx,sy,sz);m.position.set(x,y,z);m.name='D268_'+kind;parent.add(m);return m;}
function inst(parent,geo,color,list,name,o){if(!list.length)return null;const m=new THREE.InstancedMesh(geo,mat(color,o),list.length),M=new THREE.Matrix4(),q=new THREE.Quaternion(),e=new THREE.Euler();list.forEach((t,i)=>{e.set(t.rx||0,t.ry||0,t.rz||0);M.compose(new THREE.Vector3(t.x,t.y,t.z),q.setFromEuler(e),new THREE.Vector3(t.sx,t.sy,t.sz));m.setMatrixAt(i,M);});m.name=name;parent.add(m);return m;}
const CAB268=/^(Interruptor_15kV|Sala_relevadores|Cargador_rectificador|Telefonia|Conmutador_general|Cabina_|Gabinete_respaldo|Proteccion_|Control_carcamos|Interruptor_baja|Seccionador_Soule|Consola_bombeo|Lockers)/;
const DESK268=/^(Pupitre_|Escritorio_|Puesto_supervision|Simulador_instructor|Videovigilancia_consola|BINOI_puesto|Oficinas$|Programa_general_trafico)/;
const POR268=/^(Mufa_|TP_|TC_|Boquilla_|Oerlikon_polo)/;
// Añade piezas de detalle a cada equipo según su nombre. Devuelve cuántos equipos detalló.
export function detail268(root){let n=0;const todo=[];root.traverse(o=>{if(o.isMesh&&!o.isInstancedMesh&&o.name&&!/^(D268|E268)/.test(o.name))todo.push(o);});
 const lamps=new Map();const lamp=(o,x,y,z,c)=>{const g=o.parent;if(!lamps.has(g))lamps.set(g,{g:[],r:[]});const v=new THREE.Vector3(x,y,z).applyQuaternion(o.quaternion).add(o.position);lamps.get(g)[c].push({x:v.x,y:v.y,z:v.z,sx:.07,sy:.07,sz:.04});};
 for(const o of todo){const p=o.geometry.parameters||{},w=p.width,h=p.height,d=p.depth,name=o.name;
  if(/^Transformador_/.test(name)&&w){n++;kid(o,UB,'#3d484e',w+.5,.3,d+.5,0,-h/2+.15,0,'metal');kid(o,UB,'#4f5d65',w+.25,.14,d+.25,0,h/2+.07,0,'metal');for(const s of[-1,1])kid(o,UB,'#2d3438',w+1,.25,.3,0,-h/2-.1,s*d*.3,'metal');
   if(h>3){const c=kid(o,UC,'#5c6b73',.5,w*.7,.5,0,h/2+1.25,-d*.3,'metal');c.rotation.z=Math.PI/2;for(const s of[-1,1])kid(o,UB,'#3d484e',.14,1,.14,s*w*.25,h/2+.55,-d*.3,'metal');kid(o,UC,'#8c979c',.07,1.2,.07,w*.3,h/2+.6,-d*.05,'metal').rotation.x=.9;kid(o,UB,'#d8d2b8',.7,.45,.04,-w*.2,.3,-d/2-.03,'screen');kid(o,UB,'#33474f',.9,1.3,.4,w/2+.22,-h/2+1,-d*.2,'cabinet');
    for(let k=0;k<3;k++){const f=kid(o,UC,'#20272b',.42,.12,.42,-1.4+k*1.4,-.2,d/2+.62,'metal');f.rotation.x=Math.PI/2;kid(o,UC,'#9aa5aa',.1,.14,.1,-1.4+k*1.4,-.2,d/2+.64,'metal').rotation.x=Math.PI/2;}}
   else{for(let k=0;k<3;k++){kid(o,UC,'#c9b79a',.1,.5,.1,(k-1)*.5,h/2+.25,0,'porcelain');for(let j=0;j<3;j++)kid(o,UC,'#b7a587',.17,.04,.17,(k-1)*.5,h/2+.12+j*.13,0,'porcelain');}kid(o,UB,'#d8d2b8',.5,.3,.04,0,.2,-d/2-.03,'screen');}}
  else if(POR268.test(name)&&p.radiusTop){n++;const r=p.radiusTop,hh=p.height,k=Math.max(4,Math.floor(hh/.26));for(let j=0;j<k;j++)kid(o,UC,j%2?'#a8532f':'#8f4526',r*1.55,.07,r*1.55,0,-hh/2+.18+j*(hh-.3)/k,0,'porcelain');kid(o,UC,'#9aa5aa',r*.9,.16,r*.9,0,hh/2+.08,0,'metal');kid(o,UC,'#c8ccd0',r*.25,.3,r*.25,0,hh/2+.3,0,'metal');kid(o,UC,'#5a6a72',r*1.25,.12,r*1.25,0,-hh/2+.06,0,'metal');}
  else if(/^Interruptor_Oerlikon_/.test(name)&&w){n++;for(const sx of[-1,1])for(const sz of[-1,1])kid(o,UB,'#3d484e',.14,h,.14,sx*(w/2-.1),0,sz*(d/2-.1),'metal');kid(o,UB,'#33474f',1,1.3,.5,0,.2,-d/2-.3,'cabinet');kid(o,UB,'#d8d2b8',.4,.25,.03,0,.5,-d/2-.57,'screen');kid(o,UC,'#b0762c',.05,w*.9,.05,0,h/2+.1,d/2-.2,'metal').rotation.z=Math.PI/2;lamp(o,-.25,.9,-d/2-.57,'g');lamp(o,.25,.9,-d/2-.57,'r');}
  else if(/^(Bus_85kV|Bus_traccion|Bus_alumbrado)/.test(name)&&w){n++;const k=Math.max(3,Math.round(w/5));for(let j=0;j<k;j++){const x=-w/2+w*(j+.5)/k;kid(o,UC,'#8f4526',.09,.5,.09,x,.34,0,'porcelain');kid(o,UC,'#a8532f',.15,.05,.15,x,.3,0,'porcelain');kid(o,UC,'#a8532f',.15,.05,.15,x,.45,0,'porcelain');kid(o,UB,'#3d484e',.12,.08,.6,x,.62,0,'metal');}}
  else if(name==='SRM_seccionador_rotativo_medio'){n++;for(let j=0;j<3;j++){const a=j*Math.PI*2/3,b=kid(o,UB,'#b0762c',.12,.12,1.9,Math.cos(a)*.0,0,0,'metal');b.rotation.y=a;const i1=kid(o,UC,'#8f4526',.16,.7,.16,Math.sin(a)*.95,.5,Math.cos(a)*.95,'porcelain');i1.rotation.z=0;}kid(o,UC,'#3d484e',.3,.9,.3,0,.6,0,'metal');kid(o,UC,'#d8c23a',.5,.08,.5,0,1.1,0,'metal');}
  else if(/^Tanque_CO2/.test(name)){n++;const hh=p.height,r=p.radiusTop;kid(o,US,'#c0392b',r,r*.6,r,0,hh/2,0,'metal');kid(o,UC,'#c8ccd0',.06,.22,.06,0,hh/2+r*.6+.08,0,'metal');kid(o,UC,'#20272b',.1,.05,.1,0,hh/2+r*.6+.2,0,'metal');kid(o,UB,'#3d484e',.5,.05,.5,0,-hh/2+.4,-.18,'metal');}
  else if(/^Tanque_aceite/.test(name)){n++;const hh=p.height,r=p.radiusTop;for(const s of[-1,1]){kid(o,UB,'#3d484e',.3,.25,r*1.6,-r*.75,s*hh*.3,0,'metal').rotation.z=0;kid(o,US,'#7d8a70',r,.35,r,0,s*hh/2,0,'metal');}kid(o,UC,'#c8ccd0',.05,.6,.05,r+.25,0,0,'metal');kid(o,UC,'#d8d2b8',.16,.05,.16,r+.05,.5,0,'screen').rotation.z=Math.PI/2;}
  else if(/^Botella_nitrogeno/.test(name)){n++;kid(o,US,'#3d5a80',p.radiusTop,p.radiusTop*.7,p.radiusTop,0,p.height/2,0,'metal');kid(o,UC,'#c8ccd0',.05,.2,.05,0,p.height/2+.25,0,'metal');}
  else if(CAB268.test(name)&&w){n++;kid(o,UB,'#1c2327',w*.96,.12,d*.96,0,-h/2+.06,0,'metal');kid(o,UB,'#2b3236',w*.7,.1,d*.5,0,h/2+.05,0,'metal');if(!/Lockers|Seccionador_Soule/.test(name)){lamp(o,-w*.22,h*.36,-d/2-.02,'g');lamp(o,w*.1,h*.36,-d/2-.02,'r');lamp(o,-w*.22,h*.36,d/2+.02,'g');}
   if(/Seccionador_Soule/.test(name)){for(let j=0;j<3;j++){kid(o,UC,'#8f4526',.14,1,.14,(j-1)*.6,h/2+.5,0,'porcelain');for(let q=0;q<4;q++)kid(o,UC,'#a8532f',.22,.05,.22,(j-1)*.6,h/2+.2+q*.22,0,'porcelain');}kid(o,UB,'#b0762c',1.5,.06,.08,0,h/2+1.03,0,'metal');}}
  else if(/^(Tablero_distribucion_PDC|Videovigilancia_muro)/.test(name)&&w){n++;kid(o,UB,'#1c2327',w+.2,.2,d+.3,0,-h/2+.1,0,'metal');kid(o,UB,'#1c2327',w+.2,.12,d+.3,0,h/2+.06,0,'metal');if(/PDC/.test(name))for(let j=0;j<16;j++){lamp(o,-w/2+.6+j*(w-1.2)/15,.75,d/2+.02,j%5===2?'r':'g');lamp(o,-w/2+.6+j*(w-1.2)/15,.5,d/2+.02,'g');}}
  else if(DESK268.test(name)&&w){n++;const top=h/2,big=w>4;kid(o,UB,'#2b3236',w+.1,.06,d+.1,0,top+.03,0,'metal');const k=big?Math.round(w/1.6):w>1.8?2:1;for(let j=0;j<k;j++){const x=k===1?0:-w/2+w*(j+.5)/k;kid(o,UC,'#20272b',.04,.3,.04,x,top+.2,-d*.2,'metal');kid(o,UB,'#11171a',.62,.4,.04,x,top+.52,-d*.2,'metal');kid(o,UB,'#39a7ff',.56,.34,.01,x,top+.52,-d*.2+.026,'screen');kid(o,UB,'#20272b',.42,.02,.15,x,top+.07,d*.18,'metal');
    kid(o,UC,'#20272b',.25,.05,.25,x,-h/2+.03,d/2+.65,'metal');kid(o,UC,'#3d484e',.035,.42,.035,x,-h/2+.25,d/2+.65,'metal');kid(o,UB,'#27323a',.5,.09,.5,x,-h/2+.5,d/2+.65,'rubber');kid(o,UB,'#27323a',.5,.55,.08,x,-h/2+.85,d/2+.9,'rubber');}}
  else if(/^(Galeria_cables|Charola_cables|Cableado_control)/.test(name)&&w){n++;const long=d>w,L=long?d:w,W=long?w:d,cols=['#111417','#c0392b','#1f6fb2','#e8d44d','#2e9d55','#d9d9d9'];if(!/Cableado/.test(name)){for(const s of[-1,1])kid(o,UB,'#8c979c',long?.05:L,.14,long?L:.05,long?s*W/2:0,h/2+.05,long?0:s*W/2,'metal');const k=Math.max(3,Math.floor(W/.16));for(let j=0;j<k;j++){const c=kid(o,UC,cols[j%cols.length],.055,L*.995,.055,long?-W/2+W*(j+.5)/k:0,h/2+.06,long?0:-W/2+W*(j+.5)/k,'rubber');if(long)c.rotation.x=Math.PI/2;else c.rotation.z=Math.PI/2;}}else{kid(o,UB,'#1c2327',w+.1,.1,d+.1,0,-h/2+.05,0,'metal');for(let j=0;j<6;j++)kid(o,UC,cols[j],.05,h*.9,.05,(j-2.5)*.09,0,-d/2-.05,'rubber');}}
  else if(name==='Puente_grua_viajera_80t'){n++;for(const s of[-1,1]){kid(o,UB,'#b59f24',1.2,1.1,3,s*(w/2-.6),0,0,'metal');for(const t of[-1,1])kid(o,UC,'#20272b',.3,.3,.3,s*(w/2-.6),-.5,t*1.1,'metal').rotation.z=Math.PI/2;}kid(o,UB,'#b59f24',w,.1,.25,0,h/2+.05,d/2-.1,'metal');kid(o,UB,'#b59f24',w,.1,.25,0,h/2+.05,-d/2+.1,'metal');kid(o,UB,'#11171a',2.6,.5,.04,-6,0,d/2+.03,'screen');}
  else if(name==='Polipasto_grua'){n++;kid(o,UC,'#20272b',.45,1.3,.45,0,.1,0,'metal').rotation.z=Math.PI/2;for(const s of[-1,1])kid(o,UC,'#111417',.03,2.6,.03,s*.2,-1.7,0,'rubber');kid(o,UB,'#d8c23a',.7,.5,.4,0,-3.1,0,'metal');const hk=new THREE.Mesh(new THREE.TorusGeometry(.28,.07,8,16,Math.PI*1.5),mat('#20272b'));hk.position.set(0,-3.65,0);hk.name='D268_metal';o.add(hk);}
  else if(/^(Baterias|Banco_baterias)/.test(name)&&w){n++;kid(o,UB,'#3d484e',w+.12,.08,d+.12,0,-h/2+.04,0,'metal');const k=Math.max(2,Math.round(w/.4));for(let j=0;j<k;j++){const x=-w/2+w*(j+.5)/k;kid(o,UB,'#11171a',w/k*.9,.05,d*.9,x,h/2+.03,0,'rubber');kid(o,UC,'#c0392b',.03,.07,.03,x-.05,h/2+.09,d*.2,'metal');kid(o,UC,'#1f6fb2',.03,.07,.03,x+.05,h/2+.09,-d*.2,'metal');}}
  else if(/^Bodega_permanencias/.test(name)&&w){n++;for(let j=1;j<4;j++)kid(o,UB,'#2b3236',w+.04,.05,d+.04,0,-h/2+j*h/4,0,'metal');for(const sx of[-1,1])for(const sz of[-1,1])kid(o,UB,'#1f6fb2',.08,h+.1,.08,sx*w/2,.05,sz*d/2,'metal');}
  else if(/^Bobina_punto_neutro/.test(name)){n++;const r=p.radiusTop,hh=p.height;for(let j=0;j<6;j++)kid(o,UC,'#5d4f86',r*1.06,.05,r*1.06,0,-hh/2+.15+j*(hh-.3)/5,0,'metal');kid(o,UC,'#8f4526',.12,.5,.12,0,hh/2+.25,0,'porcelain');kid(o,UB,'#3d484e',r*2.2,.1,r*2.2,0,-hh/2+.05,0,'metal');}
  else if(/^Grupo_volante_(motor|volante)/.test(name)){n++;const hh=p.height;for(const s of[-1,1])kid(o,UB,'#3d484e',.5,.5,.25,0,s*(hh/2+.1),0,'metal').rotation.z=Math.PI/2;kid(o,UC,'#c8ccd0',.12,hh+.8,.12,0,0,0,'metal');}
  else if(name==='Simulador'&&w){n++;kid(o,UB,'#9fd0e8',w*.8,h*.4,.05,0,h*.15,d/2+.03,'glass',{transparent:true,opacity:.45});for(const sx of[-1,1])for(const sz of[-1,1])kid(o,UC,'#c8ccd0',.09,.5,.09,sx*w*.4,-h/2-.2,sz*d*.4,'metal');kid(o,UB,'#f2f2f0',w,.12,d,0,h/2+.06,0,'metal');}
  else if(/^(Cuchilla_tierra|Proteccion_catodica)/.test(name)&&w){n++;kid(o,UB,'#1c2327',w*.96,.1,d*.96,0,-h/2+.05,0,'metal');kid(o,UC,'#b0762c',.04,.9,.04,0,h/2+.2,0,'metal').rotation.z=.8;}
  else if(/^Escalera_/.test(name)&&w){kid(o,UB,'#8c979c',.05,1,.05,-w/2+.05,.6,0,'metal');kid(o,UB,'#8c979c',.05,1,.05,w/2-.05,.6,0,'metal');}}
 for(const[g,L]of lamps){inst(g,UB,'#3fd17f',L.g,'D268_lampG',{emissive:'#3fd17f',emissiveIntensity:1.6});inst(g,UB,'#ff4d3d',L.r,'D268_lampR',{emissive:'#ff4d3d',emissiveIntensity:1.6});}
 root.userData.detailed268=n;return n;}

// Estructura del P.C.C. 1: columnas y trabes perimetrales por piso, núcleo de escalera y elevador,
// zócalo, pretil, equipos de azotea, marquesina y portón de maniobras. Ilustrativa.
export function structure268(root){const A=ASSUMED265,S=A.side,{floors,shell}=root.userData,e=S/2-.55,pts=[-e,-e/3,e/3,e];
 floors.forEach((f,i)=>{const h=floorHeight265(i)-.35,g=new THREE.Group();g.name='Estructura268_'+f.userData.id;const col=[],beam=[];
  for(const a of pts)for(const b of pts){if(Math.abs(a)<e-.01&&Math.abs(b)<e-.01)continue;col.push({x:a,y:h/2,z:b,sx:.8,sy:h,sz:.8});col.push({x:a,y:h-.2,z:b,sx:1.15,sy:.4,sz:1.15});}
  for(const s of[-1,1]){beam.push({x:0,y:h-.35,z:s*e,sx:S-1,sy:.7,sz:.45});beam.push({x:s*e,y:h-.35,z:0,sx:.45,sy:.7,sz:S-1});}
  inst(g,UB,'#b8bcb6',col,'E268_concrete_columnas');inst(g,UB,'#a9ada7',beam,'E268_concrete_trabes');
  // Núcleo de escalera y elevador en la esquina noroeste.
  const c=new THREE.Group(),dh=Math.min(h,2.4);c.position.set(-S/2+.3,0,S/2-6.6);kid(c,UB,'#c9cdc6',.25,h,6.3,4.6,h/2,3.15,'concrete');kid(c,UB,'#c9cdc6',4.7,h,.25,2.3,h/2,0,'concrete');kid(c,UB,'#7f8a90',2.2,dh,.1,1.5,dh/2,-.16,'metal');kid(c,UB,'#3d484e',1.05,dh-.1,.04,.96,dh/2,-.22,'metal');kid(c,UB,'#3d484e',1.05,dh-.1,.04,2.04,dh/2,-.22,'metal');kid(c,UB,'#d8d2b8',.2,.2,.03,2.9,1.3,-.2,'screen');g.add(c);
  // Puerta de acceso al piso y extintor.
  kid(g,UB,'#5a6a72',1.8,2.3,.12,S/2-6,1.15,-S/2+.2,'metal');kid(g,UC,'#c0392b',.12,.55,.12,S/2-4.4,.9,-S/2+.35,'metal');kid(g,UB,'#2e9d55',.9,.3,.04,S/2-6,2.65,-S/2+.3,'screen',{emissive:'#2e9d55',emissiveIntensity:.8});
  f.add(g);f.userData.structure=g;});
 const top=floorBase265(7)+A.storey;kid(shell,UB,'#8d9288',S+1.2,1.1,S+1.2,0,.55,0,'concrete');for(const[w,d,x,z]of[[S+.9,.35,0,-S/2-.3],[S+.9,.35,0,S/2+.3],[.35,S+.9,-S/2-.3,0],[.35,S+.9,S/2+.3,0]])kid(shell,UB,'#7a1c22',w,1.1,d,x,top+.9,z,'metal');
 for(const[x,z]of[[-12,-12],[-12,10],[12,-13],[13,9]]){kid(shell,UB,'#c8ccd0',4,1.8,2.6,x,top+1.4,z,'ribbed');kid(shell,UC,'#3d484e',.8,.15,.8,x,top+2.35,z,'metal');kid(shell,UB,'#8c979c',.5,.5,7,x+2.4,top+.8,z+2,'metal');}
 kid(shell,UC,'#c8ccd0',.06,6,.06,-17,top+3.5,15,'metal');kid(shell,UC,'#f2f2f0',.7,.2,.7,-17,top+5.4,15,'metal').rotation.x=1.2;
 kid(shell,UB,'#2b2f33',11.5,.35,4.5,0,4.4,S/2+2.4,'metal');for(const s of[-1,1]){kid(shell,UC,'#c8ccd0',.1,4.4,.1,s*5.3,2.2,S/2+4.3,'metal');kid(shell,UB,'#9fd0e8',2.3,3.2,.08,s*1.25,1.9,S/2+.55,'glass',{transparent:true,opacity:.5});kid(shell,UB,'#20272b',.08,3.3,.12,s*2.45,1.9,S/2+.55,'metal');}kid(shell,UB,'#20272b',.08,3.3,.12,0,1.9,S/2+.55,'metal');
 kid(shell,UB,'#5a6a72',.25,6,9,S/2+.45,3.2,-9,'ribbed');kid(shell,UB,'#d8c23a',.3,.25,9.4,S/2+.5,6.35,-9,'metal');
 root.userData.structured268=floors.length;return floors.length;}

// P.C.C. 2: como ninguna fuente describe el edificio, se dibuja en corte: muros bajos, columnas y canceles entre áreas.
export function shell268(root,W,D){const g=new THREE.Group();g.name='Corte268';const col=[],wall=[];for(const sx of[-1,1])for(let k=0;k<=6;k++){col.push({x:-W/2+.4+k*(W-.8)/6,y:2.2,z:sx*(D/2-.4),sx:.7,sy:4.4,sz:.7});}
 for(const s of[-1,1]){wall.push({x:0,y:.7,z:s*(D/2-.15),sx:W,sy:1.4,sz:.3});wall.push({x:s*(W/2-.15),y:.7,z:0,sx:.3,sy:1.4,sz:D});}inst(g,UB,'#b8bcb6',col,'E268_concrete_columnas');inst(g,UB,'#c9cdc6',wall,'E268_concrete_muros');
 for(const x of[-6,17]){kid(g,UB,'#c9cdc6',.25,1.1,D-1,x,.55,0,'concrete');kid(g,UB,'#9fd0e8',.08,1.9,D-1,x,2.05,0,'glass',{transparent:true,opacity:.28,depthWrite:false});kid(g,UB,'#3d484e',.14,.1,D-1,x,3.05,0,'metal');}
 kid(g,UB,'#5a6a72',2,2.4,.14,-30,1.2,D/2-.12,'metal');kid(g,UB,'#2e9d55',.9,.3,.04,-30,2.75,D/2-.3,'screen',{emissive:'#2e9d55',emissiveIntensity:.8});root.add(g);return g;}
// Entorno urbano alrededor de un edificio de huella w × d.
export function surroundings268(root,w,d,seed=7){const g=new THREE.Group();g.name='Entorno268';const r=rnd(seed),lotX=w/2+9,lotZ=d/2+11,sw=4,st=11,Y=-.3;
 const flat=(name,color,sx,sz,x,z,y=Y,kind='concrete')=>{const m=new THREE.Mesh(UB,mat(color));m.scale.set(sx,.12,sz);m.position.set(x,y,z);m.name='E268_'+kind+'_'+name;g.add(m);return m;};
 flat('patio','#8f948c',lotX*2,lotZ*2,0,0,Y+.02,'pavers');
 // Banquetas y calles en los cuatro lados.
 const ox=lotX+sw/2,oz=lotZ+sw/2,rx=lotX+sw+st/2,rz=lotZ+sw+st/2,L=(rx+st/2+sw)*2+60;
 for(const s of[-1,1]){flat('banqueta','#b3b6ae',L,sw,0,s*oz,Y+.1,'sidewalk');flat('banqueta','#b3b6ae',sw,lotZ*2,s*ox,0,Y+.1,'sidewalk');flat('calle','#3b3f43',L,st,0,s*rz,Y-.04,'road');flat('calle','#3b3f43',st,L,s*rx,0,Y-.05,'road');flat('banqueta','#b3b6ae',L,sw,0,s*(rz+st/2+sw/2),Y+.1,'sidewalk');flat('banqueta','#b3b6ae',sw,L,s*(rx+st/2+sw/2),0,Y+.1,'sidewalk');}
 const dash=[],cross=[];for(const s of[-1,1]){for(let x=-L/2+3;x<L/2;x+=7){if(Math.abs(Math.abs(x)-rx)<st/2+3)continue;dash.push({x,y:Y+.035,z:s*rz,sx:3,sy:.02,sz:.16});}for(let z=-L/2+3;z<L/2;z+=7){if(Math.abs(Math.abs(z)-rz)<st/2+3)continue;dash.push({x:s*rx,y:Y+.035,z,sx:.16,sy:.02,sz:3});}
  for(const t of[-1,1])for(let k=0;k<7;k++){cross.push({x:s*rx-st/2+.9+k*1.55,y:Y+.035,z:t*(rz-st/2-1.6),sx:.75,sy:.02,sz:3});cross.push({x:s*(rx-st/2-1.6),y:Y+.035,z:t*rz-st/2+.9+k*1.55,sx:3,sy:.02,sz:.75});}}
 inst(g,UB,'#e9e4c8',dash,'E268_paint_carriles');inst(g,UB,'#f2f2f0',cross,'E268_paint_cebras');
 // Barda perimetral con reja y portón al frente.
 const post=[],bar=[];const fence=(x0,z0,x1,z1)=>{const n=Math.max(1,Math.round(Math.hypot(x1-x0,z1-z0)/3));for(let k=0;k<=n;k++)post.push({x:x0+(x1-x0)*k/n,y:Y+1.25,z:z0+(z1-z0)*k/n,sx:.14,sy:2.4,sz:.14});const cx=(x0+x1)/2,cz=(z0+z1)/2,lx=Math.abs(x1-x0)||.06,lz=Math.abs(z1-z0)||.06;for(const yy of[.5,1.4,2.3])bar.push({x:cx,y:Y+yy,z:cz,sx:lx,sy:.06,sz:lz});bar.push({x:cx,y:Y+.25,z:cz,sx:lx+(.24*(lx>1)),sy:.5,sz:lz+(.24*(lz>1)),wall:1});};
 fence(-lotX,-lotZ,lotX,-lotZ);fence(-lotX,-lotZ,-lotX,lotZ);fence(lotX,-lotZ,lotX,lotZ);fence(-lotX,lotZ,-7,lotZ);fence(7,lotZ,lotX,lotZ);
 inst(g,UB,'#2b3236',post,'E268_metal_postes');inst(g,UB,'#2b3236',bar.filter(b=>!b.wall),'E268_metal_reja');inst(g,UB,'#a7aba3',bar.filter(b=>b.wall),'E268_concrete_murete');
 kid(g,UB,'#c8ccd0',2.6,2.8,2.6,-9.5,Y+1.4,lotZ-1.6,'concrete').name='E268_concrete_caseta';kid(g,UB,'#9fd0e8',2.2,1,.06,-9.5,Y+1.9,lotZ-.28,'glass',{transparent:true,opacity:.5});kid(g,UB,'#3d484e',3,.14,3,-9.5,Y+2.87,lotZ-1.6,'metal');const arm=kid(g,UB,'#f2f2f0',9,.12,.12,-3.2,Y+1.1,lotZ+.2,'metal');arm.name='E268_metal_pluma';kid(g,UB,'#c0392b',.3,1.2,.3,-7.8,Y+.6,lotZ+.2,'metal');
 // Árboles, luminarias, bancas y jardineras.
 const trunk=[],leaf=[],leaf2=[],pole=[],head=[],planter=[];const tree=(x,z,k=1)=>{const hh=(3+r()*2.2)*k;trunk.push({x,y:Y+hh/2,z,sx:.2*k,sy:hh,sz:.2*k});planter.push({x,y:Y+.16,z,sx:1.5,sy:.2,sz:1.5});for(let j=0;j<4;j++){const s=(1.5+r()*1.2)*k;(j%2?leaf:leaf2).push({x:x+(r()-.5)*1.7*k,y:Y+hh+.4+(r()-.3)*1.6*k,z:z+(r()-.5)*1.7*k,sx:s,sy:s*.82,sz:s,ry:r()*6});}};
 for(const s of[-1,1]){for(let x=-L/2+9;x<L/2-6;x+=12.5){if(Math.abs(Math.abs(x)-rx)<st/2+5)continue;if(!(s>0&&Math.abs(x)<9))tree(x+(r()-.5)*2,s*(oz+.2));tree(x+5,s*(rz+st/2+sw/2+.2),1.15);}for(let z=-lotZ+5;z<lotZ-3;z+=11)tree(s*(ox+.2),z+(r()-.5)*2);}
 for(const[x,z]of[[-lotX+4,-lotZ+4],[lotX-4,-lotZ+4],[-lotX+4,lotZ-4],[lotX-5,lotZ-6],[lotX-4,0],[-lotX+4,2]])tree(x,z,.9);
 const lampAt=(x,z,ry)=>{pole.push({x,y:Y+3.6,z,sx:.09,sy:7.2,sz:.09});pole.push({x:x+Math.sin(ry)*.9,y:Y+7.15,z:z+Math.cos(ry)*.9,sx:.07,sy:.07,sz:1.9,ry});head.push({x:x+Math.sin(ry)*1.8,y:Y+7.08,z:z+Math.cos(ry)*1.8,sx:.32,sy:.1,sz:.7,ry});};
 for(const s of[-1,1]){for(let x=-L/2+15;x<L/2;x+=25)if(Math.abs(Math.abs(x)-rx)>st/2+3)lampAt(x,s*(oz+1.3),s>0?0:Math.PI);for(let z=-lotZ+8;z<lotZ;z+=22)lampAt(s*(ox+1.3),z,s>0?Math.PI/2:-Math.PI/2);}
 inst(g,UC,'#5b4634',trunk,'E268_bark_troncos');inst(g,US,'#3f7a3a',leaf,'E268_leaves_follaje');inst(g,US,'#2f6a35',leaf2,'E268_leaves_follaje2');inst(g,UB,'#6f5a45',planter,'E268_soil_cajetes');inst(g,UB,'#4b5357',pole,'E268_metal_luminarias');inst(g,UB,'#fff3c4',head,'E268_light_cabezas',{emissive:'#fff3c4',emissiveIntensity:.9});
 for(const[x,z]of[[lotX-6,lotZ-3],[-lotX+7,lotZ-3]]){kid(g,UB,'#7a5a3a',2.4,.12,.6,x,Y+.6,z,'wood');kid(g,UB,'#7a5a3a',2.4,.5,.1,x,Y+.95,z-.3,'wood');for(const s of[-1,1])kid(g,UB,'#2b3236',.1,.6,.6,x+s*1,Y+.3,z,'metal');}
 for(const[x,z,sx,sz]of[[lotX-5,-lotZ+7,6,9],[-lotX+5,-6,6,14]])flat('jardin','#4f8a45',sx,sz,x,z,Y+.14,'grass');
 // Edificios vecinos genéricos, del otro lado de las calles.
 const far=rx+st/2+sw+2,farZ=rz+st/2+sw+2,pal=['#b9b2a3','#9aa3a8','#c4a98c','#8e9aa6','#b7bcb4','#a39489','#c9c3b4'];let b=0;const bld=(x,z,sx,sz,low)=>{const hh=low?5+r()*6:8+r()*15;const m=new THREE.Mesh(UB,mat(pal[b++%pal.length]));m.scale.set(sx,hh,sz);m.position.set(x,Y+hh/2,z);m.name='E268_windows_edificio';g.add(m);const t=new THREE.Mesh(UB,mat('#6f757a'));t.scale.set(sx*.4,1.6,sz*.4);t.position.set(x+(r()-.5)*sx*.3,Y+hh+.8,z);t.name='E268_ribbed_azotea';g.add(t);kid(g,UB,'#5a5f63',sx+.3,.5,sz+.3,x,Y+hh+.25,z,'concrete');};
 for(const s of[-1,1]){let x=-far-6;while(x<far+10){const sx=13+r()*12;bld(x+sx/2,s*(farZ+9+r()*2),sx,16+r()*5,s>0);x+=sx+1.5+r()*3;}let z=-farZ+16;while(z<farZ-22){const sz=13+r()*10;bld(s*(far+9+r()*2),z+sz/2,16+r()*5,sz,s>0);z+=sz+1.5+r()*3;}}
 // Autos estacionados y uno circulando en cada calle. Genéricos.
 const cc=['#b03a2e','#d9d9d9','#2c3e50','#7f8c8d','#f1c40f','#1f6fb2','#f2f2f0','#27323a'];let ci=0;const car=(x,z,ry)=>{const c=new THREE.Group();c.position.set(x,Y+.08,z);c.rotation.y=ry;c.name='E268_auto';const col=cc[ci++%cc.length];kid(c,UB,col,4.2,.7,1.75,0,.6,0,'paint',{metalness:.6,roughness:.35});kid(c,UB,col,2.2,.6,1.6,-.15,1.2,0,'paint',{metalness:.6,roughness:.35});kid(c,UB,'#1b2a33',2.25,.45,1.62,-.15,1.2,0,'glass',{metalness:.8,roughness:.15});kid(c,UB,'#fff6d0',.06,.16,1.3,2.1,.7,0,'light',{emissive:'#fff6d0',emissiveIntensity:.5});kid(c,UB,'#b0201a',.06,.16,1.3,-2.1,.7,0,'light',{emissive:'#b0201a',emissiveIntensity:.5});for(const sx of[-1,1])for(const sz of[-1,1])kid(c,UC,'#15181a',.34,.24,.34,sx*1.35,.34,sz*.82,'rubber').rotation.x=Math.PI/2;g.add(c);};
 for(const s of[-1,1]){for(let x=-far+4;x<far;x+=8+r()*9)if(Math.abs(Math.abs(x)-rx)>st/2+6&&r()>.35)car(x,s*(rz+st/2-1.3),s>0?0:Math.PI);car(s*20+r()*8,s*(rz-1.7),s>0?Math.PI:0);car(s*(rx+1.7),-s*18,s>0?-Math.PI/2:Math.PI/2);}
 for(let k=0;k<4;k++)car(lotX-3.2,-lotZ+16+k*3.1,Math.PI/2+(k%2?Math.PI:0));
 root.add(g);root.userData.surroundings=g;return g;}

// --- Vista ---
const doc=typeof document!=='undefined'?document:null;let dialog,view;
class PccView265{
 constructor(dlg){this.dialog=dlg;this.canvas=dlg.querySelector('canvas');this.building=null;this.floor=null;this.buildT=null;}
 async init(){const {OrbitControls}=await import('./vendor/OrbitControls.js');this.renderer=new THREE.WebGLRenderer({canvas:this.canvas,antialias:true,powerPreference:'high-performance'});this.renderer.setPixelRatio(Math.min(2,window.devicePixelRatio||1));this.renderer.outputColorSpace=THREE.SRGBColorSpace;this.renderer.toneMapping=THREE.ACESFilmicToneMapping;installFx312(this.renderer,{radius:1});this.renderer.toneMappingExposure=.95;this.renderer.shadowMap.enabled=true;this.renderer.shadowMap.type=THREE.PCFSoftShadowMap;this.scene=new THREE.Scene();this.scene.background=sky266();this.hemi=new THREE.HemisphereLight('#eaf3ff','#6b665c',1.25);this.scene.add(this.hemi);const sun=this.sun=new THREE.DirectionalLight('#fff1d6',3);sun.position.set(55,90,70);sun.castShadow=true;sun.shadow.mapSize.set(4096,4096);const sc=sun.shadow.camera;sc.left=sc.bottom=-110;sc.right=sc.top=110;sc.near=10;sc.far=320;sun.shadow.bias=-.0006;sun.shadow.normalBias=.05;this.scene.add(sun,sun.target);const fill=this.fill=new THREE.DirectionalLight('#bcd4ff',.7);fill.position.set(-60,40,-50);this.scene.add(fill);this.scene.fog=new THREE.Fog('#cfdde4',170,520);try{const pm=new THREE.PMREMGenerator(this.renderer),es=new THREE.Scene();es.background=sky266();const sunBall=new THREE.Mesh(new THREE.SphereGeometry(6,12,8),new THREE.MeshBasicMaterial({color:'#fff6dc'}));sunBall.position.set(30,45,35);es.add(sunBall);this.scene.environment=pm.fromScene(es,.04).texture;this.scene.environmentIntensity=.55;pm.dispose();}catch{}
  this.camera=new THREE.PerspectiveCamera(42,1,.5,1400);this.controls=new OrbitControls(this.camera,this.canvas);this.controls.enableDamping=true;this.controls.maxPolarAngle=Math.PI*.495;this.controls.minDistance=8;this.controls.maxDistance=330;this.clock=new THREE.Clock();this.resize=()=>{const r=this.canvas.parentElement.getBoundingClientRect();if(r.width<2)return;this.renderer.setSize(r.width,r.height,false);this.camera.aspect=r.width/r.height;this.camera.updateProjectionMatrix();};window.addEventListener('resize',this.resize);}
 load(id){if(this.root){this.scene.remove(this.root);}this.id=id;this.root=id==='pcc1'?buildPcc1():buildPcc2();dress266(this.root);prepareNight290(this.root);setNight290(this,!!this.night);this.scene.add(this.root);staffPcc296(this);this.floor=null;this.buildT=null;this.apply();this.frame(id==='pcc1'?[78,40,104]:[30,46,84],id==='pcc1'?[0,12,0]:[0,2,0]);}
 frame(pos,target){this.camera.position.set(...pos);this.controls.target.set(...target);this.controls.update();}
 // floor: null = edificio completo; -1 = corte con todos los pisos; n = un piso.
 show(mode){this.buildT=null;this.floor=mode;this.apply();const fl=this.root.userData.floors;if(mode==null)this.frame(this.id==='pcc1'?[78,40,104]:[30,46,84],this.id==='pcc1'?[0,12,0]:[0,2,0]);else if(mode===-1)this.frame([78,50,84],[0,12,0]);else if(this.id==='pcc2'){const x=fl[mode].userData.center;this.frame([x+16,20,30],[x,2,0]);}else{const y=fl[mode].userData.base;this.frame([30,y+30,42],[0,y+1,0]);}}
 apply(){const {floors,shell}=this.root.userData,m=this.floor;if(this.sun){const y=typeof m==='number'&&m>=0?floors[m].userData.base:10;this.sun.target.position.set(0,y,0);this.sun.position.set(55,y+80,70);}shell.visible=m==null;for(const f of floors){const i=f.userData.index;f.position.y=f.userData.base;f.visible=m==null?false:m===-1?true:i===m;f.userData.content.visible=true;f.traverse(o=>{if(o.isSprite)o.visible=m!==-1;else if(this.id==='pcc1'&&(o.name==='Contorno266'||/^(D268|G290)/.test(o.name)))o.visible=m!==-1;});}if(this.id==='pcc2'){shell.visible=true;shell.traverse(o=>{if(o.isSprite)o.visible=m==null;});for(const f of floors)f.visible=m==null||f.userData.index===m;}const ground=this.root.getObjectByName('Terreno');if(ground)ground.visible=!(this.id==='pcc1'&&m===0);const sur=this.root.userData.surroundings;if(sur)sur.visible=!(this.id==='pcc1'&&m===0);}
 build(){const {floors,shell}=this.root.userData;this.floor='build';this.buildT=0;shell.visible=false;for(const f of floors){f.visible=false;f.userData.content.visible=true;f.traverse(o=>{if(o.isSprite||o.name==='Contorno266'||/^(D268|G290)/.test(o.name))o.visible=false;});}this.frame([84,56,96],[0,12,0]);}
 tick=()=>{if(!this.running)return;this.frameId=requestAnimationFrame(this.tick);const dt=Math.min(.05,this.clock.getDelta());if(this.buildT!=null){this.buildT+=dt;const {floors,shell}=this.root.userData,step=1.1;floors.forEach((f,i)=>{const t=(this.buildT-i*step)/step;f.visible=t>0;const e=Math.min(1,Math.max(0,t)),k=1-(1-e)**3;f.position.y=f.userData.base+(1-k)*26;});const done=this.buildT>floors.length*step;shell.visible=done&&this.buildT>floors.length*step+.6;this.onBuild?.(Math.min(floors.length,Math.floor(this.buildT/step)+1),shell.visible);if(shell.visible&&this.buildT>floors.length*step+2.4){this.buildT=null;this.floor=null;this.apply();}}this.staff296?.update(dt);this.controls.update();this.renderer.render(this.scene,this.camera);}
 start(){this.resize();if(this.running)return;this.running=true;this.clock.getDelta();this.frameId=requestAnimationFrame(this.tick);}stop(){this.running=false;cancelAnimationFrame(this.frameId);}}

function html(){return `<div class="pcc265-header"><div><small>INFRAESTRUCTURA · EDIFICIOS DE MANDO</small><h2 id="pcc265-heading">Puestos Centrales de Control</h2></div><button type="button" data-pcc265-close>Volver ×</button></div>
<div class="pcc265-pick" data-pcc265-pick><p>Elige el edificio que quieres recorrer.</p><div>${BUILDINGS265.map(b=>`<button type="button" data-pcc265-building="${b.id}"><b>${b.name}</b><em>${b.place}</em><span>${b.lines}</span><small>${b.text}</small></button>`).join('')}</div></div>
<div class="pcc265-layout" data-pcc265-layout hidden><section class="pcc265-viewport"><canvas></canvas><div class="pcc265-tools"><button type="button" data-pcc265-back>← Elegir edificio</button><button type="button" data-pcc265-mode="shell" aria-pressed="true">Edificio completo</button><button type="button" data-pcc265-mode="cut">Corte por pisos</button><button type="button" data-pcc265-mode="build">Ver el armado</button><button type="button" data-pcc290-night aria-pressed="false">Ver de noche</button><button type="button" data-pcc277-open>Entrar al centro de control</button></div><p class="pcc265-hint">Arrastra para girar · rueda para acercar · clic derecho para desplazar</p><p class="pcc277-arrival" role="status" hidden></p></section>
<aside class="pcc265-side"><h3 data-pcc265-name></h3><p data-pcc265-about></p><div data-pcc265-info></div><div class="pcc265-floors" data-pcc265-floors></div><p class="pcc265-note">${ASSUMED265.note}</p><p class="pcc265-note">${NOTE290}</p><p class="pcc265-note">Fuente: ${SOURCE265}</p></aside></div><section class="pcc277-center" aria-label="Centro de control de ambas líneas" hidden></section>`;}
function make(){dialog=doc.createElement('dialog');dialog.id='pcc265-dialog';dialog.setAttribute('aria-labelledby','pcc265-heading');dialog.innerHTML=html();doc.body.append(dialog);const q=s=>dialog.querySelector(s),pick=q('[data-pcc265-pick]'),layout=q('[data-pcc265-layout]'),info=q('[data-pcc265-info]'),floorsEl=q('[data-pcc265-floors]');
 const press=m=>dialog.querySelectorAll('[data-pcc265-mode]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.pcc265Mode===m)));
 const pressFloor=i=>floorsEl.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',String(Number(b.dataset.pcc265Floor)===i)));
 const showFloor=i=>{const f=(view.id==='pcc2'?AREAS267:FLOORS265)[i];view.show(i);press('');pressFloor(i);info.innerHTML=`<h4>${f.name}</h4><p class="pcc265-slide">${view.id==='pcc2'?'':'En la diapositiva: '}${f.slide}</p><ul>${f.items.map(x=>`<li>${x}</li>`).join('')}</ul><p>${f.text}</p>`;};
 const center=q('.pcc277-center'), arrival=q('.pcc277-arrival'), enter=q('[data-pcc277-open]');
 let control, pending;
 function clearControl(){
  pending?.abort();pending=null;control?.dispose();control=null;
  center.hidden=true;arrival.hidden=true;layout.inert=false;enter.disabled=false;
 }
 async function openControl(){
  if(!view?.root||pending)return;
  const request=pending=new AbortController();
  const fromPosition=view.camera.position.clone(),fromTarget=view.controls.target.clone();
  const floor=view.id==='pcc1'?FLOORS265.length-1:0;
  showFloor(floor);
  const toPosition=view.camera.position.clone(),toTarget=view.controls.target.clone();
  enter.disabled=true;
  layout.inert=true;
  arrival.hidden=false;
  arrival.textContent=view.id==='pcc1'?'Subiendo al sexto piso…':'Entrando a la sala de regulación…';
  const motion=matchMedia('(prefers-reduced-motion: reduce)').matches?0:950;
  const flight=new Promise(resolve=>{
   const start=performance.now();
   const move=now=>{
    if(request.signal.aborted){resolve();return;}
    const p=motion?Math.min(1,(now-start)/motion):1;
    const t=THREE.MathUtils.smoothstep(p,0,1);
    view.camera.position.lerpVectors(fromPosition,toPosition,t);
    view.controls.target.lerpVectors(fromTarget,toTarget,t);
    if(p<1)requestAnimationFrame(move);else resolve();
   };
   requestAnimationFrame(move);
  });
  try {
   const [{mountControl277}]=await Promise.all([import('./pcc-centro277.js?v=331'),flight]);
   request.signal.throwIfAborted();
   control=await mountControl277(center,{signal:request.signal,onBack(){clearControl();layout.hidden=false;view.start();enter.focus();}});
   if(request.signal.aborted){control?.dispose();control=null;return;}
   view.stop();layout.hidden=true;center.hidden=false;arrival.hidden=true;layout.inert=false;
   control.focus();
  } catch(error) {
   if(!request.signal.aborted){arrival.textContent='No se pudo abrir el centro de control. Vuelve a intentarlo.';console.warn(error);}
  } finally {
   if(pending===request){pending=null;enter.disabled=false;layout.inert=false;}
  }
 }
 enter.addEventListener('click',()=>void openControl());
 q('[data-pcc265-close]').addEventListener('click',()=>dialog.close());dialog.addEventListener('close',()=>{clearControl();view?.stop();});
 q('[data-pcc265-back]').addEventListener('click',()=>{clearControl();view?.stop();layout.hidden=true;pick.hidden=false;});
 let initialization;
 pick.addEventListener('click',async e=>{const b=e.target.closest('[data-pcc265-building]');if(!b)return;const B=BUILDINGS265.find(x=>x.id===b.dataset.pcc265Building);pick.hidden=true;layout.hidden=false;
  q('[data-pcc265-name]').textContent=`${B.name} · ${B.place}`;
  q('[data-pcc265-about]').textContent=`${B.lines}. ${B.text}`;
  info.textContent='Cargando la maqueta del edificio…';
  try{
   if(!view){
    const candidate=new PccView265(dialog);
    initialization??=candidate.init().then(()=>candidate).finally(()=>{initialization=null;});
    view=await initialization;
    if(globalThis.location?.search?.includes('depurar225'))globalThis.pccView265=view;
   }
   if(!dialog.open||layout.hidden)return;
  }catch(error){
   console.warn('Vista 3D del P.C.C.:',error);
   info.textContent='No se pudo iniciar la vista 3D del edificio.';
   return;
  }
  view.onBuild=(n,shell)=>{info.innerHTML=`<h4>Armado del edificio</h4><p>${shell?'Se coloca la fachada: celosía oscura, azotea roja y pórtico de estructura blanca.':`Se coloca: ${FLOORS265[Math.min(n,FLOORS265.length)-1].name}.`}</p>`;};
  view.load(B.id);view.start();press('shell');info.innerHTML='';const one=B.id==='pcc1';dialog.querySelectorAll('[data-pcc265-mode="cut"],[data-pcc265-mode="build"]').forEach(x=>x.hidden=!one);
  floorsEl.innerHTML=one?[...FLOORS265].map((f,i)=>[f,i]).reverse().map(([f,i])=>`<button type="button" data-pcc265-floor="${i}" aria-pressed="false"><b>${f.name}</b><span>${f.slide}</span></button>`).join(''):AREAS267.map((f,i)=>`<button type="button" data-pcc265-floor="${i}" aria-pressed="false"><b>${f.name}</b><span>${f.slide}</span></button>`).join('')+`<ul class="pcc267-notes">${PCC2_NOTES267.map(x=>`<li>${x}</li>`).join('')}</ul><p class="pcc265-note">Fuentes del P.C.C. 2: ${Object.values(SOURCES267).join('; ')}.</p>`;});
 const nightBtn=q('[data-pcc290-night]');nightBtn.addEventListener('click',()=>{if(!view?.root)return;view.night=!view.night;setNight290(view,view.night);nightBtn.setAttribute('aria-pressed',String(view.night));nightBtn.textContent=view.night?'Ver de día':'Ver de noche';});
 floorsEl.addEventListener('click',e=>{const b=e.target.closest('[data-pcc265-floor]');if(b)showFloor(Number(b.dataset.pcc265Floor));});
 dialog.addEventListener('click',e=>{const b=e.target.closest('[data-pcc265-mode]');if(!b||!view)return;const m=b.dataset.pcc265Mode;press(m);pressFloor(-9);info.innerHTML=m==='cut'?'<h4>Corte por pisos</h4><p>Sótano, planta baja y seis pisos. Elige un piso en la lista para ver su equipo.</p>':'';if(m==='shell')view.show(null);else if(m==='cut')view.show(-1);else view.build();});}
export async function open({building}={}){if(!doc)return;if(!dialog)make();if(dialog.open)return;const pick=dialog.querySelector('[data-pcc265-pick]');pick.hidden=false;dialog.querySelector('[data-pcc265-layout]').hidden=true;dialog.showModal();if(BUILDINGS265.some(b=>b.id===building))pick.querySelector(`[data-pcc265-building="${building}"]`)?.click();}
if(typeof window!=='undefined')window.metroPcc265={open};
