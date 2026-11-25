import * as T from 'three';

export function buildPower282(kind){
 const root=new T.Group();
 const materials=Object.fromEntries(Object.entries({steel:'#718290',dark:'#273949',black:'#1c2026',ceramic:'#dfcaa4',copper:'#c78245',board:'#375e4b',fin:'#a7bac0',red:'#894536'}).map(([name,color])=>[name,new T.MeshStandardMaterial({color,metalness:['steel','fin','copper'].includes(name)?.58:.17,roughness:.48})]));
 const moving=[];
 let parent=root;
 function mesh(name,geometry,material,x,y,z){
  const m=new T.Mesh(geometry,materials[material]);m.name=name;m.position.set(x,y,z);parent.add(m);return m;
 }
 const box=(name,material,x,y,z,w,h,d)=>mesh(name,new T.BoxGeometry(w,h,d),material,x,y,z);
 const cyl=(name,material,x,y,z,r,h,segments=24)=>mesh(name,new T.CylinderGeometry(r,r,h,segments),material,x,y,z);
 function group(name,offset,build){
  parent=new T.Group();parent.name=name;root.add(parent);moving.push([parent,new T.Vector3(...offset)]);build();parent=root;
 }
 function stud(x,y,z){cyl('Terminal de cobre','copper',x,y,z,.032,.075);cyl('Tuerca hexagonal','steel',x,y+.042,z,.043,.024,6);}
 function puck(x,y,z,thyristor){
  cyl('Disco de contacto superior','copper',x,y+.07,z,.18,.026);
  cyl('Cápsula cerámica','ceramic',x,y,z,.16,.13);
  for(const yy of [-.046,0,.045])cyl('Nervadura aislante','ceramic',x,y+yy,z,.175,.018);
  cyl('Disco de contacto inferior','copper',x,y-.07,z,.18,.026);
  if(thyristor){box('Salida de compuerta','red',x+.17,y,z,.09,.024,.024);box('Terminal de compuerta','copper',x+.23,y,z,.04,.026,.026);}
 }
 function module(x,y,z){
  box('Placa térmica del IGBT','fin',x,y,z,.34,.026,.28);
  box('Encapsulado aislante','black',x,y+.05,z,.31,.084,.25);
  for(const dx of [-.09,0,.09]){box('Pletina de potencia','copper',x+dx,y+.101,z,.059,.022,.12);stud(x+dx,y+.122,z);}
  for(const dx of [-.027,.027])box('Terminal de mando','fin',x+dx,y+.10,z+.101,.018,.05,.017);
 }
 function sink(x,y,z,w,d){
  box('Placa disipadora','fin',x,y,z,w,.039,d);
  for(let i=0;i<9;i++)box('Aleta de refrigeración','steel',x-w*.44+i*w*.11,y-.055,z,.016,.08,d*.96);
 }
 if(kind==='igbt'){group('Módulo de potencia',[0,.18,0],()=>module(0,0,0));sink(0,-.028,0,.35,.30);}
 else if(['diode','scr','gto'].includes(kind)){
  group('Cápsula y contactos',[0,.20,0],()=>puck(0,0,0,kind!=='diode'));
  box('Placa de presión','steel',0,-.115,0,.51,.06,.42);
  for(const x of [-.22,.22]){cyl('Tirante','steel',x,.005,0,.018,.26);cyl('Tuerca','fin',x,.136,0,.039,.028,6);}
  group('Placa superior',[0,.29,0],()=>box('Placa de presión superior','steel',0,.12,0,.51,.055,.42));
 }else if(kind==='brake'){
  box('Bastidor ventilado','steel',0,-.12,0,1.4,.055,.77);
  group('Banco resistivo',[0,.27,0],()=>{
   for(const z of [-.27,.27])box('Soporte cerámico','ceramic',0,.02,z,1.30,.11,.055);
   for(let i=0;i<14;i++)box('Lámina resistiva','red',-.57+i*.088,.033,0,.036,.09,.53);
   for(const x of [-.65,.65])stud(x,.06,.26);
  });
  group('Protección ventilada',[0,.50,0],()=>{for(let i=0;i<13;i++)box('Rejilla protectora','steel',-.63+i*.105,.16,0,.038,.03,.73);});
 }else{
  const rect=kind==='rect6'||kind==='rect12', inverter=kind==='inverter', filter=kind==='filter';
  box('Bandeja de montaje','steel',0,-.20,0,1.52,.055,.96);
  for(const x of [-.74,.74]){
   box('Larguero del cofre','dark',x,-.145,0,.042,.10,.93);
   for(const z of [-.40,.40])cyl('Tornillo de anclaje','fin',x,-.08,z,.022,.026,6);
  }
  if(rect){
   for(let row=0;row<(kind==='rect12'?2:1);row++){
    const z=kind==='rect12'?(row===0?-.23:.23):0;
    group(`Puente trifásico ${row+1}`,[0,.32+row*.20,0],()=>{
     for(let n=0;n<6;n++){
      const bridge=parent,cell=new T.Group();
      bridge.add(cell);parent=cell;
      cell.position.set(-.60+n*.24,0,z);cell.scale.setScalar(.60);
      puck(0,0,0,false);parent=bridge;
     }
     box('Barra de salida CC','copper',0,.118,z,1.42,.035,.056);
    });
   }
  }else{
   if(!filter)group(inverter?'Puente inversor U–V–W':'Conmutador y rueda libre',[0,.36,.10],()=>{
    sink(.12,-.093,-.10,.98,.65);
    if(inverter)for(const x of [-.23,.13,.49])for(const z of [-.24,.07])module(x,-.04,z);
    else{puck(-.19,.005,-.15,true);puck(.29,.005,-.15,false);stud(.52,.046,.07);}
   });
   group('Filtro y enlace de CC',[0,.25,-.17],()=>{
    for(const x of [-.59,-.38,-.17]){
     cyl('Condensador','dark',x,.02,.30,.083,.262);
     cyl('Tapa aislante','black',x,.155,.30,.077,.014);
     for(const dx of [-.034,.034])cyl('Borne del condensador','copper',x+dx,.175,.30,.013,.032,8);
    }
    box('Bus positivo','copper',.22,.16,.29,.79,.025,.067);
    if(filter)for(let i=0;i<11;i++)cyl('Espira del reactor','copper',.11+i*.042,-.01,-.125,.15,.027).rotation.z=Math.PI/2;
   });
  }
  group('Cubierta ventilada',[0,.74,.28],()=>{
   for(const z of [-.45,.45])box('Pestaña de la tapa','dark',0,.23,z,1.5,.044,.055);
   for(let i=0;i<12;i++)box('Lama de ventilación','steel',-.69+i*.125,.23,0,.078,.024,.86);
   for(const x of [-.72,.72])box('Costado del cofre','dark',x,.04,0,.035,.365,.90);
  });
 }
 return {root,explode(amount){for(const [object,offset] of moving)object.position.copy(offset).multiplyScalar(amount);}};
}

export function mountTractionPack282(view,id,powered){
 view.powerPack282=null;
 if(!powered)return;
 const cabinet=buildPower282(id==='NM22'?'inverter':'chopper');
 cabinet.root.position.set(0,.52,0);
 cabinet.root.scale.setScalar(.83);
 const assembled=new Map(),travel=new Map();
 cabinet.root.updateMatrixWorld(true);
 cabinet.root.traverse(o=>{if(o.isMesh)assembled.set(o,o.matrixWorld.clone());});
 cabinet.explode(1);
 cabinet.root.updateMatrixWorld(true);
 for(const [source,matrix] of assembled){
  const mesh=new T.Mesh(source.geometry,source.material);
  mesh.name=source.name;
  mesh.userData.workshopGroup='powerPack';
  mesh.matrixAutoUpdate=false;
  mesh.matrix.copy(matrix);
  view.groups.powerPack.add(mesh);
  view.meshes.powerPack.push(mesh);
  const offset=source.getWorldPosition(new T.Vector3()).sub(new T.Vector3().setFromMatrixPosition(matrix));
  travel.set(mesh,[matrix,offset]);
 }
 view.powerPack282=amount=>{
  for(const [mesh,[base,offset]] of travel){
   mesh.matrix.copy(base);
   mesh.matrix.elements[12]+=offset.x*amount;
   mesh.matrix.elements[13]+=offset.y*amount;
   mesh.matrix.elements[14]+=offset.z*amount;
   mesh.matrixWorldNeedsUpdate=true;
  }
 };
}
