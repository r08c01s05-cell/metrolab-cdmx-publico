/* Línea 2 en la red (etapa 1): motor, datos y conexión con app.js, sin navegador.
   El motor original (engine.js, archivo protegido) no se edita: linea2-313.js lo extiende. */
const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path'),assert=require('node:assert/strict');
const dist=path.resolve(__dirname,'..','dist'),read=f=>fs.readFileSync(path.join(dist,f),'utf8');
const ctx={console,Math,JSON,Intl,Response,fetch:async u=>({ok:true,json:async()=>JSON.parse(read(u.split('?')[0]))})};ctx.window=ctx;ctx.globalThis=ctx;vm.createContext(ctx);
vm.runInContext(read('engine.js'),ctx);const Base=ctx.MetroEngine;
vm.runInContext(read('linea2-313.js'),ctx);
assert.notEqual(ctx.MetroEngine,Base,'MetroEngine se extiende sin tocar engine.js');
(async()=>{
 const demand=JSON.parse(read('demanda_horaria.json')),fresh=()=>{const d=JSON.parse(read('datos.json'));d.demanda_horaria=demand;return d;};
 const data=fresh(),n0=data.estaciones.length,m0=data.interestaciones.length;
 assert.equal(await ctx.Linea2_313.cargar(data),true);
 assert.equal(data.estaciones.length,n0+24);assert.equal(data.interestaciones.length,m0+23);
 assert.equal(await ctx.Linea2_313.cargar(data),true);assert.equal(data.estaciones.length,n0+24,'cargar dos veces no duplica estaciones');
 const e=new ctx.MetroEngine(data);
 assert.deepEqual(Object.keys(e.lines).sort(),['1','2','8']);
 const gaps=[1800,1600,700,800,600,700,800,800,700,600,500,800,900,1000,800,900,600,800,900,1100,900,1000,1500];
 assert.equal(e.lines[2].stations.length,24);assert.equal(e.lines[2].total,gaps.reduce((a,b)=>a+b,0)+23*150,'distancias publicadas más 150 m por parada, como L1 y L8');
 assert(e.trains.filter(t=>t.line===2).length===e.fleet&&e.trains.filter(t=>t.line===2).every(t=>t.model==='NM-02'));
 // L1 y L8 se comportan como con el motor original
 const bd=fresh(),base=new Base(bd);
 assert.deepEqual(e.trains.filter(t=>t.line!==2).map(t=>[t.id,t.model,t.position,t.load]),base.trains.map(t=>[t.id,t.model,t.position,t.load]));
 for(let i=0;i<3000;i++){e.step(1);base.step(1);}
 const sig=l=>l.map(t=>[t.id,Math.round(t.position*1000),t.stops,t.load]);
 assert.deepEqual(sig(e.trains.filter(t=>t.line!==2)),sig(base.trains),'L1 y L8 idénticos al motor original tras 3000 s');
 const l2=e.trains.filter(t=>t.line===2);assert(l2.every(t=>t.stops>5),'los trenes de L2 paran en estaciones');
 let vmax=0;{const e2=new ctx.MetroEngine(data);for(let i=0;i<2000;i++){e2.step(1);for(const t of e2.trains)if(t.line===2)vmax=Math.max(vmax,t.speed*3.6);}}
 assert(vmax>50&&vmax<=70.01,'velocidad de L2 limitada a 70 km/h (provisional): '+vmax);
 const waiting=Object.entries(e.waiting).filter(([id])=>id.startsWith('L2-')).map(x=>x[1]);assert.equal(waiting.length,24);assert(waiting.every(x=>x>=0&&Number.isFinite(x)));
 assert(e.stationDaily(data.estaciones.find(s=>s.id==='L2-11'))>10000,'afluencia de julio de 2026 de L2 en el motor');
 e.weather='rain';e.rainScope='exterior';
 const surface={line:2,position:e.lines[2].distances[18]+300},tunnel={line:2,position:e.lines[2].distances[3]+300};
 assert.equal(e.weatherExposure(surface),true);assert.equal(e.weatherExposure(tunnel),false);assert(e.speedLimit(surface)<70&&e.speedLimit(tunnel)===70);
 e.fleet=6;e.reset();assert.equal(e.trains.filter(t=>t.line===2).length,6);
 const e3=new ctx.MetroEngine(fresh());assert.deepEqual(Object.keys(e3.lines).sort(),['1','8'],'sin los datos de L2 el motor queda como antes');
 const pts=data.recorrido_L2.stations;let prev=null;
 for(const s of e.lines[2].stations){const p=pts[s.id];assert(p&&p[0]>0&&p[0]<1100&&p[1]>150&&p[1]<1100,s.id);if(prev)assert(Math.hypot(p[0]-prev[0],p[1]-prev[1])>25,'estaciones muy juntas en el esquema: '+s.id);prev=p;}
 // Conexión en la interfaz
 const html=read('index.html'),app=read('app.js');
 assert(html.indexOf('engine.js')<html.indexOf('linea2-313.js')&&html.indexOf('linea2-313.js')<html.indexOf('app.js?'),'linea2-313.js se carga entre engine.js y app.js');
 assert(html.includes('id="line2"'));assert(app.includes("$('line2').onclick=()=>lineSelect(2)")&&app.includes('drawMap2'));
 assert(/\$\('line2'\)\.hidden=!engine\.lines\[2\]/.test(app),'el botón se oculta si no hay datos de L2');
 console.log('313 PASS línea 2 (etapa 1): 24 estaciones, motor con tercera línea, L1/L8 idénticos al motor original, vmax',vmax.toFixed(1),'km/h (provisional).');
})().catch(error=>{console.error(error);process.exit(1);});
