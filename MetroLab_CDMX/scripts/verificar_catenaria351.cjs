/* Optional live-browser regression for the overhead catenary over the pantograph trains (Líneas A and 12) in the depot.
 * Start the simulator first, then:
 * METROLAB_PLAYWRIGHT_PATH=/path/to/playwright METROLAB_CHROMIUM=/path/to/chrome node scripts/verificar_catenaria351.cjs [baseURL]
 * Draw calls are skipped: this checks scene structure and positions, not GPU speed or appearance.
 */
const assert=require('node:assert/strict');
const{chromium}=require(process.env.METROLAB_PLAYWRIGHT_PATH||'playwright');
(async()=>{const browser=await chromium.launch({executablePath:process.env.METROLAB_CHROMIUM||'/usr/bin/chromium',headless:true,args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
try{const page=await browser.newPage({viewport:{width:1440,height:900}}),errors=[];page.setDefaultTimeout(120000);
page.on('pageerror',error=>errors.push(error.message));
page.on('console',message=>{if(message.type()==='error'&&!/demand-summary\.json/.test(message.text())&&!/status of 404/.test(message.text()))errors.push(message.text());});
await page.addInitScript(()=>{for(const C of[window.WebGLRenderingContext,window.WebGL2RenderingContext])if(C)for(const name of['drawArrays','drawElements','drawArraysInstanced','drawElementsInstanced'])if(C.prototype[name])C.prototype[name]=()=>{};});
await page.route('**/depot86.js?*',async route=>{const response=await route.fetch();await route.fulfill({response,body:(await response.text()).replace('this.items=new Map();','this.items=new Map();window.depot351=this;')});});
await page.goto(process.argv[2]||'http://127.0.0.1:8100/',{waitUntil:'domcontentloaded'});await page.waitForFunction(()=>window.metroGame&&window.workshopGame);
await page.evaluate(()=>metroGame.choose('explore'));await page.waitForFunction(()=>document.querySelectorAll('#game-train-labels button:not([hidden])').length===14,null,{timeout:200000});
const info=await page.evaluate(()=>{const d=window.depot351;d.scene.updateMatrixWorld(true);const out={convoys:{},cat:[],rails:[]};
 for(const [id,convoy] of d.items)out.convoys[id]=convoy.position.x;
 d.scene.traverse(o=>{if(o.name==='Catenaria351'){const contact=o.children.find(c=>c.name==='Hilo de contacto351');contact.geometry.computeBoundingBox();out.cat.push({x:o.position.x,wires:o.userData.contactWires,meshes:o.children.map(c=>c.name),minY:contact.geometry.boundingBox.min.y,maxY:contact.geometry.boundingBox.max.y,zMin:contact.geometry.boundingBox.min.z,zMax:contact.geometry.boundingBox.max.z});}
  if(o.isMesh&&o.geometry?.parameters&&Math.abs(o.geometry.parameters.width-.08)<1e-6&&Math.abs(o.geometry.parameters.height-.10)<1e-6){out.rails.push(o.getWorldPosition(o.position.clone()).x);}});return out;});
// 1. Catenary only over the pantograph trains (FE-07, FM-86, FM-95A on Línea A and FE-10 on Línea 12), and over their own track axis.
assert.deepEqual(info.cat.map(c=>c.x).sort((a,b)=>a-b),[info.convoys.FE07,info.convoys.FM86,info.convoys.FM95A,info.convoys.FE10],'one catenary per pantograph train, centred on its track');
for(const id of['NM22','NM79','MP82','NM02','NM83A','NE92','NM73','MP68','NM16','NC82'])assert(!info.cat.some(c=>Math.abs(c.x-info.convoys[id])<1),id+' has no catenary');
// 2. Pieces and real-life data.
for(const c of info.cat){
 for(const name of['Acero de catenaria351','Aisladores de catenaria351','Sustentador de catenaria351','Hilo de contacto351','Pendolas de catenaria351'])assert(c.meshes.includes(name),'catenary piece '+name+' at x='+c.x);
 assert(c.minY>=4.07&&c.maxY<=4.48,'contact wire inside the 4.07 to 4.48 m pantograph working range: '+c.minY+' to '+c.maxY);
 assert(c.zMax-c.zMin>100,'the wire runs along the whole train length: '+(c.zMax-c.zMin));}
for(const id of['FE07','FM86','FM95A'])assert.equal(info.cat.find(c=>c.x===info.convoys[id]).wires,2,id+' (Línea A) has two contact wires');
assert.equal(info.cat.find(c=>c.x===info.convoys.FE10).wires,1,'FE10 (Línea 12) has the assumed single contact wire');
console.log('351 PASS catenary only over the Línea A and Línea 12 tracks, inside the pantograph range');
// 3. The depot rails sit under every train (they were offset before revision 351).
for(const [id,x] of Object.entries(info.convoys)){const near=info.rails.filter(r=>Math.abs(r-x)<1);assert.equal(near.length,2,id+' has a rail pair under it: '+near.join(','));assert(Math.abs((near[0]+near[1])/2-x)<.01,id+' rails are centred on the train');}
console.log('351 PASS depot rails centred under all fourteen trains');
assert.deepEqual(errors,[],'no console or page errors');
console.log('351 PASS catenary depot (software rendering only; no GPU/FPS claim)');
}finally{await browser.close();}})().catch(error=>{console.error(error);process.exit(1);});
