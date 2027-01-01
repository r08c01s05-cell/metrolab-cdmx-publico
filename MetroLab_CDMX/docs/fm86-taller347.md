# FM-86 en el patio y el taller (revisión 347)

El FM-86 es el tren de rodadura férrea que CNCF/Concarril construyó para la Línea A, de ruedas de acero y pantógrafo. Ocupa el duodécimo carril de la pantalla "Elige un tren" y se abre en el taller con despiece, interior y prácticas de mantenimiento, igual que los demás. Solo taller: conducir y observar avisan que la Línea A no está en la red del simulador.

## De dónde sale

- La figura 28 del compendio (`COMPENDIO_INFORME_TÉCNICO_LÍNEAS_METRO_7EV1.pdf`, p. 352): un costado de un coche de cabina con la unidad "FM.016".
- Siete capturas de pantalla que el usuario mandó el 1 de enero de 2027 con fotos públicas del FM-86: las unidades 33, 14 y 31 de frente, el costado visto desde lejos, una vista desde arriba con el pantógrafo y un modelo 3D de referencia. Se usaron como referencia visual; no se descargó ni se copió ninguna imagen.
- Cifras de la tabla 49 del compendio (comparación histórica): 6 coches (4 motrices y 2 remolques), 99.080 m de largo, 2.50 m de ancho, caja de 3.60 m, motor de corriente continua con chopper de tiristores y puertas neumáticas. No se buscaron planos ni fichas técnicas.

Los archivos propios son `dist/models/FM86_cabina.glb.gz` y `dist/models/FM86_intermedio.glb.gz`. Se generan, desde `MetroLab_CDMX` y sin Blender, con:

    python3 scripts/build-fm86-taller347.py
    python3 scripts/build-ventiladores-338.py FM86

El primer script carga la cadena del FE-07 (ruedas de acero y pantógrafo, sobre la del NC-82, el NM-73, el NE-92 y el NM-83A) sobre los GLB del NM-79 y sustituye colores, frente, franjas y techo. Ninguno lee ni modifica los demás modelos.

## Qué sale de las fotos

- Caja blanca crema con una franja ancha naranja abajo y, encima, una franja naranja más delgada con una línea oscura fina. Marcos de ventana negros, puertas de hojas oscuras y el rótulo "FM.031" en negro junto a una puerta del coche de cabina.
- Frente casi plano: parabrisas grande con pilares crema a los lados y limpiaparabrisas; bajo el vidrio, línea oscura y franja delgada naranja; faldón naranja con el número 31 en blanco abajo a la derecha (vista de frente) y una bandera tricolor pequeña encima; cuatro faros redondos bajos en dos parejas; y el acoplador a la vista en el centro.
- Pantógrafo plegado sobre el techo del coche de cabina. En las fotos no se ve sobre los demás coches, así que los intermedios no lo llevan.
- Techo gris claro.

No se dibujó el logotipo del Metro que va a la izquierda de la franja del frente ni el escudo de la bandera.

## Qué no está respaldado por fotos

Interior, puertas, ventanas, cabina por dentro, testero y equipo bajo caja quedan como en el NM-73 y el NM-79. El tren de rodaje es el dibujo sencillo de ruedas de acero del FE-07, no una copia del bogie real. Son aproximaciones las cotas del frente (salen de las fotos y del modelo del NM-79, no de un plano), el color exacto de las lentes de los faros, el gris del techo, la posición del pantógrafo sobre el coche de cabina y su dibujo, y el número de pantógrafos del tren completo.

## Qué se agregó

- Duodécimo carril en el patio, con etiqueta naranja ("Línea A"). El patio mide 143 m de ancho con centro en x = 49.5, la cámara se aleja un poco, la distancia máxima sube a 255 y la niebla va de 190 a 420.
- `dist/nm83a-taller315.js`: ajuste de asientos del NM-79, sin cerraduras de testero, descripción y aviso propios; `TRAIN_LINES315.FM86 = ['A']`.
- `dist/workshop-core.js`: entrada `FM86`. `dist/depot86.js`: carril nuevo y versión de activos `?v=347`. `dist/compressed-assets89.js` acepta los nombres nuevos.
- `dist/maintenance179.css`: doce columnas en la fila de etiquetas. Módulos con sufijo `?v=362` (`scripts/sync-runtime362.py`).
- Prueba: `scripts/verificar_fm86_taller347.cjs`; se ajustaron las del FE-07, NC-82, NM-16, acabados, líneas y MP-68 para contar doce trenes.

Se comprobó con render por software (SwiftShader): no hay verificación con GPU ni de fluidez.
