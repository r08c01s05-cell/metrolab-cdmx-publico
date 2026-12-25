# Modelo 3D del tren NM-02 (Línea 2)

Modelo educativo del único tren de pasajeros que hoy circula por la Línea 2, hecho en Blender con un script y exportado a GLB. No está conectado al simulador: es material de partida para cuando se integre la Línea 2.

Historial corto: la primera versión salió toda naranja, con el piso a 1.00 m y tres tipos de coche. La segunda se corrigió con descripciones escritas (carrocería blanca con franja delgada, piso a 1.20 m, cuatro tipos de coche) y tampoco se parecía al tren real. La tercera, la actual, se rehízo mirando fotos y capturas de pantalla que aportó la persona que lleva el proyecto: frente redondeado, parabrisas negro, faros circulares, mentón naranja que sube por el costado, banda naranja en la zona de ventanas, parte baja plata con rejillas y puertas grises.

## Qué se modeló

El NM-02 se arma con 9 coches. La fuente de CAF y Bombardier lo escribe Mc-R-M-M-R-M-M-R-Mc, y Wikipedia en español M-R-N-N-PR-N-N-R-M. Las dos coinciden en la posición de la cabina y de los remolques. La segunda marca el coche 5 como PR, un remolque distinto. Por eso hay cuatro tipos de coche, cada uno con su archivo:

| Archivo | Contenido |
| --- | --- |
| `NM02_Mc.glb` | Coche motriz con cabina |
| `NM02_M.glb` | Coche motriz sin cabina |
| `NM02_R.glb` | Coche remolque |
| `NM02_PR.glb` | Remolque del centro del tren (coche 5) |
| `NM02_tren_9_coches.glb` | Los 9 coches armados, con el coche trasero girado 180 grados |
| `NM02_linea2.blend` | Escena de Blender con colecciones por tipo, el tren armado y una fila aparte con los cuatro coches sueltos |
| `NM02_modelo.json` | Medidas del modelo, supuestos y fuentes |
| `renders/` | 9 imágenes (exterior, costados, interior, bogie) |

Los trenes anteriores de la línea (MP-68, NM-73, NM-79, MP-82 y NC-82) se retiraron entre 2005 y 2007 según la ficha de la Línea 2 en Wikipedia. No se modelaron. El proyecto ya tiene sus propios GLB de NM-79 y MP-82.

## Cotas públicas usadas

| Dato | Valor | Fuente |
| --- | --- | --- |
| Coches por tren | 9 | Wikipedia en inglés, Vía Libre |
| Largo del tren | 150.9 m (Vía Libre dice 150 m) | Wikipedia en inglés |
| Ancho de caja | 2.52 m (Wikipedia en inglés redondea a 2.5 m) | Vía Libre |
| Alto | 3.6 m | Wikipedia en inglés |
| Piso sobre el carril | 1.20 m | Vía Libre |
| Altura interior | 2.14 m | Vía Libre |
| Puertas | 1.9 m de alto y 1.3 m de paso libre | Vía Libre |
| Bogies | 2 por coche (810 bogies para 405 coches) | Nota de Bombardier, 2002 |
| Frente de cabina | Luna muy amplia, luces integradas en el carenado que cubre anticabalgamiento y enganche | Vía Libre |

Vía Libre es una nota de prensa ferroviaria de la época de la entrega de los trenes, basada en datos de CAF y Bombardier. Las medidas del modelo salen con 150.9 x 2.52 x 3.6 m y se comprobaron leyendo el propio GLB, no solo la escena de Blender.

## Lo que salió de las fotos de referencia

La persona que lleva el proyecto pasó cinco capturas de pantalla: dos de resultados de Google Imágenes con fotos del NM-02 (una de ellas en Tasqueña, de frente y de costado), una de un modelo 3D de SketchUp 3D Warehouse y dos de un modelo 3D que se vende en Free3D. Se usaron solo para ver forma y colores. No se copió geometría ni texturas de ninguna de ellas, y las imágenes no están en el repositorio. Lo que se tomó de ahí:

- Pintura: cabina blanca, mentón naranja bajo el frente que sube en diagonal por el costado y se une a una banda naranja que cubre la zona de ventanas hasta el techo, parte baja gris plata y faldón gris oscuro.
- Frente: nariz redondeada, parabrisas negro amplio e inclinado unos 16 grados, pantalla de destino roja arriba, dos faros circulares grandes y defensa oscura con enganche.
- Costado: puerta de cabina de una hoja detrás del frente, puertas de pasajeros grises de dos hojas, rejillas de ventilación bajas y altas entre puertas.

Todas las proporciones se midieron a ojo sobre esas imágenes, sin cotas ni escala. Por eso quedan en la lista de suposiciones.

## Lo que es suposición

Estos puntos no salieron de una cota publicada y están marcados en `NM02_modelo.json`. Si hay planos o medidas, aquí es donde conviene corregir:

- Pintura: la ficha de Wikipedia en español describe el tren blanco con franja naranja, y esa variante queda como `--librea blanca`. Con `--librea naranja` el script saca el tren todo naranja. Una nota de prensa de 2026 dice que un tren NM-02 "dejó de ser anaranjado" al estrenar la imagen de Quetzalcóatl, lo que coincide con las fotos. El tono exacto del naranja y del gris plata es aproximado.
- Largo por coche: 150.9 / 9, igual para todos, con 0.30 m de fuelle entre cajas.
- Cantidad de puertas: 4 por lado en M, R y PR, 3 por lado en la cabina motriz más la puerta de cabina. En las fotos se ven puertas dobles y una puerta angosta de cabina, pero no se pudo contar cuántas hay por coche.
- Posición de la puerta de cabina y forma exacta de la franja naranja en el costado de la cabina.
- Equipo bajo caja y bogies (separación de 11.4 m, base de ejes de 2.0 m, llanta de 0.88 m). El equipo del PR es ilustrativo: las fuentes no dicen qué lleva.
- Forma del frente: radios de las esquinas, inclinación, tamaño del parabrisas y de los faros. Sin numeración.
- Interior con bancas corridas de acero inoxidable sin respaldo, pasamanos, piso gris y paneles blanco crema (así lo describe la ficha en español). Las bancas suman unas 36 plazas por coche M, R y PR, que es la cifra publicada, a 0.45 m por plaza (ancho supuesto); la cabina lleva menos. No incluye la remodelación de 2026 ni el tren con imagen de Quetzalcóatl.
- Sin textos, logotipos ni numeración.
- Una tesis de la UNAM sobre el MP-82 habla de 4 puertas por lado y 3 ventanas por coche, pero son datos de ese tren y no se aplicaron al NM-02.

## Límites

- Los renders son de Cycles en CPU, en un entorno sin GPU. No se probó el GLB en WebGL ni en un visor con GPU.
- No es fotorrealista ni se promete que lo sea. Es un modelo de bloques con detalle moderado (unos 116 mil triángulos el tren completo). Las fotos de referencia muestran más detalle del que tiene el modelo.
- El suelo, los rieles y la barra guía de las imágenes son contexto de render, no van en los GLB.
- Las imágenes del repositorio están en JPG calidad 90. El script las escribe en PNG.
- El color de los renders depende del aspecto de color de Blender (AgX con más contraste). El GLB solo guarda el color base de cada material, así que en el simulador el tono final dependerá de la iluminación de allí.

## Cómo regenerarlo

Hace falta `bpy` instalado como módulo de Python. No se debe usar `python -I`, porque `bpy` agrega `bmesh` y `mathutils` al path al importarse.

```
python3 scripts/build-nm02-linea2.py --salida assets-source/nm02_linea2 --muestras 32
```

Opciones: `--vistas 1,3,6` para elegir imágenes (hay 9), `--librea referencia|blanca|naranja` para la pintura (por defecto `referencia`), `--sin-render` para solo exportar, `--sin-blend` para no guardar la escena. Con 2 núcleos y sin GPU, cada imagen de 1400 x 800 tarda cerca de un minuto.

## Qué ayudaría para afinar el modelo

Medidas o planos del frente de la cabina y del costado, la cantidad real de puertas por coche, y fotos del interior de la cabina, del interior de pasajeros y de los bogies. Con eso se pueden cambiar las suposiciones de arriba por datos.
