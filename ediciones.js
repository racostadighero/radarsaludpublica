/* Lista única de ediciones del Radar en Salud Pública.
   Para publicar una edición nueva basta con agregar una línea al comienzo de la lista:
   de aquí salen los enlaces "anterior" y "siguiente", las ediciones recientes del menú y archivo.html.
   n: número · fecha: rango corto · cierre: último día de la semana (AAAA-MM-DD)
   arts: número de artículos · tema: primer destacado de la edición (puede ir vacío) */
const EDICIONES = [
  {"n": "16", "fecha": "21–27 dic 2026", "cierre": "2026-12-27", "arts": 18, "tema": "Una advertencia de cáncer en la botella, mirada como experimento natural"},
  {"n": "15", "fecha": "14–20 dic 2026", "cierre": "2026-12-20", "arts": 18, "tema": "Comprar cirugías afuera no es una sola cosa"},
  {"n": "14", "fecha": "7–13 dic 2026", "cierre": "2026-12-13", "arts": 18, "tema": "Dos métodos que casi nunca se usan juntos"},
  {"n": "13", "fecha": "30 nov – 6 dic 2026", "cierre": "2026-12-06", "arts": 18, "tema": "Cuando la política entra por tandas, el ensayo diana es escalonado"},
  {"n": "12", "fecha": "23–29 nov 2026", "cierre": "2026-11-29", "arts": 18, "tema": "Después del test positivo, la fila también es desigual"},
  {"n": "11", "fecha": "16–22 nov 2026", "cierre": "2026-11-22", "arts": 18, "tema": "El PSA se pide sin programa detrás"},
  {"n": "10", "fecha": "9–15 nov 2026", "cierre": "2026-11-15", "arts": 18, "tema": "La detección precoz de próstata admite tres políticas distintas"},
  {"n": "09", "fecha": "2–8 nov 2026", "cierre": "2026-11-08", "arts": 18, "tema": "El dato administrativo puede no aguantar la pregunta causal"},
  {"n": "08", "fecha": "26 oct – 1 nov 2026", "cierre": "2026-11-01", "arts": 18, "tema": "El intervalo de derivación, leído por territorio"},
  {"n": "07", "fecha": "19–25 oct 2026", "cierre": "2026-10-25", "arts": 18, "tema": "El tiempo de espera como variable de resultado"},
  {"n": "06", "fecha": "12–18 oct 2026", "cierre": "2026-10-18", "arts": 16, "tema": ""},
  {"n": "05", "fecha": "5–11 oct 2026", "cierre": "2026-10-11", "arts": 16, "tema": ""},
  {"n": "04", "fecha": "28 sep – 4 oct 2026", "cierre": "2026-10-04", "arts": 16, "tema": ""},
  {"n": "03", "fecha": "21–27 sep 2026", "cierre": "2026-09-27", "arts": 16, "tema": ""},
  {"n": "02", "fecha": "14–20 sep 2026", "cierre": "2026-09-20", "arts": 18, "tema": ""}
];

(() => {
  const base = new URL('.', document.currentScript.src).href;
  const el = (tag, clase, texto) => {
    const e = document.createElement(tag);
    if (clase) e.className = clase;
    if (texto) e.textContent = texto;
    return e;
  };
  const ruta = (e) => base + (e === EDICIONES[0] ? 'index.html' : 'ediciones/' + e.n + '.html');

  /* Anterior y siguiente */
  for (const nav of document.querySelectorAll('[data-edicion]')) {
    const i = EDICIONES.findIndex((e) => e.n === nav.dataset.edicion);
    if (i < 0) continue;
    const enlace = (e, clase, rotulo, rel) => {
      const a = el('a', clase);
      a.href = ruta(e);
      a.rel = rel;
      a.append(el('span', 'rotulo', rotulo), el('span', 'destino', 'Edición ' + e.n), el('span', 'cuando', e.fecha));
      return a;
    };
    if (EDICIONES[i + 1]) nav.prepend(enlace(EDICIONES[i + 1], 'ant', '← Anterior', 'prev'));
    if (i > 0) nav.append(enlace(EDICIONES[i - 1], 'sig', 'Siguiente →', 'next'));
  }

  /* Menú de la portada: las cuatro más recientes */
  const recientes = document.getElementById('ediciones-recientes');
  if (recientes) for (const e of EDICIONES.slice(1, 5)) {
    const li = el('li'), a = el('a', '', 'Edición ' + e.n);
    a.href = ruta(e);
    a.append(el('span', 'fecha', e.fecha));
    li.append(a);
    recientes.append(li);
  }

  /* En el celular, el símbolo aparece en la barra cuando el logo sale de la pantalla */
  const barra = document.querySelector('.nav'), logo = document.querySelector('#inicio .logo');
  if (barra && logo) new IntersectionObserver(([x]) => barra.classList.toggle('fija', !x.isIntersecting)).observe(logo);

  /* Archivo completo, por mes */
  const archivo = document.getElementById('archivo-completo');
  if (archivo) {
    let mes = '', lista;
    for (const e of EDICIONES) {
      const [a, m] = e.cierre.split('-');
      if (a + m !== mes) {
        mes = a + m;
        const nombre = new Date(+a, +m - 1, 1).toLocaleDateString('es-CL', { month: 'long' });
        const s = el('section', 'mes');
        lista = el('ul');
        s.append(el('h2', '', nombre[0].toUpperCase() + nombre.slice(1) + ' ' + a), lista);
        archivo.append(s);
      }
      const li = el('li'), k = el('a');
      k.href = ruta(e);
      k.append(el('span', 'num', e.n), el('span', 'cuando', e.fecha + (e === EDICIONES[0] ? ' · actual' : '')),
        el('span', 'tema-ed', e.tema || e.arts + ' artículos'));
      li.append(k);
      lista.append(li);
    }
  }
})();
