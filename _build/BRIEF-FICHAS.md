# Encargo: fichas de AtencionPrimaria.org

AtencionPrimaria.org es un portal educativo independiente (ES + EN) sobre atención primaria de salud, escrito por Alejandro Rosàs, médico de familia (especialista también en Medicina Preventiva y Salud Pública), dentro de una red de enciclopedias médicas (Medpedia, Cardiolopedia, Psycholopedia...). Público: población general, estudiantes y profesionales de todas las profesiones de AP (medicina de familia, enfermería familiar y comunitaria, pediatría, trabajo social, fisioterapia, nutrición, psicología, administración). Contexto principal: España (Sistema Nacional de Salud, centros de salud, 112), con mirada internacional (OMS, WONCA, NICE, USPSTF, CDC, ECDC).

Tono: claro, cálido, riguroso, sin alarmismo, centrado en la persona. Lenguaje accesible; los tecnicismos se explican. Nunca recomendaciones individuales ni dosis de fármacos. Nunca inventar cifras: si das un dato, que sea de una fuente que has comprobado con WebSearch. Siempre incluir cuándo consultar y cuándo llamar al 112 si aplica (en EN: "your local emergency number (112 in Europe)").

## Fuentes (alta fiabilidad, muy actuales)
- Usa WebSearch para comprobar CADA fuente que cites: que existe, su título exacto, organismo, año y URL real. Prioriza 2023-2026: guías NICE, OMS, semFYC/PAPPS (actualización 2024/2025), Ministerio de Sanidad (calendario vacunal 2025/2026, estrategias), USPSTF, GOLD 2025/2026, GINA 2025, ADA Standards of Care 2026, ESC 2024/2025, KDIGO 2024, Cochrane, BMJ, etc.
- Cita solo URLs que hayas visto en resultados de búsqueda (no inventes rutas). Mejor la página oficial del organismo.
- 3 a 6 fuentes por ficha.

## Formato de salida
Escribe UN archivo JSON (UTF-8, válido, sin comentarios) por área: `/home/user/atencionprimaria/_build/fichas/<area_id>.json`, con una lista de objetos, uno por ficha, en el mismo orden del índice. Valídalo con `python3 -c "import json;json.load(open('RUTA'))"` al terminar. Escribe el archivo de forma incremental si quieres (por ejemplo, ficha a ficha), pero el resultado final debe ser una lista JSON válida.

```json
{
 "slug_es": "(exacto del índice)",
 "img_query": "consulta corta en inglés para buscar una foto en Wikimedia Commons (ej. 'spirometry test')",
 "es": {
   "titulo": "(título ES del índice)",
   "resumen": "1-2 frases, máx. 155 caracteres (meta description)",
   "lead": "entradilla de 2-3 frases",
   "claves": ["4-5 ideas clave, una frase cada una"],
   "secciones": [
     {"h": "Qué es", "p": ["párrafo", "párrafo"], "ul": ["opcional", "lista"]},
     {"h": "Por qué importa en atención primaria", "p": [...]},
     {"h": "Cómo se aborda en el centro de salud", "p": [...], "ul": [...]},
     {"h": "Qué puede hacer la persona", "ul": [...]},
     {"h": "El papel del equipo", "p": [...]},
     {"h": "Cuándo consultar (y cuándo es urgente)", "ul": [...]},
     {"h": "Mitos y realidades" , "ul": ["Mito: … Realidad: …"]}
   ],
   "faq": [{"q": "...", "a": "..."}, {"q": "...", "a": "..."}, {"q": "...", "a": "..."}]
 },
 "en": { mismos campos, traducción natural (inglés británico), mismo contenido },
 "fuentes": [{"t": "título exacto", "org": "organismo", "year": 2025, "url": "https://..."}],
 "relacionadas": ["slug_es de 3-5 fichas relacionadas de cualquier área del índice"]
}
```
Los encabezados de sección pueden adaptarse al tema (por ejemplo, en temas organizativos: «Qué es / Por qué importa / Cómo funciona / Qué puede esperar la persona / Retos / Ejemplos prácticos»), pero mantén 5-7 secciones. Extensión: 700-1000 palabras en ES y equivalente en EN por ficha. Contenido sustancial y concreto (datos actuales, ejemplos prácticos, herramientas reales como PAPPS, escalas validadas, programas oficiales), no relleno genérico.

Sin HTML dentro del texto salvo nada; usa texto plano. Comillas tipográficas «» en ES. No uses el carácter " sin escapar dentro de strings JSON.

El índice completo de áreas y fichas (títulos, slugs, descripciones breves) está en `/home/user/atencionprimaria/_build/data/indice.json`.

No toques ningún otro archivo del repo. No hagas git commit ni push. Al terminar, responde solo con: áreas hechas, número de fichas, y cualquier problema.
