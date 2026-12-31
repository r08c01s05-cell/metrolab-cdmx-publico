/* Optional live-browser regression for the NM-73 (Línea 4) in the depot and the workshop.
 * Start the simulator first, then:
 * METROLAB_PLAYWRIGHT_PATH=/path/to/playwright METROLAB_CHROMIUM=/path/to/chrome node scripts/verificar_nm73_taller327.cjs [baseURL]
 * Draw calls are skipped: this checks DOM, model structure and exploded-view data, not GPU speed or appearance.
 */
const assert=require('node:assert/strict');
const{chromium}=require(process.env.METROLAB_PLAYWRIGHT_PATH||'playwright');
const EMPTY=['powerPack','collectors','locks','motors'];
(async()=>{const browser=await chromium.launch({executablePath:process.env.METROLAB_CHROMIUM||'/usr/bin/chromium',headless:true,args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
try{const page=await browser.newPage({viewport:{width:1440,height:900}}),errors=[];page.setDefaultTimeout(120000);
page.on('pageerror',error=>errors.push(error.message));
page.on('console',message=>{if(message.type()==='error'&&!/demand-summary\.json/.test(message.text())&&!/status of 404/.test(message.text()))errors.push(message.text());});
await page.addInitScript(()=>{for(const C of[window.WebGLRenderingContext,window.WebGL2RenderingContext])if(C)for(const name of['drawArrays','drawElements','drawArraysInstanced','drawElementsInstanced'])if(C.prototype[name])C.prototype[name]=()=>{};});
await page.route('**/workshop.js?*',async route=>{const response=await route.fetch();await route.fulfill({response,body:(await response.text()).replace('this.groups={};','this.groups={};window.inspection314=this;')});});
await page.goto(process.argv[2]||'http://127.0.0.1:8100/',{waitUntil:'domcontentloaded'});await page.waitForFunction(()=>window.metroGame&&window.workshopGame);
const state=()=>page.evaluate(()=>({screen:document.body.dataset.gameScreen,mode:document.body.dataset.workshopMode,title:document.getElementById('workshop-title').textContent,loading:document.getElementById('workshop-loading').hidden?'':document.getElementById('workshop-loading').textContent,line:window.metroViewState?.().currentLine}));
const parts=()=>page.evaluate(()=>{const v=inspection314;return{groups:Object.fromEntries(Object.entries(v.meshes).map(([k,a])=>[k,a.length])),disabled:Object.fromEntries([...document.querySelectorAll('[data-part]')].map(b=>[b.dataset.part,b.disabled])),units:v.explosion172.units.length};});
const ready=()=>page.waitForFunction(()=>document.body.dataset.gameScreen==='detail'&&window.inspection314?.ready);
// 1. Depot: seven trains, NM-73 last and selectable by name, with its line.
await page.evaluate(()=>metroGame.choose('explore'));
const labels=await page.evaluate(()=>[...document.querySelectorAll('#game-train-labels button')].map(b=>({id:b.id,text:b.textContent.trim().replace(/\s+/g,' '),bay:b.dataset.bayLabel})));
assert.deepEqual(labels.slice(0,7).map(l=>l.bay),['NM22','NM79','MP82','NM02','NM83A','NE92','NM73']);
assert(/NM-73/.test(labels[6].text)&&/Líneas 4 y 6/.test(labels[6].text),'NM-73 label shows model and both lines: '+labels[6].text);
console.log('327 PASS depot lists seven trains, NM-73 with Líneas 4 y 6');

// 2. Workshop: same sets as the NM-79 except the L8 testero locks, which are removed and disabled.
await page.locator('#train-label-NM73').click();await ready();await page.waitForTimeout(300);
assert.equal((await state()).title,'NM-73');
let info=await parts();
for(const key of['body','doors','interior','roof','mechanics','cab','motors'])assert(info.groups[key]>0,key+' has meshes: '+JSON.stringify(info.groups));
assert.equal(info.groups.locks||0,0,'no L8 locks on the NM-73');
assert.equal(info.disabled.locks,true,'locks button disabled');
assert.equal(info.disabled.body,false);
const names=()=>page.evaluate(()=>{const out=[];inspection314.root.traverse(n=>{if(n.name)out.push(n.name.replace(/_/g,' '));});return out;});
const own=await names();
for(const piece of['Laca bermellon carroceria NM73','Banda baja de carroceria NM73','Suciedad leve NM73','Juntas del techo NM73','Pintura gris claro del techo NM73',
  'Faldon del frente NM73','Marco del frente NM73','Hueco de enganche NM73','Panel frontal oscuro NM73','Numero del frente NM73','Faros NM73','Parabrisas oscuro NM73','Vidrio del parabrisas NM73',
  'Burlete del parabrisas NM73','Pantalla de destino NM73','Cinta azul del parabrisas NM73','Cintas grises NM73','Pilares de ventana NM73','Puerta de cabina NM73','Junta del faldon NM73','Forro azul de puerta de cabina NM73'])assert(own.some(n=>n.includes(piece)),'NM-73 piece present: '+piece);
assert(own.filter(n=>/Cintas grises NM73/.test(n)).length>=2&&own.filter(n=>/Pilares de ventana NM73/.test(n)).length>=2&&own.filter(n=>/Puerta de cabina NM73/.test(n)).length>=2&&own.filter(n=>/Forro azul de puerta de cabina NM73/.test(n)).length>=2,'stripes, window pillars, cab door and its blue lining on both sides');
assert(!own.some(n=>/Bandera blanco/.test(n)),'the L8 flag box is gone');
assert(!own.some(n=>/Cerradura_testero_L8|Cerradura testero L8/.test(n)),'no lock nodes survive');
assert(!own.some(n=>/NM83A|NE92/.test(n)),'no NM83A or NE92 named piece leaks into the NM-73');
assert(!own.some(n=>/Marcas del piso|Piel del frente|Pupitre curvo/.test(n)),'the NE-92 floor marks, rounded nose and cab console are not here');
assert(own.filter(n=>/interior__Piso/i.test(n)).every(n=>/Piso gris antideslizante/.test(n)),'only the real floor answers to the seat-fit check name: '+own.filter(n=>/interior__Piso/i.test(n)).join(' | '));
const finish=await page.evaluate(()=>{const out={};inspection314.root.traverse(o=>{if(!o.isMesh)return;for(const m of[].concat(o.material)){out[m.name]={r:m.color.r,g:m.color.g,b:m.color.b,opacity:m.opacity,transparent:m.transparent,metal:m.metalness,rough:m.roughness,emissive:m.emissive?m.emissive.r:0,coat:m.clearcoat||0,map:!!m.map,user:o.name};}});return out;});
const find=re=>Object.entries(finish).find(([k])=>re.test(k));
const roof=find(/^Pintura gris claro del techo NM73/),seat=find(/^Asiento polimero azul/),floor=find(/^Piso verde antideslizante/),body=find(/^Laca bermellon de carroceria NM73/),
  windshield=find(/^Tinte oscuro de parabrisas NM73/),door=find(/^Pintura gris de puerta NM73/),frame=find(/^Marco frontal blanquecino NM73/),wall=find(/^Panel interior crema NM73/),
  stripe=find(/^Cinta gris lateral NM73/),panel=find(/^Panel frontal oscuro NM73/),skirt=find(/^Hueco de enganche oscuro NM73/);
assert(roof&&roof[1].r>.45&&Math.abs(roof[1].r-roof[1].b)<.12,'roof is a light neutral gray: '+JSON.stringify(roof));
assert(body&&body[1].r>.85&&body[1].g<.25&&body[1].b<.1,'body keeps the red-orange lacquer: '+JSON.stringify(body));
assert(body[1].map&&body[1].coat>.1&&body[1].coat<.4&&body[1].rough>.35&&body[1].rough<.7,'the lacquer carries a texture and is a semi-gloss enamel with a light clear coat (336): '+JSON.stringify(body));
assert(door&&door[1].r<.35&&door[1].g<.35,'door leaves are dark gray as in the photos: '+JSON.stringify(door));
assert(frame&&frame[1].r>.6&&frame[1].g>.6&&frame[1].b>.6&&frame[1].r<.85,'the front frame is light gray: '+JSON.stringify(frame));
assert(stripe&&stripe[1].r>.5&&Math.abs(stripe[1].r-stripe[1].b)<.1,'side stripes are light gray: '+JSON.stringify(stripe));
assert(panel&&panel[1].r<.15&&skirt&&skirt[1].r<.1,'front panel and coupler recess are dark');
assert(windshield&&windshield[1].transparent&&windshield[1].opacity<.8&&windshield[1].opacity>.05,'the windshield glass is tinted and translucent: '+JSON.stringify(windshield));
assert(seat&&seat[1].b>seat[1].r*1.4&&seat[1].b>seat[1].g*1.1&&seat[1].b<.7,'seats are blue-gray: '+JSON.stringify(seat));
assert(floor&&floor[1].g>floor[1].r&&floor[1].g>floor[1].b*.9,'floor tint is gray-green: '+JSON.stringify(floor));
assert(wall&&wall[1].r>.7&&wall[1].r>wall[1].b*1.15,'interior walls are cream: '+JSON.stringify(wall));
assert(!Object.keys(finish).some(k=>/Verde Línea 8|Franja verde limón|verde moldeado|lima NM83A|Pintura naranja exterior|Franja del color/.test(k)),'no L8 green or leftover paint material');
for(const name of['Placa numero frente NM73','Rotulo numero frente NM73','Pantalla de destino NM73'])assert(finish[name]&&finish[name].map,'front lettering carries its drawn texture: '+name);
console.log('327 PASS NM-73 groups',JSON.stringify(info.groups));

// 3. Exploded view works and preserves triangles.
const ex=await page.evaluate(()=>{const e=inspection314.explosion172,out={units:e.units.length,tri:inspection314.root.userData.explosion172};e.apply(1);out.moved=e.units.filter(u=>u.position.length()>.05).length;e.apply(0);out.rest=e.units.map(u=>u.position.length());return out;});
assert(ex.units>10,'cabin car has exploded units: '+ex.units);
assert(ex.moved>0,'some units move when exploding');
assert(ex.rest.every(v=>v<1e-6),'reassembly returns every unit');
if(ex.tri)assert.equal(ex.tri.triangleCountBefore,ex.tri.triangleCountAfter,'exploding does not add or drop triangles');
console.log('327 PASS despiece: units',ex.units,'moved',ex.moved);

// 4. Intermediate car loads without cab; its interior carries the blue-gray seats, chrome arches and no yellow floor marks.
await page.evaluate(()=>document.querySelector('[data-car-index="3"]').click());
await page.waitForFunction(()=>document.getElementById('workshop-subtitle').textContent.includes('Carro 4')&&inspection314.ready);await page.waitForTimeout(300);
info=await parts();assert.equal(info.groups.cab||0,0);assert.equal(info.disabled.cab,true);assert.equal(info.groups.locks||0,0);
const seats=await page.evaluate(()=>{let n=0;inspection314.root.traverse(o=>{if(o.isMesh&&[].concat(o.material).some(m=>/^Asiento polimero azul/.test(m.name)))n++;});return n;});
assert(seats>0,'intermediate car has blue-gray seat meshes: '+seats);
const inner=await names();
for(const piece of['Arcos cromados de respaldo NM73','Ventilador del cielo NM73','Rejillas rectangulares de ventilacion NM73','Cintas grises NM73','Pilares de ventana NM73'])assert(inner.some(n=>n.includes(piece)),'NM-73 interior or body piece present: '+piece);
assert(!inner.some(n=>/^Barra respaldo|Marcas del piso/.test(n)),'NM-79 seat-back bars and NE-92 floor marks are gone');
assert(!inner.some(n=>/NM83A|NE92/.test(n)),'no NM83A or NE92 named piece in the intermediate car');
const mats=await page.evaluate(()=>{const out={};inspection314.root.traverse(o=>{if(!o.isMesh)return;for(const m of[].concat(o.material))out[m.name]={r:m.color.r,g:m.color.g,b:m.color.b,metal:m.metalness,emissive:m.emissive?m.emissive.r:0,eg:m.emissive?m.emissive.g:0,eb:m.emissive?m.emissive.b:0};});return out;});
assert(mats['Arco cromado de respaldo NM73']&&mats['Arco cromado de respaldo NM73'].metal>.3,'arches read as chrome');
assert(mats['Tubo lustroso de pasillo NM73']&&mats['Tubo lustroso de pasillo NM73'].r>.45,'poles are light stainless, not black');
assert(mats['Difusor opalino estriado141'].emissive>.3&&mats['Difusor opalino estriado141'].eb<mats['Difusor opalino estriado141'].emissive,'luminaires are warm');
assert(mats['Friso gris metalico interior NM73']&&mats['Friso gris metalico interior NM73'].r>.4,'ceiling flanks are metallic gray');
// 338: the ceiling fans follow the user's photo (square plate with two screws, cream frame, four rings, mesh); in the NM-73 they are black. The flat gray decal and the L8 diffuser are gone.
assert(inner.filter(n=>n.includes('Ventilador del cielo NM73')).length>=3,'three ceiling fans per car');
assert(!inner.some(n=>/Difusor_L8_referencia140|Rejillas circulares de ventilacion|Ventilacion techo39|Ventilador amarillo/.test(n)),'no flat gray fan decal, gray box, L8 diffuser or yellow fan left in the NM-73');
for(const m of['Marco del ventilador NM73','Junta oscura del ventilador NM73','Recuadro negro del ventilador NM73','Malla del ventilador NM73','Aros negros del ventilador NM73','Varillas del ventilador NM73','Tornillos del ventilador NM73'])assert(mats[m],'fan material present: '+m);
const fanTone=await page.evaluate(()=>{const out={};inspection314.root.traverse(o=>{if(!o.isMesh)return;for(const m of[].concat(o.material)){if(!/^(Recuadro|Aros) negros? del ventilador NM73|^(Recuadro|Aros) negro/.test(m.name)||!m.map?.image||out[m.name])continue;const img=m.map.image,c=document.createElement('canvas');c.width=img.width;c.height=img.height;const x=c.getContext('2d');x.drawImage(img,0,0);const d=x.getImageData(0,0,c.width,c.height).data;let r=0,g=0,b=0;for(let i=0;i<d.length;i+=4){r+=d[i];g+=d[i+1];b+=d[i+2];}const n=d.length/4;out[m.name]=[r/n,g/n,b/n];}});return out;});
for(const name of['Recuadro negro del ventilador NM73','Aros negros del ventilador NM73']){const t=fanTone[name];assert(t,'fan texture readable: '+name);assert(Math.max(...t)<110&&Math.abs(t[0]-t[2])<25,'NM-73 fan is black/gray, not yellow: '+name+' '+t.map(v=>Math.round(v)));}
console.log('338 PASS black ceiling fans, three per car, no leftover gray decal');
console.log('327 PASS intermediate car without cab or locks, seats:',seats);

// 5. Driving and observing are declined with a message that names Line 4 and the NM-73; the workshop stays open.
await page.evaluate(()=>document.getElementById('workshop-launch').click());await page.waitForTimeout(400);
let now=await state();assert.equal(now.screen,'detail');assert(/Líneas 4 y 6 todavía no están en la red/.test(now.loading)&&/NM-73/.test(now.loading),now.loading);
await page.evaluate(()=>document.getElementById('workshop-observe').click());await page.waitForTimeout(400);
now=await state();assert.equal(now.screen,'detail','observing the network stays in the workshop');assert(/Líneas 4 y 6 todavía no están en la red/.test(now.loading),now.loading);
console.log('327 PASS driving and observing declined with a message');

// 6. The other trains stay untouched when switching models.
await page.evaluate(()=>document.querySelector('[data-workshop-model="NM79"]').click());
await page.waitForFunction(()=>document.getElementById('workshop-title').textContent==='NM-79'&&document.body.dataset.gameScreen==='detail'&&inspection314.ready&&inspection314.meshes.locks?.length>0);await page.waitForTimeout(300);
info=await parts();assert(info.groups.locks>0,'NM-79 still has its L8 locks');
const base79=await names();assert(!base79.some(n=>/NM73|NE92|NM83A/.test(n)),'NM-79 has none of the NM-73, NE-92 or NM-83A pieces');assert(base79.some(n=>/Bandera/.test(n)),'NM-79 keeps its flag');
await page.evaluate(()=>document.querySelector('[data-workshop-model="NE92"]').click());
await page.waitForFunction(()=>document.getElementById('workshop-title').textContent==='NE-92'&&document.body.dataset.gameScreen==='detail'&&inspection314.ready&&inspection314.meshes.cab?.length>0);await page.waitForTimeout(300);
const n92=await names();assert(n92.some(n=>/Piel del frente NE92/.test(n))&&!n92.some(n=>/NM73/.test(n)),'NE-92 keeps its own pieces and none of the NM-73');
await page.evaluate(()=>document.querySelector('[data-workshop-model="NM73"]').click());
await page.waitForFunction(()=>document.getElementById('workshop-title').textContent==='NM-73'&&document.body.dataset.gameScreen==='detail'&&inspection314.ready&&inspection314.meshes.cab?.length>0);await page.waitForTimeout(300);
info=await parts();assert.equal(info.groups.locks||0,0);assert.equal(info.disabled.locks,true,'locks disabled again for NM-73');
console.log('327 PASS switching NM-79 / NE-92 / NM-73 keeps each one independent');

assert.deepEqual(errors,[],'no console or page errors');
console.log('327 PASS NM-73 depot and workshop (software rendering only; no GPU/FPS claim)');
}finally{await browser.close();}})().catch(error=>{console.error(error);process.exit(1)});
