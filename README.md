# Radar en Salud Pública

Boletín semanal de evidencia en salud pública, epidemiología y metodología de la
investigación, dirigido a la comunidad universitaria y al público general.

Sitio: https://radarsaludpublica.cl

## Cómo funciona

Cada lunes, una tarea automatizada ejecuta nueve búsquedas fijas en PubMed, aplica criterios de
selección definidos de antemano y redacta las fichas. Tres búsquedas miran los últimos siete días y
seis los últimos catorce. PubMed es la única fuente. El detalle está en la página
[Cómo se arma este boletín](https://radarsaludpublica.cl/como-se-arma).

La página declara de forma permanente que se genera con inteligencia artificial y que nadie revisa
el resultado antes de publicarlo. Cloudflare Pages despliega el sitio con cada cambio.

## Estructura

```
index.html              portada, siempre la edición más reciente
ediciones/NN.html       ediciones archivadas, con dirección permanente
ediciones.js            lista única de ediciones: alimenta los enlaces "anterior" y
                        "siguiente", el menú de la portada y el archivo
archivo.html            todas las ediciones, por mes
como-se-arma.html       método, fuentes, transparencia y derechos de uso
404.html                página de error
herramientas/           programa que arma cada edición nueva
logo/                   logo y símbolo en SVG
robots.txt              indexación
sitemap.xml             mapa del sitio
_headers                cabeceras de seguridad y caché para Cloudflare Pages
```

## Al publicar una edición nueva

```
python3 herramientas/armar_edicion.py EDICION.html . SALIDA
```

El programa deja en la carpeta de salida la portada, la edición archivada, `ediciones.js` y
`sitemap.xml`. Si algo no cuadra, se detiene y explica por qué. Después hay que copiar esos archivos,
confirmar los cambios y subirlos.

Las ediciones archivadas no cambian de contenido. Excepciones: el 31 de diciembre de 2026 se
reescribieron comentarios de las ediciones 02 a 16 para dirigirlos a cualquier lector, y el 1 de
enero de 2027 se actualizó el diseño de todas.

## Derechos

Los artículos, títulos y resúmenes pertenecen a sus autores y editoriales. Los textos propios se
comparten bajo licencia [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.es), en la medida
en que existan derechos sobre ellos. El nombre y el logo no están incluidos.
