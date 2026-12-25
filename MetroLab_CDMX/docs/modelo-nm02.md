# Modelo 3D del tren NM-02 (Línea 2)

Modelo educativo del único tren de pasajeros que hoy circula por la Línea 2, hecho en Blender con un script y exportado a GLB. No está conectado al simulador: es material de partida para cuando se integre la Línea 2.

La primera versión salió toda naranja, con el piso a 1.00 m y tres tipos de coche. Se corrigió con las fuentes de abajo: carrocería blanca, piso a 1.20 m y cuatro tipos de coche.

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
| Pintura | Blanca con franja naranja y partes bajas en gris oscuro | Wikipedia en español |
| Frente de cabina | Luna muy amplia, luces integradas en el carenado que cubre anticabalgamiento y enganche | Vía Libre |

Vía Libre es una nota de prensa ferroviaria de la época de la entrega de los trenes, basada en datos de CAF y Bombardier. Las medidas del modelo salen con 150.9 x 2.52 x 3.6 m y se comprobaron leyendo el propio GLB, no solo la escena de Blender.

## Lo que es suposición

Estos puntos no salieron de una fuente y están marcados en `NM02_modelo.json`. Si hay fotos o planos, aquí es donde conviene corregir:

- Pintura: Wikipedia en español describe el tren blanco con franja naranja, pero otra página de la misma enciclopedia dice mitad superior naranja y mitad inferior blanca, y Vía Libre habla del fondo naranja del Metro. No pude ver fotos, solo descripciones, así que la posición y el ancho de la franja son supuestos. Con `--librea naranja` el script saca el tren todo naranja.
- Largo por coche: 150.9 / 9, igual para todos, con 0.30 m de fuelle entre cajas.
- Cantidad de puertas: 4 por lado en M, R y PR, 3 por lado en la cabina motriz.
- Equipo bajo caja y bogies (separación de 11.4 m, base de ejes de 2.0 m, llanta de 0.88 m). El equipo del PR es ilustrativo: las fuentes no dicen qué lleva.
- Forma del frente de la cabina: luna muy amplia y un carenado bajo gris oscuro con las luces integradas, que es lo que describe la nota de CAF y Bombardier. La silueta exacta es inventada, y no lleva pantalla de destino ni numeración porque no hay fuente de dónde van.
- Interior con bancas corridas de acero inoxidable sin respaldo, pasamanos, piso gris y paneles blanco crema (así lo describe la ficha en español). Las bancas suman unas 36 plazas por coche M, R y PR, que es la cifra publicada, a 0.45 m por plaza (ancho supuesto); la cabina lleva menos. No incluye la remodelación de 2026 ni el tren con imagen de Quetzalcóatl.
- Sin textos, logotipos ni numeración.
- Una tesis de la UNAM sobre el MP-82 habla de 4 puertas por lado y 3 ventanas por coche, pero son datos de ese tren y no se aplicaron al NM-02.

## Límites

- Los renders son de Cycles en CPU, en un entorno sin GPU. No se probó el GLB en WebGL ni en un visor con GPU.
- No es fotorrealista ni se promete que lo sea. Es un modelo de bloques con detalle moderado (unos 83 mil triángulos el tren completo).
- El suelo, los rieles y la barra guía de las imágenes son contexto de render, no van en los GLB.
- Las imágenes del repositorio están en JPG calidad 90. El script las escribe en PNG.

## Cómo regenerarlo

Hace falta `bpy` instalado como módulo de Python. No se debe usar `python -I`, porque `bpy` agrega `bmesh` y `mathutils` al path al importarse.

```
python3 scripts/build-nm02-linea2.py --salida assets-source/nm02_linea2 --muestras 32
```

Opciones: `--vistas 1,3,6` para elegir imágenes (hay 9), `--librea naranja` para la pintura toda naranja, `--sin-render` para solo exportar, `--sin-blend` para no guardar la escena. Con 2 núcleos y sin GPU, cada imagen de 1400 x 800 tarda cerca de un minuto.

## Qué ayudaría para afinar el modelo

Fotos o video del exterior del NM-02 (frente, costado, puertas), de la cabina, del interior y de los bogies, además de la cantidad real de puertas por coche y de dónde va la franja naranja.
