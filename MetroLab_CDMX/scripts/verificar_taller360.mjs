// Static check of revision 360: window reflection opacity in the 20 NM-83A-body cars, and the workshop catenary module wiring.
import {readFileSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import assert from 'node:assert/strict';
const root=new URL('../dist/models/',import.meta.url);
function glb(name){const raw=gunzipSync(readFileSync(new URL(name,root)));const len=raw.readUInt32LE(12);return JSON.parse(raw.subarray(20,20+len).toString('utf8'));}
const trains=['NM83A','NE92','NM73','MP68','NM16','NC82','FE07','FM86','FM95A','FE10'];
let cars=0;
for(const t of trains)for(const c of['cabina','intermedio']){
 const j=glb(`${t}_${c}.glb.gz`);
 const used=new Set();
 for(const n of j.nodes)if(n.extras?.familia_visual_extra==='reflejo357'&&n.mesh!==undefined)for(const p of j.meshes[n.mesh].primitives)used.add(p.material);
 assert(used.size>=1,`${t} ${c}: reflection materials in use`);
 for(const m of used)assert.equal(j.materials[m].pbrMetallicRoughness.baseColorFactor[3],0.28,`${t} ${c}: reflection opacity`);
 cars++;
}
const src=new URL('../dist/',import.meta.url);
const ws=readFileSync(new URL('workshop.js',src),'utf8'),mod=readFileSync(new URL('catenaria-taller360.js',src),'utf8');
assert(/mountCatenary360\(viewer,gltf\.scene,model\)/.test(ws),'workshop mounts the catenary after setModel');
assert(/followCatenary360\(this,/.test(ws),'workshop follows the root each frame');
assert(/removeCatenary360\(this\)/.test(ws),'workshop removes it when the model is cleared');
for(const id of['FE07','FM86','FM95A','FE10'])assert(mod.includes(`${id}:`),`catenary only for ${id}`);
assert(!/NM83A:|NM22:|MP82:/.test(mod),'no catenary for trains without a pantograph');
console.log(`360 PASS reflection opacity on ${cars} cars, workshop catenary wiring`);
