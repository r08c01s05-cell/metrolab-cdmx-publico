# NE-92 en el patio y el taller (revisión 321)

El NE-92 es el último tren de la Línea 3 que faltaba junto al NM-79 y el NM-83A. Ahora ocupa el sexto carril de la pantalla "Elige un tren" y se abre en el taller con despiece, interior y prácticas de mantenimiento, igual que los demás.

## De dónde sale

Según el STC y Wikipedia, la Línea 3 corre con NM-79, NM-83A y NE-92. El NM-73, el MP-68 y el NC-82 ya no circulan, así que el NE-92 es el único tren actual que faltaba.

El NE-92 lo construyó CAF entre 1992 y 1994. La ficha del STC da 17.18 m para el coche con cabina y 16.18 m para los intermedios, con 2.50 m de ancho y 3.60 m de alto. Son las mismas cotas del NM-79, por eso el modelo parte de sus coches.

Los archivos propios son `dist/models/NE92_cabina.glb.gz` y `dist/models/NE92_intermedio.glb.gz`. Se generan con `python3 scripts/build-ne92-taller321.py`, sin Blender. El script reutiliza las funciones de `scripts/build-nm83a-taller315.py` (ventanas, puertas, techo liso) y no modifica ni el NM-79 ni el NM-83A.

## Qué sale de las fotos

Se usaron cuatro fotografías de referencia (unidades 520 y 542, en vía y en andén). Las fotos no están en el repositorio.

- Carrocería naranja lisa, sin franja lateral. La franja heredada del NM-79 quedó del mismo naranja que el cuerpo.
- Techo gris oscuro, con material propio y normales suavizadas.
- Frente: parabrisas oscuro casi de lado a lado, placa de destino verde amarillenta con UNIVERSIDAD arriba, panel gris debajo con el número 542 y un faro rojo y uno blanco a cada lado, faldón naranja con rejilla y una bandera de México pequeña. No hay travesaño ni enganche saliente.
- Puerta de cabina gris, angosta y alta, con ventana angosta justo detrás del frente.
- Puertas de pasajeros grises con dos ventanas angostas, como se ven en las fotos.
- Ventanas casi cuadradas con marco oscuro y rejillas de ventilación debajo.
- Interior: asientos azules brillantes, piso verde, paredes y cielo gris claro, friso gris oscuro y luces fluorescentes.

Un punto donde las fuentes escritas y las fotos no coinciden: los textos hablan de piso azul y las fotos muestran piso verde. Se siguió la foto.

## Qué se agregó

- Un sexto carril en el patio con etiqueta verde olivo (Línea 3). El patio mide ahora 77 m de ancho y la cámara se aleja un poco más en pantallas verticales para que quepan los seis trenes. En un celular de 390 px el NE-92 queda al borde derecho, pero con el frente a la vista.
- `dist/nm83a-taller315.js`: el NE-92 usa el ajuste de asientos del NM-79, va sin cerraduras de testero y tiene su propio aviso al conducir o al observar la red.
- `dist/workshop-core.js`: entrada `NE92` en el catálogo, con la descripción y los límites del modelo.
- `dist/depot86.js`: carril nuevo y versión de activos `?v=321`. `dist/compressed-assets89.js` acepta los nombres nuevos.
- `dist/maintenance179.css`: la fila de etiquetas pasa a seis columnas, a tres por debajo de 1100 px y a dos por debajo de 760 px.
- Módulos con sufijo `?v=340` (`scripts/sync-runtime340.py`).

## Lo que todavía no hay

- Bogies, motores, equipo bajo caja y el testero trasero de la cabina son los del NM-79. No hay fotografías de los bajos ni de las uniones entre coches.
- El frente ya tiene forma (revisión 322), pero sus curvas y medidas salen de cuatro fotografías y son aproximadas, no de un plano de fabricante.
- Los asientos siguen siendo las carcasas individuales del NM-79, con arcos cromados añadidos. En la foto son cubetas dobles de plástico moldeado; no se rehicieron.
- El número 542 sale de una foto. No es un dato del STC.
- La Línea 3 no está en la red del simulador. "Conducir" y "Observar la red" muestran un aviso y dejan abierto el taller.
- La página de información de trenes y los selectores de fallos y de energía no incluyen el NE-92.

## Verificación

- `scripts/verificar_ne92_taller321.cjs`: seis etiquetas en el patio, piezas propias del NE-92 y ningún nombre de NM-83A, colores (techo gris, cuerpo naranja, asientos azules, piso verde), ventanas tintadas, despiece, coche intermedio sin cabina, avisos al conducir y observar, y cambio independiente entre NM-79, NM-83A y NE-92.
- `scripts/verificar_nm83a_taller315.cjs` y `scripts/verificar_exploracion195.cjs` se ajustaron a seis trenes (y siete cuadros en la lista de exploración).
- Todo se revisó con render por software (SwiftShader). No hay medición de GPU ni de cuadros por segundo, y el parecido con las fotos se juzgó en capturas de software. Los grises se ven algo más oscuros en el taller por la iluminación del entorno.

## Revisión 322: pintura, forma del frente y accesorios

Se pidió afinar los detalles, mejorar la pintura y los accesorios, y después dijo que el modelo se veía muy cuadrado. Se compararon los renders con las cuatro fotos y esto es lo que cambió en `scripts/build-ne92-taller321.py`.

Pintura
- Las paredes y la franja baja comparten un solo material de laca bermellón con una textura de moteado muy suave, brillo medio y capa transparente. Antes eran dos materiales distintos y se notaba una cuadrícula de paneles.
- Las normales de las paredes se aplanaron por cara. Las normales suavizadas del NM-79 hacían que cada panel grande tuviera un tono distinto.
- Una banda baja con suciedad leve entre las puertas y un rótulo lateral "M. 0542". El formato sale de una foto de la unidad 520 ("M. 0520"); el 542 viene de otra foto, no del STC.
- Juntas finas transversales en el techo, siguiendo su arco.

Forma del frente
- La placa plana se cambió por una piel paramétrica: en planta es una D con esquinas de 0.40 m de radio y la cara ligeramente abombada; de perfil el faldón se recoge hacia abajo, el parabrisas se inclina unos 7 grados y la visera se curva hasta el techo.
- El panel gris, los faros, el número, la bandera, la rejilla, el vidrio, el burlete, el limpiaparabrisas y la placa de destino siguen esa superficie, con filas que coinciden con las de la piel para que no se hundan en las curvas.
- El perfil usa interpolación monótona (PCHIP). Con Catmull-Rom, los puntos muy desiguales hacían rizos y bordes dentados en el panel gris.
- Se quitaron del NM-79 el travesaño delantero y los restos de goma que asomaban bajo el faldón y junto a los faros.

Accesorios
- Parabrisas con fondo oscuro, vidrio tintado translúcido, burlete negro y un limpiaparabrisas de brazo único.
- Alojamientos oscuros para los faros, con aro y lente blanco o rojo.
- Rejilla redonda con lamas a la izquierda y bandera de México al centro del faldón.
- Manija en la puerta de cabina y zócalo bajo ella.
- Interior: el cielo gris claro emite un poco de luz y lleva dos rejillas circulares de ventilador, como en las fotos.

Versiones: activos `?v=322` (`dist/depot86.js`), módulos `?v=341` (`scripts/sync-runtime341.py`). La descripción del taller (`NE92_DESCRIPTION`) menciona los detalles nuevos.

Verificación: `scripts/verificar_ne92_taller321.cjs` ahora comprueba las piezas nuevas, que la laca tenga textura, capa transparente y brillo, que paredes y banda baja compartan material, y que el vidrio del parabrisas sea translúcido. También pasan las pruebas de NM-83A, NM-02, exploración, apartados, giro, referencias, realismo, colaboración e imports. Todo se vio con render por software (SwiftShader): no hay medición de GPU ni de cuadros por segundo, y el parecido con las fotos se juzgó en capturas, no en pantalla real. Siguen fallando, igual que en `main`, `verificar_depot86.mjs`, `verificar_carga88.mjs` y `verificar_game86.mjs`.

## Revisión 323: interiores

Se comparó el interior con la única foto interior que hay (la misma de la revisión 321) y se ajustó lo que se veía distinto.

- Respaldos: se quitaron las barras rectas del NM-79 y se puso un arco cromado de media elipse sobre cada pareja de respaldos.
- Asientos: azul más intenso, más cercano al plástico brillante de la foto.
- Piso: verde más claro, con dos rayas amarillas gastadas junto al pasillo y un desgaste suave al centro (calcomanía propia `Marcas del piso NE92`, un cuarto de centímetro sobre el piso).
- Luces: los difusores del cielo pasan de blanco frío a amarillo cálido, como los tubos fluorescentes de la foto.
- Postes y barras: acero inoxidable claro. El material de origen se veía casi negro en el visor, así que se reasignó a `Tubo lustroso de pasillo NE92`. El nombre no lleva "Pasamanos" ni "acero" a propósito: el visor reclasifica por nombre y los volvía a oscurecer.
- Cielo: las tres rejillas circulares de ventilador quedan justo bajo el friso, con lamas y emisión propia. El friso y las cajas del difusor (antes marrón o negro casi puro) pasan a gris oscuro mate con un poco de emisión, porque en el taller la cara inferior quedaba sin luz.

Límites. Los asientos no son cubetas dobles. Los arcos y los postes son aproximados y salen de una sola foto. Las tiras con el mapa de la línea sobre las ventanas no se hicieron: no hay foto legible de ese rótulo y no se quiso inventar el contenido. Las franjas naranjas de los marcos de puerta se dejaron como estaban.

Versiones: activos `?v=323` (`dist/depot86.js`), módulos `?v=342` (`scripts/sync-runtime342.py`).

Verificación: `scripts/verificar_ne92_taller321.cjs` comprueba ahora las piezas `Arcos cromados de respaldo NE92`, `Marcas del piso NE92` y `Rejillas circulares de ventilacion NE92`, que no queden las barras del NM-79, y los materiales de arco, tubo, marcas, rejilla y caja. También pasan NM-83A, NM-02, exploración, apartados, giro, referencias, realismo, colaboración, integración e imports. Todo con render por software (SwiftShader), sin medición de GPU ni de cuadros por segundo. Siguen fallando, igual que en `main`, `verificar_depot86.mjs`, `verificar_carga88.mjs` y `verificar_game86.mjs`.

## Revisión 324: piso y rejillas del cielo

- Piso: la calcomanía `Marcas del piso NE92` ahora cubre todo el ancho del piso (no solo el pasillo) con un moteado fino claro y oscuro, suciedad más marcada junto a las paredes y bajo los asientos, el desgaste claro del centro y las dos marcas amarillas. En la foto el piso verde no es liso. La textura es de 2368 x 380 px en paleta de 64 colores: en RGBA pleno cada GLB crecía 1.1 MB y con la paleta crece unos 0.15 MB.
- Cielo: dos rejillas rectangulares de lamas (`Rejillas rectangulares de ventilacion NE92`) entre las tres redondas. La foto muestra varias a lo largo del techo; su número y posición exactos son aproximados.
- Despiece: se revisó con la vista explotada. Arcos, calcomanía del piso y rejillas se mueven con sus conjuntos.

Límites. El moteado y la suciedad imitan lo que se ve en una sola foto, no son mediciones. La paleta reducida deja las manchas de suciedad algo escalonadas de cerca. Sigue sin haber fotos de bogies, bajos, cabina del conductor ni testero trasero del NE-92; por eso esas partes siguen siendo las del NM-79 y no se tocaron. Una búsqueda de datos técnicos del NE-92 (CAF, 1994, tracción chopper, 750 V de corriente continua) tampoco dio medidas de bogies ni motores.

Versiones: activos `?v=324` (`dist/depot86.js`), módulos `?v=343` (`scripts/sync-runtime343.py`).

Verificación: `scripts/verificar_ne92_taller321.cjs` comprueba además la pieza y el material de las rejillas rectangulares y que la calcomanía del piso mida al menos 2000 x 300 px. Mismas pruebas de regresión que en la revisión 323. Render por software (SwiftShader), sin GPU ni cuadros por segundo.

## Revisión 325: cabina del conductor

Referencia nueva: una foto de la cabina del NE-92 (pupitre curvo gris azulado con palancas, tablero y paredes azules, puerta lateral azul con ventanilla, asiento gris) y otra del frente de la unidad 44 con el enganche a la vista. Hasta aquí la cabina era el pupitre recto, simétrico y negro del NM-79.

- Se quitan unas 100 piezas del pupitre del NM-79 (cubierta, faldón, tres relojes con marcas y agujas, pulsadores, palancas, radio, tapas).
- Pupitre nuevo (`Pupitre curvo y tablero NE92`, familia `cab`): cubierta inclinada con borde trasero curvo y alas que abrazan al conductor, faldón gris azulado y moldura negra. La cubierta lleva una textura dibujada con teclado, luces testigo, pantalla verde, llave, interruptores, botones y soporte del micrófono. Dos palancas sobre bases grises: la de la izquierda con asa en T y la de la derecha con perilla.
- Tablero azul de pared a pared con dos relojes grandes y uno chico, matriz de luces testigo, rótulos y una pantalla blanca. Es una textura de 1170 x 260 px.
- Paredes del frente de la cabina y panel superior en azul cobalto (`Pared azul de cabina NE92`). Asiento del operador en gris (`Asiento operador gris NE92`).
- El fondo oscuro del parabrisas pasa a una sola cara: desde afuera sigue opaco y desde la cabina ya no se ve un rectángulo negro, sino el vidrio tintado con la luz de afuera, como en la foto.

Límites. La disposición del pupitre es una interpretación de una sola foto: el conductor queda al centro, con el pupitre simétrico, y los relojes, rótulos y luces no tienen los textos ni la distribución reales. El enganche del frente de la unidad 44 no se modeló: las fotos del NE-92 con la que se hizo el frente muestran la fascia naranja cerrada con rejilla y bandera, y no hay forma de saber si son dos estados de la misma unidad. Los bajos y bogies siguen sin fotos.

Versiones: activos `?v=325` (`dist/depot86.js`), módulos `?v=344` (`scripts/sync-runtime344.py`). El GLB de la cabina crece unos 0.1 MB.

Verificación: `scripts/verificar_ne92_taller321.cjs` comprueba que exista el pupitre nuevo, que no quede ninguna pieza del pupitre del NM-79, los materiales de cabina y que las paredes sean azules. Mismas regresiones que en la revisión 324. Render por software (SwiftShader), sin GPU ni cuadros por segundo.

## Revisión 326: detalles de la cabina

Se vuelve a comparar con la misma foto de la cabina (paredes y puerta azules con ventana de esquinas redondeadas, asiento gris perforado, piso oscuro acanalado) y se cierran tres diferencias que quedaban.

- Forro azul de la puerta de cabina (`Forro azul de puerta de cabina NE92`, uno por lado, en las familias `wallPos` y `wallNeg`, así que sigue a la pared en el despiece). Cubre el interior de la puerta y la pared hasta el coche de pasajeros, con la ventana en forma de arco de esquinas redondeadas y un aro claro. La hoja original no se toca: el forro va 6 mm delante, por dentro.
- Hule acanalado (`interior__Alfombra acanalada de cabina NE92`): crestas gris oscuro y canales casi negros, con costillas a lo largo del tren cada 25 mm. Cubre la cabina entre las paredes y una franja alrededor del pupitre y la butaca. La textura de 32 x 32 px se repite cada 10 cm.
- Tapizado perforado (`cab__Tapizado perforado del operador NE92`): textura de 256 x 256 px con perforaciones finas y un filete oscuro, sobre el cojín y el frente del respaldo.

Aviso para quien edite el piso: `interior-clearance174.js` mide el piso con cualquier malla cuyo nombre contenga `interior__Piso`. El primer intento llamó así al hule y el patio dejó de preparar el tren (el ajuste de asientos pasó del límite de 4 cm). Por eso el nodo se llama `Alfombra` y la prueba verifica que solo el piso original responda a ese nombre.

Límites. Sigue siendo una sola foto de referencia. El forro azul llega hasta donde empieza el coche de pasajeros; no hay foto de dónde terminaba en el tren real. No se agregó el asiento plegable de la pared (se ve en la foto, pero no hay datos de su posición). El frente de la unidad 44, los bogies y el testero trasero siguen igual que en la revisión 325. Render por software (SwiftShader), sin GPU ni cuadros por segundo.

Versiones: activos `?v=326` (`dist/depot86.js`), módulos `?v=345` (`scripts/sync-runtime345.py`).

## Revisión 335: frente continuo

La cabina del NE-92 se reconstruyó con `scripts/build-frentes-nm73-ne92-335.py` (ver `docs/mp68-taller332.md`, sección Revisión 335): la parte alta del frente sigue la corona del techo, la cuña llega hasta arriba, se quitan los paneles interiores y los tubos que asomaban; además se hunden los extremos del panel frontal gris para que no sobresalgan en la esquina.
