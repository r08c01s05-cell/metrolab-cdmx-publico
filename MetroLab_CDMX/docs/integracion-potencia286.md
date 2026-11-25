# Integración local de electrónica de potencia

- La rama reúne las revisiones de electrónica `d7c6bf2`, `8df21ad` y `12647a1` con la base `3887cf4` que contiene el terreno y las estaciones exteriores.
- El menú añade **08 Electrónica de potencia**. El laboratorio muestra la ubicación ilustrativa por coche, símbolos, modelos 3D y gráficas de chopper, VVVF y rectificación. Para los rectificadores reutiliza el cálculo del reactor de equilibrio. A 60 Hz se muestran 360 Hz en un puente y 720 Hz con dos puentes desfasados 30°.
- El análisis eléctrico, el unifilar y la consola de regulación identifican datos documentados, referencias y parámetros didácticos. Los 10 000 A identifican la suma indicativa de las corrientes de motor que usa el escenario. La cifra de 525 V del prototipo no se incorpora como límite normativo.

## Auditoría de los prototipos

| Prototipo | Resultado |
| --- | --- |
| Panel de ingeniería STC | Alimentación, caída de tensión, frenado, peralte y señalización ya tienen vistas funcionales. El panel sigue disponible localmente como presentación, incluida su demostración de freno de resorte. |
| Reserva de alimentación | Su maqueta y fichas tienen continuidad en el módulo activo de alimentación. Se preservó el módulo activo con el terreno ampliado y sus guías. |
| Reserva de electrónica | El laboratorio integrado aporta las fichas de equipos, símbolos y gráficas interactivas. Se conservó el prototipo local para referencia. |

Las cédulas editables y sus exportaciones se conservan en el unifilar existente. Los prototipos quedan fuera del commit que integra el laboratorio.
