// Static check of the side details on the nine trains of revision 355 and on the MP-82: each car carries the detail meshes (four; three on the MP-82, which has no roof gutter),
// they sit on the body and stay inside the car length. Reads the GLB files; needs no browser.
import {readFileSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import assert from 'node:assert/strict';
const root=new URL('../dist/models/',import.meta.url);
function glb(name){const raw=gunzipSync(readFileSync(new URL(name,root)));const len=raw.readUInt32LE(12);return JSON.parse(raw.subarray(20,20+len).toString('utf8'));}
const trains=['NE92','NM73','MP68','NM22','NM79','NM16','FM86','FM95A','FE10','MP82'];
for(const train of trains)for(const car of['cabina','intermedio']){
 const j=glb(`${train}_${car}.glb.gz`);
 const nodes=j.nodes.filter(n=>n.extras?.familia_visual==='detalle353');
 assert.equal(nodes.length,train==='MP82'?3:4,`${train} ${car}: detail meshes`);
 for(const n of nodes)for(const p of j.meshes[n.mesh].primitives){
  const a=j.accessors[p.attributes.POSITION],[x0,y0,z0]=a.min,[x1,y1,z1]=a.max;
  assert(y0>=1.15&&y1<=3.45,`${train} ${car} ${n.name}: height ${y0}..${y1}`);
  assert(Math.max(Math.abs(z0),Math.abs(z1))<=1.36&&Math.max(Math.abs(z0),Math.abs(z1))>=1.25,`${train} ${car} ${n.name}: width ${z0}..${z1}`);
  assert(x0>=-8.3&&x1<=8.3,`${train} ${car} ${n.name}: length ${x0}..${x1}`);
 }
}
console.log(`355 PASS side details on ${trains.length} trains, both cars each`);
