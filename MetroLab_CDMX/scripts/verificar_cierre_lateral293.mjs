import './node-textures40.mjs';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import * as THREE from 'three';
import {GLTFLoader} from '../dist/vendor/GLTFLoader.js';
import {closeSidePanel293} from '../dist/cierre-lateral293.js';
import {batchTrainStatics} from '../dist/metro-render.js';

function ray(x, y, side) {
 return new THREE.Raycaster(
  new THREE.Vector3(x, y, side * 2),
  new THREE.Vector3(0, 0, -side),
  0, 1
 );
}

for (const train of ['NM79', 'NM22']) {
 for (const unit of ['cabina', 'intermedio']) {
  const id = train + '_' + unit;
  const raw = gunzipSync(readFileSync(`dist/models/${id}.glb.gz`));
  const {scene} = await new GLTFLoader().parseAsync(
   raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.byteLength), ''
  );
  scene.updateMatrixWorld(true);
  const doors = [];
  scene.traverse(object => {
   if (!object.isMesh && /^Puerta_S-?1_\d+_Hoja_-?1$/.test(object.name)) doors.push(object);
  });
  assert(doors.length > 0, id + ' conserva puertas articuladas');
  const doorTransforms = doors.map(door => door.matrixWorld.clone());
  closeSidePanel293(scene, id);
  closeSidePanel293(scene, id);
  scene.updateMatrixWorld(true);
  const panels = scene.children.filter(object => object.name.startsWith('Cierre_lateral293_'));
  assert.equal(panels.length, 6, id);
  assert(doors.every((door, i) => door.matrixWorld.equals(doorTransforms[i])));
  for (const side of [-1, 1]) {
   for (const [x, y, material] of [
    [-7.43, 1.4, 'Franja'],
    [-7.43, 1.9, 'Pintura'],
    [-7.70, 2.7, 'Pintura'],
    [-7.16, 2.7, 'Pintura'],
    [-7.43, 3.10, 'Pintura'],
   ]) {
    const hits = ray(x, y, side).intersectObjects(panels);
    assert(hits.some(hit => hit.object.name.includes(material)), `${id}: chapa en ${x}, ${y}, costado ${side}`);
    assert(hits.some(hit => hit.object.name.includes('Panel_interior')), id + ': revestimiento interior');
   }
   assert.equal(ray(-7.43, 2.7, side).intersectObjects(panels).length, 0, id + ': ventana libre');
   assert(ray(-7.43, 2.7, side).intersectObject(scene, true).some(hit => /Cristal/.test(hit.object.name)),
    id + ': conserva el cristal');
   assert.equal(ray(-6.7, 1.85, side).intersectObjects(panels).length, 0, id + ': acceso libre');
  }
  if (id === 'NM79_intermedio') {
   const exterior = panels.find(panel => panel.name.includes('Pintura') && panel.userData.familia_visual === 'wallNeg');
   const material = exterior.material;
   batchTrainStatics(scene);
   scene.updateMatrixWorld(true);
   const merged = ray(-7.43, 1.9, 1).intersectObject(scene, true);
   assert(merged.some(hit => hit.object.name.startsWith('wall') && hit.object.material === material),
    'El cierre persiste tras agrupar la geometría en la vista de red');
  }
 }
}
console.log('293 PASS: cierre de ambos costados en cabecera e intermedio del NM-79 y NM-22, cristal y puertas intactos.');
