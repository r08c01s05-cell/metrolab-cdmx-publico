# Acabados de los trenes (329)

Pedido: que todos los modelos tengan acabado metálico donde el tren real lo tiene, brillo en la pintura y vidrios translúcidos con reflejo, ahora y en los trenes que se agreguen después.

## Cómo funciona

- `dist/metro-render.js`: `enhanceMetroMaterials` marca el modelo con `userData.trainFinish329`. Solo los trenes pasan por ahí, así que andenes, personajes y equipos no cambian.
- `dist/material-realism110.js`: si el modelo trae esa marca, el refinado de materiales usa además las reglas de `dist/acabados329.js`. Un tren nuevo las recibe sin tocar nada, siempre que sus materiales tengan nombres con las palabras de siempre (laca, pintura, acero, cromado, tinte, vidrio, lustrosa).
- `dist/acabados329.js` (módulo nuevo):
  - Laca o pintura de carrocería: capa transparente de brillo alto (0.95, rugosidad 0.05), base lisa (0.26) y un toque metálico en el pigmento. Se baja el grano de cáscara de naranja del mapa de detalle. Las pinturas claras (puertas) llevan menos capa para que no se vean blancas.
  - Acero cepillado, acero, cromo, pasamanos y cobre: rugosidad más baja y más reflejo del entorno; el acero muy oscuro se aclara lo justo para que no se vea negro.
  - Piezas que el modelo ya traía con metal propio (marcos de ventana, puertas metálicas, rejillas) y que la regla general dejaba en plástico liso: conservan su metal.
  - Molduras lustrosas: conservan su metal y ganan reflejo, sin volverse espejo.
  - Carrocería plateada (NM-02): metal medio con capa fina.
  - Neumáticos, butacas, aisladores cerámicos, lentes y botones: se clasifican como hule, asiento, cerámica o plástico liso.
  - Vidrio y tintes: más lisos, con efecto Fresnel (casi transparentes de frente y más reflectantes de lado). Cada tinte conserva su opacidad propia.
- `dist/render-environment122.js` (solo el entorno del taller y el patio): franjas verticales de luz de estudio en las cuatro paredes. Antes los costados del tren reflejaban un fondo oscuro uniforme y ni la laca ni el metal mostraban brillo. El entorno de andén no cambia.

## Lo que no se hizo en esta revisión

- Curvas y formas: solo el NM-73 y el NE-92 tienen frente redondeado a partir de fotos. El resto (NM-22, NM-79, MP-82, NM-02, NM-83A) sigue con su geometría; rehacer sus frentes y esquinas es trabajo de modelado por tren y va en revisiones aparte.
- Los valores salen de ajuste a ojo con render por software, no de mediciones de pintura o metal reales.

## Pruebas

`scripts/verificar_acabados329.cjs` (navegador, sin dibujar): en los siete trenes, la pintura de carrocería lleva laca con capa transparente, los metales siguen siendo metal con reflejo del entorno, hay vidrio con efecto Fresnel, los asientos no se vuelven laca y ningún material tiene parámetros inválidos. Se ajustaron las pruebas de laca de las revisiones 321 y 327 a la rugosidad nueva. Todo comprobado con render por software, sin GPU ni medición de cuadros por segundo.
