(() => {
  const root = document.getElementById('corte-electrico-metro');
  const system = root.querySelector('[data-system]');
  const etapas = [...root.querySelectorAll('[data-etapa]')];
  let etapa = 'cfe';
  const detail = root.querySelector('[data-detail]');
  const data = {
    l1: { high:'230 kV CA', medium:'15 kV CA', dc:'750 V CC', seat:'Subestación receptora', secondary:'571 V CA', example:'Grupo de 12 pulsos documentado por el IPN.' },
    l8: { high:'230 kV CA', medium:'23 kV CA', dc:'750 V CC', seat:'Subestación receptora', secondary:'540 V CA', example:'Grupo documentado por la UNAM.' },
    lb: { high:'230 kV CA', medium:'23 kV CA', dc:'750 V CC', seat:'SEAT Oceanía' },
    la: { high:'23 kV CA', medium:'23 kV CA', dc:'750 V CC', seat:'Cabecera de línea', overhead:true, mediumOnly:true },
    l12: { high:'230 kV CA', medium:'23 kV CA', dc:'1 500 V CC', seat:'Subestación receptora', overhead:true, secondary:'1 182 V CA', example:'Caso de tracción aérea según el anexo aportado.' },
    hist: { high:'85 kV CA', medium:'15 kV CA', dc:'750 V CC', seat:'Buen Tono histórico', secondary:'571 V CA', example:'Grupo de referencia del anexo aportado.' }
  };
  function update() {
    const s = data[system.value];
    const descriptions = {
      cfe:'Acometida de alta tensión · '+s.high+'. '+(system.value==='l1'?'Las torres y el pórtico ilustran la red externa. El enlace a la subestación receptora es subterráneo.':'La acometida se muestra de forma esquemática.')+
        (s.mediumOnly?'':' En la vista 3D, las torres tienen una altura ilustrativa de unos 24 m.'),
      seat:s.seat+' · '+(s.mediumOnly?'recepción y distribución en '+s.medium:s.high+' → '+s.medium)+'.',
      cable:'Alimentador enterrado · '+s.medium+' hasta el grupo de tracción.',
      tr:'El transformador de tracción reduce la alimentación de '+s.medium+' antes de la rectificación. '+(s.secondary?'El secundario de referencia es de '+s.secondary+'. '+s.example:'La tensión secundaria queda pendiente de verificar.'),
      rec:'Rectificador y disyuntor · conversión a '+s.dc+' y protección de la salida hacia la vía.',
      track:(s.overhead?'Catenaria y pantógrafo':'Barra guía lateral y zapata')+' · '+s.dc+'.',
      return:'Retorno de tracción · los rieles conducen la corriente hacia el polo negativo del rectificador.',
      aux:'Alumbrado y fuerza · derivación en '+s.medium+' para los servicios de estación.'
    };
    const valores = {
      cfe:s.high, seat:s.mediumOnly?s.medium:s.high+' → '+s.medium, cable:s.medium,
      tr:s.secondary?s.medium+' → '+s.secondary+' (ejemplo)':s.medium, rec:s.dc, track:s.dc, aux:s.medium
    };
    for (const boton of etapas) {
      boton.setAttribute('aria-pressed',String(boton.dataset.etapa===etapa));
      const lectura = boton.querySelector('[data-valor]');
      if (lectura) lectura.textContent=valores[boton.dataset.etapa];
    }
    detail.textContent = descriptions[etapa];
    root.dispatchEvent(new CustomEvent('maqueta:seleccion',{detail:{sistema:system.value,etapa,...s}}));
  }
  for (const boton of etapas) {
    boton.addEventListener('click',() => {
      etapa=boton.dataset.etapa;
      update();
    });
  }
  system.addEventListener('change',update);
  root.addEventListener('maqueta:consultar',update);
  update();
})();
