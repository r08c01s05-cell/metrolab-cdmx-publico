/* Optional live-browser regression for the MP-68 (Línea 5) in the depot and the workshop.
 * Start the simulator first, then:
 * METROLAB_PLAYWRIGHT_PATH=/path/to/playwright METROLAB_CHROMIUM=/path/to/chrome node scripts/verificar_mp68_taller332.cjs [baseURL]
 * Draw calls are skipped: this checks DOM, model structure and exploded-view data, not GPU speed or appearance.
 */
const assert=require('node:assert/strict');
const{chromium}=require(process.env.METROLAB_PLAYWRIGHT_PATH||'playwright');
(async()=>{const browser=await chromium.launch({executablePath:process.env.METROLAB_CHROMIUM||'/usr/bin/chromium',headless:true,args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
try{const page=await browser.newPage({viewport:{width:1440,height:900}}),errors=[];page.setDefaultTimeout(120000);
page.on('pageerror',error=>errors.push(error.message));
page.on('console',message=>{if(message.type()==='error'&&!/demand-summary\.json/.test(message.text())&&!/status of 404/.test(message.text()))errors.push(message.text());});
await page.addInitScript(()=>{for(const C of[window.WebGLRenderingContext,window.WebGL2RenderingContext])if(C)for(const name of['drawArrays','drawElements','drawArraysInstanced','drawElementsInstanced'])if(C.prototype[name])C.prototype[name]=()=>{};});
await page.route('**/workshop.js?*',async route=>{const response=await route.fetch();await route.fulfill({response,body:(await response.text()).replace('this.groups={};','this.groups={};window.inspection314=this;')});});
await page.goto(process.argv[2]||'http://127.0.0.1:8100/',{waitUntil:'domcontentloaded'});await page.waitForFunction(()=>window.metroGame&&window.workshopGame);
const state=()=>page.evaluate(()=>({screen:document.body.dataset.gameScreen,mode:document.body.dataset.workshopMode,title:document.getElementById('workshop-title').textContent,loading:document.getElementById('workshop-loading').hidden?'':document.getElementById('workshop-loading').textContent}));
const parts=()=>page.evaluate(()=>{const v=inspection314;return{groups:Object.fromEntries(Object.entries(v.meshes).map(([k,a])=>[k,a.length])),disabled:Object.fromEntries([...document.querySelectorAll('[data-part]')].map(b=>[b.dataset.part,b.disabled])),units:v.explosion172.units.length};});
const ready=()=>page.waitForFunction(()=>document.body.dataset.gameScreen==='detail'&&window.inspection314?.ready);
const names=()=>page.evaluate(()=>{const out=[];inspection314.root.traverse(n=>{if(n.name)out.push(n.name.replace(/_/g,' '));});return out;});
// 1. Depot: nine trains, MP-68 eighth and selectable by name, with its line.
await page.evaluate(()=>metroGame.choose('explore'));
const labels=await page.evaluate(()=>[...document.querySelectorAll('#game-train-labels button')].map(b=>({id:b.id,text:b.textContent.trim().replace(/\s+/g,' '),bay:b.dataset.bayLabel})));
assert.deepEqual(labels.map(l=>l.bay),['NM22','NM79','MP82','NM02','NM83A','NE92','NM73','MP68','NM16','NC82','FE07','FM86','FM95A','FE10']);
assert(/MP-68/.test(labels[7].text)&&/Líneas 5 y B/.test(labels[7].text),'MP-68 label shows model and both lines: '+labels[7].text);
console.log('332 PASS depot lists nine trains, MP-68 (eighth) with Líneas 5 y B');

// 2. Workshop: same sets as the NM-79 except the L8 testero locks, which are removed and disabled.
await page.locator('#train-label-MP68').click();await ready();await page.waitForTimeout(300);
assert.equal((await state()).title,'MP-68');
let info=await parts();
for(const key of['body','doors','interior','roof','mechanics','cab','motors'])assert(info.groups[key]>0,key+' has meshes: '+JSON.stringify(info.groups));
assert.equal(info.groups.locks||0,0,'no L8 locks on the MP-68');
assert.equal(info.disabled.locks,true,'locks button disabled');
assert.equal(info.disabled.body,false);
const own=await names();
for(const piece of['Laca bermellon carroceria MP68','Banda baja de carroceria MP68','Suciedad leve MP68','Juntas del techo MP68','Pintura gris claro del techo MP68',
  'Faldon del frente MP68','Piel del frente MP68','Hueco bajo el frente MP68','Vidrio del parabrisas MP68','Marco del parabrisas MP68','Burlete del parabrisas MP68',
  'Faros MP68','Pantalla de destino MP68','Placa del numero MP68','Luces de posicion MP68','Placa de faros MP68','Marco de la placa MP68','Numero pintado MP68','Reflejo del parabrisas MP68','Limpiaparabrisas MP68','Defensa del frente MP68','Detalles de cabina MP68','Enganche delantero MP68','Lentes de luces de posicion MP68','Tabique de cabina MP68','Marco de ventanilla de tabique MP68','Vidrio de ventanilla de tabique MP68','Puerta del tabique de cabina MP68','Forro de techo de cabina MP68','Lampara de cabina MP68','Rejillas laterales MP68','Rejillas superiores MP68','Puerta de cabina MP68',
  'Forro azul de puerta de cabina MP68'])assert(own.some(n=>n.includes(piece)),'MP-68 piece present: '+piece);
for(const piece of['Rejillas superiores MP68','Puerta de cabina MP68','Forro azul de puerta de cabina MP68','Detalles de cabina MP68'])assert(own.filter(n=>n.includes(piece)).length>=2,piece+' on both sides');
assert(!own.some(n=>/Bandera blanco/.test(n)),'the L8 flag box is gone');
assert(!own.some(n=>/Cerradura_testero_L8|Cerradura testero L8/.test(n)),'no lock nodes survive');
assert(!own.some(n=>/NM83A|NE92|NM73/.test(n)),'no NM83A, NE92 or NM73 named piece leaks into the MP-68');
assert(!own.some(n=>/Cintas grises|Pilares de ventana|Marcas del piso|Pupitre curvo/.test(n)),'the NM-73 stripes and pillars, the NE-92 floor marks and the cab console are not here');
assert(own.filter(n=>/interior__Piso/i.test(n)).every(n=>/Piso gris antideslizante/.test(n)),'only the real floor answers to the seat-fit check name: '+own.filter(n=>/interior__Piso/i.test(n)).join(' | '));
const finish=await page.evaluate(()=>{const out={};inspection314.root.traverse(o=>{if(!o.isMesh)return;for(const m of[].concat(o.material)){out[m.name]={r:m.color.r,g:m.color.g,b:m.color.b,opacity:m.opacity,transparent:m.transparent,metal:m.metalness,rough:m.roughness,emissive:m.emissive?m.emissive.r:0,coat:m.clearcoat||0,map:!!m.map,user:o.name};}});return out;});
const find=re=>Object.entries(finish).find(([k])=>re.test(k));
const roof=find(/^Pintura gris claro del techo MP68/),body=find(/^Laca bermellon de carroceria MP68/),windshield=find(/^Tinte oscuro de parabrisas MP68/),door=find(/^Pintura gris de puerta MP68/),
  frame=find(/^Filete plateado del parabrisas MP68/),skirt=find(/^Faldon oscuro del frente MP68/),seat=find(/^Asiento polimero azul verdoso/),back=find(/^Respaldo crema de asiento MP68/),
  floor=find(/^Piso azul antideslizante/),wall=find(/^Panel interior azul grisaceo MP68/);
assert(roof&&roof[1].r>.45&&Math.abs(roof[1].r-roof[1].b)<.12,'roof is a light neutral gray: '+JSON.stringify(roof));
assert(body&&body[1].r>.85&&body[1].g<.25&&body[1].b<.1,'body keeps the red-orange lacquer: '+JSON.stringify(body));
assert(body[1].map&&body[1].coat>.1&&body[1].coat<.4&&body[1].rough>.35&&body[1].rough<.7,'the lacquer carries a texture and is a semi-gloss enamel with a light clear coat (336): '+JSON.stringify(body));
assert(door&&door[1].r>.3&&door[1].r<.8&&Math.abs(door[1].r-door[1].b)<.1,'door leaves are silver-gray: '+JSON.stringify(door));
assert(frame&&frame[1].r>.5&&frame[1].r<.9&&frame[1].b>=frame[1].r,'the windshield frame is silver: '+JSON.stringify(frame));
assert(skirt&&skirt[1].r<.15&&skirt[1].b>=skirt[1].r,'the front skirt is a very dark blue-gray: '+JSON.stringify(skirt));
assert(windshield&&windshield[1].transparent&&windshield[1].opacity<.8&&windshield[1].opacity>.05,'the windshield glass is tinted and translucent: '+JSON.stringify(windshield));
assert(seat&&seat[1].b>seat[1].r*2&&seat[1].b>seat[1].g*1.1&&seat[1].b<.6,'seat cushions are dark teal-blue: '+JSON.stringify(seat));
assert(back&&back[1].r>.5&&back[1].r>back[1].b*1.1,'seat backs are cream: '+JSON.stringify(back));
assert(floor&&floor[1].b>floor[1].r,'floor tint is blue-gray: '+JSON.stringify(floor));
assert(wall&&wall[1].b>wall[1].r*1.1&&wall[1].r>.35,'interior walls are pale blue-gray: '+JSON.stringify(wall));
assert(!Object.keys(finish).some(k=>/Verde Línea 8|Franja verde limón|verde moldeado|lima NM83A|Pintura naranja exterior|Franja del color/.test(k)),'no L8 green or leftover paint material');
for(const name of['Placa numero frente MP68','Pantalla de destino MP68','Rejilla de ventilacion superior MP68','Numero pintado del frente MP68','Reflejo del parabrisas MP68'])assert(finish[name]&&finish[name].map,'front lettering and louvers carry their drawn texture: '+name);
const hole=await page.evaluate(()=>{const root=inspection314.root;root.updateMatrixWorld(true);const V=root.position.constructor,inv=root.matrixWorld.clone().invert();let skin=0,inside=0;
  root.traverse(o=>{if(!o.isMesh||!/Piel_del_frente|Piel del frente/.test(o.name))return;skin++;const p=o.geometry.attributes.position,ix=o.geometry.index,count=ix?ix.count:p.count,v=[new V(),new V(),new V()];
    for(let i=0;i<count;i+=3){const c=new V();for(let k=0;k<3;k++){v[k].fromBufferAttribute(p,ix?ix.getX(i+k):i+k).applyMatrix4(o.matrixWorld).applyMatrix4(inv);c.add(v[k]);}c.multiplyScalar(1/3);
      if(Math.abs(c.z)<.73&&c.y>2.32&&c.y<3.26&&c.x<-8)inside++;}});return{skin,inside};});
assert(hole.skin>=1,'the front skin mesh is present');
assert.equal(hole.inside,0,'the windshield opening is really open: no skin triangle inside it ('+JSON.stringify(hole)+')');
console.log('334 PASS windshield opening',JSON.stringify(hole));
const front=await page.evaluate(()=>{const root=inspection314.root;root.updateMatrixWorld(true);const V=root.position.constructor,inv=root.matrixWorld.clone().invert(),out={roofX:9,panelX:9,rods:0,crownWidth:0};
  root.traverse(o=>{if(!o.isMesh)return;const p=o.geometry.attributes.position,v=new V();let minX=9,crown=0;
    for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i).applyMatrix4(o.matrixWorld).applyMatrix4(inv);minX=Math.min(minX,v.x);if(v.y>3.69)crown=Math.max(crown,Math.abs(v.z));}
    const n=o.name+' '+(o.parent?o.parent.name:'');
    if(/Pintura[_ ]gris[_ ]claro[_ ]del[_ ]techo/.test(n))out.roofX=Math.min(out.roofX,minX);
    if([].concat(o.material).some(m=>/^(Panel interior azul grisaceo|Zocalo crema de pared) MP68/.test(m.name)))out.panelX=Math.min(out.panelX,minX);
    if(/Pasamanos[_ ]acero[_ ]pulido/.test(n))out.rods++;
    if(/Piel[_ ]del[_ ]frente/.test(n))out.crownWidth=Math.max(out.crownWidth,crown);});return out;});
assert(front.roofX>-7.85,'335: the roof starts where the flat side ends, so it no longer overhangs the nose: '+JSON.stringify(front));
assert(front.panelX<9&&front.panelX>-7.95,'335: the interior wall panels do not poke out of the nose wedge: '+JSON.stringify(front));
assert.equal(front.rods,0,'335: no floating chrome rods beside the nose');
assert(front.crownWidth>.6,'335: the top of the front skin follows the roof crown instead of closing into a narrow arch: '+JSON.stringify(front));
console.log('335 PASS continuous front',JSON.stringify(front));
console.log('332 PASS MP-68 groups',JSON.stringify(info.groups));

// 3. Exploded view works and preserves triangles.
const ex=await page.evaluate(()=>{const e=inspection314.explosion172,out={units:e.units.length,tri:inspection314.root.userData.explosion172};e.apply(1);out.moved=e.units.filter(u=>u.position.length()>.05).length;e.apply(0);out.rest=e.units.map(u=>u.position.length());return out;});
assert(ex.units>10,'cabin car has exploded units: '+ex.units);
assert(ex.moved>0,'some units move when exploding');
assert(ex.rest.every(v=>v<1e-6),'reassembly returns every unit');
if(ex.tri)assert.equal(ex.tri.triangleCountBefore,ex.tri.triangleCountAfter,'exploding does not add or drop triangles');
console.log('332 PASS despiece: units',ex.units,'moved',ex.moved);

// 4. Intermediate car loads without cab; its interior carries teal seats with cream backs, chrome arches and no floor marks.
await page.evaluate(()=>document.querySelector('[data-car-index="3"]').click());
await page.waitForFunction(()=>document.getElementById('workshop-subtitle').textContent.includes('Carro 4')&&inspection314.ready);await page.waitForTimeout(300);
info=await parts();assert.equal(info.groups.cab||0,0);assert.equal(info.disabled.cab,true);assert.equal(info.groups.locks||0,0);
const seats=await page.evaluate(()=>{let cushions=0,backs=0;inspection314.root.traverse(o=>{if(!o.isMesh)return;for(const m of[].concat(o.material)){if(/^Asiento polimero azul verdoso/.test(m.name))cushions++;if(/^Respaldo crema de asiento MP68/.test(m.name))backs++;}});return{cushions,backs};});
assert(seats.cushions>0&&seats.backs>0,'intermediate car has teal cushions and cream backs: '+JSON.stringify(seats));
assert.equal(seats.backs,28,'every one of the 28 seat shells has its cream back part');assert(seats.cushions>=seats.backs,'the cushions and the front edges keep the teal material');
const inner=await names();
for(const piece of['Arcos cromados de respaldo MP68','Ventilador del cielo MP68','Rejillas rectangulares de ventilacion MP68','Rejillas superiores MP68','Rejillas laterales MP68'])assert(inner.some(n=>n.includes(piece)),'MP-68 interior or body piece present: '+piece);
assert(!inner.some(n=>/^Barra respaldo|Marcas del piso|Cintas grises|Pilares de ventana/.test(n)),'NM-79 seat-back bars, floor marks, stripes and pillars are gone');
assert(!inner.some(n=>/NM83A|NE92|NM73/.test(n)),'no NM83A, NE92 or NM73 named piece in the intermediate car');
const mats=await page.evaluate(()=>{const out={};inspection314.root.traverse(o=>{if(!o.isMesh)return;for(const m of[].concat(o.material))out[m.name]={r:m.color.r,g:m.color.g,b:m.color.b,metal:m.metalness,emissive:m.emissive?m.emissive.r:0,eg:m.emissive?m.emissive.g:0,eb:m.emissive?m.emissive.b:0};});return out;});
assert(mats['Arco cromado de respaldo MP68']&&mats['Arco cromado de respaldo MP68'].metal>.3,'arches read as chrome');
for(const piece of['Travesanos y abrazaderas MP68','Jambas cromadas de puerta MP68'])assert(inner.some(n=>n.includes(piece)),'interior detail present: '+piece);
const detail=inner.filter(n=>n.includes('Detalle de asiento MP68')).length;assert(detail>=28&&detail%28===0,'every one of the 28 seat shells carries the same detail mesh (frame, panels and rims; one three.js mesh per primitive): '+detail);
assert(inner.filter(n=>n.includes('Jambas cromadas de puerta MP68')).length>=2,'chrome door jambs on both sides');
assert(mats['Marco metalico de respaldo MP68']&&mats['Marco metalico de respaldo MP68'].metal>.3&&mats['Marco metalico de respaldo MP68'].r>.6,'seat-back frames are light metal');
assert(mats['Panel acolchado de asiento MP68']&&mats['Panel acolchado de asiento MP68'].b>mats['Panel acolchado de asiento MP68'].r*2,'seat panels are teal');
assert(mats['Panel crema de respaldo MP68']&&mats['Panel crema de respaldo MP68'].r>mats['Panel crema de respaldo MP68'].b,'seat-back panels are cream');
assert(mats['Zocalo crema de pared MP68']&&mats['Zocalo crema de pared MP68'].r>mats['Zocalo crema de pared MP68'].b*1.1,'the lower wall is cream');
assert(mats['Tubo lustroso de pasillo MP68']&&mats['Tubo lustroso de pasillo MP68'].r>.45,'poles are light stainless, not black');
assert(mats['Difusor opalino estriado141'].emissive>.3&&mats['Difusor opalino estriado141'].eb>=mats['Difusor opalino estriado141'].emissive,'luminaires are cool white');
assert(mats['Friso gris azulado interior MP68']&&mats['Friso gris azulado interior MP68'].r>.15,'ceiling flanks are slate gray');
console.log('332 PASS intermediate car without cab or locks, seats:',JSON.stringify(seats));

// 5. Driving and observing are declined with a message that names Line 5 and the MP-68; the workshop stays open.
await page.evaluate(()=>document.getElementById('workshop-launch').click());await page.waitForTimeout(400);
let now=await state();assert.equal(now.screen,'detail');assert(/Líneas 5 y B todavía no están en la red/.test(now.loading)&&/MP-68/.test(now.loading),now.loading);
await page.evaluate(()=>document.getElementById('workshop-observe').click());await page.waitForTimeout(400);
now=await state();assert.equal(now.screen,'detail','observing the network stays in the workshop');assert(/Líneas 5 y B todavía no están en la red/.test(now.loading),now.loading);
console.log('332 PASS driving and observing declined with a message');

// 6. The other trains stay untouched when switching models.
await page.evaluate(()=>document.querySelector('[data-workshop-model="NM79"]').click());
await page.waitForFunction(()=>document.getElementById('workshop-title').textContent==='NM-79'&&document.body.dataset.gameScreen==='detail'&&inspection314.ready&&inspection314.meshes.locks?.length>0);await page.waitForTimeout(300);
info=await parts();assert(info.groups.locks>0,'NM-79 still has its L8 locks');
const base79=await names();assert(!base79.some(n=>/MP68|NM73|NE92|NM83A/.test(n)),'NM-79 has none of the MP-68, NM-73, NE-92 or NM-83A pieces');assert(base79.some(n=>/Bandera/.test(n)),'NM-79 keeps its flag');
await page.evaluate(()=>document.querySelector('[data-workshop-model="NM73"]').click());
await page.waitForFunction(()=>document.getElementById('workshop-title').textContent==='NM-73'&&document.body.dataset.gameScreen==='detail'&&inspection314.ready&&inspection314.meshes.cab?.length>0);await page.waitForTimeout(300);
const n73=await names();assert(n73.some(n=>/Cintas grises NM73/.test(n))&&!n73.some(n=>/MP68/.test(n)),'NM-73 keeps its own pieces and none of the MP-68');
await page.evaluate(()=>document.querySelector('[data-workshop-model="MP68"]').click());
await page.waitForFunction(()=>document.getElementById('workshop-title').textContent==='MP-68'&&document.body.dataset.gameScreen==='detail'&&inspection314.ready&&inspection314.meshes.cab?.length>0);await page.waitForTimeout(300);
info=await parts();assert.equal(info.groups.locks||0,0);assert.equal(info.disabled.locks,true,'locks disabled again for MP-68');
console.log('332 PASS switching NM-79 / NM-73 / MP-68 keeps each one independent');

assert.deepEqual(errors,[],'no console or page errors');
console.log('332 PASS MP-68 depot and workshop (software rendering only; no GPU/FPS claim)');
}finally{await browser.close();}})().catch(error=>{console.error(error);process.exit(1)});
