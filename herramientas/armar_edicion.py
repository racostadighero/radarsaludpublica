#!/usr/bin/env python3
"""Arma los archivos del sitio a partir de la edición publicada en claude.ai.

Uso:  python3 armar_edicion.py EDICION.html CARPETA_DEL_SITIO CARPETA_DE_SALIDA

Lee el HTML de la edición y usa como plantilla la portada y la última edición archivada.
Escribe en la salida: index.html, ediciones/NN.html, ediciones.js y sitemap.xml.
No modifica la carpeta del sitio. Si algo no cuadra, se detiene y dice qué es.
"""
import argparse, datetime, glob, html, json, os, re, sys

MESES = {m: i for i, m in enumerate('enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split(), 1)}
SECCIONES = {'onco': ('Cáncer y políticas', 'Cáncer'), 'sist': ('Sistemas y servicios', 'Sistemas'),
             'eco': ('Economía de la salud', 'Economía'), 'epi': ('Epidemiología', 'Epidemiología'),
             'met': ('Métodos y datos', 'Métodos')}
NOTA_MAX = 600


def alto(msg):
    sys.exit('DETENIDO: ' + msg)


def uno(patron, texto, que):
    r = re.findall(patron, texto, re.S)
    if len(r) != 1:
        alto(f'se esperaba una vez «{que}» y aparece {len(r)}.')
    return r[0]


def cambiar(patron, nuevo, texto, que):
    t, n = re.subn(patron, lambda _: nuevo, texto, flags=re.S)
    if n != 1:
        alto(f'la plantilla debía tener una vez «{que}» y tiene {n}.')
    return t


def legible(t):
    """Pasa las entidades a letras, salvo las que protegen el HTML."""
    return re.sub(r'&(#?\w+);', lambda m: m[0] if m[1] in ('amp', 'lt', 'gt', 'quot', 'nbsp', '#38', '#60', '#62') else html.unescape(m[0]), t)


def plano(t):
    return re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', '', t))).strip()


def leer_edicion(ruta):
    t = legible(open(ruta, encoding='utf-8').read())
    spans = [plano(s) for s in re.findall(r'<span>(.*?)</span>', uno(r'<div class="edicion">(.*?)</div>', t, 'cabecera de la edición'), re.S)]
    if len(spans) != 3:
        alto('la cabecera no tiene número, fechas y conteo.')
    n = uno(r'^Edición (\d+)$', spans[0], 'número de edición').zfill(2)
    d = re.search(r'(\d+) de (\w+) de (\d{4})$', spans[1]) or alto('no se entiende el rango de fechas: ' + spans[1])
    c = re.match(r'(\d+) artículos seleccionados de (\d+) registros encontrados$', spans[2]) or alto('no se entiende el conteo: ' + spans[2])
    temas = re.findall(r'<section class="tema" id="sec-(\w+)".*?</section>', t, re.S)
    for k in temas:
        if k not in SECCIONES:
            alto(f'hay una sección nueva («{k}») que este programa no conoce.')
    cuerpo = re.findall(r'<section class="tema".*?</section>', t, re.S)
    busq = uno(r'(<section class="busqueda".*?</section>)', t, 'panel de búsquedas')
    lista = uno(r'(<ul class="consultas">.*?</ul>)', busq, 'lista de búsquedas')
    nota = re.sub(r'^\s*<b>.*?</b>', '', uno(r'<div class="pendiente">(.*?)</div>', t, 'nota de la edición'), count=1, flags=re.S)
    e = dict(n=n, spans=spans, cierre=datetime.date(int(d[3]), MESES[d[2]], int(d[1])), arts=int(c[1]), reg=int(c[2]),
             temas=[(k, b.count('<article')) for k, b in zip(temas, cuerpo)], cuerpo='\n\n  '.join(cuerpo),
             esencial=uno(r'(<section class="esencial".*?</section>)', t, 'destacados'), lista=lista,
             totales=uno(r'(<p class="totales">.*?</p>)', busq, 'fechas de las búsquedas'), nota=re.sub(r'\s+', ' ', nota).strip(),
             pie=re.sub(r'\s+', ' ', re.sub('<[^>]+>', '', uno(r'<p class="pie">(.*?)</p>', t, 'pie de página'))).strip(),
             corta=re.sub(r'^· | · esta edición$', '', plano(uno(r'<a class="actual"[^>]*>.*?<span class="fecha">(.*?)</span>', t, 'edición actual en el menú'))))
    e['busquedas'] = lista.count('<li>')
    suma = sum(int(x.replace('.', '')) for x in re.findall(r'<span class="n">\s*([\d.]+) registros?', lista))
    if suma != e['reg']:
        alto(f'las búsquedas suman {suma} registros y la cabecera dice {e["reg"]}.')
    if sum(k for _, k in e['temas']) != e['arts']:
        alto(f'hay {sum(k for _, k in e["temas"])} fichas y la cabecera dice {e["arts"]}.')
    for f in re.findall(r'<article.*?</article>', e['cuerpo'], re.S):
        if 'pubmed.ncbi.nlm.nih.gov' not in f or 'class="porque"' not in f:
            alto('una ficha no tiene enlace a PubMed o comentario: ' + plano(f)[:90])
    for a in re.findall(r'href="#(f-\d+)"', e['esencial']):
        if f'id="{a}"' not in e['cuerpo']:
            alto(f'un destacado apunta a una ficha que no existe ({a}).')
    visible = plano(e['esencial'] + e['cuerpo'] + e['nota'])
    for p in ('FEI', 'Roberto', 'tu propuesta', 'tu sublínea', 'tus tesistas', 'tu curso'):
        if re.search(rf'\b{p}\b', visible):
            alto(f'el texto público menciona «{p}»; hay que reescribirlo.')
    if len(plano(e['nota'])) > NOTA_MAX:
        alto(f'la nota de la edición tiene {len(plano(e["nota"]))} caracteres; el máximo es {NOTA_MAX}. Resúmela y vuelve a ejecutar.')
    return e


def sobre(e, pre):
    f = ''.join(f'      <li style="--k:{k};--c:var(--t-{s})"><b>{k}</b> {SECCIONES[s][1]}</li>\n' for s, k in e['temas'])
    return f'''<section class="sobre" id="sobre">
    <h2>Sobre esta edición</h2>
    <ol class="embudo">
      <li><b>{e['busquedas']}</b><span>búsquedas</span></li>
      <li><b>{e['reg']}</b><span>registros encontrados</span></li>
      <li><b>{e['arts']}</b><span>artículos seleccionados</span></li>
    </ol>
    <ul class="reparto" aria-label="Artículos por sección">
{f}    </ul>
    <p>{e['nota']}</p>
    <details class="plegado">
      <summary>Ver las búsquedas y sus fechas</summary>
      {e['lista']}
      {e['totales']}
    </details>
    <p><a href="{pre}como-se-arma.html">Cómo se arma este boletín →</a></p>
  </section>'''


def rellenar(t, e, pre):
    t = cambiar(r'<div class="edicion">.*?</div>', '<div class="edicion">\n' + ''.join(f'      <span>{s}</span>\n' for s in e['spans']) + '    </div>', t, 'cabecera')
    t = cambiar(r'<section class="esencial".*?</section>', e['esencial'], t, 'destacados')
    t = cambiar(r'<section class="tema".*(?=\n\s*(?:<!--[^>]*-->\s*)?<section class="sobre")', e['cuerpo'] + '\n', t, 'fichas')
    t = cambiar(r'<section class="sobre".*?</section>', sobre(e, pre), t, 'sobre esta edición')
    t = cambiar(r'(?<=<p class="pie">).*?(?= · <a href="[^"]*#derechos">)', e['pie'], t, 'pie')
    return re.sub(r'data-edicion="\d+"', f'data-edicion="{e["n"]}"', t)


def main():
    a = argparse.ArgumentParser(); a.add_argument('edicion'); a.add_argument('sitio'); a.add_argument('salida')
    a.add_argument('--rehacer', action='store_true', help='permite volver a armar una edición que ya existe')
    a = a.parse_args(); e = leer_edicion(a.edicion); n = e['n']
    leer = lambda p: open(os.path.join(a.sitio, p), encoding='utf-8').read()
    js = leer('ediciones.js'); previas = re.findall(r'"n": "(\d+)"', js)
    if n in previas and not a.rehacer:
        alto(f'la edición {n} ya está en el sitio; no hay nada nuevo.')
    if n not in previas and int(n) != int(previas[0]) + 1:
        alto(f'la edición {n} no sigue a la {previas[0]}.')
    portada = rellenar(leer('index.html'), e, '')
    menu = '\n'.join(f'      <li><a href="#sec-{s}">{SECCIONES[s][0]}</a></li>' for s, _ in e['temas'])
    portada = cambiar(r'(?<=<ul class="nav-sec">\n).*?(?=\n\s*<li class="info primera">)', menu, portada, 'menú de secciones')
    vieja = sorted(os.path.basename(p)[:-5] for p in glob.glob(os.path.join(a.sitio, 'ediciones', '*.html')))[-1]
    arch = rellenar(leer(f'ediciones/{vieja}.html'), e, '../')
    i = arch.index('</head>')
    arch = arch[:i].replace(f'Edición {vieja}', f'Edición {n}').replace(f'/ediciones/{vieja}"', f'/ediciones/{n}"') + arch[i:]
    mapa = leer('sitemap.xml')
    if n not in previas:
        tema = plano(uno(r'^.*?<strong>(.*?)</strong>', e['esencial'], 'primer destacado'))
        fila = json.dumps(dict(n=n, fecha=e['corta'], cierre=str(e['cierre']), arts=e['arts'], tema=tema), ensure_ascii=False)
        js = cambiar(r'const EDICIONES = \[\n', f'const EDICIONES = [\n  {fila},\n', js, 'lista de ediciones')
        hoy = str(e['cierre'] + datetime.timedelta(days=1))
        bloque = uno(rf'(  <url>\s*<loc>[^<]*/ediciones/{vieja}(?:\.html)?</loc>.*?</url>\n)', mapa, 'última edición en el mapa')
        nuevo = re.sub(r'<lastmod>.*?</lastmod>', f'<lastmod>{hoy}</lastmod>', bloque.replace(f'/ediciones/{vieja}', f'/ediciones/{n}'))
        mapa = mapa.replace(bloque, nuevo + bloque)
        for u in ('/', '/archivo'):
            mapa = cambiar(rf'(?<=<loc>https://radarsaludpublica\.cl{u}</loc>)\s*<lastmod>.*?</lastmod>', f'\n    <lastmod>{hoy}</lastmod>', mapa, 'fecha de ' + u)
    for f, t in {'index.html': portada, f'ediciones/{n}.html': arch}.items():
        for x in ('section', 'article', 'div', 'ul', 'p'):
            if len(re.findall(rf'<{x}[\s>]', t)) != t.count(f'</{x}>'):
                alto(f'{f}: etiquetas <{x}> sin cerrar.')
        if t.count('<article') != e['arts'] or f'data-edicion="{n}"' not in t:
            alto(f'{f}: no quedó completo.')
    for f, t in {'index.html': portada, f'ediciones/{n}.html': arch, 'ediciones.js': js, 'sitemap.xml': mapa}.items():
        d = os.path.join(a.salida, f); os.makedirs(os.path.dirname(d), exist_ok=True)
        open(d, 'w', encoding='utf-8').write(t)
    cortados = len(re.findall(r'(?:…|\.\.\.)\s*</a>\s*</h3>', e['cuerpo']))
    print(f'LISTO: edición {n}, {e["spans"][1]}. {e["arts"]} artículos de {e["reg"]} registros.')
    print(f'Archivos: index.html, ediciones/{n}.html, ediciones.js, sitemap.xml')
    if cortados:
        print(f'AVISO: {cortados} títulos siguen cortados con puntos suspensivos.')


if __name__ == '__main__':
    main()
