# Encargo: fotos de Unsplash para AtencionPrimaria.org

Portal educativo sobre atención primaria de salud (centros de salud, medicina de familia, enfermería, comunidad). Necesitamos UNA foto adecuada por clave.

Entrada: un archivo de lote JSON {clave: {"query": "consulta en inglés", "topic": "título de la ficha en inglés"}}.

Para cada clave:
1. Usa la herramienta mcp__Unsplash__search_photos con una consulta corta y concreta en inglés (puedes mejorar la propuesta; piensa en una imagen realista y respetuosa que ilustre el tema), per_page 4, orientation "landscape", content_filter "high". Si hace falta, prueba otra consulta.
2. Elige la foto que mejor ilustre el tema. Evita: imágenes sangrientas, desnudos, logos, texto grande, marcas visibles, personas en situación indigna, estereotipos. Prefiere personas reales en contextos de salud cotidianos, naturaleza o objetos claros. No repitas la misma foto (id) en dos claves del lote.
3. No hace falta llamar a download_asset.

Salida: escribe /home/user/atencionprimaria/_build/data/unsplash-N.json (N = número del lote) con:
{"clave": {"id": "...", "raw": "urls.raw tal cual", "alt_en": "descripción breve en inglés de lo que se ve", "alt_es": "la misma descripción en español", "author": "user.name", "author_url": "user.links.html", "page": "links.html", "w": width, "h": height}}
Escribe el archivo de forma incremental (cada pocas claves) para no perder trabajo, y valida el JSON con python al final. Todas las claves del lote deben aparecer. No toques otros archivos ni hagas git. Responde al final solo con: claves hechas / total y problemas.
