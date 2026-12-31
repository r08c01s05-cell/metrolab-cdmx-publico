# NM-73 en el patio y el taller (revisión 327)

El NM-73 es el tren de la Línea 4 (Martín Carrera a Santa Anita). Ahora ocupa el séptimo carril de la pantalla "Elige un tren" y se abre en el taller con despiece, interior y prácticas de mantenimiento, igual que los demás.

## De dónde sale

El modelo se hizo con las fotografías que mandó el usuario: tres de la serie con cabina modernizada (unidades 580 y 581, 2026) y las de las unidades 143, 149 y 200 con la cabina clásica, más dos del interior (una de la cola de maniobras de Santa Anita). Las fotos no están en el repositorio. No se buscaron planos ni fichas técnicas: las medidas salen del modelo del NM-79 y de lo que se ve en las fotos.

Los archivos propios son `dist/models/NM73_cabina.glb.gz` y `dist/models/NM73_intermedio.glb.gz`. Se generan con `python3 scripts/build-nm73-taller327.py`, sin Blender. El script parte de los coches del NM-79 y reutiliza las funciones de `scripts/build-ne92-taller321.py` (que a su vez usa las de `scripts/build-nm83a-taller315.py`): ventanas, puertas, techo liso, laca, suciedad baja, arcos cromados y luminarias. No lee ni modifica el NM-79, el NM-83A ni el NE-92. Necesita numpy, Pillow y scipy.

## Qué sale de las fotos

- Carrocería naranja rojiza con laca brillante (más roja que la del NM-79) y dos franjas grises horizontales bajo las ventanas, una ancha y otra angosta, que se cortan en las puertas. Se quitó la banda verde limón.
- Techo gris claro.
- Ventanas con marco negro de hule, partidas en dos por un pilar del color de la carrocería, con la rejilla de ventilación debajo.
- Puertas de pasajeros gris oscuro con ventana angosta y puerta de cabina cerrada, también gris oscuro.
- Frente de la cabina modernizada: marco gris claro que envuelve el frente, parabrisas oscuro casi de lado a lado, pantalla de destino arriba (muestra "01", como en las fotos) con una cinta azul clara, panel oscuro con la placa blanca "581" y el rótulo "3-581", tira de luces redondas (rojas en los extremos, blancas hacia el centro, dos cuadradas al centro) y faldón naranja rojizo con un hueco oscuro delante del enganche. No se dibujó ningún logotipo.
- Interior: paredes y cielo crema, friso del cielo gris metálico, difusores amarillentos, asientos azul grisáceo con arcos cromados, piso gris verdoso y postes de acero claro.

## Qué se agregó

- Un séptimo carril en el patio con etiqueta turquesa (Línea 4). El patio mide 88 m de ancho, la cámara se aleja y la distancia máxima del control orbital sube de 120 a 175 para que quepan los siete trenes también en pantalla vertical. La niebla empieza más lejos (140 a 330).
- `dist/nm83a-taller315.js`: el NM-73 usa el ajuste de asientos del NM-79, va sin cerraduras de testero y tiene su propio aviso al conducir o al observar la red (la Línea 4 no está en la red del simulador).
- `dist/workshop-core.js`: entrada `NM73` en el catálogo, con la descripción y los límites del modelo.
- `dist/depot86.js`: carril nuevo y versión de activos `?v=327`. `dist/compressed-assets89.js` acepta los nombres nuevos.
- `dist/maintenance179.css`: la fila de etiquetas pasa a siete columnas (tres por debajo de 1100 px y dos por debajo de 760 px, como antes) y la Línea 4 tiene su color.
- Módulos con sufijo `?v=346` (`scripts/sync-runtime346.py`).

## Lo que todavía no hay

- Frente clásico: la cabina facetada de gris plateado con cuatro faros redondos, que traen las unidades 143, 149 y 200, no está modelada. Solo está la modernizada.
- Bogies, motores, equipo bajo caja, la cabina del conductor por dentro y el testero trasero son los del NM-79. No hay fotos de esas partes del NM-73.
- Los asientos siguen siendo las carcasas del NM-79 con color nuevo y arcos cromados. Las fotos muestran bancas longitudinales y pares transversales de fibra moldeada; no se rehicieron.
- Las ventanas son las del NM-79 partidas con un pilar, no ventanas altas y angostas de verdad. Las franjas y las cotas del frente son aproximadas, no de un plano de fabricante.
- La Línea 4 no está en la red del simulador: "Conducir" y "Observar la red" avisan y el taller sigue abierto.

## Pruebas

`scripts/verificar_nm73_taller327.cjs` (navegador, sin dibujar): siete trenes en el patio con el NM-73 y su línea, grupos de piezas, piezas y materiales propios, ningún nombre del NM-83A o del NE-92 en el modelo, despiece, coche intermedio sin cabina, aviso al conducir y al observar, y cambio entre modelos. Se ajustaron `verificar_ne92_taller321.cjs` y `verificar_exploracion195.cjs` a siete trenes. Todo se comprobó con render por software, sin GPU ni medición de cuadros por segundo.


## Revisión 328: detalles

Se revisó el modelo de cerca, pieza por pieza, contra las fotos y el despiece. Cambios en `scripts/build-nm73-taller327.py`:

- Los pilares que parten cada ventana pasan de 9 a 22 cm, con un filete negro de hule a cada lado, y se recortan a la altura del marco. Antes la cara interior del pilar se veía naranja desde dentro; ahora lleva una placa crema como las paredes.
- La ventana es un poco más ancha y más baja (1.10 x 1.04 m) antes de partirla.
- El marco del frente baja de gris casi blanco a gris muy claro, que es lo que muestran las fotos con luz de patio.
- El parabrisas se inclina unos 6° en lugar de 4° y hay una junta oscura entre el marco y el faldón naranja.
- La cinta de la parte alta del parabrisas es azul claro con degradado (más opaca arriba, translúcida abajo).
- La puerta de cabina lleva por dentro un forro azul con ventana de esquinas redondeadas, igual que en el NE-92. Sale de una sola foto (la cabina de la unidad 581); no se tomó como dato de las demás unidades.

Se mantienen los límites de la revisión 327. Módulos con sufijo `?v=347` (`scripts/sync-runtime347.py`), activos del NM-73 con `?v=328`. Comprobado con render por software, sin GPU ni medición de cuadros por segundo.

## Revisión 335: frente continuo

La cabina del NM-73 se reconstruyó con `scripts/build-frentes-nm73-ne92-335.py` (ver `docs/mp68-taller332.md`, sección Revisión 335): la parte alta del frente sigue la corona del techo, la cuña llega hasta arriba, se quitan los paneles interiores y los tubos que asomaban.

## Revisión 337: ventiladores del cielo

La foto de referencia muestra un recuadro amarillo con dos tornillos dentro de un marco crema, un plato circular con cuatro aros escalonados, malla romboidal negra al fondo, varillas radiales, una tapa central en forma de copa y hollín en la parte baja de los aros. El NM-73 tenía una imagen plana gris heredada del NE-92 que tapaba el difusor de la Línea 8. `scripts/build-ventiladores-338.py` (antes `build-ventiladores-nm73-337.py`) retira esa imagen, la caja gris y el difusor L8 de cada bahía y modela el ventilador en 3D con texturas ligeras (paleta reducida, unos 45 KB en total por coche). Las medidas son aproximadas: el recuadro mide 0.46 m, el aro exterior 0.32 m de diámetro y la tapa 0.08 m, tomando los tubos de aluminio de la foto como escala. Los otros trenes conservan su ventilación. Las imágenes se revisaron con render por software; no se verificó en GPU.

## Revisión 338: ventiladores negros en el NM-73 y en los demás trenes

El usuario aclaró que el ventilador es el mismo en todos los trenes y que solo cambia el color: negro en general y amarillo en la Línea 2. Por eso el NM-73 deja el amarillo de la 337 y queda en negro (recuadro gris muy oscuro, aros grises oscuros, malla de rombos y varillas del mismo tono, suciedad en gris claro). El mismo modelo se aplicó a NM22, NM79, MP82, NM83A, NE92 y MP68 en negro y al NM02 en amarillo, con `scripts/build-ventiladores-338.py`. En esos trenes reemplaza el difusor de cinco aros de la Línea 8, el registro marfil del NM-22 y los paneles naranjas del NM-02. Las medidas siguen siendo aproximadas. Las imágenes se revisaron con render por software; no se verificó en GPU.
