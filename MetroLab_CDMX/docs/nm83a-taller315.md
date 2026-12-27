# NM-83A en el patio y el taller (revisión 315)

El tren de la Línea 3 aparece ahora como quinto carril en la pantalla "Elige un tren" y se puede abrir en el taller, con despiece, interior y prácticas de mantenimiento.

## Qué es este modelo

Primero (revisión 315) el NM-83A reutilizó los coches del NM-79, porque los dos trenes son de la misma familia Concarril y, según la ficha del STC, comparten el ancho de 2.50 m y la altura de 3.60 m. En la revisión 316 se ajustó el exterior a cuatro fotografías de referencia (unidades 461, 498 y 499 y un tren naranja antiguo) y ahora tiene sus propios archivos de coche, `NM83A_cabina.glb.gz` y `NM83A_intermedio.glb.gz`. El NM-79 no se tocó.

Qué sale de las fotos:
- Frente plano y naranja, sin la caja de bandera del NM-79, con la pantalla de destino dentro del parabrisas (se rotuló UNIVERSIDAD, terminal de la Línea 3), un panel gris con cuatro focos redondos debajo del parabrisas y los rótulos CDMX y 461 en la parte baja.
- Puerta de cabina cerrada, con ventanilla estrecha, y la franja lima que termina en el borde trasero de esa puerta, sube en curva por su canto y abre una media luna sobre ella. Se cerró el hueco que el NM-79 deja entre el costado y el frente.
- Puertas de pasajeros grises, techo rojizo oscuro y un naranja más rojizo que el del NM-79.
- Rótulo CDMX pequeño en el costado, junto a la cabina.

Qué sigue siendo del NM-79: interior, asientos, bogies, motores, equipo bajo caja y techo. No se tienen fotografías del interior ni de los bajos del NM-83A. El número 461 se tomó de una foto y no corresponde a un dato del STC.

Los archivos se generan con `python3 scripts/build-nm83a-taller315.py`, que parte de los GLB del NM-79 y escribe los del NM-83A sin necesitar Blender. Las fotografías no se guardaron en el repositorio porque llevan marca de agua de Metrofilia México.

## Qué se agregó

- Un quinto carril en el patio con etiqueta verde olivo, Línea 3. El patio se amplió a la derecha y la cámara se aleja un poco en pantallas verticales para que quepan los cinco trenes.
- `dist/nm83a-taller315.js`: de qué modelo toma el NM-83A el ajuste de asientos, qué trenes van sin cerraduras de testero (equipo de la Línea 8, que el script de construcción ya quita), el texto del catálogo y los avisos de "Conducir" y "Observar la red".
- `trainAsset` del patio lee los archivos propios del NM-83A y guarda cada coche en su entrada, de modo que el taller y el mantenimiento reciben una copia independiente. `dist/compressed-assets89.js` acepta esos nombres.
- El botón de cerraduras queda desactivado en el NM-83A, igual que en el NM-22.
- En el taller, el NM-02 y el NM-83A tienen ahora color propio de línea (azul y verde olivo) en la lista de modelos.
- Las prácticas de mantenimiento montan el NM-83A con la puerta 2 a 1.80 m del centro, como el NM-79.

## Lo que todavía no hay

- La Línea 3 no existe en la red del simulador. "Conducir" y "Observar la red" muestran un aviso y dejan abierto el taller.
- No hay plano del NM-83A ni fotografías de su interior. No se inventaron datos de la serie A ni de la B.
- La página de información de trenes y los selectores de las pruebas de fallos y de energía no incluyen el NM-83A.
- Las fuentes no coinciden en las líneas donde circula el NM-83 (el STC lo lista en 1, 3 y 7). Por ahora el simulador lo asigna solo a la Línea 3.

## Verificación

- `scripts/verificar_nm83a_taller315.cjs`: cinco etiquetas en el patio, grupos del taller sin cerraduras, despiece, coche intermedio sin cabina, avisos al conducir y observar, y cambio NM-79 y NM-83A con las cerraduras y la bandera del NM-79 intactas. Desde la revisión 316 comprueba además que el NM-83A trae el panel de focos, la pantalla UNIVERSIDAD, los rótulos y la puerta de cabina propios, y que el NM-79 no los tiene.
- `scripts/verificar_nm02_taller314.cjs` y `scripts/verificar_exploracion195.cjs` se ajustaron a cinco trenes.
- Pasan además las comprobaciones de archivos protegidos (213), imports (122), colaboración, giro (196), tren montado (156), realismo (205) y controles (181).
- Todo se revisó con render por software (SwiftShader). No hay medición de GPU ni de cuadros por segundo, y la apariencia se revisó en capturas de software contra las fotografías, no en una pantalla real.
