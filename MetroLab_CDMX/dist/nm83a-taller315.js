// NM-83A (Línea 3) en el patio y el taller.
// Tiene sus propios coches (models/NM83A_*.glb.gz, hechos por scripts/build-nm83a-taller315.py a partir del NM-79 y
// de fotografías de referencia). La distribución interior es la del NM-79 (misma familia Concarril), así que el ajuste
// de asientos de metro-render.js sigue usando la clave del NM-79.
export const NM83A_ID='NM83A';
// Modelo cuyo interior comparte el NM-83A (clave del ajuste de asientos).
export const ASSET_BASE315={NM83A:'NM79'};
// Trenes sin las cerraduras de testero (equipo observado en la Línea 8).
export const NO_LOCKS315=new Set(['NM22','NM83A']);
export const NM83A_DESCRIPTION='Línea 3 · Indios Verdes a Universidad. Exterior ajustado a cuatro fotografías (frente, pintura, puertas y franja); interior, bogies y equipo bajo caja son los del NM-79, sin las cerraduras de testero de la Línea 8. No es plano de fabricante.';

export function assetBase315(id){return ASSET_BASE315[id]||id;}

// Mensaje cuando el tren todavía no se puede conducir u observar en la red; cadena vacía si sí se puede.
export function entryBlock315(model,mode){
  if(model==='NM02'&&mode==='operator')return 'El NM-02 todavía no tiene cabina de conducción. Para conducir, elige NM-22, NM-79 o MP-82.';
  if(model===NM83A_ID)return 'La Línea 3 todavía no está en la red del simulador, así que el NM-83A solo se puede revisar en el taller. Para conducir u observar la red, elige NM-22, NM-79, MP-82 o NM-02.';
  return '';
}
