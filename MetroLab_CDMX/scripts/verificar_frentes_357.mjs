// Static check of revision 357: the 12 cab cars with the front detail kit (windshield gasket, rain visor, hose and coupling sets) and the 10 NM-83A-body trains
// with the window reflection nodes. Reads the GLB files; needs no browser.
import {readFileSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import assert from 'node:assert/strict';
const root=new URL('../dist/models/',import.meta.url);
function glb(name){const raw=gunzipSync(readFileSync(new URL(name,root)));const len=raw.readUInt32LE(12);return JSON.parse(raw.subarray(20,20+len).toString('utf8'));}
const fronts=['NM83A','NE92','NM73','MP68','NM22','NM79','NM16','NC82','FE07','FM86','FM95A','FE10'];
for(const train of fronts){
 const j=glb(`${train}_cabina.glb.gz`);
 const nodes=j.nodes.filter(n=>n.extras?.familia_visual==='frente357');
 assert.equal(nodes.length,4,`${train}: front detail meshes`);
 for(const n of nodes)for(const p of j.meshes[n.mesh].primitives){
  const a=j.accessors[p.attributes.POSITION],[x0,y0,z0]=a.min,[x1,y1,z1]=a.max;
  assert(x0>=-8.9&&x1<=-8.0,`${train} ${n.name}: sits at the front x ${x0}..${x1}`);
  assert(y0>=0.5&&y1<=3.7,`${train} ${n.name}: height ${y0}..${y1}`);
  assert(Math.max(Math.abs(z0),Math.abs(z1))<=1.4,`${train} ${n.name}: width ${z0}..${z1}`);
 }
 const inter=glb(`${train}_intermedio.glb.gz`);
 assert.equal(inter.nodes.filter(n=>n.extras?.familia_visual==='frente357').length,0,`${train}: the intermediate car has no front kit`);
}
const windows=['NM83A','NE92','NM73','MP68','NM16','NC82','FE07','FM86','FM95A','FE10'];
for(const train of windows)for(const car of['cabina','intermedio']){
 const j=glb(`${train}_${car}.glb.gz`);
 const nodes=j.nodes.filter(n=>n.extras?.familia_visual_extra==='reflejo357'&&n.mesh!==undefined);
 assert.equal(nodes.length,2,`${train} ${car}: reflection nodes (one per side)`);
 for(const n of nodes){
  const a=j.accessors[j.meshes[n.mesh].primitives[0].attributes.POSITION],[x0,y0,z0]=a.min,[x1,y1,z1]=a.max;
  assert(y0>=2.05&&y1<=3.2,`${train} ${car}: reflection height ${y0}..${y1}`);
  assert(x0>=-4.8&&x1<=5.2,`${train} ${car}: reflection stays inside the windows ${x0}..${x1}`);
  assert(Math.min(Math.abs(z0),Math.abs(z1))>1.23&&Math.max(Math.abs(z0),Math.abs(z1))<1.24,`${train} ${car}: reflection depth ${z0}..${z1}`);
 }
}
console.log(`357 PASS front kit on ${fronts.length} cabs, window reflections on ${windows.length} trains`);
