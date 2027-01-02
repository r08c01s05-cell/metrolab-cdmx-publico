# Catenaria en el taller y reflejos de ventana (revisión 360)

## Catenaria en la vista del taller

Antes la catenaria solo estaba en el patio. Ahora el taller dibuja un tramo corto (24 m, dos postes) sobre el coche que lleva el pantógrafo: FE-07 e FE-10 en el coche intermedio, FM-86 y FM-95A en la cabecera. La Línea A lleva dos hilos de contacto y la 12 uno, igual que en el patio, con las mismas cifras aproximadas de `catenaria351.js` (ver `docs/catenaria351.md` para lo que sí tiene fuente y lo que no).

El tramo se mueve junto con el coche, así que al girar la vista el hilo sigue sobre el pantógrafo. Se oculta al despiezar, al aislar una pieza y en la vista del interior. Los demás trenes no la llevan.

Código: `dist/catenaria-taller360.js`, llamado desde `dist/workshop.js`.

## Reflejos de ventana

La opacidad de los reflejos de las ventanas de costado pasó de 0.18 a 0.28 en los 20 coches de los diez trenes con carrocería NM-83A (`scripts/build-reflejos-360.py`). Solo cambia ese valor.

## Verificación

`scripts/verificar_taller360.mjs` (estática) más render en el navegador con render por software (SwiftShader). No se comprobó con GPU real ni fluidez. GLB `?v=360`, módulos `?v=376`.
