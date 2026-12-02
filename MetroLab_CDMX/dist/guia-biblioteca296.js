const recorridos = [
 {
  title: 'Observa la red y cambia de cámara',
  image: 'red.webp',
  alt: 'Ilustración de un tren al lado de un andén con estaciones numeradas en el mapa.',
  steps: ['En el menú, selecciona **Observar la red** y elige la Línea 1 o la Línea 8.',
   'Abre **Mapa** para elegir una estación por número. En **Cámaras**, alterna entre seguir el tren y caminar por el andén.',
   'Abre **Análisis eléctrico** para comparar velocidad, corriente y potencia. Usa la pausa del análisis para conservar las gráficas.']
 },
 {
  title: 'Conduce y prepara la parada',
  image: 'cabina.webp',
  alt: 'Ilustración de un pupitre con manipulador, velocímetro y mandos de puertas.',
  steps: ['Entra en **Tomar los mandos** y selecciona una línea. Consulta la lista de mandos de la cabina.',
   'Confirma el cierre de puertas y aplica tracción. Regula la velocidad y aplica freno de servicio al aproximarte.',
   'Detén el tren alineado con el andén. Comprueba el lado de apertura antes de operar las puertas.']
 },
 {
  title: 'Inspecciona el tren y practica en el taller',
  image: 'taller.webp',
  alt: 'Ilustración de un despiece con la carrocería arriba del bogie, el motor y el captador.',
  steps: ['En **Explorar la flota**, elige NM-22, NM-79 o MP-82. Usa el despiece para localizar el bogie, el motor y los captadores.',
   'En **Misiones de taller**, elige una práctica y sigue la lista de pasos. Abre **Herramientas** y selecciona el instrumento que indique la misión.',
   'Completa las comprobaciones de la práctica. Si te detienes, consulta la pista contextual y el control que aparece en pantalla.']
 },
 {
  title: 'Sigue la energía hasta el tren',
  image: 'energia.webp',
  alt: 'Ilustración del recorrido de la energía desde una torre a un transformador, un rectificador, la vía y su retorno.',
  steps: ['Abre **Alimentación eléctrica**. Cuando termine la carga, elige una etapa o selecciona el equipo en la maqueta 3D.',
   'Sigue la secuencia **acometida → transformación → rectificación → captación → retorno**. Compara barra guía y catenaria con el selector.',
   'En **Explorar subestaciones**, consulta el unifilar. En **Electrónica de potencia**, compara los modelos y gráficas de chopper, VVVF y rectificación.']
 },
 {
  title: 'Presenta el simulador y úsalo sin conexión',
  steps: ['En el menú, selecciona **Pantalla completa**. Pulsa **Iniciar recorrido automático** para presentar el sistema desde la vía hasta el PCC.',
   'En **Puestos Centrales de Control**, elige un edificio y un piso o entra a la sala de regulación.',
   'Para usar el ZIP, extrae todo y ejecuta **INICIAR_SIMULADOR.bat** en Windows con Python 3.10 o posterior. En macOS o Linux, ejecuta **python3 iniciar_simulador.py** desde la carpeta **MetroLab_CDMX**. Mantén abierto el servidor local.']
 }
];

const emphasize = text => text.replace(/\*\*([^*]+)\*\*/g,'<strong>$1</strong>');

export function montarGuia296(host) {
 host.innerHTML = `
  <header class="guia296-portada">
   <div><p class="guia296-subtitulo">Biblioteca</p><h2>Guía de uso del simulador</h2>
    <p>Elige una actividad para ver sus pasos. Las ilustraciones muestran qué buscar en cada vista.</p></div>
  </header>
  <div class="guia296-recorridos">${recorridos.map(({title,image,alt,steps},i)=>`
   <details ${i===0?'open':''}>
    <summary>${title}</summary>
    <div class="guia296-contenido">
     ${image?`<img src="./biblioteca/${image}" alt="${alt}" width="800" height="450" loading="lazy">`:''}
     <ol>${steps.map(step=>`<li>${emphasize(step)}</li>`).join('')}</ol>
    </div>
   </details>`).join('')}
  </div>`;
}
