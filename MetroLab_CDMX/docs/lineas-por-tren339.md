# Líneas por tren (revisión 339)

El título de cada tren muestra todas las líneas en que circula. Antes solo mostraba una. Con el cambio, el patio y el taller escriben "Líneas 4 y 6" cuando el tren sirve a dos.

| Tren | Título |
|---|---|
| NM-22 | Línea 1 |
| NM-79 | Línea 8 |
| MP-82 | Línea 8 |
| NM-02 | Líneas 2 y 7 |
| NM-83A | Línea 3 |
| NE-92 | Línea 3 |
| NM-73 | Líneas 4 y 6 |
| MP-68 | Líneas 5 y B |

Los dobles salen de la lista de composiciones del artículo "Material rodante del Metro de la Ciudad de México" de Wikipedia: MP-68 en 5 y B, NM-73 en 4 y 6, NM-02 en 2 y 7. Esa lista usa fichas técnicas de 2013 y el propio artículo advierte que la asignación pudo cambiar; otras páginas dan combinaciones distintas (por ejemplo, el NM-73 también aparece en la Línea 5 y el NM-79 en la Línea 6). Los trenes con más de dos líneas en esa fuente (NM-79, NM-83) y los demás conservan la línea con que ya estaban. No es un inventario operativo actual del STC.

Dónde vive el dato: `TRAIN_LINES315` y `lineLabel315` en `dist/nm83a-taller315.js`. `dist/workshop-core.js` arma de ahí la etiqueta del taller y `dist/depot86.js` la lista `lines` de cada bahía. Para cambiar una asignación basta editar `TRAIN_LINES315`. La línea principal (`line`) no cambia y sigue decidiendo el color del borde. En el patio, la línea y "Seleccionar" van en dos renglones para que quepan "Líneas 4 y 6" o "Líneas 5 y B" (`dist/maintenance179.css`).

Los avisos al conducir u observar la red del NM-73 y del MP-68 ahora nombran las dos líneas ("Las Líneas 4 y 6 todavía no están en la red del simulador…").

Prueba: `scripts/verificar_lineas339.mjs`, más las comprobaciones de etiqueta en `verificar_nm73_taller327.cjs`, `verificar_mp68_taller332.cjs` y `verificar_nm02_taller314.cjs`.

## Línea 6

Según Wikipedia, la Línea 6 corre con NM-73 y NM-79, que ya están en el simulador; el NM-73 ya muestra "Líneas 4 y 6". La lista de composiciones también da el NC-82 en las Líneas 6 y 9. Se modeló en la revisión 343 con una sola foto del compendio técnico (`docs/nc82-taller343.md`) y el título muestra "Líneas 6 y 9".

## Línea A

La lista de composiciones da a la Línea A los FM-86, FM-95A y FE-07, trenes férreos de ruedas de acero con pantógrafo. El FE-07 se modeló en la revisión 345 con una sola foto del compendio técnico (`docs/fe07-taller345.md`); su título muestra "Línea A". El FM-86 se modeló en la revisión 347 con una foto del compendio y fotos públicas que mandó el usuario (`docs/fm86-taller347.md`); su título también muestra "Línea A". El FM-95A se modeló en la revisión 349 con la foto del frente del compendio y fotos públicas que mandó el usuario (`docs/fm95a-taller349.md`) y también muestra "Línea A". Con eso los tres trenes de la Línea A están en el taller.

El FE-10 (Línea 12) se modeló en la revisión 350 con fotos públicas que mandó el usuario (`docs/fe10-taller350.md`); su título muestra "Línea 12". Solo se abre en el taller.

## Línea 7 y trenes que faltan (revisión 340, solo documentación)

La Línea 7 (El Rosario a Barranca del Muerto) corre, según la página de la línea en Wikipedia en inglés, con NM-73BR, NM-79, NM-83A y NM-02. La lista de composiciones en español da lo mismo con otros nombres (NM-73, NM-79, NM-83 y NM-02). Los cuatro ya están en el simulador, así que la Línea 7 no necesita un tren nuevo. El NM-02 ya muestra "Líneas 2 y 7". El NM-73, el NM-79 y el NM-83A circulan en más de dos líneas en esas fuentes y conservan su título.

El NM-16 (que no estaba en el simulador hasta la revisión 341) está relacionado con la Línea 7: apodado "toro", construido por CAF y en servicio en la Línea 1 desde 2019. Según Excélsior (16 de diciembre de 2026), el STC planea pasar 10 de esos trenes a la Línea 7; sigue siendo un plan, sin fecha.

Modelos de la lista de composiciones que siguen fuera del simulador:

| Modelo | Líneas según la lista | Nota |
|---|---|---|
| FM-86, FM-95A | A | Trenes férreos |

Para modelar cualquiera de ellos hacen falta fotografías de referencia (frente, costado, interior y cabina); no se inventa un tren sin ellas.
