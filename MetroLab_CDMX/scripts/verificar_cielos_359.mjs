// Static check of revision 359: the interior ceiling of NM-22, NM-02 and MP-82 has its own emissive material, and the walls keep theirs.
// Reads the GLB files; needs no browser.
import {readFileSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import assert from 'node:assert/strict';
const root=new URL('../dist/models/',import.meta.url);
function glb(name){const raw=gunzipSync(readFileSync(new URL(name,root)));const len=raw.readUInt32LE(12);return JSON.parse(raw.subarray(20,20+len).toString('utf8'));}
const cielos={
 NM22:['roof__Panel interior marfil','Panel interior marfil cielo NM22 359'],
 NM02:['Cielo interior · Panel interior marfil','Panel interior marfil cielo NM02 359'],
 MP82:['Cielo interior claro39','Panel cielo marfil cielo MP82 359']
};
let n=0;
for(const [train,[node,mat]] of Object.entries(cielos))for(const car of ['cabina','intermedio']){
 const j=glb(`${train}_${car}.glb.gz`);
 const ceil=j.nodes.find(x=>x.name===node&&x.mesh!==undefined);
 assert(ceil,`${train} ${car}: ceiling node`);
 for(const p of j.meshes[ceil.mesh].primitives){
  const m=j.materials[p.material];
  assert.equal(m.name,mat,`${train} ${car}: ceiling material`);
  assert.deepEqual(m.emissiveFactor,[0.30,0.31,0.29],`${train} ${car}: ceiling emissive`);
 }
 // Other nodes must not share the ceiling material (walls keep the original one).
 for(const x of j.nodes)if(x!==ceil&&x.mesh!==undefined)for(const p of j.meshes[x.mesh].primitives)
  assert.notEqual(j.materials[p.material].name,mat,`${train} ${car}: ${x.name} must not use the ceiling material`);
 n++;
}
console.log(`359 PASS ceiling material on ${n} cars`);
