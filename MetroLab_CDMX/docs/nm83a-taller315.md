# NM-83A en el patio y el taller (revisiones 315 a 320)

El tren de la Línea 3 aparece ahora como quinto carril en la pantalla "Elige un tren" y se puede abrir en el taller, con despiece, interior y prácticas de mantenimiento.

## Qué es este modelo

Primero (revisión 315) el NM-83A reutilizó los coches del NM-79, porque los dos trenes son de la misma familia Concarril y, según la ficha del STC, comparten el ancho de 2.50 m y la altura de 3.60 m. En la revisión 316 se ajustó el exterior a cuatro fotografías de referencia (unidades 461, 498 y 499 y un tren naranja antiguo) y ahora tiene sus propios archivos de coche, `NM83A_cabina.glb.gz` y `NM83A_intermedio.glb.gz`. El NM-79 no se tocó.

Qué sale de las fotos (revisiones 316 y 317):
- Frente plano y naranja, sin la caja de bandera del NM-79. Parabrisas con marco plateado y vidrio oscuro, pantalla de destino dentro del parabrisas (se rotuló UNIVERSIDAD, terminal de la Línea 3), panel gris con cuatro focos redondos debajo, y en la parte baja un emblema azul y blanco aproximado, CDMX y 461. Se quitaron el travesaño y la cabeza del enganche que el NM-79 saca 0.4 m al frente; en su lugar hay un faldón oscuro, como el hueco oscuro de las fotos.
- Puerta de cabina cerrada, con ventanilla estrecha, y la franja lima que termina en el borde trasero de esa puerta, sube en curva por su canto y abre una media luna sobre ella. Se cerró el hueco que el NM-79 deja entre el costado y el frente.
- Ventanas laterales de 1.18 por 0.98 m con esquinas redondeadas y marco claro, centradas entre puertas. El NM-79 las trae de 2.0 m con marco negro y una barra.
- Puertas de pasajeros en gris claro con ventana angosta en cada hoja y jambas grises finas (en el NM-79 son de acero oscuro con ventana ancha). Las placas que angostan la ventana son hijas de cada hoja y se mueven con ella.
- Techo del mismo naranja que el cuerpo (foto de la unidad 498; en las revisiones 317 y 318 se había puesto gris por error) y un naranja más rojizo que el del NM-79.
- Rótulo CDMX blanco en el costado, junto a la cabina.

Un detalle que costó una revisión: `dist/material-realism110.js` clasifica los materiales por nombre y, si no reconoce el nombre, por el de la malla. Una hoja con material gris pero malla llamada "Acero inoxidable..." salía con 0.88 de metal y se veía casi negra. Los materiales nuevos del NM-83A se llaman "Pintura ..." o "Junta ..." para evitarlo, y la prueba 315 comprueba que la hoja siga clara.

Revisión 318, acabado: ventanas de 1.02 por 1.06 m con marco de aluminio, rebaje hacia el vidrio y vidrio oscuro tintado (también en las hojas y en la puerta de cabina), molduras de ventanas, puertas, parabrisas, aros de focos y tapa del enganche con acabado metálico propio, techo reconstruido con normales suavizadas, y un realce emisivo muy bajo en el naranja y la franja para que el costado no se vea marrón en el taller. Los materiales metálicos propios llevan una textura blanca de un texel y se llaman "lustrosa" porque el visor reclasifica por nombre los materiales sin mapa y palabras como satinado, cromado o aluminio los vuelven acero oscuro. Los activos van con `?v=318` y los módulos con `?v=337` (`scripts/sync-runtime337.py`).

Revisión 319: el techo vuelve al naranja del cuerpo, con el mismo material `Pintura naranja exterior` (la foto de la unidad 498 lo muestra naranja). Activos `?v=319`, módulos `?v=338` (`scripts/sync-runtime338.py`).

Revisión 320, puertas: cada hoja lleva una ventana angosta de 0.24 por 0.82 m con marco fino y vidrio oscuro, hecha con una placa gris por fuera y otra por dentro (hijas de la hoja, viajan con ella). Se quitaron la junta negra del hueco ancho y las piezas `Sello metalico puerta45` y `Junta inferior vidrio45` del NM-79, que dejaban una barra negra bajo la ventana. El vidrio de las hojas se llama `Tinte oscuro de puerta`: con `Cristal` en el nombre de la malla el visor lo clasifica como vidrio claro (`material-realism110.js` mira también el nombre de la malla) y se veía transparente. Activos `?v=320`, módulos `?v=339` (`scripts/sync-runtime339.py`).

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
