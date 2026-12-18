# Generador estático de AtencionPrimaria.org (ES + EN)
# python3 _build/build.py  -> escribe el sitio en la raíz del repositorio
import json, os, re, glob, html, shutil, datetime, sys
from urllib.parse import quote

B = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(B)
sys.path.insert(0, B)
import topics as T

SITE = 'https://atencionprimaria.org'
NAME = 'AtencionPrimaria.org'
TODAY = '2026-12-05'
VER = '6'
AUTHOR_ES = 'Alejandro Rosàs, médico de familia'
AUTHOR_EN = 'Alejandro Rosàs, family physician'

def J(p):
    return json.load(open(os.path.join(B, p), encoding='utf-8'))

FOTOS_EXTRA = {}
AREAS = T.load()
AREA = {a['id']: a for a in AREAS}
FICHA = {}
for a in AREAS:
    data = {x['slug_es']: x for x in J('fichas/%s.json' % a['id'])}
    if os.path.exists(os.path.join(B, 'fichas2', a['id'] + '.json')):
        for x in J('fichas2/%s.json' % a['id']):
            data[x['slug_es']] = x
            if x.get('foto'):
                FOTOS_EXTRA['f-' + x['slug_es']] = x['foto']
    for t in a['topics']:
        f = data[t['slug_es']]
        f.update(area=a['id'], slug_en=t['slug_en'], ds=t['ds'], de=t['de'])
        t['data'] = f
        FICHA[t['slug_es']] = f
# Entradas semanales automáticas: un archivo por entrada en _build/blog-semanal/AAAA-MM-DD-slug.json. Se suman a las anteriores; nunca se borra ninguna.
BLOG_SEMANAL = [json.load(open(fp, encoding='utf-8')) for fp in sorted(glob.glob(os.path.join(B, 'blog-semanal', '*.json')))]
BLOG = sorted(J('data/blog.json') + (J('data/blog2.json') if os.path.exists(os.path.join(B, 'data/blog2.json')) else []) + BLOG_SEMANAL, key=lambda x: x['fecha'], reverse=True)
_dup = [x['slug_es'] for x in BLOG if [y['slug_es'] for y in BLOG].count(x['slug_es']) > 1]
if _dup: sys.exit('slug de blog repetido: %s' % sorted(set(_dup)))
for _b in BLOG:
    if _b.get('foto'):
        FOTOS_EXTRA['b-' + _b['slug_es']] = _b['foto']
CASOS = J('data/casos.json') + (J('data/casos2.json') if os.path.exists(os.path.join(B, 'data/casos2.json')) else [])
EQUIPO = J('data/equipo.json')
QUIZ = J('data/quiz.json')
GLOS = J('data/glosario.json')
EXTRAS = J('data/extras.json')
HIST = sorted(J('data/historia.json'), key=lambda x: str(x['year']))
GUIAS = J('data/guias.json')
FOTOS = J('data/fotos.json')
FOTOS.update(FOTOS_EXTRA)
if os.path.exists(os.path.join(B, 'data/fotos-override.json')):
    FOTOS.update(J('data/fotos-override.json'))
ESQ = J('data/esquema.json')

esc = lambda s: html.escape(str(s if s is not None else ''), quote=True)

# ---------- rutas ----------
P = {
 'home': ('/', '/en/'), 'temas': ('/temas/', '/en/topics/'), 'equipo': ('/equipo/', '/en/team/'),
 'casos': ('/casos/', '/en/cases/'), 'guias': ('/guias/', '/en/guidelines/'), 'blog': ('/blog/', '/en/blog/'),
 'formacion': ('/formacion/', '/en/learning/'), 'historia': ('/historia/', '/en/history/'),
 'glosario': ('/glosario/', '/en/glossary/'), 'faq': ('/preguntas-frecuentes/', '/en/faq/'),
 'preparar': ('/preparar-la-visita/', '/en/prepare-your-visit/'), 'mejora': ('/mejora/', '/en/improvement/'),
 'derechos': ('/derechos/', '/en/rights/'), 'buscar': ('/buscar/', '/en/search/'),
 'quien': ('/quien-esta-detras/', '/en/about/'), 'editorial': ('/enfoque-editorial/', '/en/editorial-policy/'),
 'fuentes': ('/fuentes/', '/en/sources/'), 'aviso': ('/aviso-legal/', '/en/legal-notice/'),
 'privacidad': ('/privacidad/', '/en/privacy/'), 'cookies': ('/cookies/', '/en/cookies/'),
 'red': ('/red-medpedia/', '/en/medpedia-network/'),
}
def u(key, lang): return P[key][0 if lang == 'es' else 1]
def area_url(a, lang): return (u('temas', lang) + (a['slug_es'] if lang == 'es' else a['slug_en']) + '/')
def ficha_url(f, lang): a = AREA[f['area']]; return area_url(a, lang) + (f['slug_es'] if lang == 'es' else f['slug_en']) + '/'
def blog_url(b, lang): return u('blog', lang) + (b['slug_es'] if lang == 'es' else b['slug_en']) + '/'
def caso_url(c, lang): return u('casos', lang) + (c['slug_es'] if lang == 'es' else c['slug_en']) + '/'
def eq_url(e, lang): return u('equipo', lang) + (e['slug_es'] if lang == 'es' else e['slug_en']) + '/'
def L(lang, es, en): return es if lang == 'es' else en
def tx(obj, lang): return obj['es'] if lang == 'es' else obj['en']

MESES = ['enero','febrero','marzo','abril','mayo','junio','julio','agosto','septiembre','octubre','noviembre','diciembre']
MONTHS = ['January','February','March','April','May','June','July','August','September','October','November','December']
def fdate(d, lang):
    y, m, dd = map(int, d.split('-'))
    return ('%d de %s de %d' % (dd, MESES[m-1], y)) if lang == 'es' else ('%d %s %d' % (dd, MONTHS[m-1], y))

# ---------- imágenes ----------
USED_IDS = {}
def foto(key):
    f = FOTOS.get(key)
    return f
def usrc(f, w):
    raw = f['raw']
    sep = '&' if '?' in raw else '?'
    return raw + sep + 'w=%d&q=70&auto=format&fit=crop&crop=entropy' % w
def figure(key, lang, cls='fig', eager=False, ratio='16/9', fallback=None, caption=None):
    f = foto(key) or (foto(fallback) if fallback else None)
    if not f:
        return ''
    alt = f.get('alt_es' if lang == 'es' else 'alt_en') or ''
    utm = '?utm_source=atencionprimaria&utm_medium=referral'
    credit = L(lang, 'Foto', 'Photo') + ': <a href="%s%s" rel="noopener">%s</a> · <a href="%s%s" rel="noopener">Unsplash</a>' % (
        esc(f['author_url']), utm, esc(f['author']), esc(f['page']), utm)
    load = 'eager" fetchpriority="high' if eager else 'lazy'
    cap = ('<span class="capt">%s</span> ' % esc(caption)) if caption else ''
    return ('<figure class="%s"><img src="%s" srcset="%s 640w, %s 1100w, %s 1600w" sizes="(max-width: 760px) 100vw, 900px" alt="%s" loading="%s" decoding="async" style="aspect-ratio:%s">'
            '<figcaption>%s<span class="credit">%s</span></figcaption></figure>') % (
        cls, usrc(f, 1100), usrc(f, 640), usrc(f, 1100), usrc(f, 1600), esc(alt), load, ratio, cap, credit)
def thumb(key, lang, fallback=None):
    f = foto(key) or (foto(fallback) if fallback else None)
    if not f:
        return ''
    alt = f.get('alt_es' if lang == 'es' else 'alt_en') or ''
    return '<img class="thumb" src="%s" alt="%s" loading="lazy" decoding="async" width="640" height="360">' % (usrc(f, 640), esc(alt))
def og_img(key):
    f = foto(key)
    return usrc(f, 1200) if f else SITE + '/assets/img/the-doctor-fildes.jpg'

# ---------- plantilla ----------
NAV = [('temas', 'Temas', 'Topics'), ('equipo', 'El equipo', 'The team'), ('casos', 'Casos', 'Cases'),
       ('guias', 'Guías', 'Guidelines'), ('blog', 'Blog', 'Blog'), ('formacion', 'Formación', 'Learning')]
NETWORK = [('Medpedia', 'https://medpedia.net/'), ('Cardiolopedia', 'https://cardiolopedia.com/'),
           ('Neurolopedia', 'https://neurolopedia.com/'), ('Pulmonopedia', 'https://pulmonopedia.com/'),
           ('Hormonapedia', 'https://hormonapedia.com/'), ('Gastroenteropedia', 'https://gastroenteropedia.com/'),
           ('Rheumatopedia', 'https://rheumatopedia.com/'), ('Uronephropedia', 'https://uronephropedia.com/'),
           ('Oncolopedia', 'https://oncolopedia.com/'), ('Microbiolopedia', 'https://microbiolopedia.com/'),
           ('Geneticapedia', 'https://geneticapedia.com/'), ('Psycholopedia', 'https://psycholopedia.com/'),
           ('Enfermería', 'https://enfermeria.si/'), ('Fármacos', 'https://farmacos.ai/')]

LOGO = '<span class="logo" aria-hidden="true"><svg viewBox="0 0 40 40" width="38" height="38"><rect width="40" height="40" rx="11" fill="#205466"/><path d="M16.5 9h7v7.5H31v7h-7.5V31h-7v-7.5H9v-7h7.5z" fill="#fff"/><circle cx="31" cy="9" r="4" fill="#d79b62"/></svg></span>'

def mega(lang):
    cols = [
     (L(lang, 'Conocer', 'Explore'), [('temas', 'Todos los temas', 'All topics'), ('equipo', 'El equipo', 'The team'), ('historia', 'Historia', 'History'), ('red', 'Red Medpedia', 'Medpedia network')]),
     (L(lang, 'Practicar', 'Practice'), [('casos', 'Casos', 'Cases'), ('guias', 'Guías y marcos', 'Guidelines'), ('mejora', 'Mejora de servicios', 'Service improvement'), ('formacion', 'Formación', 'Learning')]),
     (L(lang, 'Para las personas', 'For people'), [('preparar', 'Preparar la visita', 'Prepare your visit'), ('derechos', 'Derechos', 'Rights'), ('faq', 'Preguntas frecuentes', 'FAQ'), ('glosario', 'Glosario', 'Glossary'), ('blog', 'Blog', 'Blog')]),
    ]
    out = '<div class="mega" id="mega"><div class="mgrid">'
    for h, items in cols:
        out += '<div class="mcol"><p class="mh">%s</p><ul>%s</ul></div>' % (esc(h), ''.join('<li><a href="%s">%s</a></li>' % (u(k, lang), esc(L(lang, es, en))) for k, es, en in items))
    out += '<div class="mcol"><p class="mh">%s</p><ul class="mareas">%s</ul></div>' % (L(lang, 'Áreas', 'Areas'), ''.join('<li><a href="%s">%s</a></li>' % (area_url(a, lang), esc(a[lang])) for a in AREAS[:10]))
    out += '<div class="mcol"><p class="mh">&nbsp;</p><ul class="mareas">%s</ul></div>' % ''.join('<li><a href="%s">%s</a></li>' % (area_url(a, lang), esc(a[lang])) for a in AREAS[10:])
    return out + '</div></div>'

def header(lang, alt, home=False):
    nav = ''.join('<a class="mtop" href="%s">%s</a>' % (u(k, lang), esc(L(lang, es, en))) for k, es, en in NAV)
    other = 'en' if lang == 'es' else 'es'
    return ('<a class="skip" href="#main">%s</a><header class="top"><div class="wrap hbar">'
            '<a class="brand" href="%s">%s<span>AtencionPrimaria<b>.org</b><small>%s</small></span></a>'
            '<nav class="menu" id="menu" aria-label="%s">%s<button class="mbtn" type="button" aria-expanded="false" aria-controls="mega">%s</button>%s</nav>'
            '%s'
            '<a class="lang" href="%s" hreflang="%s" lang="%s">%s</a>'
            '<button class="burger" type="button" aria-expanded="false" aria-controls="menu">%s</button>'
            '</div></header>') % (
        L(lang, 'Saltar al contenido', 'Skip to content'), u('home', lang), LOGO,
        L(lang, 'Personas · Equipo · Comunidad', 'People · Team · Community'), L(lang, 'Secciones', 'Sections'), nav,
        L(lang, 'Explorar', 'Explore'), mega(lang), '' if home else ('<a class="hsearch" href="%s" aria-label="%s" title="%s"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M15.5 15.5 21 21" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg></a>' % (u('buscar', lang), L(lang, 'Buscar', 'Search'), L(lang, 'Buscar', 'Search'))),
        alt, other, other, other.upper(), L(lang, 'Menú', 'Menu'))

def footer(lang):
    net = ''.join('<a href="%s" rel="noopener">%s</a>' % (h, n) for n, h in NETWORK)
    links = [('quien', 'Quién está detrás', 'About'), ('editorial', 'Enfoque editorial', 'Editorial policy'), ('fuentes', 'Fuentes', 'Sources'),
             ('aviso', 'Aviso legal', 'Legal notice'), ('privacidad', 'Privacidad', 'Privacy'), ('cookies', 'Cookies', 'Cookies')]
    cols = ('<div class="fcol"><p class="fh">%s</p>%s</div>' % (L(lang, 'Explorar', 'Explore'), ''.join('<a href="%s">%s</a>' % (u(k, lang), L(lang, es, en)) for k, es, en in NAV + [('preparar', 'Preparar la visita', 'Prepare your visit'), ('historia', 'Historia', 'History'), ('glosario', 'Glosario', 'Glossary')])) +
            '<div class="fcol"><p class="fh">%s</p>%s</div>' % (L(lang, 'Proyecto', 'Project'), ''.join('<a href="%s">%s</a>' % (u(k, lang), L(lang, es, en)) for k, es, en in links)))
    return ('<footer class="foot"><div class="wrap"><div class="fgrid"><div class="fabout"><a class="brand" href="%s">%s<span>AtencionPrimaria<b>.org</b></span></a>'
            '<p>%s</p><p class="warn">%s</p></div>%s</div>'
            '<div class="fnet"><p class="fh">%s</p><div>%s</div></div>'
            '<p class="copy">© 2026 Alejandro Rosàs · %s · <a href="https://creativecommons.org/licenses/by-nc/4.0/deed.%s" rel="license noopener">CC BY-NC 4.0</a></p></div></footer>') % (
        u('home', lang), LOGO,
        L(lang, 'Conocimiento compartido sobre atención primaria de salud: clínica, cuidados, prevención y comunidad, en lenguaje claro y con fuentes identificadas.',
              'Shared knowledge about primary health care: clinical care, nursing, prevention and community, in plain language with identified sources.'),
        L(lang, 'Información educativa. No sustituye la consulta con tu equipo de salud. Ante una emergencia, llama al 112.',
              'Educational information. It does not replace care from your health team. In an emergency, call 112 (or your local emergency number).'),
        cols, L(lang, 'Red de enciclopedias médicas', 'Medical encyclopedia network'), net,
        L(lang, 'Textos de elaboración propia', 'Original texts'), lang)

def page(path, lang, title, desc, body, alt, img=None, kind='WebPage', extra_ld=None, extra_head='', crumbs=None, scripts=''):
    full = title if title == NAME else '%s · %s' % (title, NAME)
    canon = SITE + path
    alt_full = SITE + alt
    es_url, en_url = (canon, alt_full) if lang == 'es' else (alt_full, canon)
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Organization", "@id": SITE + "/#org", "name": NAME, "url": SITE + "/", "logo": SITE + "/assets/favicon.svg"},
        {"@type": "WebSite", "@id": SITE + "/#web", "name": NAME, "url": SITE + "/", "inLanguage": ["es", "en"], "publisher": {"@id": SITE + "/#org"},
         "potentialAction": {"@type": "SearchAction", "target": SITE + u('buscar', lang) + "?q={q}", "query-input": "required name=q"}},
        dict({"@type": kind, "@id": canon + "#page", "url": canon, "name": title, "description": desc, "inLanguage": lang,
              "isPartOf": {"@id": SITE + "/#web"}, "dateModified": TODAY}, **(extra_ld or {}))]}
    if crumbs:
        ld['@graph'].append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + h} for i, (n, h) in enumerate(crumbs)]})
    head = ('<!doctype html><html lang="%s"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">'
            '<title>%s</title><meta name="description" content="%s"><link rel="canonical" href="%s">'
            '<link rel="alternate" hreflang="es" href="%s"><link rel="alternate" hreflang="en" href="%s"><link rel="alternate" hreflang="x-default" href="%s">'
            '<meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:type" content="%s"><meta property="og:site_name" content="%s">'
            '<meta property="og:url" content="%s"><meta property="og:locale" content="%s"><meta property="og:image" content="%s"><meta name="twitter:card" content="summary_large_image">'
            '<meta name="theme-color" content="#205466"><link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">'
            '<link rel="preconnect" href="https://images.unsplash.com"><link rel="alternate" type="application/rss+xml" title="%s" href="%sfeed.xml">'
            '<link rel="stylesheet" href="/assets/site.css?v=%s"><script type="application/ld+json">%s</script>%s</head><body>') % (
        lang, esc(full), esc(desc), canon, es_url, en_url, es_url, esc(full), esc(desc),
        'article' if kind in ('MedicalWebPage', 'BlogPosting', 'Article') else 'website', NAME, canon,
        'es_ES' if lang == 'es' else 'en_GB', esc(img or SITE + '/assets/img/the-doctor-fildes.jpg'), NAME, u('blog', lang), VER,
        json.dumps(ld, ensure_ascii=False).replace('</', '<\\/'), extra_head)
    bc = ''
    if crumbs and len(crumbs) > 1:
        bc = '<nav class="crumbs wrap" aria-label="%s">%s</nav>' % (L(lang, 'Ruta', 'Breadcrumb'), ' <span aria-hidden="true">›</span> '.join(
            ('<a href="%s">%s</a>' % (h, esc(n))) if i < len(crumbs) - 1 else '<span aria-current="page">%s</span>' % esc(n) for i, (n, h) in enumerate(crumbs)))
    return head + header(lang, alt, path == u('home', lang)) + '<main id="main">' + bc + body + '</main>' + footer(lang) + '<script src="/assets/app.js?v=%s" defer></script><script src="/assets/buscar.js?v=%s" defer></script>%s</body></html>' % (VER, VER, scripts)

WRITTEN = []
def write(path, content):
    fp = os.path.join(ROOT, path.strip('/'), 'index.html') if path.endswith('/') else os.path.join(ROOT, path.strip('/'))
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    open(fp, 'w', encoding='utf-8').write(content)
    WRITTEN.append(path)

def crumbs_home(lang): return [(L(lang, 'Inicio', 'Home'), u('home', lang))]

def phead(eyebrow, h1, lead, extra=''):
    return '<header class="phead wrap"><p class="eyebrow">%s</p><h1>%s</h1>%s%s</header>' % (esc(eyebrow), esc(h1), ('<p class="lead">%s</p>' % esc(lead)) if lead else '', extra)

def ul(items, cls=''):
    return '<ul%s>%s</ul>' % (' class="%s"' % cls if cls else '', ''.join('<li>%s</li>' % esc(i) for i in items))

def sources_block(fuentes, lang):
    if not fuentes:
        return ''
    items = ''
    for s in fuentes:
        meta = ' · '.join(str(x) for x in [s.get('org'), s.get('year')] if x)
        items += '<li><a href="%s" rel="noopener">%s</a>%s</li>' % (esc(s.get('url', '#')), esc(s.get('t', '')), (' <span class="smeta">%s</span>' % esc(meta)) if meta else '')
    return '<section class="sources" aria-labelledby="fuentes-h"><h2 id="fuentes-h">%s</h2><ol>%s</ol></section>' % (L(lang, 'Fuentes', 'Sources'), items)

def faq_block(faq, lang, hid='faq-h'):
    if not faq:
        return ''
    return '<section class="faq" aria-labelledby="%s"><h2 id="%s">%s</h2>%s</section>' % (hid, hid, L(lang, 'Preguntas frecuentes', 'Frequently asked questions'),
        ''.join('<details><summary>%s</summary><p>%s</p></details>' % (esc(q['q']), esc(q['a'])) for q in faq))

def disclaimer(lang):
    return '<p class="disclaim">%s</p>' % L(lang, 'Información educativa con fuentes identificadas. No sustituye la valoración de un profesional sanitario ni es una recomendación para una persona concreta. Ante una emergencia, llama al 112.',
                                              'Educational information with identified sources. It does not replace assessment by a health professional and is not advice for any individual. In an emergency, call 112 (or your local emergency number).')

def sections_html(secs):
    out = ''
    for i, s in enumerate(secs):
        sid = 's%d' % (i + 1)
        out += '<section id="%s"><h2>%s</h2>' % (sid, esc(s.get('h', '')))
        for p in s.get('p', []) or []:
            out += '<p>%s</p>' % esc(p)
        if s.get('ul'):
            out += ul(s['ul'])
        out += '</section>'
    return out

def toc(secs, lang, extra):
    items = ''.join('<li><a href="#s%d">%s</a></li>' % (i + 1, esc(s.get('h', ''))) for i, s in enumerate(secs))
    items += ''.join('<li><a href="#%s">%s</a></li>' % (a, esc(t)) for a, t in extra)
    return '<nav class="toc" aria-label="%s"><p class="mh">%s</p><ol>%s</ol></nav>' % (L(lang, 'En esta página', 'On this page'), L(lang, 'En esta página', 'On this page'), items)

def card_ficha(f, lang, show_area=False):
    a = AREA[f['area']]
    d = tx(f, lang)
    return '<a class="tcard" href="%s">%s<span class="tbody">%s<strong>%s</strong><span>%s</span></span></a>' % (
        ficha_url(f, lang), thumb('f-' + f['slug_es'], lang, 'a-' + f['area']),
        ('<span class="tag">%s</span>' % esc(a[lang])) if show_area else '', esc(d['titulo']), esc(d['resumen']))

# ---------- fichas ----------
def build_fichas():
    for a in AREAS:
        for i, t in enumerate(a['topics']):
            f = t['data']
            for lang in ('es', 'en'):
                d = tx(f, lang)
                other = 'en' if lang == 'es' else 'es'
                path, alt = ficha_url(f, lang), ficha_url(f, other)
                prev_t = a['topics'][i - 1]['data'] if i > 0 else None
                next_t = a['topics'][i + 1]['data'] if i < len(a['topics']) - 1 else None
                rel = [FICHA[s] for s in f.get('relacionadas', []) if s in FICHA and s != f['slug_es']][:5]
                guias = [g for g in GUIAS if f['slug_es'] in (g.get('relacionadas') or [])][:4]
                casos = [c for c in CASOS if f['slug_es'] in (c.get('relacionadas') or [])][:3]
                blogs = [b for b in BLOG if f['slug_es'] in (b.get('relacionadas') or [])][:3]
                body = '<header class="phead wrap"><p class="eyebrow"><a href="%s">%s</a></p><h1>%s</h1><p class="lead">%s</p><p class="byline"><a href="%s">%s</a> · %s <time datetime="%s">%s</time> · %s</p></header>' % (
                    area_url(a, lang), esc(a[lang]), esc(d['titulo']), esc(d['lead']), u('quien', lang), L(lang, 'Texto: ' + AUTHOR_ES, 'Text: ' + AUTHOR_EN),
                    L(lang, 'Actualizado:', 'Updated:'), TODAY, fdate(TODAY, lang), L(lang, '%d fuentes' % len(f.get('fuentes', [])), '%d sources' % len(f.get('fuentes', []))))
                extra_toc = [('claves', L(lang, 'Ideas clave', 'Key points'))] if d.get('claves') else []
                extra_toc2 = [('faq-h', L(lang, 'Preguntas frecuentes', 'FAQ')), ('fuentes-h', L(lang, 'Fuentes', 'Sources'))]
                body += '<div class="wrap article"><aside class="side">%s</aside><article class="prose">' % toc(d['secciones'], lang, extra_toc2)
                body += figure('f-' + f['slug_es'], lang, 'fig hero', eager=True, fallback='a-' + f['area'])
                body += disclaimer(lang)
                if d.get('claves'):
                    body += '<section class="keys" id="claves"><h2>%s</h2>%s</section>' % (L(lang, 'Ideas clave', 'Key points'), ul(d['claves']))
                body += sections_html(d['secciones'])
                body += faq_block(d.get('faq'), lang)
                body += sources_block(f.get('fuentes'), lang)
                if guias:
                    body += '<section class="also"><h2>%s</h2><ul class="links">%s</ul></section>' % (L(lang, 'Guías comentadas relacionadas', 'Related guideline summaries'),
                        ''.join('<li><a href="%s#%s">%s</a> <span class="smeta">%s · %s</span></li>' % (u('guias', lang), g['slug'], esc(g['titulo']), esc(g['org']), g['year']) for g in guias))
                if casos or blogs:
                    body += '<section class="also"><h2>%s</h2><ul class="links">%s%s</ul></section>' % (L(lang, 'Para seguir leyendo', 'Further reading'),
                        ''.join('<li><span class="tag">%s</span> <a href="%s">%s</a></li>' % (L(lang, 'Caso', 'Case'), caso_url(c, lang), esc(tx(c, lang)['titulo'])) for c in casos),
                        ''.join('<li><span class="tag">Blog</span> <a href="%s">%s</a></li>' % (blog_url(b, lang), esc(tx(b, lang)['titulo'])) for b in blogs))
                body += '<nav class="pager">%s%s</nav>' % (
                    ('<a class="prev" href="%s"><small>%s</small>%s</a>' % (ficha_url(prev_t, lang), L(lang, '← Anterior', '← Previous'), esc(tx(prev_t, lang)['titulo']))) if prev_t else '<span></span>',
                    ('<a class="next" href="%s"><small>%s</small>%s</a>' % (ficha_url(next_t, lang), L(lang, 'Siguiente →', 'Next →'), esc(tx(next_t, lang)['titulo']))) if next_t else '<span></span>')
                body += '</article></div>'
                if rel:
                    body += '<section class="band"><div class="wrap"><h2>%s</h2><div class="tgrid">%s</div></div></section>' % (L(lang, 'Fichas relacionadas', 'Related topics'), ''.join(card_ficha(r, lang, True) for r in rel))
                cr = crumbs_home(lang) + [(L(lang, 'Temas', 'Topics'), u('temas', lang)), (a[lang], area_url(a, lang)), (d['titulo'], path)]
                faq_ld = {"mainEntity": [{"@type": "Question", "name": q['q'], "acceptedAnswer": {"@type": "Answer", "text": q['a']}} for q in d.get('faq', [])]} if False else {}
                ld = {"headline": d['titulo'], "datePublished": TODAY, "author": {"@type": "Person", "name": "Alejandro Rosàs", "url": SITE + u('quien', lang), "jobTitle": L(lang, 'Médico de familia', 'Family physician')},
                      "image": og_img('f-' + f['slug_es']), "about": {"@type": "Thing", "name": d['titulo']}, "lastReviewed": TODAY}
                write(path, page(path, lang, d['titulo'], d['resumen'], body, alt, og_img('f-' + f['slug_es']), 'MedicalWebPage', ld, crumbs=cr))

def build_areas():
    for lang in ('es', 'en'):
        other = 'en' if lang == 'es' else 'es'
        # índice de temas
        cards = ''
        for a in AREAS:
            cards += '<article class="acard" data-area="%s">%s<div class="abody"><span class="badge">%d %s</span><h2><a href="%s">%s</a></h2><p>%s</p><ul class="topic-links">%s</ul></div></article>' % (
                a['id'], thumb('a-' + a['id'], lang), len(a['topics']), L(lang, 'fichas', 'topics'), area_url(a, lang), esc(a[lang]), esc(a['ds'] if lang == 'es' else a['de']),
                ''.join('<li data-q="%s"><a href="%s">%s</a></li>' % (esc((t['es'] + ' ' + t['en'] + ' ' + (t['ds'] or '') + ' ' + (t['de'] or '')).lower()), ficha_url(t['data'], lang), esc(t[lang])) for t in a['topics']))
        filt = '<div class="filterbar wrap"><label class="sr" for="tq">%s</label><input id="tq" type="search" placeholder="%s" autocomplete="off"><select id="ta" aria-label="%s"><option value="">%s</option>%s</select><p class="count" id="tcount" aria-live="polite"></p></div>' % (
            L(lang, 'Filtrar temas', 'Filter topics'), L(lang, 'Filtra %d fichas: diabetes, caídas, duelo…' % len(FICHA), 'Filter %d topics: diabetes, falls, grief…' % len(FICHA)), L(lang, 'Área', 'Area'),
            L(lang, 'Todas las áreas', 'All areas'), ''.join('<option value="%s">%s</option>' % (a['id'], esc(a[lang])) for a in AREAS))
        body = phead(L(lang, 'Explorar el conocimiento', 'Explore the knowledge'), L(lang, 'Temas de atención primaria', 'Primary care topics'),
                     L(lang, '%d fichas en 20 áreas: la consulta' % len(FICHA) + ', los cuidados, la prevención, la cronicidad, la comunidad y la organización del primer nivel de atención.',
                           '%d topics in 20 areas: the consultation' % len(FICHA) + ', nursing care, prevention, chronic conditions, community and the organisation of first-contact care.'))
        body += filt + '<div class="wrap agrid" id="catalog">%s</div><p class="wrap empty hide" id="tempty">%s</p>' % (cards, L(lang, 'No hay coincidencias. Prueba otro término.', 'No matches. Try another term.'))
        path = u('temas', lang)
        write(path, page(path, lang, L(lang, 'Temas', 'Topics'), L(lang, '%d fichas de atención primaria de salud organizadas en 20 áreas, en español e inglés.' % len(FICHA), '%d primary health care topics in 20 areas, in Spanish and English.' % len(FICHA)),
                         body, u('temas', other), crumbs=crumbs_home(lang) + [(L(lang, 'Temas', 'Topics'), path)], kind='CollectionPage'))
        for ai, a in enumerate(AREAS):
            path = area_url(a, lang)
            body = '<header class="phead wrap split"><div><p class="eyebrow">%s %d/20</p><h1>%s</h1><p class="lead">%s</p></div>%s</header>' % (
                L(lang, 'Área', 'Area'), ai + 1, esc(a[lang]), esc(a['ds'] if lang == 'es' else a['de']), figure('a-' + a['id'], lang, 'fig side-fig', eager=True, ratio='4/3'))
            body += '<div class="wrap tgrid">%s</div>' % ''.join(card_ficha(t['data'], lang) for t in a['topics'])
            casos = [c for c in CASOS if c.get('area') == a['id']]
            guias = [g for g in GUIAS if g.get('area') == a['id']]
            qs = [q for q in QUIZ if q.get('area') == a['id']]
            extra = ''
            if guias:
                extra += '<div><h2>%s</h2><ul class="links">%s</ul></div>' % (L(lang, 'Guías y marcos', 'Guidelines and frameworks'), ''.join('<li><a href="%s#%s">%s</a> <span class="smeta">%s · %s</span></li>' % (u('guias', lang), g['slug'], esc(g['titulo']), esc(g['org']), g['year']) for g in guias))
            if casos:
                extra += '<div><h2>%s</h2><ul class="links">%s</ul></div>' % (L(lang, 'Casos', 'Cases'), ''.join('<li><a href="%s">%s</a></li>' % (caso_url(c, lang), esc(tx(c, lang)['titulo'])) for c in casos))
            if qs:
                extra += '<div><h2>%s</h2><p>%s</p><a class="btn" href="%s?area=%s">%s</a></div>' % (L(lang, 'Ponte a prueba', 'Test yourself'), L(lang, '%d preguntas de autoevaluación sobre esta área.' % len(qs), '%d self-assessment questions on this area.' % len(qs)), u('formacion', lang), a['id'], L(lang, 'Empezar', 'Start'))
            if extra:
                body += '<section class="band"><div class="wrap cols3">%s</div></section>' % extra
            nav = '<nav class="wrap pager">%s%s</nav>' % (
                ('<a class="prev" href="%s"><small>%s</small>%s</a>' % (area_url(AREAS[ai - 1], lang), L(lang, '← Área anterior', '← Previous area'), esc(AREAS[ai - 1][lang]))) if ai > 0 else '<span></span>',
                ('<a class="next" href="%s"><small>%s</small>%s</a>' % (area_url(AREAS[ai + 1], lang), L(lang, 'Área siguiente →', 'Next area →'), esc(AREAS[ai + 1][lang]))) if ai < len(AREAS) - 1 else '<span></span>')
            body += nav
            write(path, page(path, lang, a[lang], (a['ds'] if lang == 'es' else a['de']) + L(lang, ' %d fichas con fuentes.' % len(a['topics']), ' %d topics with sources.' % len(a['topics'])), body, area_url(a, other), og_img('a-' + a['id']),
                             'CollectionPage', crumbs=crumbs_home(lang) + [(L(lang, 'Temas', 'Topics'), u('temas', lang)), (a[lang], path)]))

# ---------- blog ----------
def build_blog():
    for lang in ('es', 'en'):
        other = 'en' if lang == 'es' else 'es'
        for b in BLOG:
            d = tx(b, lang)
            path = blog_url(b, lang)
            rel = [FICHA[s] for s in b.get('relacionadas', []) if s in FICHA][:4]
            body = '<header class="phead wrap narrow"><p class="eyebrow"><a href="%s">Blog</a> · %s</p><h1>%s</h1><p class="lead">%s</p><p class="byline"><a href="%s">%s</a> · <time datetime="%s">%s</time></p></header>' % (
                u('blog', lang), esc(b['categoria_es'] if lang == 'es' else b['categoria_en']), esc(d['titulo']), esc(d['lead']), u('quien', lang),
                L(lang, AUTHOR_ES, AUTHOR_EN), b['fecha'], fdate(b['fecha'], lang))
            body += '<div class="wrap narrow"><article class="prose">%s%s' % (figure('b-' + b['slug_es'], lang, 'fig hero', eager=True, fallback='s-blog'), disclaimer(lang))
            if d.get('claves'):
                body += '<section class="keys"><h2>%s</h2>%s</section>' % (L(lang, 'En resumen', 'In brief'), ul(d['claves']))
            body += sections_html(d['secciones']) + sources_block(b.get('fuentes'), lang) + '</article></div>'
            if rel:
                body += '<section class="band"><div class="wrap"><h2>%s</h2><div class="tgrid">%s</div></div></section>' % (L(lang, 'Fichas relacionadas', 'Related topics'), ''.join(card_ficha(r, lang, True) for r in rel))
            ld = {"headline": d['titulo'], "datePublished": b['fecha'], "author": {"@type": "Person", "name": "Alejandro Rosàs", "url": SITE + u('quien', lang)}, "image": og_img('b-' + b['slug_es'])}
            write(path, page(path, lang, d['titulo'], d['resumen'], body, blog_url(b, other), og_img('b-' + b['slug_es']), 'BlogPosting', ld,
                             crumbs=crumbs_home(lang) + [('Blog', u('blog', lang)), (d['titulo'], path)]))
        cats = sorted({b['categoria_es'] if lang == 'es' else b['categoria_en'] for b in BLOG})
        items = ''
        for b in BLOG:
            d = tx(b, lang)
            items += '<a class="tcard post" href="%s" data-cat="%s">%s<span class="tbody"><span class="tag">%s</span><time datetime="%s">%s</time><strong>%s</strong><span>%s</span></span></a>' % (
                blog_url(b, lang), esc(b['categoria_es'] if lang == 'es' else b['categoria_en']), thumb('b-' + b['slug_es'], lang, 's-blog'),
                esc(b['categoria_es'] if lang == 'es' else b['categoria_en']), b['fecha'], fdate(b['fecha'], lang), esc(d['titulo']), esc(d['resumen']))
        chips = '<div class="chips wrap" id="bcats"><button type="button" aria-pressed="true" data-cat="">%s</button>%s</div>' % (L(lang, 'Todo', 'All'), ''.join('<button type="button" aria-pressed="false" data-cat="%s">%s</button>' % (esc(c), esc(c)) for c in cats))
        body = phead('Blog', L(lang, 'Actualidad de la atención primaria', 'Primary care news and insight'),
                     L(lang, 'Campañas de vacunación, nuevas guías, planes y debates del primer nivel de atención, explicados con fuentes.', 'Vaccination campaigns, new guidelines, plans and debates in first-contact care, explained with sources.'))
        body += chips + '<div class="wrap tgrid" id="bposts">%s</div>' % items
        path = u('blog', lang)
        write(path, page(path, lang, 'Blog', L(lang, 'Artículos de actualidad sobre atención primaria de salud con fuentes actuales.', 'Up-to-date articles on primary health care with current sources.'), body, u('blog', other),
                         og_img('s-blog'), 'Blog', crumbs=crumbs_home(lang) + [('Blog', path)]))
        # RSS
        rss = '<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>%s · Blog</title><link>%s%s</link><description>%s</description><language>%s</language>' % (
            NAME, SITE, u('blog', lang), L(lang, 'Actualidad de la atención primaria', 'Primary care news'), lang)
        for b in BLOG:
            d = tx(b, lang)
            dt = datetime.datetime.strptime(b['fecha'], '%Y-%m-%d').strftime('%a, %d %b %Y 08:00:00 +0100')
            rss += '<item><title>%s</title><link>%s%s</link><guid>%s%s</guid><pubDate>%s</pubDate><description>%s</description></item>' % (esc(d['titulo']), SITE, blog_url(b, lang), SITE, blog_url(b, lang), dt, esc(d['resumen']))
        rss += '</channel></rss>'
        write(u('blog', lang) + 'feed.xml', rss)

# ---------- casos ----------
def build_casos():
    for lang in ('es', 'en'):
        other = 'en' if lang == 'es' else 'es'
        for c in CASOS:
            d = tx(c, lang)
            path = caso_url(c, lang)
            a = AREA.get(c.get('area'))
            rel = [FICHA[s] for s in c.get('relacionadas', []) if s in FICHA][:5]
            body = '<header class="phead wrap narrow"><p class="eyebrow"><a href="%s">%s</a>%s</p><h1>%s</h1><p class="lead">%s</p></header>' % (
                u('casos', lang), L(lang, 'Caso educativo', 'Teaching case'), (' · <a href="%s">%s</a>' % (area_url(a, lang), esc(a[lang]))) if a else '', esc(d['titulo']), esc(d['resumen']))
            body += '<div class="wrap narrow"><article class="prose case">%s<p class="disclaim">%s</p>' % (figure('s-casos', lang, 'fig hero') if False else '', esc(d.get('nota') or L(lang, 'Caso ficticio con fines educativos.', 'Fictional case for teaching purposes.')))
            body += '<section><h2>%s</h2>%s</section>' % (L(lang, 'La situación', 'The situation'), ''.join('<p>%s</p>' % esc(p) for p in d['situacion']))
            body += '<section class="qbox"><h2>%s</h2>%s</section>' % (L(lang, 'Preguntas que se hace el equipo', 'Questions the team asks'), ul(d['preguntas']))
            body += '<section><h2>%s</h2><ol class="steps-list">%s</ol></section>' % (L(lang, 'Cómo se abordó', 'How it was approached'), ''.join('<li>%s</li>' % esc(s) for s in d['abordaje']))
            body += '<section class="keys"><h2>%s</h2>%s</section>' % (L(lang, 'Aprendizajes', 'Lessons'), ul(d['aprendizajes']))
            body += '</article></div>'
            if rel:
                body += '<section class="band"><div class="wrap"><h2>%s</h2><div class="tgrid">%s</div></div></section>' % (L(lang, 'Fichas para profundizar', 'Topics to explore'), ''.join(card_ficha(r, lang, True) for r in rel))
            write(path, page(path, lang, d['titulo'], d['resumen'], body, caso_url(c, other), og_img('s-casos'), 'Article', {"headline": d['titulo']},
                             crumbs=crumbs_home(lang) + [(L(lang, 'Casos', 'Cases'), u('casos', lang)), (d['titulo'], path)]))
        items = ''.join('<article class="card case-card"><span class="tag">%s</span><h2><a href="%s">%s</a></h2><p>%s</p><a class="btn" href="%s">%s</a></article>' % (
            esc(AREA[c['area']][lang]) if c.get('area') in AREA else '', caso_url(c, lang), esc(tx(c, lang)['titulo']), esc(tx(c, lang)['resumen']), caso_url(c, lang), L(lang, 'Leer el caso', 'Read the case')) for c in CASOS)
        body = '<header class="phead wrap split"><div><p class="eyebrow">%s</p><h1>%s</h1><p class="lead">%s</p></div>%s</header>' % (
            L(lang, 'Consulta, contexto y continuidad', 'Consultation, context and continuity'), L(lang, 'Casos educativos', 'Teaching cases'),
            L(lang, '%d situaciones ficticias' % len(CASOS) + ' centradas en el proceso asistencial: qué se pregunta el equipo, cómo se aborda y qué se aprende. No son recomendaciones para una persona concreta.',
                  '%d fictional situations' % len(CASOS) + ' focused on the care process: what the team asks, how it is approached and what we learn. They are not recommendations for any individual.'),
            figure('s-casos', lang, 'fig side-fig', eager=True, ratio='4/3'))
        body += '<div class="wrap grid">%s</div>' % items
        path = u('casos', lang)
        write(path, page(path, lang, L(lang, 'Casos educativos', 'Teaching cases'), L(lang, '%d casos educativos ficticios de atención primaria.' % len(CASOS), '%d fictional primary care teaching cases.' % len(CASOS)), body, u('casos', other), og_img('s-casos'), 'CollectionPage',
                         crumbs=crumbs_home(lang) + [(L(lang, 'Casos', 'Cases'), path)]))

# ---------- equipo ----------
def build_equipo():
    for lang in ('es', 'en'):
        other = 'en' if lang == 'es' else 'es'
        for e in EQUIPO:
            d = tx(e, lang)
            path = eq_url(e, lang)
            rel = [FICHA[s] for s in e.get('relacionadas', []) if s in FICHA][:6]
            body = '<header class="phead wrap split"><div><p class="eyebrow"><a href="%s">%s</a></p><h1>%s</h1><p class="lead">%s</p></div>%s</header>' % (
                u('equipo', lang), L(lang, 'El equipo de atención primaria', 'The primary care team'), esc(d['titulo']), esc(d['resumen']), figure('e-' + e['slug_es'], lang, 'fig side-fig', eager=True, ratio='4/3'))
            body += '<div class="wrap narrow"><article class="prose">'
            body += '<section><h2>%s</h2>%s</section>' % (L(lang, 'Qué hace', 'What they do'), ul(d.get('que_hace', [])))
            body += '<section><h2>%s</h2>%s</section>' % (L(lang, 'Cuándo acudir', 'When to see them'), ul(d.get('cuando_acudir', [])))
            if d.get('formacion'):
                body += '<section><h2>%s</h2><p>%s</p></section>' % (L(lang, 'Formación en España', 'Training in Spain'), esc(d['formacion']))
            if d.get('colaboracion'):
                body += '<section><h2>%s</h2><p>%s</p></section>' % (L(lang, 'Trabajo en equipo', 'Teamwork'), esc(d['colaboracion']))
            if d.get('datos'):
                body += '<p class="callout">%s</p>' % esc(d['datos'])
            body += sources_block(e.get('fuentes'), lang) + '</article></div>'
            if rel:
                body += '<section class="band"><div class="wrap"><h2>%s</h2><div class="tgrid">%s</div></div></section>' % (L(lang, 'Temas relacionados', 'Related topics'), ''.join(card_ficha(r, lang, True) for r in rel))
            write(path, page(path, lang, d['titulo'], d['resumen'], body, eq_url(e, other), og_img('e-' + e['slug_es']), crumbs=crumbs_home(lang) + [(L(lang, 'El equipo', 'The team'), u('equipo', lang)), (d['titulo'], path)]))
        items = ''.join('<a class="tcard" href="%s">%s<span class="tbody"><strong>%s</strong><span>%s</span></span></a>' % (eq_url(e, lang), thumb('e-' + e['slug_es'], lang), esc(tx(e, lang)['titulo']), esc(tx(e, lang)['resumen'])) for e in EQUIPO)
        body = '<header class="phead wrap split"><div><p class="eyebrow">%s</p><h1>%s</h1><p class="lead">%s</p></div>%s</header>' % (
            L(lang, 'Un equipo, competencias complementarias', 'One team, complementary skills'), L(lang, 'El equipo de atención primaria', 'The primary care team'),
            L(lang, 'Cuidar requiere más de una mirada. La composición del equipo y su cartera de servicios varían entre sistemas y territorios: estos perfiles describen aportaciones complementarias, no una organización universal.',
                  'Caring takes more than one perspective. Team composition and services vary between systems and regions: these profiles describe complementary contributions, not a universal model.'),
            figure('s-home-equipo', lang, 'fig side-fig', eager=True, ratio='4/3'))
        body += '<div class="wrap tgrid">%s</div>' % items
        path = u('equipo', lang)
        write(path, page(path, lang, L(lang, 'El equipo', 'The team'), L(lang, 'Las profesiones del equipo de atención primaria: qué hace cada una y cuándo acudir.', 'The professions in the primary care team: what each one does and when to see them.'),
                         body, u('equipo', other), og_img('s-home-equipo'), 'CollectionPage', crumbs=crumbs_home(lang) + [(L(lang, 'El equipo', 'The team'), path)]))

# ---------- guías ----------
def build_guias():
    for lang in ('es', 'en'):
        other = 'en' if lang == 'es' else 'es'
        by = {}
        for g in GUIAS:
            by.setdefault(g.get('area'), []).append(g)
        out = ''
        for a in AREAS:
            gs = by.get(a['id'], [])
            if not gs:
                continue
            out += '<section class="gsec" data-area="%s"><h2>%s</h2><div class="glist">' % (a['id'], esc(a[lang]))
            for g in gs:
                d = tx(g, lang)
                rel = [FICHA[s] for s in g.get('relacionadas', []) if s in FICHA][:4]
                out += '<article class="gcard" id="%s"><p class="gmeta"><span class="tag">%s</span> %s · %s</p><h3><a href="%s" rel="noopener">%s</a></h3><p>%s</p><details><summary>%s</summary>%s%s</details>%s</article>' % (
                    g['slug'], esc(g['tipo_es'] if lang == 'es' else g['tipo_en']), esc(g['org']), g['year'], esc(g['url']), esc(g['titulo']), esc(d['resumen']),
                    L(lang, 'Mensajes clave', 'Key messages'), ul(d.get('mensajes', [])), ('<p class="smeta"><strong>%s</strong> %s</p>' % (L(lang, 'Para quién:', 'For whom:'), esc(d.get('para_quien', '')))) if d.get('para_quien') else '',
                    ('<p class="grel">%s %s</p>' % (L(lang, 'Fichas:', 'Topics:'), ' · '.join('<a href="%s">%s</a>' % (ficha_url(r, lang), esc(tx(r, lang)['titulo'])) for r in rel))) if rel else '')
            out += '</div></section>'
        sel = '<div class="filterbar wrap"><input id="gq" type="search" placeholder="%s" aria-label="%s"><select id="ga" aria-label="%s"><option value="">%s</option>%s</select></div>' % (
            L(lang, 'Buscar guía, organismo o tema…', 'Search guideline, body or topic…'), L(lang, 'Buscar guías', 'Search guidelines'), L(lang, 'Área', 'Area'), L(lang, 'Todas las áreas', 'All areas'),
            ''.join('<option value="%s">%s</option>' % (a['id'], esc(a[lang])) for a in AREAS if a['id'] in by))
        body = '<header class="phead wrap split"><div><p class="eyebrow">%s</p><h1>%s</h1><p class="lead">%s</p></div>%s</header>' % (
            L(lang, 'Biblioteca de práctica y organización', 'Practice and organisation library'), L(lang, 'Guías y marcos comentados', 'Guidelines and frameworks, summarised'),
            L(lang, '%d guías, marcos y programas vigentes (OMS, semFYC-PAPPS, Ministerio de Sanidad, NICE, USPSTF, ESC, ADA, GOLD, GINA, KDIGO…) resumidos con nuestras palabras y enlazados a su organismo. Consulta siempre la versión oficial: una guía de otro país no sustituye los circuitos ni las recomendaciones locales.' % len(GUIAS),
                  '%d current guidelines, frameworks and programmes (WHO, semFYC-PAPPS, Spanish Ministry of Health, NICE, USPSTF, ESC, ADA, GOLD, GINA, KDIGO…) summarised in our own words and linked to the issuing body. Always check the official version: a guideline from another country does not replace local pathways.' % len(GUIAS)),
            figure('s-guias', lang, 'fig side-fig', eager=True, ratio='4/3'))
        body += sel + '<div class="wrap">%s<p class="note">%s</p></div>' % (out, L(lang, 'Los textos de las guías no se reproducen aquí. Los enlaces no implican afiliación ni aval de los organismos responsables.', 'Guideline texts are not reproduced here. Links do not imply affiliation with or endorsement by the issuing bodies.'))
        path = u('guias', lang)
        write(path, page(path, lang, L(lang, 'Guías y marcos', 'Guidelines'), L(lang, '%d guías de práctica clínica y marcos de atención primaria resumidos y enlazados.' % len(GUIAS), '%d clinical guidelines and primary care frameworks summarised and linked.' % len(GUIAS)),
                         body, u('guias', other), og_img('s-guias'), 'CollectionPage', crumbs=crumbs_home(lang) + [(L(lang, 'Guías', 'Guidelines'), path)]))

# ---------- historia ----------
def build_historia():
    for lang in ('es', 'en'):
        other = 'en' if lang == 'es' else 'es'
        items = ''
        for h in HIST:
            d = tx(h, lang)
            src = h.get('fuente') or {}
            items += '<li><span class="year">%s</span><div><h2>%s</h2><p>%s</p>%s</div></li>' % (esc(h['year']), esc(d['titulo']), esc(d['texto']),
                ('<p class="smeta">%s <a href="%s" rel="noopener">%s</a></p>' % (L(lang, 'Fuente:', 'Source:'), esc(src.get('url', '#')), esc(src.get('t', '')))) if src else '')
        hero = '<figure class="fig side-fig"><img src="/assets/img/the-doctor-fildes.jpg?v=luz1" alt="%s" width="703" height="481"><figcaption><span class="capt">%s</span><span class="credit">Luke Fildes, 1891 · Tate · %s</span></figcaption></figure>' % (
            L(lang, 'Cuadro «The Doctor»: un médico vela a una niña enferma en una casa humilde', 'The Doctor painting: a doctor watches over a sick child in a humble home'),
            L(lang, '«The Doctor», 1891.', 'The Doctor, 1891.'), L(lang, 'Dominio público', 'Public domain'))
        body = '<header class="phead wrap split"><div><p class="eyebrow">%s</p><h1>%s</h1><p class="lead">%s</p></div>%s</header>' % (
            L(lang, 'Un enfoque con historia', 'An approach with a history'), L(lang, 'Historia de la atención primaria', 'History of primary care'),
            L(lang, 'De la relación clínica junto a la cama al compromiso colectivo con la salud de la población: %d hitos internacionales y de España.' % len(HIST),
                  'From the bedside relationship to a collective commitment to population health: %d international and Spanish milestones.' % len(HIST)), hero)
        body += '<div class="wrap narrow"><ol class="timeline-v">%s</ol></div>' % items
        path = u('historia', lang)
        write(path, page(path, lang, L(lang, 'Historia', 'History'), L(lang, 'Hitos de la historia de la atención primaria y la medicina de familia, de 1891 a hoy.', 'Milestones in the history of primary care and family medicine, from 1891 to today.'),
                         body, u('historia', other), crumbs=crumbs_home(lang) + [(L(lang, 'Historia', 'History'), path)]))

# ---------- glosario ----------
def build_glosario():
    import unicodedata
    def key(s): return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(c) != 'Mn')
    for lang in ('es', 'en'):
        other = 'en' if lang == 'es' else 'es'
        terms = sorted([tx(g, lang) for g in GLOS], key=lambda d: key(d['t']))
        letters = []
        out = ''
        cur = None
        for d in terms:
            l = key(d['t'])[0].upper()
            if l != cur:
                if cur:
                    out += '</dl>'
                out += '<h2 id="l-%s">%s</h2><dl>' % (l, l)
                letters.append(l)
                cur = l
            out += '<dt id="%s">%s</dt><dd>%s</dd>' % (T.slug(d['t']), esc(d['t']), esc(d['d']))
        out += '</dl>'
        az = '<nav class="az wrap">%s</nav>' % ''.join('<a href="#l-%s">%s</a>' % (l, l) for l in letters)
        body = phead(L(lang, 'Palabras claras', 'Plain words'), L(lang, 'Glosario de atención primaria', 'Primary care glossary'),
                     L(lang, '%d términos explicados en lenguaje claro.' % len(terms), '%d terms explained in plain language.' % len(terms)))
        body += az + '<div class="wrap narrow glos">%s</div>' % out
        path = u('glosario', lang)
        ld = {"@type": "DefinedTermSet"}
        write(path, page(path, lang, L(lang, 'Glosario', 'Glossary'), L(lang, 'Glosario de atención primaria: %d términos explicados.' % len(terms), 'Primary care glossary: %d terms explained.' % len(terms)),
                         body, u('glosario', other), og_img('s-glosario'), crumbs=crumbs_home(lang) + [(L(lang, 'Glosario', 'Glossary'), path)]))

# ---------- recuadro de Medpedia (formación y portada) ----------
def medpedia_box(lang, home=False):
    mp_spec = 'https://medpedia.net/especialidades/atencion-primaria/' if lang == 'es' else 'https://medpedia.net/en/specialties/primary-care-and-family-medicine/'
    return (('<section class="wrap medpedia-cta"%s>' % ('' if home else ' id="examenes"')) + '<div class="mp-box"><p class="eyebrow">%s</p><h2>%s</h2><p>%s</p>'
                 '<ul class="mp-list"><li>%s</li><li>%s</li><li>%s</li></ul>'
                 '<div class="actions"><a class="btn primary" href="https://medpedia.net/cuenta/?banco=atencion-primaria">%s</a><a class="btn" href="%s">%s</a></div>'
                 '<p class="mp-note">%s</p></div></section>') % (
            L(lang, 'Exámenes completos en Medpedia', 'Full exams on Medpedia'),
            L(lang, '5 exámenes de 200 preguntas de atención primaria y medicina de familia', '5 exams of 200 questions on primary care and family medicine'),
            (L(lang, 'Aprende poniéndote a prueba. En <a href="%s">Formación</a> tienes %d preguntas gratuitas con explicación.' % (u('formacion', lang), len(QUIZ)), 'Learn by testing yourself. <a href="%s">Learning</a> has %d free questions with explanations.' % (u('formacion', lang), len(QUIZ))) + ' ' if home else '') + L(lang, ('' if home else 'Las preguntas de esta página son gratuitas. ') + 'Si preparas una oposición o un concurso de plazas de medicina familiar y comunitaria, o quieres poner a prueba tus conocimientos, los 5 exámenes completos están disponibles con la suscripción anual a <a href="https://medpedia.net/">Medpedia</a> (45 €/año, todas las especialidades).',
                  ('' if home else 'The questions on this page are free. ') + 'If you are preparing for a family medicine post or exam, or want to test your knowledge, the 5 full exams are available with an annual <a href="https://medpedia.net/">Medpedia</a> subscription (€45/year, all specialties).'),
            L(lang, '1.000 preguntas tipo test con 4 opciones, en castellano e inglés', '1,000 multiple-choice questions with 4 options, in Spanish and English'),
            L(lang, 'Más de la mitad son casos clínicos de consulta, como en los exámenes de plazas', 'Over half are clinical cases from the consultation, as in recruitment exams'),
            L(lang, 'Explicación de cada respuesta, resultado en tu correo y examen y soluciones en PDF', 'An explanation for every answer, results by email, and the exam and answers as PDFs'),
            L(lang, 'Suscribirse en Medpedia', 'Subscribe on Medpedia'), mp_spec, L(lang, 'Ver los exámenes', 'See the exams'),
            L(lang, 'Preguntas formativas basadas en el contenido de AtencionPrimaria.org y en sus fuentes. No sustituyen al temario oficial de ninguna convocatoria.',
                  'Educational questions based on the content of AtencionPrimaria.org and its sources. They do not replace the official syllabus of any exam.'))

# ---------- formación (cuestionario) ----------
def build_formacion():
    for lang in ('es', 'en'):
        other = 'en' if lang == 'es' else 'es'
        data = [{'a': q.get('area'), 'q': tx(q, lang)['q'], 'o': tx(q, lang)['opts'], 'k': tx(q, lang)['ok'], 'e': tx(q, lang)['exp']} for q in QUIZ]
        areas = {a['id']: a[lang] for a in AREAS}
        opts = ''.join('<option value="%s">%s</option>' % (a['id'], esc(a[lang])) for a in AREAS)
        body = '<header class="phead wrap split"><div><p class="eyebrow">%s</p><h1>%s</h1><p class="lead">%s</p></div>%s</header>' % (
            L(lang, 'Aprender de la práctica', 'Learning from practice'), L(lang, 'Ponte a prueba', 'Test yourself'),
            L(lang, '%d preguntas sobre principios, actividad y organización de la atención primaria, con explicación en cada respuesta. Sin registro ni acreditación: las respuestas no salen de tu navegador.' % len(data),
                  '%d questions on the principles, practice and organisation of primary care, with an explanation for every answer. No sign-up or accreditation: answers never leave your browser.' % len(data)),
            figure('s-formacion', lang, 'fig side-fig', eager=True, ratio='4/3'))
        body += ('<div class="wrap quizwrap"><div class="quizctl"><label for="qa">%s</label><select id="qa"><option value="">%s</option>%s</select><label for="qn">%s</label><select id="qn"><option>10</option><option>20</option><option value="0">%s</option></select><button class="btn primary" id="qstart" type="button">%s</button></div>'
                 '<div class="quizbox" id="quiz" aria-live="polite"></div></div>') % (
            L(lang, 'Área', 'Area'), L(lang, 'Todas las áreas', 'All areas'), opts, L(lang, 'Preguntas', 'Questions'), L(lang, 'Todas', 'All'), L(lang, 'Empezar', 'Start'))
        body += medpedia_box(lang)
        script = '<script>window.QUIZ=%s;window.AREAS=%s;window.LANG="%s";</script>' % (json.dumps(data, ensure_ascii=False).replace('</', '<\\/'), json.dumps(areas, ensure_ascii=False), lang)
        path = u('formacion', lang)
        write(path, page(path, lang, L(lang, 'Formación', 'Learning'), L(lang, 'Cuestionario de autoevaluación sobre atención primaria: %d preguntas con explicación.' % len(data), 'Primary care self-assessment quiz: %d questions with explanations.' % len(data)),
                         body, u('formacion', other), og_img('s-formacion'), crumbs=crumbs_home(lang) + [(L(lang, 'Formación', 'Learning'), path)], scripts=script))

# ---------- preparar / derechos / mejora / faq ----------
def build_people():
    pr = EXTRAS['preparar']
    for lang in ('es', 'en'):
        other = 'en' if lang == 'es' else 'es'
        def checks(lst, name):
            return '<div class="checklist">%s</div>' % ''.join('<label><input type="checkbox" name="%s"> <span>%s</span></label>' % (name, esc(i[lang])) for i in lst)
        body = '<header class="phead wrap split"><div><p class="eyebrow">%s</p><h1>%s</h1><p class="lead">%s</p></div>%s</header>' % (
            L(lang, 'Preparar la conversación', 'Preparing the conversation'), L(lang, 'Preparar la visita al centro de salud', 'Preparing your health centre visit'),
            L(lang, 'Una ayuda para organizar la consulta. Las casillas no se guardan ni se envían; no hace falta introducir datos personales. No evalúa síntomas ni determina la urgencia: ante una emergencia, llama al 112.',
                  'A tool to organise your appointment. Ticks are not saved or sent and no personal data is needed. It does not assess symptoms or urgency: in an emergency, call 112.'),
            figure('s-preparar', lang, 'fig side-fig', eager=True, ratio='4/3'))
        body += '<div class="wrap cols3 prep"><section class="card"><h2>%s</h2>%s</section><section class="card"><h2>%s</h2>%s</section><section class="card"><h2>%s</h2>%s</section></div>' % (
            L(lang, 'Antes', 'Before'), checks(pr['antes'], 'a'), L(lang, 'Durante', 'During'), checks(pr['durante'], 'd'), L(lang, 'Después', 'After'), checks(pr['despues'], 'p'))
        body += '<div class="wrap actions"><button class="btn" type="button" data-print>%s</button><button class="btn" type="button" data-clear>%s</button><a class="btn" href="%s">%s</a></div>' % (
            L(lang, 'Imprimir la lista', 'Print the list'), L(lang, 'Borrar selección', 'Clear ticks'), u('derechos', lang), L(lang, 'Tus derechos en la consulta', 'Your rights in the consultation'))
        body += '<section class="band"><div class="wrap narrow"><h2>%s</h2><ol class="steps-list">%s</ol><p class="note">%s</p></div></section>' % (
            L(lang, 'Durante la conversación: comprender es parte del plan', 'During the conversation: understanding is part of the plan'),
            ''.join('<li>%s</li>' % L(lang, es, en) for es, en in [('¿Cuál es la prioridad de hoy?', 'What is today’s priority?'), ('¿Qué sabemos y qué queda por aclarar?', 'What do we know and what still needs clarifying?'),
                                                                  ('¿Qué opciones tenemos y qué implica cada una?', 'What are the options and what does each involve?'), ('¿Qué seguimiento hemos acordado?', 'What follow-up have we agreed?'),
                                                                  ('¿Qué cambios harían necesario volver a consultar?', 'What changes would mean I should come back?')]),
            L(lang, 'El profesional adapta estas preguntas al contexto y a las necesidades de comunicación de cada persona.', 'Professionals adapt these questions to each person’s context and communication needs.'))
        path = u('preparar', lang)
        write(path, page(path, lang, L(lang, 'Preparar la visita', 'Prepare your visit'), L(lang, 'Lista práctica para preparar la consulta en el centro de salud: antes, durante y después.', 'A practical checklist for your health centre appointment: before, during and after.'),
                         body, u('preparar', other), og_img('s-preparar'), crumbs=crumbs_home(lang) + [(L(lang, 'Preparar la visita', 'Prepare your visit'), path)]))
        # derechos
        body = phead(L(lang, 'Personas en el centro', 'People at the centre'), L(lang, 'Tus derechos en atención primaria', 'Your rights in primary care'),
                     L(lang, 'Diez derechos que conviene conocer. Se basan en la normativa general del Sistema Nacional de Salud (Ley 14/1986 General de Sanidad y Ley 41/2002 de autonomía del paciente); cada comunidad autónoma los concreta.',
                           'Ten rights worth knowing. They are based on the general law of the Spanish National Health System (General Health Act 14/1986 and Patient Autonomy Act 41/2002); each region sets out the details.'))
        body += '<div class="wrap narrow"><ol class="rights">%s</ol></div>' % ''.join('<li>%s</li>' % esc(d[lang]) for d in EXTRAS['derechos'])
        path = u('derechos', lang)
        write(path, page(path, lang, L(lang, 'Derechos', 'Rights'), L(lang, 'Derechos de las personas en la atención primaria de salud.', 'People’s rights in primary health care.'), body, u('derechos', other),
                         crumbs=crumbs_home(lang) + [(L(lang, 'Derechos', 'Rights'), path)]))
        # mejora
        mj = [tx(m, lang) for m in EXTRAS['mejora']]
        body = '<header class="phead wrap split"><div><p class="eyebrow">%s</p><h1>%s</h1><p class="lead">%s</p></div>%s</header>' % (
            L(lang, 'Mejora de servicios', 'Service improvement'), L(lang, 'Una idea de mejora, un plan concreto', 'One improvement idea, one concrete plan'),
            L(lang, 'Selecciona un ámbito y revisa una propuesta orientativa de trabajo para el equipo. No es un indicador calculado con datos del centro ni una evaluación acreditada.',
                  'Choose an area and review an indicative work plan for the team. It is not an indicator calculated from practice data or an accredited assessment.'),
            figure('s-mejora', lang, 'fig side-fig', eager=True, ratio='4/3'))
        body += '<div class="wrap improvement"><div><label for="mj">%s</label><select id="mj">%s</select><p class="note">%s</p></div><div id="mjout" aria-live="polite"></div></div>' % (
            L(lang, '¿Qué queréis mejorar?', 'What do you want to improve?'), ''.join('<option value="%d">%s</option>' % (i, esc(m['t'])) for i, m in enumerate(mj)),
            L(lang, 'El plan debe discutirse con el equipo, adaptarse al contexto e incorporar la experiencia de las personas.', 'The plan should be discussed with the team, adapted to context and include people’s experience.'))
        body += '<div class="wrap grid mj-all">%s</div>' % ''.join('<article class="card"><h2>%s</h2><p>%s</p></article>' % (esc(m['t']), esc(m['problema'])) for m in mj)
        script = '<script>window.MEJORA=%s;window.LANG="%s";</script>' % (json.dumps(mj, ensure_ascii=False).replace('</', '<\\/'), lang)
        path = u('mejora', lang)
        write(path, page(path, lang, L(lang, 'Mejora de servicios', 'Service improvement'), L(lang, 'Diez ámbitos de mejora para equipos de atención primaria, con acciones y medidas.', 'Ten improvement areas for primary care teams, with actions and measures.'),
                         body, u('mejora', other), og_img('s-mejora'), crumbs=crumbs_home(lang) + [(L(lang, 'Mejora', 'Improvement'), path)], scripts=script))
        # faq
        faq = [tx(q, lang) for q in EXTRAS['faq']]
        body = phead(L(lang, 'Dudas habituales', 'Common questions'), L(lang, 'Preguntas frecuentes', 'Frequently asked questions'), '')
        body += '<div class="wrap narrow">%s</div>' % ''.join('<details><summary>%s</summary><p>%s</p></details>' % (esc(q['q']), esc(q['a'])) for q in faq)
        ld = {"mainEntity": [{"@type": "Question", "name": q['q'], "acceptedAnswer": {"@type": "Answer", "text": q['a']}} for q in faq]}
        path = u('faq', lang)
        write(path, page(path, lang, L(lang, 'Preguntas frecuentes', 'FAQ'), L(lang, 'Respuestas a las dudas más habituales sobre la atención primaria y este portal.', 'Answers to common questions about primary care and this website.'),
                         body, u('faq', other), og_img('s-faq'), 'FAQPage', ld, crumbs=crumbs_home(lang) + [(L(lang, 'Preguntas frecuentes', 'FAQ'), path)]))

# ---------- fuentes agregadas ----------
def build_fuentes():
    allsrc = {}
    for f in FICHA.values():
        for s in f.get('fuentes', []):
            k = s.get('url')
            if k and k not in allsrc:
                allsrc[k] = s
    for b in BLOG:
        for s in b.get('fuentes', []):
            if s.get('url') and s['url'] not in allsrc:
                allsrc[s['url']] = s
    lst = sorted(allsrc.values(), key=lambda s: (str(s.get('org') or 'zzz').lower(), -int(s.get('year') or 0)))
    for lang in ('es', 'en'):
        other = 'en' if lang == 'es' else 'es'
        body = phead(L(lang, 'Método', 'Method'), L(lang, 'Todas las fuentes', 'All sources'),
                     L(lang, '%d documentos citados en las fichas y el blog: guías de práctica clínica, organismos públicos, sociedades científicas y artículos revisados por pares.' % len(lst),
                           '%d documents cited in the topics and blog: clinical guidelines, public bodies, professional societies and peer-reviewed articles.' % len(lst)))
        body += '<div class="wrap narrow"><input id="sq" class="sfilter" type="search" placeholder="%s" aria-label="%s"><ol class="srclist" id="srclist">%s</ol></div>' % (
            L(lang, 'Filtrar por organismo, año o título…', 'Filter by body, year or title…'), L(lang, 'Filtrar fuentes', 'Filter sources'),
            ''.join('<li><a href="%s" rel="noopener">%s</a> <span class="smeta">%s</span></li>' % (esc(s['url']), esc(s.get('t', '')), esc(' · '.join(str(x) for x in [s.get('org'), s.get('year')] if x))) for s in lst))
        path = u('fuentes', lang)
        write(path, page(path, lang, L(lang, 'Fuentes', 'Sources'), L(lang, 'Fuentes citadas en AtencionPrimaria.org.', 'Sources cited on AtencionPrimaria.org.'), body, u('fuentes', other),
                         crumbs=crumbs_home(lang) + [(L(lang, 'Fuentes', 'Sources'), path)]))
    return len(lst)

# ---------- páginas de proyecto ----------
def legal_pages(nsrc):
    titular = 'Alejandro Rosàs Navarro · NIF 35056148P · Calle Blaumar 19, bajos 1.ª, Sant Pere de Ribes (Barcelona) · <a href="mailto:info@medpedia.net">info@medpedia.net</a>'
    pages = {
     'quien': (('Quién está detrás', 'About'), (
        '<p>AtencionPrimaria.org es un proyecto de <strong>Alejandro Rosàs Navarro</strong>, médico de familia y especialista en Medicina Preventiva y Salud Pública, con más de 38 años de experiencia en atención primaria y colegiado en el Col·legi Oficial de Metges de Barcelona con el número 28574.</p>'
        '<p>Nace de la consulta del centro de salud, donde cada día se cruzan la clínica, los cuidados, la prevención, la familia y el barrio. La atención primaria es la puerta de entrada al sistema sanitario y el lugar donde se acompaña a las personas a lo largo de la vida, pero a menudo es la parte del sistema que peor se explica. Este portal quiere contarla con claridad: qué hace cada profesión del equipo, cómo se toman las decisiones, qué aporta la continuidad y cómo se conecta con la comunidad.</p>'
        '<p>Está pensado para tres públicos: la población general, que quiere entender y preparar mejor sus visitas; los estudiantes de ciencias de la salud; y los profesionales de todas las disciplinas de atención primaria, que encontrarán marcos, guías comentadas, casos y herramientas para la mejora.</p>'
        '<p>Forma parte de una red de enciclopedias médicas (Medpedia, Cardiolopedia, Neurolopedia, Pulmonopedia, Hormonapedia, Rheumatopedia y otras). AtencionPrimaria.org conecta motivos de consulta, cuidados, seguimiento y contexto; las enciclopedias de especialidad permiten profundizar en cada enfermedad sin duplicar contenido.</p>'
        '<p>No representa a ninguna sociedad científica ni administración, no recibe financiación de la industria y no ofrece asistencia sanitaria.</p>',
        '<p>AtencionPrimaria.org is a project by <strong>Alejandro Rosàs Navarro</strong>, a family physician and specialist in Preventive Medicine and Public Health with more than 38 years of experience in primary care, registered with the Barcelona Medical Council (no. 28574).</p>'
        '<p>It grew out of the health centre consulting room, where clinical care, nursing, prevention, family and neighbourhood meet every day. Primary care is the front door to the health system and the place that supports people throughout life, yet it is often the least well explained part of the system. This website aims to explain it clearly: what each profession in the team does, how decisions are made, what continuity adds and how care connects with the community.</p>'
        '<p>It is written for three audiences: the general public, who want to understand and prepare for their visits; health sciences students; and professionals from every primary care discipline, who will find frameworks, guideline summaries, cases and improvement tools.</p>'
        '<p>It is part of a network of medical encyclopedias (Medpedia, Cardiolopedia, Neurolopedia, Pulmonopedia, Hormonapedia, Rheumatopedia and others). AtencionPrimaria.org connects reasons for consultation, care, follow-up and context; the specialty encyclopedias go deeper into each condition.</p>'
        '<p>It does not represent any professional society or public body, receives no industry funding and does not provide health care.</p>')),
     'editorial': (('Enfoque editorial', 'Editorial policy'), (
        '<h2>Fuentes identificadas y actuales</h2><p>Cada ficha cita entre tres y seis fuentes, priorizando documentos vigentes de 2022 a 2026: Organización Mundial de la Salud, WONCA, semFYC y su Programa de Actividades Preventivas y de Promoción de la Salud (PAPPS), Ministerio de Sanidad, GuíaSalud, NICE, USPSTF, sociedades científicas europeas y revisiones Cochrane. En total, el portal enlaza %d documentos (<a href="/fuentes/">ver todas las fuentes</a>).</p>'
        '<h2>Lenguaje claro, sin alarmismo</h2><p>Explicamos los tecnicismos, evitamos cifras sin fuente y no prometemos curas. Distinguimos lo que se sabe de lo que está en debate.</p>'
        '<h2>Sin recomendaciones individuales</h2><p>No damos dosis ni pautas para personas concretas. Cada ficha indica cuándo consultar y cuándo llamar al 112.</p>'
        '<h2>Contexto español con mirada internacional</h2><p>Describimos el Sistema Nacional de Salud y sus programas, y señalamos cuándo una guía procede de otro país y puede no aplicarse aquí.</p>'
        '<h2>Revisión y actualización</h2><p>Cada página muestra su fecha de actualización. Revisamos las fichas cuando cambian las guías o los programas oficiales. Si detectas un error, escríbenos al correo del aviso legal.</p>'
        '<h2>Imágenes</h2><p>Las fotografías proceden de Unsplash y se acreditan junto a cada imagen. La pintura «The Doctor» (Luke Fildes, 1891) es de dominio público.</p>'
        '<h2>Uso de herramientas</h2><p>Para redactar y traducir los borradores se usan herramientas de apoyo, incluida la inteligencia artificial; el contenido se organiza, se contrasta con las fuentes citadas y se publica bajo la responsabilidad del autor.</p>' % nsrc,
        '<h2>Identified, current sources</h2><p>Each topic cites three to six sources, prioritising documents current between 2022 and 2026: the World Health Organization, WONCA, semFYC and its Preventive Activities and Health Promotion Programme (PAPPS), the Spanish Ministry of Health, GuíaSalud, NICE, USPSTF, European professional societies and Cochrane reviews. In total, the site links to %d documents (<a href="/en/sources/">see all sources</a>).</p>'
        '<h2>Plain language, no alarmism</h2><p>We explain technical terms, avoid unsourced figures and promise no cures. We distinguish what is known from what is debated.</p>'
        '<h2>No individual advice</h2><p>We give no doses or regimens for individuals. Each topic explains when to seek care and when to call 112.</p>'
        '<h2>Spanish context, international outlook</h2><p>We describe the Spanish National Health System and its programmes, and flag when a guideline comes from another country and may not apply locally.</p>'
        '<h2>Review and updates</h2><p>Every page shows its update date. We review topics when guidelines or official programmes change. If you spot an error, contact us at the address in the legal notice.</p>'
        '<h2>Images</h2><p>Photographs come from Unsplash and are credited next to each image. The painting The Doctor (Luke Fildes, 1891) is in the public domain.</p>'
        '<h2>Use of tools</h2><p>Drafting and translation use support tools, including artificial intelligence; content is organised, checked against the cited sources and published under the author’s responsibility.</p>' % nsrc)),
     'aviso': (('Aviso legal', 'Legal notice'), (
        '<h2>Titular</h2><p>%s</p><p>Médico de familia, especialista en Medicina Preventiva y Salud Pública. Colegiado en Barcelona con el número 28574.</p>'
        '<h2>Qué es AtencionPrimaria.org</h2><p>Un portal divulgativo y gratuito sobre atención primaria de salud, disponible en atencionprimaria.org. No presta servicios sanitarios, no ofrece diagnóstico ni tratamiento, no es un directorio de profesionales ni permite pedir cita, y no sustituye la consulta con tu equipo de salud.</p>'
        '<h2>Contenidos y licencia</h2><p>Los textos, preguntas y diseño son de elaboración propia y se publican bajo licencia <a href="https://creativecommons.org/licenses/by-nc/4.0/deed.es">CC BY-NC 4.0</a>, salvo indicación en contrario. Las fotografías proceden de Unsplash con la licencia indicada junto a cada una.</p>'
        '<h2>Responsabilidad</h2><p>Revisamos el contenido con regularidad, pero no podemos garantizar que esté libre de errores. Las recomendaciones cambian con las guías y con los programas de cada comunidad autónoma; en caso de duda prevalece el criterio de tu equipo sanitario. Los enlaces externos se ofrecen como referencia y no implican aval.</p>'
        '<h2>Ley aplicable</h2><p>Este aviso se rige por la legislación española.</p>' % titular,
        '<h2>Owner</h2><p>%s</p><p>Family physician, specialist in Preventive Medicine and Public Health. Registered with the Barcelona Medical Council, no. 28574.</p>'
        '<h2>What AtencionPrimaria.org is</h2><p>A free educational website about primary health care, available at atencionprimaria.org. It provides no health care, diagnosis or treatment, is not a directory of professionals or a booking service, and does not replace your health team.</p>'
        '<h2>Content and licence</h2><p>Texts, questions and design are original and published under a <a href="https://creativecommons.org/licenses/by-nc/4.0/">CC BY-NC 4.0</a> licence unless stated otherwise. Photographs come from Unsplash under the licence shown next to each.</p>'
        '<h2>Liability</h2><p>We review content regularly but cannot guarantee it is error-free. Recommendations change with guidelines and regional programmes; if in doubt, your health team’s judgement prevails. External links are provided for reference and imply no endorsement.</p>'
        '<h2>Applicable law</h2><p>This notice is governed by Spanish law.</p>' % titular)),
     'privacidad': (('Privacidad', 'Privacy'), (
        '<p>AtencionPrimaria.org no usa publicidad, cookies de seguimiento ni herramientas de estadísticas, y el autor no recoge datos personales de quienes la visitan.</p>'
        '<p>El cuestionario, la lista para preparar la visita y los filtros funcionan solo en tu navegador: no se envía ni se guarda nada.</p>'
        '<p>Las fotografías se cargan desde el servidor de imágenes de Unsplash (images.unsplash.com), que recibe la dirección IP y los datos técnicos habituales de tu navegador para servirlas, según su propia política de privacidad. El alojamiento (Hostinger) conserva durante un tiempo limitado registros técnicos de las visitas por motivos de seguridad.</p>'
        '<p>Si escribes al correo de contacto, tu dirección y tu mensaje se usan solo para responderte. No envíes informes médicos ni datos de salud: no podemos valorarlos. Puedes ejercer tus derechos de acceso, rectificación y supresión escribiendo al correo del aviso legal y reclamar ante la Agencia Española de Protección de Datos.</p>',
        '<p>AtencionPrimaria.org uses no advertising, tracking cookies or analytics, and the author collects no personal data from visitors.</p>'
        '<p>The quiz, the visit checklist and the filters run only in your browser: nothing is sent or stored.</p>'
        '<p>Photographs load from Unsplash’s image server (images.unsplash.com), which receives your IP address and the usual technical browser data needed to serve them, under its own privacy policy. The host (Hostinger) keeps technical visit logs for a limited time for security reasons.</p>'
        '<p>If you email us, your address and message are used only to reply. Please do not send medical reports or health data: we cannot assess them. You can exercise your rights of access, rectification and erasure by writing to the address in the legal notice and complain to the Spanish Data Protection Agency (AEPD).</p>')),
     'cookies': (('Cookies', 'Cookies'), (
        '<p>AtencionPrimaria.org no instala cookies propias ni de terceros con fines de publicidad o estadística. Por eso no verás un aviso de cookies. Si en el futuro se activaran estadísticas, se pedirá antes tu permiso y se actualizará esta página.</p><p>Puedes ver, borrar o bloquear las cookies en la configuración de tu navegador.</p>',
        '<p>AtencionPrimaria.org sets no first- or third-party cookies for advertising or analytics, which is why you will not see a cookie banner. If analytics were ever enabled, we would ask for your consent first and update this page.</p><p>You can view, delete or block cookies in your browser settings.</p>')),
    }
    for key, ((tes, ten), (bes, ben)) in pages.items():
        for lang in ('es', 'en'):
            other = 'en' if lang == 'es' else 'es'
            title = L(lang, tes, ten)
            body = phead(L(lang, 'Proyecto', 'Project'), title, '') + '<div class="wrap narrow"><article class="prose legal">%s<p class="smeta">%s %s</p></article></div>' % (L(lang, bes, ben), L(lang, 'Última actualización:', 'Last updated:'), fdate(TODAY, lang))
            path = u(key, lang)
            write(path, page(path, lang, title, title + ' · ' + NAME, body, u(key, other), crumbs=crumbs_home(lang) + [(title, path)]))
    # red Medpedia
    for lang in ('es', 'en'):
        other = 'en' if lang == 'es' else 'es'
        body = phead(L(lang, 'La red Medpedia', 'The Medpedia network'), L(lang, 'Una persona. Conocimiento conectado.', 'One person. Connected knowledge.'),
                     L(lang, 'AtencionPrimaria.org conecta motivos de consulta, cuidados, seguimiento y contexto. Las enciclopedias de especialidad permiten profundizar en cada problema sin duplicar contenido.',
                           'AtencionPrimaria.org connects reasons for consultation, care, follow-up and context. The specialty encyclopedias let you go deeper into each condition without duplication.'))
        body += '<div class="wrap resources">%s</div>' % ''.join('<a href="%s" rel="noopener"><strong>%s</strong><span>%s</span></a>' % (h, n, h.replace('https://', '').strip('/')) for n, h in NETWORK)
        path = u('red', lang)
        write(path, page(path, lang, L(lang, 'Red Medpedia', 'Medpedia network'), L(lang, 'Enciclopedias médicas conectadas con AtencionPrimaria.org.', 'Medical encyclopedias connected with AtencionPrimaria.org.'), body, u('red', other),
                         crumbs=crumbs_home(lang) + [(L(lang, 'Red Medpedia', 'Medpedia network'), path)]))

# ---------- buscador ----------
def _txt(o):
    if isinstance(o, str): return o
    if isinstance(o, dict): return ' '.join(_txt(v) for v in o.values())
    if isinstance(o, list): return ' '.join(_txt(v) for v in o)
    return ''

def _cut(t, n): 
    t = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', t)).strip()
    return t[:n]

def build_search():
    for lang in ('es', 'en'):
        other = 'en' if lang == 'es' else 'es'
        idx = []
        def add(t, url, k, d, h='', n=''):
            idx.append({'t': t, 'u': url, 'k': k, 'd': _cut(d, 220), 'h': _cut(h, 400), 'n': _cut(n, 2600)})
        for f in FICHA.values():
            d = tx(f, lang)
            add(d['titulo'], ficha_url(f, lang), L(lang, 'Ficha', 'Topic') + ' · ' + AREA[f['area']][lang], d['resumen'],
                ' '.join(d.get('claves', []) + [x.get('h', '') for x in d['secciones']] + [AREA[f['area']]['es'], AREA[f['area']]['en']]),
                ' '.join([d['lead'], _txt(d['secciones']), _txt(d.get('faq', []))]))
        for a in AREAS:
            add(a[lang], area_url(a, lang), L(lang, 'Área', 'Area'), a['ds'] if lang == 'es' else a['de'],
                ' '.join(tx(f, lang)['titulo'] for f in FICHA.values() if f['area'] == a['id']) if 'id' in a else '')
        for b in BLOG:
            d = tx(b, lang); add(d['titulo'], blog_url(b, lang), 'Blog · ' + b.get('categoria_' + lang, ''), d['resumen'], ' '.join(d.get('claves', [])), d['lead'] + ' ' + _txt(d.get('secciones', [])))
        for c in CASOS:
            d = tx(c, lang); add(d['titulo'], caso_url(c, lang), L(lang, 'Caso práctico', 'Case study'), d['resumen'], '', _txt({k: v for k, v in d.items() if k not in ('titulo', 'resumen')}))
        for e in EQUIPO:
            d = tx(e, lang); add(d['titulo'], eq_url(e, lang), L(lang, 'Equipo', 'Team'), d['resumen'], '', _txt({k: v for k, v in d.items() if k not in ('titulo', 'resumen')}))
        for g in GUIAS:
            d = tx(g, lang); add(g['titulo'], u('guias', lang) + '#' + g['slug'], L(lang, 'Guía', 'Guideline') + ' · ' + g['org'] + ' · ' + str(g.get('year', '')), d['resumen'],
                                 g['org'] + ' ' + g.get('tipo_' + lang, ''), _txt(d.get('mensajes', [])) + ' ' + _txt(d.get('para_quien', '')))
        for g in GLOS:
            d = tx(g, lang); add(d['t'], u('glosario', lang) + '#' + T.slug(d['t']), L(lang, 'Glosario', 'Glossary'), d['d'], '', d['d'])
        for k, es, en in [('temas', 'Todos los temas', 'All topics'), ('guias', 'Guías clínicas y de práctica', 'Clinical guidelines'), ('casos', 'Casos prácticos', 'Case studies'),
                          ('equipo', 'El equipo de atención primaria', 'The primary care team'), ('blog', 'Blog', 'Blog'), ('glosario', 'Glosario', 'Glossary'),
                          ('preparar', 'Preparar la visita', 'Prepare your visit'), ('formacion', 'Formación: cuestionario', 'Learning: quiz'), ('mejora', 'Mejora de servicios', 'Service improvement'),
                          ('historia', 'Historia de la atención primaria', 'History of primary care'), ('derechos', 'Derechos', 'Rights'), ('faq', 'Preguntas frecuentes', 'FAQ'), ('fuentes', 'Fuentes', 'Sources'), ('red', 'Red Medpedia', 'Medpedia network')]:
            add(L(lang, es, en), u(k, lang), L(lang, 'Sección', 'Section'), '')
        os.makedirs(os.path.join(ROOT, 'assets'), exist_ok=True)
        json.dump(idx, open(os.path.join(ROOT, 'assets', 'search-%s.json' % lang), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        body = phead(L(lang, 'Buscar', 'Search'), L(lang, 'Buscar en AtencionPrimaria.org', 'Search AtencionPrimaria.org'), '')
        body += '<div class="wrap narrow"><div id="srch-page" class="srch-page" role="search"><noscript>%s</noscript></div></div>' % L(lang, 'El buscador necesita JavaScript.', 'Search needs JavaScript.')
        path = u('buscar', lang)
        write(path, page(path, lang, L(lang, 'Buscar', 'Search'), L(lang, 'Buscador de AtencionPrimaria.org.', 'AtencionPrimaria.org search.'), body, u('buscar', other),
                         crumbs=crumbs_home(lang) + [(L(lang, 'Buscar', 'Search'), path)], scripts='<script>window.LANG="%s";</script>' % lang))

# ---------- home ----------
def build_home():
    acts = ESQ['activities']
    for lang in ('es', 'en'):
        other = 'en' if lang == 'es' else 'es'
        i = 0 if lang == 'es' else 1
        nf = len(FICHA)
        hero = ('<section class="hero"><div class="wrap hero-grid"><div><p class="eyebrow">%s</p><h1>%s</h1><p class="lead">%s</p>'
                '<form class="search" role="search" action="%s"><label class="sr" for="hero-q">%s</label><input id="hero-q" name="q" type="search" autocomplete="off" placeholder="%s"><button class="btn primary">%s</button></form>'
                '<div class="chips">%s</div><div class="actions"><a class="btn primary" href="%s">%s</a><a class="btn" href="%s">%s</a></div></div>'
                '<figure class="fig hero-fig"><img src="/assets/img/the-doctor-fildes.jpg?v=luz1" alt="%s" width="703" height="481" fetchpriority="high"><figcaption><strong>%s</strong>%s<span class="credit">«The Doctor» · Luke Fildes, 1891 · Tate · %s</span></figcaption></figure></div>'
                '<div class="wrap stats"><div><strong>%d</strong><span>%s</span></div><div><strong>20</strong><span>%s</span></div><div><strong>%d</strong><span>%s</span></div><div><strong>%d</strong><span>%s</span></div><div><strong>%d</strong><span>%s</span></div><div><strong>2</strong><span>%s</span></div></div></section>') % (
            L(lang, 'Atención primaria de salud · Personas y comunidad', 'Primary health care · People and community'),
            L(lang, 'Cerca de las personas. <em>Conectados con su salud.</em>', 'Close to people. <em>Connected to their health.</em>'),
            L(lang, 'Atención clínica, cuidados, prevención y comunidad. Un portal para comprender y mejorar el primer nivel de atención, con una mirada integral a personas, familias y territorio.',
                  'Clinical care, nursing, prevention and community. A website to understand and improve first-contact care, with a whole-person view of individuals, families and places.'),
            u('buscar', lang), L(lang, 'Buscar', 'Search'), L(lang, 'Busca un tema: diabetes, caídas, duelo, vacunas…', 'Search a topic: diabetes, falls, grief, vaccines…'), L(lang, 'Buscar', 'Search'),
            ''.join('<a class="chip" href="%s">%s</a>' % (ficha_url(FICHA[s], lang), esc(tx(FICHA[s], lang)['titulo'])) for s in ['vacunacion-a-lo-largo-de-la-vida', 'hipertension-arterial', 'multimorbilidad', 'insomnio', 'prevencion-de-caidas', 'polifarmacia-y-deprescripcion'] if s in FICHA),
            u('temas', lang), L(lang, 'Explorar los %d temas' % nf, 'Explore all %d topics' % nf), u('preparar', lang), L(lang, 'Preparar mi visita', 'Prepare my visit'),
            L(lang, 'Cuadro «The Doctor»: un médico vela a una niña enferma', 'The Doctor painting: a doctor watches over a sick child'),
            L(lang, 'La presencia también forma parte del cuidado.', 'Being there is part of care.'),
            L(lang, 'Una imagen histórica de la atención en el domicilio. Hoy, esa relación se apoya en evidencia, equipos y participación de la persona. ', 'A historical image of home care. Today that relationship rests on evidence, teams and people’s participation. '),
            L(lang, 'Dominio público', 'Public domain'),
            nf, L(lang, 'fichas', 'topics'), L(lang, 'áreas', 'areas'), len(GUIAS), L(lang, 'guías comentadas', 'guideline summaries'), len(CASOS), L(lang, 'casos', 'cases'), len(BLOG), L(lang, 'artículos', 'articles'), L(lang, 'idiomas', 'languages'))
        principles = '<section class="compact"><div class="wrap principles">%s</div></section>' % ''.join('<div><h3>%s</h3><p>%s</p></div>' % (L(lang, a, b), L(lang, c, d)) for a, b, c, d in [
            ('Accesibilidad', 'Accessibility', 'Un primer contacto próximo y adecuado a cada necesidad.', 'A close first point of contact suited to each need.'),
            ('Continuidad', 'Continuity', 'Una relación que ayuda a comprender la trayectoria de salud.', 'A relationship that helps make sense of a person’s health journey.'),
            ('Integralidad', 'Comprehensiveness', 'Atender problemas físicos, emocionales y sociales relacionados.', 'Caring for related physical, emotional and social problems.'),
            ('Coordinación', 'Coordination', 'Conectar personas, profesionales y niveles asistenciales.', 'Connecting people, professionals and levels of care.')])
        routes = '<section><div class="wrap"><div class="section-head"><div><p class="eyebrow">%s</p><h2>%s</h2></div><p>%s</p></div><div class="route-grid">%s</div></div></section>' % (
            L(lang, 'Rutas de lectura', 'Reading routes'), L(lang, 'Tres maneras de empezar', 'Three ways to start'),
            L(lang, 'Para profesionales, estudiantes y personas que quieren conocer mejor qué aporta la atención primaria.', 'For professionals, students and anyone who wants to understand what primary care offers.'),
            ''.join('<article>%s<h3>%s</h3><p>%s</p><a class="btn" href="%s">%s</a></article>' % (thumb(img, lang), L(lang, a, b), L(lang, c, d), h, L(lang, 'Explorar esta ruta', 'Explore this route')) for a, b, c, d, h, img in [
                ('Personas y familias', 'People and families', 'Entender la atención, preparar la consulta y participar en el plan.', 'Understand care, prepare for appointments and take part in the plan.', u('preparar', lang), 's-preparar'),
                ('Profesionales y estudiantes', 'Professionals and students', 'Conectar clínica, cuidados, evidencia y aprendizaje.', 'Connect clinical care, nursing, evidence and learning.', u('guias', lang), 's-formacion'),
                ('Equipos y comunidad', 'Teams and community', 'Explorar organización, acceso, equidad y evaluación.', 'Explore organisation, access, equity and evaluation.', u('mejora', lang), 's-home-comunidad')]))
        act = acts[0]
        activity = ('<section class="dark"><div class="wrap"><div class="section-head"><div><p class="eyebrow">%s</p><h2>%s</h2></div><p>%s</p></div>'
                    '<div class="activity-tabs" id="acts" role="group" aria-label="%s">%s</div><div class="activity-panel" id="actpanel" aria-live="polite"></div></div></section>') % (
            L(lang, 'La atención primaria en la práctica', 'Primary care in practice'), L(lang, 'Atención que acompaña, dentro y fuera de la consulta.', 'Care that accompanies, inside and outside the consulting room.'),
            L(lang, 'Un equipo con competencias complementarias atiende necesidades nuevas, acompaña enfermedades crónicas y conecta los cuidados con el entorno.', 'A team with complementary skills meets new needs, supports long-term conditions and connects care with people’s surroundings.'),
            L(lang, 'Actividad', 'Activity'), ''.join('<button type="button" data-act="%d" aria-pressed="%s">%s</button>' % (k, 'true' if k == 0 else 'false', esc(a[lang])) for k, a in enumerate(acts)))
        team = '<section><div class="wrap"><div class="section-head"><div><p class="eyebrow">%s</p><h2>%s</h2></div><p>%s</p></div><div class="tgrid small">%s</div></div></section>' % (
            L(lang, 'Un equipo, competencias complementarias', 'One team, complementary skills'), L(lang, 'Cuidar requiere más de una mirada.', 'Caring takes more than one perspective.'),
            L(lang, 'La composición del equipo varía entre sistemas y territorios. Conoce qué aporta cada profesión y cuándo acudir.', 'Team composition varies between systems and regions. Find out what each profession offers and when to see them.'),
            ''.join('<a class="tcard" href="%s">%s<span class="tbody"><strong>%s</strong><span>%s</span></span></a>' % (eq_url(e, lang), thumb('e-' + e['slug_es'], lang), esc(tx(e, lang)['titulo']), esc(tx(e, lang)['resumen'])) for e in EQUIPO))
        areas = '<section class="tint"><div class="wrap"><div class="section-head"><div><p class="eyebrow">%s</p><h2>%s</h2></div><p>%s</p></div><div class="agrid compact-areas">%s</div><p class="center"><a class="btn primary" href="%s">%s</a></p></div></section>' % (
            L(lang, 'Explorar el conocimiento', 'Explore the knowledge'), L(lang, 'Un mapa de la atención cotidiana.', 'A map of everyday care.'),
            L(lang, '%d fichas en veinte áreas, cada una con ideas clave, abordaje, papel del equipo, cuándo consultar y fuentes actuales.' % nf, '%d topics in twenty areas, each with key points, approach, team roles, when to seek care and current sources.' % nf),
            ''.join('<a class="acard mini" href="%s">%s<span class="abody"><strong>%s</strong><span>%s</span></span></a>' % (area_url(a, lang), thumb('a-' + a['id'], lang), esc(a[lang]), esc(a['ds'] if lang == 'es' else a['de'])) for a in AREAS),
            u('temas', lang), L(lang, 'Ver todas las fichas', 'See all topics'))
        casos = '<section><div class="wrap"><div class="section-head"><div><p class="eyebrow">%s</p><h2>%s</h2></div><p>%s</p></div><div class="grid">%s</div><p class="center"><a class="btn" href="%s">%s</a></p></div></section>' % (
            L(lang, 'Consulta, contexto y continuidad', 'Consultation, context and continuity'), L(lang, 'Situaciones reales. Una mirada integral.', 'Realistic situations. A whole-person view.'),
            L(lang, 'Casos ficticios centrados en el proceso asistencial. No representan recomendaciones para una persona concreta.', 'Fictional cases focused on the care process. They are not recommendations for any individual.'),
            ''.join('<article class="card case-card"><span class="tag">%s</span><h3><a href="%s">%s</a></h3><p>%s</p></article>' % (esc(AREA[c['area']][lang]) if c.get('area') in AREA else '', caso_url(c, lang), esc(tx(c, lang)['titulo']), esc(tx(c, lang)['resumen'])) for c in CASOS[:6]),
            u('casos', lang), L(lang, 'Ver los %d casos' % len(CASOS), 'See all %d cases' % len(CASOS)))
        tools = '<section class="tint"><div class="wrap cols3">%s</div></section>' % ''.join('<article class="card tool"><p class="eyebrow">%s</p><h3>%s</h3><p>%s</p><a class="btn primary" href="%s">%s</a></article>' % (L(lang, a, b), L(lang, c, d), L(lang, e, f), h, L(lang, g, hh)) for a, b, c, d, e, f, h, g, hh in [
            ('Preparar la conversación', 'Prepare the conversation', 'Una consulta mejor preparada', 'A better-prepared appointment', 'Lista práctica para antes, durante y después de la visita, que no guarda ni envía datos.', 'A practical checklist for before, during and after your visit. No data is saved or sent.', u('preparar', lang), 'Preparar la visita', 'Prepare your visit'),
            ('Mejora de servicios', 'Service improvement', 'Una idea de mejora, un plan concreto', 'One idea, one concrete plan', 'Diez ámbitos de mejora para equipos con acciones y medidas orientativas.', 'Ten improvement areas for teams, with indicative actions and measures.', u('mejora', lang), 'Ver los planes', 'See the plans'),
            ('Aprender de la práctica', 'Learning from practice', 'Ponte a prueba', 'Test yourself', '%d preguntas con explicación sobre principios, actividad y organización.' % len(QUIZ), '%d questions with explanations on principles, practice and organisation.' % len(QUIZ), u('formacion', lang), 'Empezar el cuestionario', 'Start the quiz')])
        guias = '<section><div class="wrap"><div class="section-head"><div><p class="eyebrow">%s</p><h2>%s</h2></div><p>%s</p></div><div class="resources">%s</div><p class="center"><a class="btn" href="%s">%s</a></p></div></section>' % (
            L(lang, 'Biblioteca de práctica y organización', 'Practice and organisation library'), L(lang, 'Marcos y guías para profundizar.', 'Frameworks and guidelines to go deeper.'),
            L(lang, 'Resúmenes propios de %d guías vigentes, enlazadas a su organismo. Una guía de otro país no sustituye los circuitos locales.' % len(GUIAS), 'Our own summaries of %d current guidelines, linked to the issuing body. A guideline from another country does not replace local pathways.' % len(GUIAS)),
            ''.join('<a href="%s#%s"><strong>%s</strong><span>%s · %s</span></a>' % (u('guias', lang), g['slug'], esc(g['titulo']), esc(g['org']), g['year']) for g in GUIAS[:6]),
            u('guias', lang), L(lang, 'Ver las %d guías' % len(GUIAS), 'See all %d guidelines' % len(GUIAS)))
        blog = '<section class="tint"><div class="wrap"><div class="section-head"><div><p class="eyebrow">Blog</p><h2>%s</h2></div><p>%s</p></div><div class="tgrid">%s</div><p class="center"><a class="btn" href="%s">%s</a></p></div></section>' % (
            L(lang, 'Actualidad de la atención primaria', 'Primary care news'), L(lang, 'Campañas, guías nuevas y debates del primer nivel de atención, con fuentes.', 'Campaigns, new guidelines and debates in first-contact care, with sources.'),
            ''.join('<a class="tcard post" href="%s">%s<span class="tbody"><time datetime="%s">%s</time><strong>%s</strong><span>%s</span></span></a>' % (blog_url(b, lang), thumb('b-' + b['slug_es'], lang, 's-blog'), b['fecha'], fdate(b['fecha'], lang), esc(tx(b, lang)['titulo']), esc(tx(b, lang)['resumen'])) for b in BLOG[:3]),
            u('blog', lang), L(lang, 'Todos los artículos', 'All articles'))
        hist_sel = [h for h in HIST if str(h['year']) in ('1891', '1920', '1978', '1986', '2018', '2024')][:6]
        hist = '<section><div class="wrap"><div class="section-head"><div><p class="eyebrow">%s</p><h2>%s</h2></div><p>%s</p></div><div class="timeline">%s</div><p class="center"><a class="btn" href="%s">%s</a></p></div></section>' % (
            L(lang, 'Un enfoque con historia', 'An approach with a history'), L(lang, 'De la relación clínica al compromiso colectivo.', 'From the clinical relationship to a collective commitment.'),
            L(lang, 'La atención primaria contemporánea añade equipos, participación, evidencia y responsabilidad sobre la salud de la población.', 'Modern primary care adds teams, participation, evidence and responsibility for population health.'),
            ''.join('<div><b>%s</b><h3>%s</h3><p>%s</p></div>' % (esc(h['year']), esc(tx(h, lang)['titulo']), esc(tx(h, lang)['texto'][:170].rsplit(' ', 1)[0] + '…')) for h in hist_sel),
            u('historia', lang), L(lang, 'Ver los %d hitos' % len(HIST), 'See all %d milestones' % len(HIST)))
        net = '<section class="dark"><div class="wrap editorial"><div><p class="eyebrow">%s</p><h2>%s</h2><p>%s</p><div class="network">%s</div></div><div><p class="eyebrow">%s</p><h2>%s</h2><p>%s</p><p><a class="btn" href="%s">%s</a> <a class="btn" href="%s">%s</a></p></div></div></section>' % (
            L(lang, 'La red Medpedia', 'The Medpedia network'), L(lang, 'Una persona. Conocimiento conectado.', 'One person. Connected knowledge.'),
            L(lang, 'AtencionPrimaria.org conecta motivos de consulta, cuidados, seguimiento y contexto. Las enciclopedias de especialidad permiten profundizar en cada problema.', 'AtencionPrimaria.org connects reasons for consultation, care, follow-up and context. The specialty encyclopedias go deeper into each condition.'),
            ''.join('<a href="%s" rel="noopener">%s</a>' % (h, n) for n, h in NETWORK),
            L(lang, 'Un proyecto de Alejandro Rosàs', 'A project by Alejandro Rosàs'), L(lang, 'Conocimiento compartido para cuidar mejor.', 'Shared knowledge for better care.'),
            L(lang, 'Médico de familia y especialista en Medicina Preventiva y Salud Pública. Lenguaje claro, fuentes identificadas y conocimiento centrado en las personas. No representa a ninguna sociedad científica ni ofrece asistencia sanitaria.',
                  'Family physician and specialist in Preventive Medicine and Public Health. Plain language, identified sources and person-centred knowledge. It does not represent any professional society or provide health care.'),
            u('quien', lang), L(lang, 'Quién está detrás', 'About'), u('editorial', lang), L(lang, 'Enfoque editorial', 'Editorial policy'))
        faq = '<section><div class="wrap editorial"><div><p class="eyebrow">%s</p><h2>%s</h2></div><div>%s<p><a class="btn" href="%s">%s</a></p></div></div></section>' % (
            L(lang, 'Preguntas frecuentes', 'FAQ'), L(lang, 'Dudas habituales', 'Common questions'),
            ''.join('<details><summary>%s</summary><p>%s</p></details>' % (esc(tx(q, lang)['q']), esc(tx(q, lang)['a'])) for q in EXTRAS['faq'][:5]),
            u('faq', lang), L(lang, 'Todas las preguntas', 'All questions'))
        body = hero + principles + routes + activity + team + areas + casos + tools + guias + medpedia_box(lang, True) + blog + hist + net + faq
        script = '<script>window.ACTS=%s;window.LANG="%s";</script>' % (json.dumps([{'t': a['title'][i], 'd': a['desc'][i], 's': [s[i] for s in a['steps']]} for a in acts], ensure_ascii=False), lang)
        path = u('home', lang)
        desc = L(lang, 'Portal educativo de atención primaria de salud: %d fichas' % len(FICHA) + ', equipo, casos, guías comentadas, blog y formación. Clínica, cuidados, prevención y comunidad con fuentes actuales.',
                 'Educational website on primary health care: %d topics' % len(FICHA) + ', the team, cases, guideline summaries, blog and learning. Clinical care, nursing, prevention and community with current sources.')
        write(path, page(path, lang, NAME if lang == 'es' else NAME, desc, body, u('home', other), SITE + '/assets/img/the-doctor-fildes.jpg', scripts=script))

def build_404():
    for lang in ('es',):
        body = phead('404', 'Página no encontrada', 'La página que buscas no existe o ha cambiado de dirección.') + '<div class="wrap narrow"><p><a class="btn primary" href="/">Ir al inicio</a> <a class="btn" href="/buscar/">Buscar</a> <a class="btn" href="/en/">English</a></p></div>'
        html_ = page('/404.html', 'es', 'Página no encontrada', 'Página no encontrada.', body, '/en/').replace('<meta name="description"', '<meta name="robots" content="noindex"><meta name="description"')
        open(os.path.join(ROOT, '404.html'), 'w', encoding='utf-8').write(html_)

def build_sitemap():
    urls = sorted(set(p for p in WRITTEN if p.endswith('/')))
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join('<url><loc>%s%s</loc><lastmod>%s</lastmod></url>\n' % (SITE, p, TODAY) for p in urls) + '</urlset>\n'
    open(os.path.join(ROOT, 'sitemap.xml'), 'w').write(sm)
    open(os.path.join(ROOT, 'robots.txt'), 'w').write('User-agent: *\nAllow: /\nDisallow: /_build/\nSitemap: %s/sitemap.xml\n' % SITE)
    return len(urls)

GEN_DIRS = ['temas', 'equipo', 'casos', 'guias', 'blog', 'formacion', 'historia', 'glosario', 'preguntas-frecuentes', 'preparar-la-visita', 'mejora', 'derechos', 'buscar',
            'quien-esta-detras', 'enfoque-editorial', 'fuentes', 'aviso-legal', 'privacidad', 'cookies', 'red-medpedia', 'en']

if __name__ == '__main__':
    for d in GEN_DIRS:
        shutil.rmtree(os.path.join(ROOT, d), ignore_errors=True)
    build_fichas(); build_areas(); build_blog(); build_casos(); build_equipo(); build_guias(); build_historia(); build_glosario()
    build_formacion(); build_people(); n = build_fuentes(); legal_pages(n); build_search(); build_home(); build_404()
    print('páginas', build_sitemap(), 'fuentes', n)
    import red_prevenir; red_prevenir.apply('atencionprimaria.org', ROOT)  # bloque de enlaces a prevenir.si
