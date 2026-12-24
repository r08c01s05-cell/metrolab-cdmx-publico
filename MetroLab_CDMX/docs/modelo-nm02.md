# Modelo 3D del tren NM-02 (Línea 2)

Modelo educativo del único tren de pasajeros que hoy circula por la Línea 2, hecho en Blender con un script y exportado a GLB. No está conectado al simulador: es material de partida para cuando se integre la Línea 2.

## Qué se modeló

El NM-02 se arma con 9 coches: Mc + T + M + M + T + M + M + T + Mc. Son tres tipos de coche, y cada uno tiene su propio archivo:

| Archivo | Contenido |
| --- | --- |
| `NM02_Mc.glb` | Coche motriz con cabina |
| `NM02_M.glb` | Coche motriz sin cabina |
| `NM02_T.glb` | Coche remolque |
| `NM02_tren_9_coches.glb` | Los 9 coches armados, con el coche trasero girado 180 grados |
| `NM02_linea2.blend` | Escena de Blender con colecciones por tipo, el tren armado y una fila aparte con los tres coches sueltos |
| `NM02_modelo.json` | Medidas del modelo, supuestos y fuentes |
| `renders/` | 8 imágenes (exterior, costados, interior, bogie) |

Los trenes anteriores de la línea (MP-68, NM-73, NM-79, MP-82 y NC-82) se retiraron entre 2005 y 2007 según la ficha de la Línea 2 en Wikipedia. No se modelaron. El proyecto ya tiene sus propios GLB de NM-79 y MP-82.

## Cotas públicas usadas

| Dato | Valor | Fuente |
| --- | --- | --- |
| Coches por tren | 9 | Wikipedia, NM-02 |
| Composición | Mc+T+M+M+T+M+M+T+Mc | Wikipedia, NM-02 |
| Largo del tren | 150.9 m | Wikipedia, NM-02 |
| Ancho | 2.5 m | Wikipedia, NM-02 |
| Alto | 3.6 m | Wikipedia, NM-02 |
| Bogies | 2 por coche (810 bogies para 405 coches) | Nota de prensa de Bombardier, 2002 |

El modelo sale con 150.9 x 2.5 x 3.6 m. Se comprobó leyendo el propio GLB, no solo la escena de Blender.

## Lo que es suposición

Estos puntos no salieron de una fuente y están marcados en `NM02_modelo.json`. Si hay fotos o planos, aquí es donde conviene corregir:

- Largo por coche: 150.9 / 9, igual para todos, con 0.30 m de fuelle entre cajas.
- Cantidad de puertas: 4 por lado en M y T, 3 por lado en la cabina motriz, de 1.30 m con dos hojas.
- Tono de naranja y techo gris claro. Puertas del color de la caja.
- Altura del piso (1.00 m), bogies (separación de 11.4 m, base de ejes de 2.0 m, llanta de 0.88 m) y equipo bajo caja.
- Frente de la cabina: forma general inventada, no es un calco del frente real.
- Interior con bancas de acero sin respaldo, pasamanos, piso gris y paneles marfil. No incluye la remodelación de 2026 ni el tren con imagen de Quetzalcóatl.
- Sin textos, logotipos ni numeración.

## Límites

- Los renders son de Cycles en CPU, en un entorno sin GPU. No se probó el GLB en WebGL ni en un visor con GPU.
- No es fotorrealista ni se promete que lo sea. Es un modelo de bloques con detalle moderado (unos 75 mil triángulos el tren completo).
- El suelo, los rieles y la barra guía de las imágenes son contexto de render, no van en los GLB.
- Las imágenes del repositorio están en JPG calidad 90. El script las escribe en PNG.

## Cómo regenerarlo

Hace falta `bpy` instalado como módulo de Python. No se debe usar `python -I`, porque `bpy` agrega `bmesh` y `mathutils` al path al importarse.

```
python3 scripts/build-nm02-linea2.py --salida assets-source/nm02_linea2 --muestras 32
```

Opciones: `--vistas 1,3,6` para elegir imágenes, `--sin-render` para solo exportar, `--sin-blend` para no guardar la escena. Con 2 núcleos y sin GPU, cada imagen de 1400 x 800 tarda cerca de un minuto.

## Qué ayudaría para afinar el modelo

Fotos o video del exterior del NM-02 (frente, costado, puertas), de la cabina, del interior y de los bogies, además de la cantidad real de puertas por coche y la imagen exterior vigente.
