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

Según Wikipedia, la Línea 6 corre con NM-73 y NM-79, que ya están en el simulador; el NM-73 ya muestra "Líneas 4 y 6". La lista de composiciones también da el NC-82 en las Líneas 6 y 9. No se modeló: no hay fotografías ni referencias suyas en el proyecto, y no se inventa un tren sin ellas. Queda pendiente como noveno tren cuando haya imágenes de frente, costado, interior y cabina.
