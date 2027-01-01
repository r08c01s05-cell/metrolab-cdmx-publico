# NC-82 en el patio y el taller (revisión 343)

El NC-82 es el tren Bombardier que aparece en el compendio técnico del usuario con presencia documentada en la Línea 6, y que la lista de composiciones de Wikipedia asigna a las Líneas 6 y 9. Ahora ocupa el décimo carril de la pantalla "Elige un tren" y se abre en el taller con despiece, interior y prácticas de mantenimiento, igual que los demás. Solo taller: conducir y observar avisan.

## De dónde sale

Una sola fotografía: la figura 27 del compendio (`COMPENDIO_INFORME_TÉCNICO_LÍNEAS_METRO_7EV1.pdf`, p. 99), "NC-82 fotografiado en Martín Carrera", un cuadro de video pequeño y borroso de la unidad 348. La pantalla de esa foto dice "05 PANTITLAN"; no se usó para asignar líneas. No hay fotos del costado de cerca, del interior ni de la cabina, y no se buscaron planos ni fichas técnicas.

Los archivos propios son `dist/models/NC82_cabina.glb.gz` y `dist/models/NC82_intermedio.glb.gz`. Se generan, desde `MetroLab_CDMX` y sin Blender, con:

    python3 scripts/build-nc82-taller343.py
    python3 scripts/build-ventiladores-338.py NC82

El primer script carga la cadena de constructores del NM-73 y sustituye el frente, el color y las cintas del costado. El segundo pone en el cielo el mismo ventilador que los demás trenes. Ninguno lee ni modifica el NM-73 ni los otros modelos.

## Qué sale de la foto

- Carrocería roja lisa, sin cintas grises, con puertas grises.
- Frente casi plano con marco rojo, parabrisas oscuro casi de lado a lado, pantalla de destino arriba a la izquierda ("05" verde amarillento y "PANTITLAN" tenue), banda gris bajo el vidrio con cuatro luces redondas repartidas a todo lo ancho y el número "348" en blanco en el panel rojo de abajo, a la derecha vista de frente.

## Detalle añadido en la revisión 344

El primer modelo se veía muy básico. Se le añadió: esquinas de la cara más vivas (arista vertical, como se ve facetado en la foto), banda gris con filo claro arriba y sombra abajo, faros con bisel oscuro, aro claro, lente y un brillo, rectángulo verde bajo el número de la pantalla, reflejos tenues en diagonal sobre el parabrisas, marcos de ventana claros y un rojo más profundo sin el brillo naranja heredado de la laca.

## Qué no está respaldado por fotos

Queda igual que en el NM-73: interior (paredes crema, asientos azul grisáceo, piso verdoso), techo gris claro, ventanas altas partidas por pilares y con hule negro (en la foto los marcos parecen claros), bogies, equipo bajo caja, cabina por dentro y testero (del NM-79). Las cotas del frente son aproximadas.

## Qué se agregó

- Décimo carril en el patio, con etiqueta amarilla (Líneas 6 y 9). El patio mide 121 m de ancho con centro en x = 38.5, la cámara se aleja un poco, la distancia máxima sube a 225 y la niebla va de 170 a 380.
- `dist/nm83a-taller315.js`: ajuste de asientos del NM-79, sin cerraduras de testero, descripción y aviso propios; `TRAIN_LINES315.NC82 = [6, 9]`.
- `dist/workshop-core.js`: entrada `NC82`. `dist/depot86.js`: carril nuevo y versión de activos `?v=343`. `dist/compressed-assets89.js` acepta los nombres nuevos.
- `dist/maintenance179.css`: diez columnas en la fila de etiquetas. Módulos con sufijo `?v=360` (`scripts/sync-runtime360.py`).
- Prueba: `scripts/verificar_nc82_taller343.cjs`; se ajustaron las de NM-16, acabados, líneas y MP-68 para contar diez trenes.

Se comprobó con render por software (SwiftShader): no hay verificación con GPU ni de fluidez.
