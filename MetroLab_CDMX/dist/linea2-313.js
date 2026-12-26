/* Línea 2 en la red del simulador (etapa 1).
   Extiende MetroEngine con una tercera línea sin editar engine.js (archivo protegido) y
   trae los datos de lineas/L2/datos_L2.json al formato de datos.json.
   Alcance: datos, motor de circulación y esquema del mapa. Sin geometría 3D de estaciones
   ni modelo de tren NM-02 en escena todavía. */
(function(root){
 'use strict';
 const Base=root.MetroEngine;
 if(!Base||Base.linea2_313)return;
 const L2=2,COLOR='#0057B8',MODEL='NM-02';
 // Provisional: 70 km/h es la velocidad máxima publicada del tren, no un límite de la línea.
 const LIMIT_KMH=70;
 // Provisional: la menor de las tres cifras publicadas de capacidad del NM-02 (6 pasajeros por m²).
 const CAPACITY=1460;

 // Esquema proporcional a las distancias publicadas: tramo este-oeste, diagonal a 45° y tramo sur.
 // Es la forma general de la línea, no un trazado medido.
 const WAYPOINTS=[[90,230],[760,230],[900,370],[900,1040]];
 function esquema(estaciones,interestaciones){
  const cumulative=[0];
  for(const seg of interestaciones)cumulative.push(cumulative.at(-1)+seg.longitud_interestacion_publicada_m);
  const legs=[];let total=0;
  for(let i=1;i<WAYPOINTS.length;i++){const [x0,y0]=WAYPOINTS[i-1],[x1,y1]=WAYPOINTS[i],len=Math.hypot(x1-x0,y1-y0);legs.push({x0,y0,x1,y1,len,from:total});total+=len;}
  const scale=total/cumulative.at(-1),stations={};
  estaciones.forEach((s,i)=>{
   const d=cumulative[i]*scale;
   const leg=legs.find(l=>d<=l.from+l.len+1e-6)||legs.at(-1),u=Math.max(0,Math.min(1,(d-leg.from)/leg.len));
   const x=leg.x0+(leg.x1-leg.x0)*u,y=leg.y0+(leg.y1-leg.y0)*u;
   stations[s.id]=[Math.round(x*100)/100,Math.round(y*100)/100,leg.y0===leg.y1?'h':leg.x0===leg.x1?'v':'d'];
  });
  return {type:'esquema_proporcional_a_distancias_publicadas',source:'lineas/L2/datos_L2.json',width:1100,height:1100,native_canvas:true,stations,
   note:'Línea 2 sin plano CAD en el proyecto: las estaciones se reparten sobre un trazado esquemático en proporción a las distancias publicadas entre estaciones. La forma real de la línea no está medida.'};
 }

 async function cargar(data){
  try{
   const response=await fetch('lineas/L2/datos_L2.json?v=313');
   if(!response.ok)throw new Error('sin datos');
   const l2=await response.json();
   const estaciones=l2.estaciones.filter(s=>s.linea===L2).sort((a,b)=>a.orden-b.orden);
   const interestaciones=l2.interestaciones.filter(s=>s.linea===L2);
   if(estaciones.length<2||interestaciones.length!==estaciones.length-1)throw new Error('datos incompletos');
   const known=new Set(data.estaciones.map(s=>s.id));
   for(const s of estaciones)if(!known.has(s.id))data.estaciones.push(s);
   const segments=new Set(data.interestaciones.map(s=>s.id));
   for(const seg of interestaciones)if(!segments.has(seg.id))data.interestaciones.push(seg);
   data.recorrido_L2=esquema(estaciones,interestaciones);
   data.linea2_313={version:l2.version,fecha_corte:l2.fecha_corte,linea:l2.linea,estaciones:estaciones.length};
   return true;
  }catch(error){
   console.warn('Línea 2 no disponible:',error);
   return false;
  }
 }

 class MetroEngine313 extends Base{
  constructor(data){
   super(data);
   const stations=data.estaciones.filter(s=>s.linea===L2),segments=data.interestaciones.filter(s=>s.linea===L2);
   if(stations.length>1&&segments.length===stations.length-1){
    const distances=[0];
    for(const seg of segments)distances.push(distances.at(-1)+seg.longitud_interestacion_publicada_m+150);
    this.lines[L2]={stations,distances,total:distances.at(-1),color:COLOR};
    this.power[L2]=true;
    this.reset();
   }
  }
  reset(){
   super.reset();
   const line=this.lines?.[L2];
   if(!line)return;
   this.power[L2]=true;
   const capacity=this.capacity;
   for(const s of line.stations){const initial=Math.floor(this.stationArrivals(s,-180,0));this.waiting[s.id]=initial;this.arrivals+=initial;}
   for(let i=0;i<this.fleet;i++){
    const idx=Math.floor(i*(line.stations.length-1)/this.fleet),direction=i%2===0?1:-1;
    const seed=idx===0||idx===line.stations.length-1?0:Math.min(Math.floor(CAPACITY*.75),Math.floor(this.stationRate(line.stations[idx])*180*.6));
    this.initialOnboard+=seed;
    const train={id:`L${L2}-${String(i+1).padStart(2,'0')}`,line:L2,model:MODEL,position:line.distances[idx],speed:0,direction:idx===0?1:direction,target:idx,wait:this.dwell,state:'En estación',load:seed,stops:0};
    this.trains.push(train);
    train.stopDwell=this.stationDwell(train);train.wait=train.stopDwell;
   }
   this.capacity=capacity;
  }
  step(dt){
   if(dt<=0)return;
   const previous=this.time;
   super.step(dt);
   const line=this.lines[L2];
   if(line)for(const s of line.stations){const n=this.stationArrivals(s,previous,this.time);this.waiting[s.id]+=n;this.arrivals+=n;}
  }
  exchange(t){
   if(t.line!==L2)return super.exchange(t);
   const capacity=this.capacity;
   this.capacity=CAPACITY;
   try{super.exchange(t);}finally{this.capacity=capacity;}
  }
  weatherExposure(t){
   if(t.line!==L2)return super.weatherExposure(t);
   const line=this.lines[L2];let i=0;
   while(i<line.distances.length-2&&t.position>line.distances[i+1])i++;
   const u=(t.position-line.distances[i])/Math.max(1,line.distances[i+1]-line.distances[i]),surface=s=>s?.entorno_visual?.tipo==='superficial',a=surface(line.stations[i]),b=surface(line.stations[i+1]);
   return a&&b||a&&u<.35||b&&u>.65;
  }
  speedLimit(t){
   if(t.line!==L2)return super.speedLimit(t);
   return this.weatherRestricted(t)?Math.min(LIMIT_KMH,this.rainLimit||35):LIMIT_KMH;
  }
 }
 MetroEngine313.linea2_313=true;
 root.MetroEngine=MetroEngine313;
 root.Linea2_313={cargar,esquema,color:COLOR,linea:L2,modelo:MODEL,limiteKmh:LIMIT_KMH,capacidad:CAPACITY};
 if(typeof module!=='undefined')module.exports=root.Linea2_313;
})(typeof window!=='undefined'?window:globalThis);
