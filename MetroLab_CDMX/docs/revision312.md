# Revisión 312: efectos visuales en todo el simulador

Qué se hizo, qué ya existía, qué se dejó fuera a propósito y qué se comprobó. Todo el código nuevo está en `dist/visual-effects312.js`. Los archivos protegidos (`scripts/protegidos213.json`) no se tocaron.

## Cómo quedó cada efecto

1. Ruido procedural, mapa normal y mapa de rugosidad (efectos 1, 2 y 3). Ya existían en `surface-detail205.js` y `material-realism110.js`. No se duplicaron. Los materiales nuevos pasan por la misma cadena.
2. Oclusión ambiental (4). Pasada propia en espacio de pantalla, a media resolución, con 10 muestras en calidad equilibrada y 16 en cinematográfica, más dos desenfoques que respetan la profundidad. El radio se ajusta por vista (más corto en el corte de energía y en el visor de potencia).
3. Sombras direccionales suaves (5). Las escenas de inspección ya las tenían (PCFSoft). En la estación principal siguen apagadas, igual que antes: el sol no está configurado para que todos los objetos reciban sombra y activarlo cambiaría el costo de cada cuadro. La oclusión ambiental aporta el oscurecimiento de contacto.
4. Dispersión subsuperficial (6). Aproximación en el material: una banda gaussiana en el terminador de la luz direccional, con tinte cálido para piel. Se aplica a tela, asientos, lona, hule, piel, cabello y cuero. No se aplica a vidrio ni a pisos.
5. Reflexión planar (7) y cáusticas de agua (8). Omitidas, tal como se acordó.
6. Luz de borde Fresnel (9). Término `pow(1 - N·V, 3)` multiplicado por la luz recibida, con un tono frío. Pintura, tela, hule, piel, cabello, cuero y paneles, con intensidades distintas. Metales, vidrio y pisos quedan fuera.
7. Niebla volumétrica (10). Es una aproximación: niebla exponencial por altura, con la profundidad óptica calculada en forma cerrada a lo largo del rayo, y un brillo de dispersión hacia el sol. No hay volumen real.
8. Brillo emisivo (11). Bloom en cadena (3 niveles en equilibrada, 4 en cinematográfica) con umbral sobre el valor ya tonificado. El cielo se excluye usando la profundidad.
9. Tonos ACES (12). Se parchó el trozo de tonos ACES de three para mezclar la curva original con una variante que conserva el matiz (mitad y mitad) y subir la saturación 5 %. Las vistas calibradas con Neutral reciben una ganancia de exposición de 0.85.

## Dónde se aplica

La entrada común es `photographicRenderer130`, que usan taller, depósito, estación, mantenimiento (102), rectificador y laboratorio de fallas. Además se conectó a mantenimiento 87, edificio PCC, corte de energía, visor de potencia y visor 3D de alimentación.

Se saltan solos, sin error: la calidad "performance", los renders a textura, el overlay de cabina (`autoClear` apagado), las cámaras ortográficas (túnel), los lienzos transparentes (recorrido y potencia) y los tamaños fuera de 64 a 4096 px. Las miniaturas de `train-info136` solo reciben el parche de tonos. Si la tubería falla, el render vuelve al camino original.

## Interruptores

- `?efectos=0` apaga la tubería de pantalla, el borde Fresnel y la dispersión.
- `?tono=neutral` devuelve el mapeo de tonos Neutral.
- `setFx312({post, ao, bloom, fog, rim, sss, aces})` desde la consola; se guarda en `localStorage` (`metro-fx312`).
- `fxStatus312(renderer)` informa si la tubería está activa o cayó en respaldo.

## Cómo funciona la tubería

`installFx312` envuelve `renderer.render` una sola vez por renderizador. La escena se dibuja en un objetivo RGBA8 con MSAA de 4 muestras, marcado como objetivo de pantalla (el mismo recurso que usa WebXR en three), de modo que ACES y sRGB se aplican por muestra antes de resolver el MSAA. Con HDR en el resolve aparecían puntos blancos en rejillas y piezas delgadas. Con este camino, el resultado de tonos es idéntico píxel a píxel al camino sin tubería. La composición final suma oclusión, niebla y bloom en espacio de pantalla.

## Riesgos conocidos

- ACES cambia el color de los elementos de línea y de señalética. Se calibró con números (rosa y naranja, ver la tabla), pero conviene mirar cada línea con ojos humanos antes de la presentación.
- Los blancos se oscurecen un poco por el hombro de ACES (de 232 a unos 212 en una muestra).
- Los valores de oclusión, niebla, bloom, borde y dispersión son valores de partida, no medidos contra fotografías.
- El orden de las cadenas de `onBeforeCompile` importa: primero superficie 205, luego efectos 312. `verificar_realismo205` lo comprueba.

| Muestra | Original (Neutral) | Con ACES híbrido |
|---|---|---|
| Rosa F04E98 | 240, 78, 152 | 241, 75, 156 |
| Naranja del tren | 242, 140, 40 | 239, 145, 20 |

## Qué se comprobó y sus límites

Todo se verificó por software (SwiftShader en Chrome, sin GPU). No hay medición de cuadros por segundo ni de rendimiento en una tarjeta gráfica real, y no se afirma fotorrealismo.

- `scripts/verificar_efectos312.mjs` (lógica, sin GL): el parche de ACES se aplica una vez, los materiales encadenan sin romper las claves de caché, los clones heredan igual, vidrio y pisos quedan sin efecto, los renderizadores simulados no se tocan, los respaldos funcionan y la ganancia de exposición se aplica y se restituye.
- `scripts/verificar_efectos312.cjs` (WebGL por software): escena sintética con piso, caja, esfera de piel y lámpara. Comprueba que los programas compilan, que los tonos con la tubería son idénticos a los de sin tubería, que la oclusión solo oscurece (hasta 54 niveles en la suma de canales bajo la esfera), que el bloom solo aclara (hasta 117 en la suma de canales junto a la lámpara), que el cielo no cambia y que las llamadas de dibujo suben 9 en equilibrada (4 a 13) y 11 en cinematográfica (4 a 15).
- Activos reales (tren MP82, subestación, andén): programas válidos, sin errores de consola, +9 a +11 llamadas de dibujo en equilibrada.
- Regresiones que pasan: imports122, referencias213, realismo205, materiales185, materiales194, fluidez202, fluidez222, controles181, anden181, tren_montado156, conduccion177, edificio_pcc265, diseno_pcc290, alimentacion216, energia249, energia250, superficie209, afluencia210, fallos217.
- Fallan igual en la base, sin relación con este cambio: escenas122, interfaz105, mantenimiento125, realismo130 (más adelante, en `finishProfiles124`), materiales110, acabados124, calidad100. `verificar_auditoria122` se canceló por falta de memoria y no se evaluó.
- No se hizo una prueba de humo de `index.html` completo.

## Caché

`scripts/sync-runtime331.py` llevó los módulos cambiados a `?v=331`. `visual-effects312.js` se queda en `?v=312` porque es nuevo. Se actualizó el import diferido de `dist/alimentacion/activar-3d.js`. `scripts/verificar_realismo205.mjs` importaba `surface-detail205.js?v=205` fijo y ahora usa `?v=331`.
