// NM-02 (Línea 2) en el patio y en el taller.
// Reúne lo que cambia por modelo para no repartirlo en workshop.js: el extremo de la cabina,
// los conjuntos que el modelo no incluye, los textos propios y la ruta de la vista explotada.
export const NM02_ID='NM02';
// En NM-22 y NM-79 la cabina cae en -X; en MP-82 y NM-02, en +X.
export const CAB_PLUS_X=new Set(['MP82','NM02']);
// El modelo del NM-02 no trae motores, captadores ni cofre de tracción, y no tiene cerraduras de la Línea 8.
export const NM02_EMPTY_PARTS=['powerPack','collectors','locks','motors'];
export const NM02_EMPTY_NOTE='El modelo del NM-02 todavía no incluye este conjunto.';
export const NM02_DESCRIPTION='Línea 2 · Cuatro Caminos — Tasqueña. Modelo visual con el despiece propio de 22 o 23 piezas, interpretado a partir de fotografías. No es plano de fabricante; motores y captadores aún no están modelados.';
const NM02_PARTS={
 body:{function:'Paredes laterales de dos capas (librea por fuera, panel marfil por dentro y pantalla de aviso sobre cada puerta), rejillas de ventilación bajas y altas, ventanas con marco y alféizar, umbrales y fuelles de los extremos.',maintenance:'Práctica de observación de paneles, ventanas y uniones. No representa ensayos estructurales.'},
 doors:{function:'Hojas deslizantes con su ventana, cada una como pieza propia, y marcos de puerta con jambas, dintel, juntas y caja de la guía.',maintenance:'Se pueden separar hojas y marcos en el despiece. No se reproduce el mecanismo interno de la puerta.'},
 interior:{function:'Cielo interior con lámparas, paneles naranjas de ventilación y altavoces junto a cada puerta; pasamanos y postes; bancas de acero pulido con tina y respaldo naranjas; piso claro con calcomanías circulares y línea amarilla en cada puerta.',maintenance:'Selecciona cada conjunto para estudiarlo por separado. Las comprobaciones de funcionamiento son simuladas.'},
 roof:{function:'Prisma del techo con sus dos nervaduras de canaleta. No se modelan equipos sobre el techo.',maintenance:'Solo observación de la cubierta; el cielo interior con sus paneles de ventilación está en Interior y mobiliario.'},
 mechanics:{function:'Bastidor bajo el piso, equipo bajo caja ilustrativo (cajas con lamas, tanques, tuberías y cables) y dos bogies de rodadura neumática, uno a cada lado del centro del coche.',maintenance:'Geometría ilustrativa a partir de fotografías; no es un despiece de fabricante.'},
 cab:{function:'Cabina del conductor (revestimiento, mampara, tablero con pantallas, botoneras y controlador, butaca, extintor y botiquín) y la nariz con el frente de cabina.',maintenance:'Solo observación. Los mandos del simulador son didácticos y el NM-02 aún no tiene cabina de conducción activa.'}
};
export function partInfo314(model,key,base){
 if(model!=='NM02')return base;
 if(NM02_EMPTY_PARTS.includes(key))return{...base,function:NM02_EMPTY_NOTE,maintenance:'Sin geometría en este modelo.'};
 return NM02_PARTS[key]?{...base,...NM02_PARTS[key]}:base;
}
export function carScope314(model,fallback){
 return model==='NM02'?'NM-02: composición de referencia Mc + R + M + M + PR + M + M + R + Mc. Los carros 1 y 9 son Mc (cabecera); los intermedios usan el coche M, y el equipo bajo caja de R y PR se muestra con esa misma geometría ilustrativa.':fallback;
}
export function carEquipment314(model,fallback){
 return model==='NM02'?'Caja apoyada sobre dos bogies de rodadura neumática. El modelo no incluye motores de tracción ni cofre.':fallback;
}
// Ruta de la vista explotada: el modelo trae el desplazamiento de cada pieza (metros, ejes del GLB).
export function pieceRoute314(userData){
 const o=userData?.despiece172;
 if(!Array.isArray(o)||o.length!==3)return null;
 return'pieza|'+(userData.pieza172||'pieza')+'|'+o.map(v=>Number(v).toFixed(4)).join('|');
}
