# Blog semanal automático de AtencionPrimaria.org

Alex pidió el 5/12/2026: «automatizar las publicaciones en el blog, una cada semana, que se vayan acumulando con las ya editadas sin borrar las antiguas». Una tarea programada publica una entrada nueva cada semana, sin pedir confirmación.

## Regla de oro: solo se añade

- Cada entrada nueva es un archivo nuevo en `_build/blog-semanal/AAAA-MM-DD-slug-es.json` (fecha de hoy).
- No toques `_build/data/blog.json`, `_build/data/blog2.json` ni ningún archivo ya existente de `_build/blog-semanal/`. Las entradas antiguas no se borran ni se reescriben nunca.
- El generador (`_build/build.py`) suma todas las entradas y las ordena por fecha. La nueva sale la primera en /blog/, en la portada, en el RSS (feed.xml), en el sitemap y en el buscador.

## Formato del archivo (el mismo que las entradas de blog2.json)

```json
{
  "slug_es": "slug-en-castellano", "slug_en": "slug-in-english",
  "fecha": "AAAA-MM-DD",
  "categoria_es": "…", "categoria_en": "…",
  "img_query": "palabras en inglés para la foto",
  "foto": { "id": "…", "raw": "https://images.unsplash.com/photo-…", "alt_es": "…", "alt_en": "…", "author": "…", "author_url": "https://unsplash.com/@…", "page": "https://unsplash.com/photos/…", "w": 0, "h": 0 },
  "es": { "titulo": "…", "resumen": "1-2 frases", "lead": "entradilla", "claves": ["3 ideas clave"], "secciones": [ { "h": "Subtítulo", "p": ["párrafo", "párrafo"] } ] },
  "en": { "titulo": "…", "resumen": "…", "lead": "…", "claves": ["…"], "secciones": [ { "h": "…", "p": ["…"] } ] },
  "fuentes": [ { "t": "Título real", "org": "Organismo o revista", "year": 2026, "url": "https://…" } ],
  "relacionadas": ["slug_es de fichas existentes"]
}
```

- Categorías: usa una de las que ya existen (míralas con `python3 -c "import json;print(sorted({b['categoria_es'] for b in json.load(open('_build/data/blog.json'))+json.load(open('_build/data/blog2.json'))}))"`), con su traducción.
- `relacionadas`: 3-5 `slug_es` de fichas que existan (los nombres de archivo y `slug_es` de `_build/fichas/*.json` y `_build/fichas2/*.json`).
- `foto`: una foto de Unsplash (conector Unsplash, `search_photos`) que no se haya usado ya en la web (compara el `id` con `_build/data/fotos.json`, `fotos-override.json`, los `foto` de fichas2, blog2 y blog-semanal). Si no hay conector de Unsplash, quita el campo `foto`: la entrada usa la imagen genérica del blog.

## Contenido

- Unas 600-900 palabras por idioma, en castellano de España y en inglés británico, tono divulgativo para el público general y para profesionales de atención primaria.
- Temas útiles y actuales de atención primaria, alternando tipos semana a semana: novedad contrastada (guía, informe del Ministerio, OMS, semFYC, SEMERGEN, SEMG, FAECAP, NICE, campaña de vacunación…), día mundial o campaña próxima, duda frecuente en la consulta, consejo práctico, equipo y profesión, comunidad, historia.
- No repitas tema: lee antes los títulos de blog.json, blog2.json y blog-semanal/.
- Si es noticia, confírmala con WebSearch en al menos dos fuentes fiables (mejor la oficial). Si no se puede confirmar, elige otro tema.
- Rigor: nada inventado, 2-5 fuentes reales y comprobables (sin DOI ni URL inventados; si dudas, cita sin URL), sin consejos personalizados; en urgencias, 112.

## Generar, comprobar y publicar

1. `python3 _build/build.py` (debe terminar con «páginas N fuentes M» y N debe subir en 2) y `python3 _build/checklinks.py` (0 enlaces rotos).
2. `git add -A`, commit «Blog: <título>» con las líneas Co-Authored-By y Claude-Session habituales, y push a `main` (y también a la rama de trabajo si existe). Nunca force push.
3. Despliega con Hostinger `hosting_git_deploy-website-repository` (username u235595016, domain atencionprimaria.org, repository_url https://github.com/sosarme-hue/atencionprimaria.git, branch main, sin directory).
4. Comprueba con `hosting_files_list-website-and-directories` (directory `blog`, max_depth 1) que aparece la carpeta nueva: el despliegue puede decir «up to date» aunque sí haya hecho pull.
5. Nunca borres public_html ni img/, nunca uses `hosting_websites_deploy-static-site-archive`. Si algo falla, no publiques a medias y explica qué pasó.
