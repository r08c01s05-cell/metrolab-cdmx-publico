# NM-83A: detalles finos de costado (revisión 353)

Primer tren del pulido de geometría. `scripts/build-detalles-nm83a-353.py` lee los GLB `NM83A_cabina` y `NM83A_intermedio`, quita los detalles que puso antes (familia `detalle353`) y agrega en los dos costados:

- Viseras de acero sobre cada puerta (cubierta del riel y gotero).
- Umbrales de acero en el piso de cada puerta.
- Cantos de goma negra en el cierre de las dos hojas de cada puerta.
- Canaleta de lluvia a lo largo del techo, en gris carbón.

Las cotas salen de las cajas reales del modelo: puertas centradas en x = -5.8, -1.8, 2.2 y 6.2, costado a |y| = 1.26, caja de 1.2 a 3.43 m. No hay plano de fabricante; son formas genéricas de material rodante de acero inoxidable, aproximadas.

Pruebas: `scripts/verificar_detalles_nm83a_353.mjs` (estática, lee los GLB) y `scripts/verificar_nm83a_taller315.cjs` (navegador). El GLB pasa a `?v=353` en `dist/depot86.js`.

Límites: se comprobó con render por software. No hay fotos nuevas del NM-83A que respalden estos detalles uno por uno, así que pueden diferir de la unidad real. Sin cambios en el interior ni en el frente.
