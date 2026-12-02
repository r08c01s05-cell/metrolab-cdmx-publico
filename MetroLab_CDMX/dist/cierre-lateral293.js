import * as THREE from 'three';
import {mergeGeometries} from './vendor/BufferGeometryUtils.js';

// Medidas locales del recorte presente en ambos GLB del NM-79 y del NM-22.
// Los bordes entran un poco en la chapa y en la junta original de la ventana.
const cutout = {left: -7.775, right: -7.085, top: 3.162};
const window = {left: -7.648, right: -7.207, bottom: 2.395, top: 3.049};

function windowSurround(bottom) {
 return [
  [cutout.left, cutout.right, bottom, window.bottom],
  [cutout.left, window.left, window.bottom, window.top],
  [window.right, cutout.right, window.bottom, window.top],
  [cutout.left, cutout.right, window.top, cutout.top],
 ];
}

function addPanel(root, inverse, reference, rectangles) {
 if (!reference.geometry.boundingBox) reference.geometry.computeBoundingBox();
 const local = inverse.clone().multiply(reference.matrixWorld);
 const box = reference.geometry.boundingBox.clone().applyMatrix4(local);
 const center = (box.min.z + box.max.z) / 2;
 const z = center - Math.sign(center) * .001;
 const depth = box.max.z - box.min.z;
 const pieces = rectangles.map(([left, right, bottom, top]) =>
  new THREE.BoxGeometry(right - left, top - bottom, depth)
   .translate((left + right) / 2, (bottom + top) / 2, z)
 );
 const panel = new THREE.Mesh(mergeGeometries(pieces), reference.material);
 panel.name = 'Cierre_lateral293_' + reference.name;
 panel.userData.familia_visual = reference.userData.familia_visual;
 panel.castShadow = reference.castShadow;
 panel.receiveShadow = reference.receiveShadow;
 root.add(panel);
 pieces.forEach(piece => piece.dispose());
}

export function closeSidePanel293(root, modelId) {
 if (!/^NM(?:79|22)_(cabina|intermedio)$/.test(modelId) || root.userData.cierreLateral293) return;
 const sides = ['wallNeg', 'wallPos'].map(side => [
  root.getObjectByName(side + '__Pintura_naranja_exterior'),
  root.getObjectByName(side + '__Franja_verde_limón'),
  root.getObjectByName(side + '__Panel_interior_marfil'),
 ]);
 if (sides.some(side => side.some(mesh => !mesh?.isMesh))) return;

 root.updateMatrixWorld(true);
 const inverse = root.matrixWorld.clone().invert();
 for (const [paint, stripe, lining] of sides) {
  addPanel(root, inverse, paint, windowSurround(1.65));
  addPanel(root, inverse, stripe, [[cutout.left, cutout.right, 1.20, 1.65]]);
  addPanel(root, inverse, lining, windowSurround(1.20));
 }
 root.userData.cierreLateral293 = true;
}
