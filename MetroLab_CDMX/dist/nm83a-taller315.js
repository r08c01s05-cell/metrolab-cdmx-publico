// NM-83A (Línea 3) en el patio y el taller.
// Tiene sus propios coches (models/NM83A_*.glb.gz, hechos por scripts/build-nm83a-taller315.py a partir del NM-79 y
// de fotografías de referencia). La distribución interior es la del NM-79 (misma familia Concarril), así que el ajuste
// de asientos de metro-render.js sigue usando la clave del NM-79.
export const NM83A_ID='NM83A';
// Modelo cuyo interior comparte el NM-83A (clave del ajuste de asientos).
export const ASSET_BASE315={NM83A:'NM79',NE92:'NM79',NM73:'NM79',MP68:'NM79'};
// Trenes sin las cerraduras de testero (equipo observado en la Línea 8).
export const NO_LOCKS315=new Set(['NM22','NM83A','NE92','NM73','MP68']);
export const NM83A_DESCRIPTION='Línea 3 · Indios Verdes a Universidad. Exterior ajustado a cuatro fotografías (frente, pintura, puertas y franja); interior, bogies y equipo bajo caja son los del NM-79, sin las cerraduras de testero de la Línea 8. No es plano de fabricante.';
export const NE92_DESCRIPTION='Línea 3 · Indios Verdes a Universidad. Exterior e interior hechos a partir de fotografías del NE-92: carrocería naranja con laca brillante y franja baja sucia, techo gris oscuro con juntas, frente redondeado con parabrisas inclinado, limpiaparabrisas, placa de destino, panel gris con faros y número 542, faldón con bandera y rejilla redonda, puertas grises con ventana angosta, asientos azules con arcos cromados, piso verde moteado con rayas amarillas gastadas, luces cálidas, rejillas de ventilación en el cielo y cabina azul con pupitre curvo, tablero de relojes y palancas, puerta de cabina forrada de azul con ventana redondeada, piso acanalado y asiento del operador perforado. Bogies, motores, equipo bajo caja y testero trasero siguen siendo los del NM-79 y están por revisar. Las medidas del frente son aproximadas. No es plano de fabricante.';

export const NM73_DESCRIPTION='Línea 4 · Martín Carrera a Santa Anita. Exterior e interior hechos a partir de fotografías del NM-73 con cabina modernizada (unidades 580 y 581): carrocería naranja rojiza con laca brillante, dos franjas grises bajo las ventanas, techo gris claro, pilares anchos con filete de hule que parten cada ventana, puertas grises oscuras con ventana angosta, frente casi plano con marco gris claro, parabrisas oscuro con pantalla de destino y cinta azul translúcida, panel oscuro con placa y número, luces redondas y faldón con hueco para el enganche, interior crema con friso gris metálico, forro azul en la puerta de cabina, asientos azul grisáceo con arcos cromados y piso gris verdoso. El frente clásico facetado de las unidades 143, 149 y 200 no está modelado. Bogies, motores, equipo bajo caja, cabina del conductor por dentro y testero trasero siguen siendo los del NM-79 y están por revisar. Las medidas son aproximadas. No es plano de fabricante.';
export const MP68_DESCRIPTION='Línea 5 · Politécnico a Pantitlán. Exterior e interior hechos a partir de fotografías del MP-68 (unidades 120, 069 y 098 y un interior de la Línea 6): carrocería naranja con laca brillante, techo gris claro, ventanas altas de esquinas redondeadas con marco plateado y rejillas de lamas arriba y abajo, puertas gris plateado con ventana alta y angosta, frente casi vertical con parabrisas grande en marco plateado, cuatro faros redondos en la franja baja del marco, pantalla de destino, placa blanca con el número 120 y faldón oscuro; interior azul grisáceo claro con asientos azul verdoso, respaldos crema, arcos cromados, postes de acero y piso azul grisáceo. No están modelados las variantes de pintura ni los letreros de las fotos. Bogies, motores, equipo bajo caja, cabina del conductor por dentro y testero trasero siguen siendo los del NM-79 y están por revisar. Las medidas son aproximadas. No es plano de fabricante.';

export function assetBase315(id){return ASSET_BASE315[id]||id;}

// Mensaje cuando el tren todavía no se puede conducir u observar en la red; cadena vacía si sí se puede.
export function entryBlock315(model,mode){
  if(model==='NM02'&&mode==='operator')return 'El NM-02 todavía no tiene cabina de conducción. Para conducir, elige NM-22, NM-79 o MP-82.';
  if(model===NM83A_ID||model==='NE92')return 'La Línea 3 todavía no está en la red del simulador, así que el '+(model==='NE92'?'NE-92':'NM-83A')+' solo se puede revisar en el taller. Para conducir u observar la red, elige NM-22, NM-79, MP-82 o NM-02.';
  if(model==='NM73')return 'La Línea 4 todavía no está en la red del simulador, así que el NM-73 solo se puede revisar en el taller. Para conducir u observar la red, elige NM-22, NM-79, MP-82 o NM-02.';
  if(model==='MP68')return 'La Línea 5 todavía no está en la red del simulador, así que el MP-68 solo se puede revisar en el taller. Para conducir u observar la red, elige NM-22, NM-79, MP-82 o NM-02.';
  return '';
}
