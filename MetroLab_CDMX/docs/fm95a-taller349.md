# FM-95A en el patio y el taller (revisión 349)

El FM-95A es el tren de rodadura férrea que Alstom suministró a la Línea A, de ruedas de acero y pantógrafo. Ocupa el decimotercer carril de la pantalla "Elige un tren" y se abre en el taller con despiece, interior y prácticas de mantenimiento, igual que los demás. Solo taller: conducir y observar avisan que la Línea A no está en la red del simulador.

## De dónde sale

- La figura 29 del compendio (`COMPENDIO_INFORME_TÉCNICO_LÍNEAS_METRO_7EV1.pdf`, p. 353): el frente del FM95 con la unidad 58, tomado desde abajo en una nave.
- Seis capturas de pantalla que el usuario mandó el 1 de enero de 2027 con fotos públicas del FM-95A (unidades 41, 44, 45, 51 y 54): frentes, costados y la caja vista de cerca. Se usaron como referencia visual; no se descargó ni se copió ninguna imagen.
- Cifras de la tabla 49 del compendio: Alstom, 6 coches (4 motrices y 2 remolques), 99.380 m de largo, 2.50 m de ancho, caja de 3.90 m en la tabla de 2013, suspensión primaria de campana, motor asíncrono con control VVVF, puertas eléctricas, y dos trenes convertidos a 9 coches al cierre de 2024. No se buscaron planos ni fichas técnicas.

Los archivos propios son `dist/models/FM95A_cabina.glb.gz` y `dist/models/FM95A_intermedio.glb.gz`. Se generan, desde `MetroLab_CDMX` y sin Blender, con:

    python3 scripts/build-fm95a-taller349.py
    python3 scripts/build-ventiladores-338.py FM95A

El primer script carga la cadena del FM-86 (y con ella la del FE-07, el NC-82, el NM-73, el NE-92 y el NM-83A) sobre los GLB del NM-79 y cambia colores, frente y franjas. Ninguno lee ni modifica los demás modelos.

## Qué sale de las fotos

- Caja azul brillante con puertas gris plata. Una franja naranja delgada a la altura del umbral entre puertas, con una línea oscura fina encima, y otra franja naranja arriba de las ventanas que se adelgaza hacia atrás. El tramo de pared junto a la puerta de cabina y la franja baja bajo ella son naranja.
- Frente: parte alta azul con parabrisas grande y oscuro; dos cajas oscuras de faros bajo el vidrio, cada una con un faro blanco hacia el centro y uno rojo pequeño hacia la esquina; faldón naranja liso con la bandera tricolor y el "58" en blanco a la derecha vista de frente; caja azul con ranuras sobre el techo del frente. Pilotos ámbar pequeños en las esquinas altas, como en la foto del compendio.
- Pantógrafo sobre el coche de cabina, detrás de la cabina. Techo del coche de cabina azul; los intermedios conservan el techo gris claro.

No se dibujó el logotipo del Metro que va a la izquierda del faldón ni el escudo de la bandera.

## Qué no está respaldado por fotos

Las cotas del frente y de las franjas salen de las fotos y del modelo del NM-79, no de un plano. El naranja que envuelve la cabina se aproxima con franjas rectas, no con la curva real. El rótulo "FM.058" del costado repite el número del frente, como se ve en las fotos del FM-41. El acoplador se ve a la vista en algunas unidades y en otras no; aquí no se dibuja. Los bogies son el dibujo sencillo de ruedas de acero del FE-07. Interior, puertas, ventanas, cabina por dentro, testero y equipo bajo caja son los del NM-73 y el NM-79. La altura de caja de 3.90 m no se aplicó: el modelo conserva la del NM-79.

## Qué se agregó

- Decimotercer carril en el patio, con etiqueta azul ("Línea A"). El patio mide 154 m de ancho con centro en x = 55, la cámara se aleja un poco, la distancia máxima sube a 270 y la niebla va de 200 a 440.
- `dist/nm83a-taller315.js`: ajuste de asientos del NM-79, sin cerraduras de testero, descripción y aviso propios; `TRAIN_LINES315.FM95A = ['A']`.
- `dist/workshop-core.js`: entrada `FM95A`. `dist/depot86.js`: carril nuevo y versión de activos `?v=349`. `dist/compressed-assets89.js` acepta los nombres nuevos. `dist/acabados329.js`: el desgaste ligero de pintura también se pide para "FM95A".
- `dist/maintenance179.css`: trece columnas en la fila de etiquetas. Módulos con sufijo `?v=364` (`scripts/sync-runtime364.py`).
- Prueba: `scripts/verificar_fm95a_taller349.cjs`; se ajustaron las demás para contar trece trenes.

Se comprobó con render por software (SwiftShader): no hay verificación con GPU ni de fluidez.
