// Static check of the NM-83A side details (353): each car carries the four detail meshes, they sit on the body (|y| 1.17 to 1.35, z 1.15 to 3.45)
// and stay inside the car length. Reads the GLB files; needs no browser.
import {readFileSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import assert from 'node:assert/strict';
const root=new URL('../dist/models/',import.meta.url);
function glb(name){const raw=gunzipSync(readFileSync(new URL(name,root)));const len=raw.readUInt32LE(12);return JSON.parse(raw.subarray(20,20+len).toString('utf8'));}
for(const car of['cabina','intermedio']){
 const j=glb(`NM83A_${car}.glb.gz`);
 const nodes=j.nodes.filter(n=>n.extras?.familia_visual==='detalle353');
 assert.equal(nodes.length,4,car+': four detail meshes, one per group');
 const names=nodes.map(n=>n.name).sort();
 for(const w of['Canaleta del techo 353','Cantos de goma de puerta 353','Umbrales de puerta 353','Viseras de puerta 353'])assert(names.some(n=>n.includes(w)),car+': has '+w);
 for(const n of nodes){
  for(const p of j.meshes[n.mesh].primitives){
   const a=j.accessors[p.attributes.POSITION];   // GLB frame: x long, y up, z = -width
   const [x0,y0,z0]=a.min,[x1,y1,z1]=a.max;
   assert(y0>=1.15&&y1<=3.45,`${car} ${n.name}: height ${y0}..${y1}`);
   assert(Math.max(Math.abs(z0),Math.abs(z1))<=1.35&&Math.max(Math.abs(z0),Math.abs(z1))>=1.27,`${car} ${n.name}: width ${z0}..${z1}`);
   assert(x0>=-8.3&&x1<=8.3,`${car} ${n.name}: length ${x0}..${x1}`);
  }
 }
 console.log('353 PASS NM-83A '+car+' side details: '+names.length+' meshes on the body');
}
