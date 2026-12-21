# -*- coding: utf-8 -*-
"""Concordancia FR/PT no Triboulet ja traduzido: python conc.py "regex frances" [max]"""
import os, re, sys
import pypdfium2 as p
sys.stdout.reconfigure(encoding='utf-8')
os.chdir(os.path.dirname(os.path.abspath(__file__)))
def txt(f, c):
    if not os.path.exists(c):
        d = p.PdfDocument(f); open(c, 'w', encoding='utf-8').write('\f'.join(re.sub(r'\s+', ' ', pg.get_textpage().get_text_range()) for pg in d))
    return open(c, encoding='utf-8').read().split('\f')
fr, pt = txt('../Zevaco-Triboulet-Frances.pdf', 'trib_fr.txt'), txt('../Zevaco-Triboulet-PT.pdf', 'trib_pt.txt')
mx = int(sys.argv[2]) if len(sys.argv) > 2 else 3
for pat in sys.argv[1].split('||'):
    k = 0; print('####', pat)
    for n, t in enumerate(fr, 1):
        if not 5 <= n <= 873: continue
        m = re.search(pat, t)
        if m:
            r = m.start() / max(1, len(t)); q = pt[n - 5]; a = int(r * len(q))
            print(f'p{n} FR …{t[max(0, m.start()-45):m.end()+45]}…\n     PT …{q[max(0, a-110):a+120]}…'); k += 1
            if k >= mx: break
