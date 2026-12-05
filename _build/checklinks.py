"""Comprueba que los enlaces internos (href/src que empiezan por /) de todas las páginas generadas existen. Uso: python3 _build/checklinks.py"""
import os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bad = {}
for dp, dn, fn in os.walk(ROOT):
    dn[:] = [d for d in dn if d not in ('.git', '_build')]
    for f in fn:
        if not f.endswith('.html'): continue
        src = os.path.join(dp, f)
        for h in re.findall(r'(?:href|src)="(/[^"#?]*)', open(src, encoding='utf-8').read()):
            t = os.path.join(ROOT, h.lstrip('/'))
            if not (os.path.isfile(t) or os.path.isfile(os.path.join(t, 'index.html'))):
                bad.setdefault(h, os.path.relpath(src, ROOT))
for h, p in sorted(bad.items())[:50]: print('ROTO', h, 'en', p)
print('%d enlaces rotos' % len(bad)); sys.exit(1 if bad else 0)
