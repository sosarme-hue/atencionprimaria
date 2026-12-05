# Encargo (segunda tanda): 4 fichas nuevas por área

Lee primero /home/user/atencionprimaria/_build/BRIEF-FICHAS.md: el contexto, el tono, las reglas de fuentes y el FORMATO de ficha son exactamente los mismos. Mira como ejemplo una ficha ya hecha de tu área en /home/user/atencionprimaria/_build/fichas/<area>.json (mismo nivel de detalle, 700-1000 palabras por idioma, 7 secciones, 3 FAQ, 3-6 fuentes).

Diferencias:
1. Los títulos nuevos están en /home/user/atencionprimaria/_build/data/extra2.json (clave = id de área; lista de [título ES, título EN]). El `slug_es` es el título ES en minúsculas, sin acentos, con guiones (p. ej. «Dolor torácico» → `dolor-toracico`; «Children's sleep» no aplica porque el slug es del ES).
2. Salida: /home/user/atencionprimaria/_build/fichas2/<area_id>.json (lista JSON de 4 fichas en el orden de extra2.json). No toques /fichas/.
3. Cada ficha lleva además un campo "foto" con una foto de Unsplash elegida por ti: usa mcp__Unsplash__search_photos (cárgala con ToolSearch "select:mcp__Unsplash__search_photos"; per_page 5, orientation landscape, content_filter high). No uses ningún id que esté en /home/user/atencionprimaria/_build/data/ids-usados.json. Formato: "foto": {"id","raw" (urls.raw tal cual),"alt_en","alt_es","author" (user.name),"author_url" (user.links.html),"page" (links.html),"w","h"}. Evita imágenes sangrientas, con marcas o texto grande.
4. "relacionadas": 3-5 slug_es de fichas existentes del índice /home/user/atencionprimaria/_build/data/indice.json (no de las nuevas).
5. Presupuesto: como máximo 15 WebSearch en total para tus 8 fichas (el cupo se comparte con otros agentes). Cita solo URLs vistas en resultados de búsqueda o fuentes que ya aparecen citadas en /home/user/atencionprimaria/_build/fichas/*.json (puedes reutilizarlas). No inventes cifras.
6. Valida el JSON con python. No toques otros archivos ni hagas git. Responde solo con: fichas hechas y problemas.
