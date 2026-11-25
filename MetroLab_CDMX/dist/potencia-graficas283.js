import {reactorWaves279} from './balance-reactor279.js?v=279';

const colors=['#76e5d2','#f5ad63','#baa7ff'];
const svg=(label,body)=>`<svg viewBox="0 0 140 68" role="img" aria-label="${label}">${body}</svg>`;
const diode='M19 31H51m0-12v24l23-12zM75 18v26m0-13h45';
const thyristor=diode+'M97 56 75 41';
const shapes={
 diode:[diode,'<text x="13" y="19">A</text><text x="116" y="19">K</text>','Ánodo y cátodo'],
 scr:[thyristor,'<text x="13" y="19">A</text><text x="116" y="19">K</text><text x="101" y="61">G</text>','Ánodo, cátodo y compuerta'],
 gto:[thyristor+'M82 53l-1-8 8 1m-4 3 8 1-1-8','<text x="13" y="19">A</text><text x="116" y="19">K</text><text x="101" y="61">G</text>','Ánodo, cátodo y compuerta de encendido y apagado'],
 igbt:['M17 34h40m0-15v29m9-25v20m0-17 23-12V4m-23 34 23 14v10m-9-20 8 9-12-1','<text x="9" y="23">G</text><text x="97" y="12">C</text><text x="97" y="64">E</text>','Compuerta, colector y emisor'],
 brake:['M15 34h28m0-10h55v20H43zm55 10h27','','Resistencia de potencia'],
 filter:['M20 17h48m0-11v22m10-22v22m0-11h42M20 49h22a7 7 0 0 1 14 0 7 7 0 0 1 14 0 7 7 0 0 1 14 0 7 7 0 0 1 14 0h22','','Condensador e inductancia']
};
export function symbol283(key){
 const [path,pins,label]=shapes[key];
 return svg(label,`<path d="${path}" fill="none" stroke="currentColor" stroke-width="2.5"/>${pins}`);
}
const trace=(points,color,dash='')=>`<polyline points="${points}" fill="none" stroke="${color}" stroke-width="2.3" ${dash?'stroke-dasharray="6 5"':''}/>`;
const sample=fn=>Array.from({length:449},(_,i)=>`${48+i*1.2},${fn(i/448).toFixed(2)}`).join(' ');
export function wave283(mode,value,pulses=6){
 const xEnd=585,duty=value/100;
 let lines='',labels='',legend;
 if(mode==='chopper'){
  const points=[];
  for(let i=0;i<4;i++){
   const x=48+i*134.4,edge=x+134.4*duty;
   points.push(`${x},101 ${x},37 ${edge},37 ${edge},101 ${x+134.4},101`);
  }
  const average=101-64*duty;
  lines=trace(points.join(' '),colors[0])+trace(`48,${average} ${xEnd},${average}`,colors[1],true)+trace(sample(t=>{
   const phase=t*4%1;
   const triangle=phase<duty?phase/duty:1-(phase-duty)/(1-duty);
   return 151-triangle*24;
  }),colors[2]);
  labels='<text x="4" y="41">750 V</text><text x="16" y="104">0 V</text><text x="8" y="140">I rel.</text>';
  legend=['Tensión conmutada','Tensión media ideal','Corriente inductiva ilustrativa'];
 }else if(mode==='vvvf'){
  const phase=(t,i)=>Math.sin(2*Math.PI*(t*value/30-i/3));
  lines=colors.map((color,i)=>trace(sample(t=>63-30*phase(t,i)),color)).join('');
  lines+=trace(sample(t=>.85*phase(t,0)>1-4*Math.abs((t*24%1)-.5)?122:151),'#e1ecf2');
  labels='<text x="10" y="37">+1</text><text x="16" y="67">0</text><text x="10" y="97">−1</text><text x="4" y="140">PWM</text>';
  legend=['Fase U','Fase V','Fase W','PWM ilustrativa de la rama U'];
 }else{
  const {vY,vD,vOut,stats}=reactorWaves279({n:720});
  const voltage=values=>sample(t=>138-(values[Math.round(t*(values.length-1))]-690)*.75);
  lines=trace(voltage(vY),colors[0]);
  legend=[`Puente Y · ${stats.bridgeHz} Hz`];
  if(pulses===12){
   lines+=trace(voltage(vD),colors[1],true)+trace(voltage(vOut),colors[2]);
   legend.push('Puente Δ · desfase de 30°',`Salida ideal · ${stats.outHz} Hz`);
  }
  labels='<text x="4" y="43">817 V</text><text x="4" y="141">690 V</text>';
 }
 const time=mode==='rectifier'?'16.67 ms':mode==='vvvf'?'33.33 ms':'4 periodos';
 return {markup:`<path d="M48 26V158H585M48 37H585M48 101H585M48 151H585" stroke="#3e5967" fill="none"/>${labels}${lines}<text x="46" y="177">0</text><text x="585" y="177" text-anchor="end">${time}</text>`,legend};
}
export function location283(powered,cab,converter){
 return `<svg viewBox="0 0 660 155" role="img" aria-label="Ubicación lateral ilustrativa del equipo por coche">
  <path d="M45 79V48Q45 37 62 35H600Q616 35 616 49V79Z" fill="#263d49" stroke="#76929d" stroke-width="2"/>
  ${Array.from({length:10},(_,i)=>`<rect x="${80+i*53}" y="48" width="28" height="16" rx="2" fill="#526a73"/>`).join('')}
  ${cab?'<rect x="46" y="41" width="56" height="32" rx="4" fill="#d19a59"/><text x="48" y="26">Cabina</text>':''}
  <path d="M154 80v15h63V80m226 0v15h63V80M60 109H605" fill="none" stroke="#76929d" stroke-width="4"/>
  ${powered?`<path d="M185 92v35m290-35v35M330 91V22" fill="none" stroke="#f5ad63" stroke-width="2"/>
  <rect x="286" y="81" width="86" height="19" rx="4" fill="#f5ad63"/>
  <text x="330" y="17" text-anchor="middle">${converter} · bajo bastidor</text><text x="185" y="144" text-anchor="middle">Motor y captación</text><text x="475" y="144" text-anchor="middle">Motor y captación</text>`:'<text x="330" y="137" text-anchor="middle">Bogies portadores · sin tracción propia</text>'}
 </svg>`;
}
