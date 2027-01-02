// Static check of the widened side windows (revision 356): in the ten NM-83A-body trains each car and side has a 'Ventanas' node whose tinted glass
// covers three windows about 1.84 m wide between the doors, inside the 2.0 m hole of the body panel, at the right height. Reads the GLB files; needs no browser.
import {readFileSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import assert from 'node:assert/strict';
const root=new URL('../dist/models/',import.meta.url);
function glb(name){const raw=gunzipSync(readFileSync(new URL(name,root)));const len=raw.readUInt32LE(12);return JSON.parse(raw.subarray(20,20+len).toString('utf8'));}
const trains=['NM83A','NE92','NM73','MP68','NM16','NC82','FE07','FM86','FM95A','FE10'];
for(const train of trains)for(const car of['cabina','intermedio']){
 const j=glb(`${train}_${car}.glb.gz`);
 const nodes=j.nodes.filter(n=>/^wall(Pos|Neg)__Ventanas /.test(n.name||'')&&n.mesh!==undefined);
 assert.equal(nodes.length,2,`${train} ${car}: window nodes`);
 for(const n of nodes){
  const prims=j.meshes[n.mesh].primitives;
  assert.equal(prims.length,4,`${train} ${car} ${n.name}: fill, frame, reveal, glass`);
  const glass=prims[3],a=j.accessors[glass.attributes.POSITION],[x0,y0,z0]=a.min,[x1,y1,z1]=a.max;
  assert(Math.abs((x1-x0)-9.84)<0.02,`${train} ${car} ${n.name}: glass spans three windows ${x0}..${x1}`);
  assert(y0>=2.05&&y1<=3.2&&Math.abs((y1-y0)-1.09)<0.03,`${train} ${car} ${n.name}: glass height ${y0}..${y1}`);
  assert(Math.max(Math.abs(z0),Math.abs(z1))<1.24&&Math.min(Math.abs(z0),Math.abs(z1))>1.2,`${train} ${car} ${n.name}: glass depth ${z0}..${z1}`);
  // the window must stay clear of the door leaves (doors at x=-5.8,-1.8,2.2,6.2; opening 0.78): 3 windows centred at -3.8, 0.2, 4.2, half width 0.92
  assert(x0>=-4.8&&x1<=5.21,`${train} ${car} ${n.name}: glass clears the doors ${x0}..${x1}`);
 }
}
console.log(`356 PASS widened windows on ${trains.length} trains, both cars each`);
