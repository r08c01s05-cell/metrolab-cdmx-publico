# FE-07 en el patio y el taller (revisión 345)

El FE-07 es el tren CAF de la Línea A, de ruedas de acero y pantógrafo. Ocupa el undécimo carril de la pantalla "Elige un tren" y se abre en el taller con despiece, interior y prácticas de mantenimiento, igual que los demás. Solo taller: conducir y observar avisan que la Línea A no está en la red del simulador.

## De dónde sale

Una sola fotografía: la figura 30 del compendio (`COMPENDIO_INFORME_TÉCNICO_LÍNEAS_METRO_7EV1.pdf`, p. 354), el FE-07 con la unidad 73 al frente. Las cifras salen de la tabla 50 del mismo compendio (manual de 2009): CAF, formación de 9 coches, 6 pantógrafos, 24 motores, largo 151.700 m, ancho 2.500 m, techo a 3.550 m del riel, pantógrafo plegado a 3.980 m, trocha de 1.435 m y 100 km/h. No se buscaron planos ni fichas técnicas.

Los archivos propios son `dist/models/FE07_cabina.glb.gz` y `dist/models/FE07_intermedio.glb.gz`. Se generan, desde `MetroLab_CDMX` y sin Blender, con:

    python3 scripts/build-fe07-taller345.py
    python3 scripts/build-ventiladores-338.py FE07

El primer script carga la cadena del NC-82 (que a su vez carga la del NM-73, la del NE-92 y la del NM-83A) sobre los GLB del NM-79 y sustituye frente, colores, techo, costados y tren de rodaje. Ninguno lee ni modifica los demás modelos.

## Qué sale de la foto

- Carrocería naranja con franja verde limón bajo las ventanas, pilares de ventana del color de la carrocería y techo naranja.
- Frente casi plano: parabrisas negro grande con el "73" en blanco abajo a la derecha, brillo del cielo arriba y limpiaparabrisas, dos detalles verde limón en las esquinas altas, dos faros en las esquinas bajas (caja negra con luz roja arriba y blanca abajo), dos rejillas negras bajo los faros, tapa negra del enganche al centro y caja de ventilación con rejillas sobre el techo del frente.
- Pantógrafo plegado sobre los coches intermedios (en la foto se ven sobre el segundo y el tercer coche; el de cabina no lo lleva). Sobresale del techo 0.43 m, que es la diferencia entre 3.980 y 3.550 m de la tabla 50.

No se dibujó el emblema dorado del frente.

## Detalle añadido en la revisión 346

El primer frente se veía plano y de caricatura. Se rehízo con: parabrisas de esquinas redondeadas con burlete, degradado, reflejo del cielo, silueta del pupitre y del asiento dentro de la cabina y vetas; limpiaparabrisas en 3D (brazo, soporte y escobilla); faros con goma negra, aro cromado, lente roja estriada y lente blanca con reflector; cabeza del acoplador que sobresale de la tapa; sombreado y vetas de suciedad en la parte baja del frente; detalles verdes con degradado y esquinas redondeadas; y caja de ventilación del techo en dos escalones. Versión de los GLB `?v=346`. Lo del interior de la cabina visto por el vidrio es una silueta de adorno, no una copia de la cabina real.

## Qué no está respaldado por fotos

Interior, puertas, ventanas partidas por pilares, cabina por dentro, testero y equipo bajo caja quedan como en el NM-73 y el NM-79. El tren de rodaje es un dibujo sencillo de ruedas de acero (rueda, brida, cubo, eje y caja de grasa) que sustituye a los neumáticos, las ruedas guía y las zapatas captadoras del NM-79: es una aproximación, no una copia del bogie real; los motores y el resto del equipo bajo caja son los del NM-79. El radio de rueda (0.46 m) y la posición del pantógrafo son supuestos. Las cotas del frente son aproximadas.

## Qué se agregó

- Undécimo carril en el patio, con etiqueta verde limón ("Línea A"). El patio mide 132 m de ancho con centro en x = 44, la cámara se aleja un poco, la distancia máxima sube a 240 y la niebla va de 180 a 400.
- `dist/nm83a-taller315.js`: ajuste de asientos del NM-79, sin cerraduras de testero, descripción y aviso propios; `TRAIN_LINES315.FE07 = ['A']`.
- `dist/workshop-core.js`: entrada `FE07`. `dist/depot86.js`: carril nuevo y versión de activos `?v=345`. `dist/compressed-assets89.js` acepta los nombres nuevos.
- `dist/maintenance179.css`: once columnas en la fila de etiquetas. Módulos con sufijo `?v=361` (`scripts/sync-runtime361.py`).
- Prueba: `scripts/verificar_fe07_taller345.cjs`; se ajustaron las de NC-82, NM-16, acabados, líneas y MP-68 para contar once trenes.

Se comprobó con render por software (SwiftShader): no hay verificación con GPU ni de fluidez.
