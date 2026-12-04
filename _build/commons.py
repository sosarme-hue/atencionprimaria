# Busca en Wikimedia Commons una foto por clave (con autoría y licencia) -> data/imagenes.json
# Uso: python3 commons.py  (reanudable; respeta límites con pausas)
import json, os, sys, time, urllib.request, urllib.parse, glob, re, html

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, 'data', 'imagenes.json')
UA = 'AtencionPrimariaBuild/1.0 (https://atencionprimaria.org/; static educational site build)'
API = 'https://commons.wikimedia.org/w/api.php'

def get(params, tries=6):
    url = API + '?' + urllib.parse.urlencode(params)
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=40) as r:
                return json.loads(r.read().decode('utf-8'))
        except Exception as e:
            wait = 10 * (i + 1)
            print('  retry', i, e, 'wait', wait, flush=True)
            time.sleep(wait)
    return None

def strip(s):
    s = re.sub(r'<[^>]+>', '', s or '')
    return html.unescape(s).strip()

BAD = re.compile(r'(logo|icon|map|flag|coat of arms|signature|diagram of|chart|graph|svg|screenshot|stamp|banknote|poster|nude|naked|surgery video|autopsy|corpse|dead body)', re.I)

def search(q, used):
    d = get({'action': 'query', 'format': 'json', 'generator': 'search', 'gsrsearch': q + ' filetype:bitmap',
             'gsrnamespace': 6, 'gsrlimit': 20, 'prop': 'imageinfo', 'iiprop': 'url|size|mime|extmetadata',
             'iiurlwidth': 960})
    if not d or 'query' not in d:
        return None
    pages = sorted(d['query']['pages'].values(), key=lambda p: p.get('index', 99))
    for p in pages:
        t = p['title']
        if t in used or BAD.search(t):
            continue
        ii = (p.get('imageinfo') or [{}])[0]
        if ii.get('mime') not in ('image/jpeg', 'image/png'):
            continue
        if ii.get('width', 0) < 700 or ii.get('height', 0) < 400:
            continue
        m = ii.get('extmetadata', {})
        lic = strip(m.get('LicenseShortName', {}).get('value', ''))
        if not re.search(r'(CC|Public domain|PD|GFDL|CC0)', lic, re.I):
            continue
        if re.search(r'(NC|ND)', lic):
            continue
        art = strip(m.get('Artist', {}).get('value', ''))[:120] or 'Wikimedia Commons'
        desc = strip(m.get('ImageDescription', {}).get('value', ''))[:200]
        return {'src': ii.get('thumburl') or ii['url'], 'w': ii.get('thumbwidth') or ii['width'],
                'h': ii.get('thumbheight') or ii['height'], 'page': ii.get('descriptionurl'), 'title': t,
                'author': art, 'license': lic, 'license_url': strip(m.get('LicenseUrl', {}).get('value', '')),
                'desc': desc, 'query': q, 'source': 'commons'}
    return None

def queries():
    Q = {}
    for f in sorted(glob.glob(os.path.join(BASE, 'fichas', '*.json'))):
        for x in json.load(open(f)):
            Q['f-' + x['slug_es']] = x.get('img_query') or x['en']['titulo']
    for x in json.load(open(os.path.join(BASE, 'data', 'blog.json'))):
        Q['b-' + x['slug_es']] = x.get('img_query') or x['en']['titulo']
    for x in json.load(open(os.path.join(BASE, 'data', 'equipo.json'))):
        Q['e-' + x['slug_es']] = x.get('img_query') or x['en']['titulo']
    hp = os.path.join(BASE, 'data', 'historia.json')
    if os.path.exists(hp):
        for i, x in enumerate(json.load(open(hp))):
            if x.get('img_query'):
                Q['h-' + str(x['year']) + '-' + str(i)] = x['img_query']
    sys.path.insert(0, BASE)
    import topics
    for k, v in topics.AREA_IMG.items():
        Q['a-' + k] = v
    return Q

def main():
    res = json.load(open(OUT)) if os.path.exists(OUT) else {}
    used = {v['title'] for v in res.values() if v}
    Q = queries()
    todo = [k for k in Q if k not in res]
    print(len(Q), 'claves;', len(todo), 'pendientes', flush=True)
    for n, k in enumerate(todo):
        q = Q[k]
        r = search(q, used)
        if not r:
            # consulta más corta (dos primeras palabras)
            short = ' '.join(q.split()[:2])
            if short != q:
                time.sleep(1.5)
                r = search(short, used)
        res[k] = r
        if r:
            used.add(r['title'])
        print(n, k, '->', r and r['title'], flush=True)
        if n % 5 == 0:
            json.dump(res, open(OUT, 'w'), ensure_ascii=False, indent=0)
        time.sleep(1.5)
    json.dump(res, open(OUT, 'w'), ensure_ascii=False, indent=0)
    print('hecho', sum(1 for v in res.values() if v), 'con imagen de', len(res))

if __name__ == '__main__':
    main()
