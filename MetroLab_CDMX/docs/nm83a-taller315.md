# NM-83A en el patio y el taller (revisión 315)

El tren de la Línea 3 aparece ahora como quinto carril en la pantalla "Elige un tren" y se puede abrir en el taller, con despiece, interior y prácticas de mantenimiento.

## Qué es este modelo

Es un modelo visual derivado del NM-79. Los dos trenes son de la misma familia Concarril y, según la ficha del STC, comparten el ancho de 2.50 m y la altura de 3.60 m, así que el NM-83A reutiliza los coches del NM-79 y se carga como un tren aparte, con sus propios materiales. Se puede afinar con fotografías sin tocar al NM-79.

No se vieron fotografías del NM-83A al construirlo. El frente y los detalles propios (placa de construcción, aviso sonoro, banderas en la parte trasera de la cabina, tonos del interior) quedan marcados como pendientes de verificar.

## Qué se agregó

- Un quinto carril en el patio con etiqueta verde olivo, Línea 3. El patio se amplió a la derecha y la cámara se aleja un poco en pantallas verticales para que quepan los cinco trenes.
- `dist/nm83a-taller315.js`: qué archivos de coche usa el NM-83A, qué se le quita al NM-79 (las cerraduras de testero, que son equipo de la Línea 8), el texto del catálogo y los avisos de "Conducir" y "Observar la red".
- `trainAsset` del patio lee los archivos del NM-79 pero guarda el NM-83A en su propia entrada, de modo que el taller y el mantenimiento reciben una copia independiente.
- El botón de cerraduras queda desactivado en el NM-83A, igual que en el NM-22.
- En el taller, el NM-02 y el NM-83A tienen ahora color propio de línea (azul y verde olivo) en la lista de modelos.
- Las prácticas de mantenimiento montan el NM-83A con la puerta 2 a 1.80 m del centro, como el NM-79.

## Lo que todavía no hay

- La Línea 3 no existe en la red del simulador. "Conducir" y "Observar la red" muestran un aviso y dejan abierto el taller.
- No hay fotografías ni plano del NM-83A. No se inventaron datos de la serie A ni de la B.
- La página de información de trenes y los selectores de las pruebas de fallos y de energía no incluyen el NM-83A.
- Las fuentes no coinciden en las líneas donde circula el NM-83 (el STC lo lista en 1, 3 y 7). Por ahora el simulador lo asigna solo a la Línea 3.

## Verificación

- `scripts/verificar_nm83a_taller315.cjs`: cinco etiquetas en el patio, grupos del taller sin cerraduras, despiece, coche intermedio sin cabina, avisos al conducir y observar, y cambio NM-79 y NM-83A con las cerraduras del NM-79 intactas.
- `scripts/verificar_nm02_taller314.cjs` y `scripts/verificar_exploracion195.cjs` se ajustaron a cinco trenes.
- Pasan además las comprobaciones de archivos protegidos (213), imports (122), colaboración, giro (196), tren montado (156), realismo (205) y controles (181).
- Todo se revisó con render por software (SwiftShader). No hay medición de GPU ni de cuadros por segundo, y la apariencia no se comparó con una pantalla real ni con fotos del tren.
