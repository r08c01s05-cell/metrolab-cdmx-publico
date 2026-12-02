import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import * as THREE from 'three';
import {neutralStationSigns292, stationIdFromModel292} from '../dist/senales-estacion292.js';
import {L1_SR261, srLabel292} from '../dist/sr-real261.js';
import {improveLabels174} from '../dist/label-quality174.js';

const labels = [];
globalThis.document = {createElement() {
 return {width: 0, height: 0, getContext: () => ({
  fillRect() {},
  fillText(text) { labels.push(text); }
 })};
}};
const root = new THREE.Group();
function fixture(name, texto_original, z, reviewed = false) {
 const mesh = new THREE.Mesh(new THREE.BoxGeometry(2, .3, .02));
 mesh.name = name;
 mesh.position.set(0, 2.5, z);
 mesh.userData = {texto_original, cartel_despejado_revision: reviewed ? 24 : undefined};
 root.add(mesh);
 return mesh;
}
fixture('Rotulo_DOCTORES', 'DOCTORES', -7.5, true);
fixture('Rotulo_DOCTORES_2', 'DOCTORES', 7.5, true);
fixture('Rotulo_GARIBALDI', 'GARIBALDI', 7.5);
fixture('Rotulo_CONSTITUCIÓN1917', 'CONSTITUCIÓN 1917', -7.5);
const exit = fixture('Rotulo_SALIDA', '← SALIDA', 7.5, true);
const line = fixture('Rotulo_LÍNEA8', 'LÍNEA 8', 7.5, true);
fixture('Pictograma_de_estacion57', undefined, 7.5);
fixture('Cartel_mapa_aportado', undefined, 7.5);
assert.equal(stationIdFromModel292('models/andenes/L8/L8_05_Doctores.glb.gz'), 'L8-05');
neutralStationSigns292(root, 'L8-05');
assert.deepEqual(labels, ['05', 'HACIA 01', 'HACIA 19']);
assert(root.children.includes(exit) && root.children.includes(line));
const signs = root.getObjectsByProperty('name', 'Número de estación');
assert.equal(signs.length, 4);
assert.equal(signs[0].rotation.y, 0);
assert.equal(signs[1].rotation.y, Math.PI);
neutralStationSigns292(root, 'L8-05');
assert.equal(root.children.length, 6, 'La señalización se aplica una vez por modelo');
assert.equal(new Set(L1_SR261.map(sr => srLabel292(sr.name))).size, L1_SR261.length);

const exterior = new THREE.Group();
const body = new THREE.Mesh(new THREE.BoxGeometry(), new THREE.MeshStandardMaterial());
const inscription = body.clone();
inscription.name = 'exterior__Bandera_blanco';
exterior.add(body, inscription);
improveLabels174(exterior);
assert.deepEqual(exterior.children, [body], 'La inscripción se retira sin modificar la carrocería');

const data = JSON.parse(readFileSync('dist/datos.json', 'utf8'));
const manifest = JSON.parse(readFileSync('dist/audio/estaciones292/manifest.json', 'utf8'));
assert.equal(Object.keys(manifest.stations).length, data.estaciones.length);
for (const station of data.estaciones) {
 const clip = manifest.stations[station.id];
 assert.equal(clip.url, `audio/estaciones292/${station.id.slice(-2)}.wav`);
 assert(clip.end > 1 && clip.end < 6);
 const wav = readFileSync('dist/' + clip.url);
 assert.equal(wav.toString('ascii', 0, 4), 'RIFF');
 assert.equal(wav.toString('ascii', 8, 12), 'WAVE');
}
console.log('292 PASS: carteles numéricos en las dos caras, señales de salida conservadas, S.R. numeradas y 39 avisos locales.');
