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
- El frente es una placa plana. En las fotos es más anguloso e inclinado, y sus medidas son aproximadas, no de un plano de fabricante.
- El número 542 sale de una foto. No es un dato del STC.
- La Línea 3 no está en la red del simulador. "Conducir" y "Observar la red" muestran un aviso y dejan abierto el taller.
- La página de información de trenes y los selectores de fallos y de energía no incluyen el NE-92.

## Verificación

- `scripts/verificar_ne92_taller321.cjs`: seis etiquetas en el patio, piezas propias del NE-92 y ningún nombre de NM-83A, colores (techo gris, cuerpo naranja, asientos azules, piso verde), ventanas tintadas, despiece, coche intermedio sin cabina, avisos al conducir y observar, y cambio independiente entre NM-79, NM-83A y NE-92.
- `scripts/verificar_nm83a_taller315.cjs` y `scripts/verificar_exploracion195.cjs` se ajustaron a seis trenes (y siete cuadros en la lista de exploración).
- Todo se revisó con render por software (SwiftShader). No hay medición de GPU ni de cuadros por segundo, y el parecido con las fotos se juzgó en capturas de software. Los grises se ven algo más oscuros en el taller por la iluminación del entorno.
