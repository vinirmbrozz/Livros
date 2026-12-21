# -*- coding: utf-8 -*-
"""Extrai o frances pagina a pagina, com tipo de cada paragrafo, para estrutura.json e fr/*.txt"""
import glob, json, os, sys, re
from collections import Counter
import pdfplumber
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
SRC = glob.glob('../La Cour des miracles*.pdf')[0]
pdf = pdfplumber.open(SRC)
out, odd, xs = [], [], Counter()

def linhas(pg):
    cs = [c for c in pg.chars]
    cs.sort(key=lambda c: -c['matrix'][5] if c['matrix'][5] > 0 else c['bottom'])
    cs.sort(key=lambda c: c['bottom'] if c['size'] > 14 else c['bottom'])
    main = sorted([c for c in cs if c['size'] > 14 and c['text'].strip()], key=lambda c: c['bottom'])
    groups = []
    for c in main:
        if groups and abs(groups[-1]['b'] - c['bottom']) <= 6: groups[-1]['cs'].append(c)
        else: groups.append(dict(b=c['bottom'], cs=[c]))
    ids = {id(c) for c in main}
    for c in cs:
        if id(c) in ids or not groups: continue
        g = min(groups, key=lambda g: abs(g['b'] - c['bottom']))
        if abs(g['b'] - c['bottom']) <= 9: g['cs'].append(c)
    res = []
    for g in groups:
        g['cs'].sort(key=lambda c: c['x0'])
        bs = sorted(c['bottom'] for c in g['cs'] if c['text'].strip())
        b = bs[len(bs)//2]
        vis = [c for c in g['cs'] if c['text'].strip()]
        res.append(dict(chars=g['cs'], x0=vis[0]['x0'], x1=vis[-1]['x1'], top=b-15, bottom=b))
    return res

for pi, pg in enumerate(pdf.pages):
    if pi < 4 or pi >= 371: continue
    blocks, chap, title = [], None, []
    prev_top = None
    for l in linhas(pg):
        ch = [c for c in l['chars'] if c['text'].strip()]
        if l['bottom'] > 730 and len(ch) <= 2: continue  # acento vazado da pagina seguinte
        big = max(c['size'] for c in ch)
        # texto com marcas de italico e sobrescrito
        txt, it = '', False
        last = None
        for c in l['chars']:
            if last is not None and c['x0'] - last > 1.5 and not txt.endswith(' ') and c['text'] != ' ': txt += ' '
            o = 'Oblique' in c['fontname'] or 'Italic' in c['fontname']
            if c['text'].strip() and o != it: 
                txt = (txt + '*') if o else (txt.rstrip() + '*' + (' ' if txt.endswith(' ') else ''))
                it = o
            txt += c['text']; last = c['x1']
        if it: txt = txt.rstrip() + '*'
        txt = re.sub(r'\s+', ' ', txt).strip()
        for a, b in (('ﬁ','fi'),('ﬂ','fl'),('ﬀ','ff'),('ﬃ','ffi'),('ﬄ','ffl')): txt = txt.replace(a, b)
        if big > 60: chap = txt; continue
        if big > 23: continue
        if big > 20: title.append(txt); continue
        x0 = round(l['x0'], 1); xs[x0] += 1
        gap = None if prev_top is None else round(l['top'] - prev_top, 1)
        prev_top = l['top']
        if abs(x0 - 92) < 1.5: kind = 'p'
        elif abs(x0 - 77) < 1.5: kind = 'c'
        else: kind = 'x'; odd.append((pi, x0, l['x1'], txt[:60]))
        if gap and gap > 21: odd.append((pi, 'gap', gap, txt[:60]))
        if kind == 'c' and blocks and not (gap and gap > 21): blocks[-1][1] += ' ' + txt
        else:
            if kind == 'c' and chap and not blocks: kind = 'f'
            blocks.append([kind, txt])
    out.append(dict(pdf=pi + 1, chap=chap, title=' '.join(title), blocks=blocks))
print(xs.most_common(12)); print('estranhos', len(odd))
for o in odd: print(o)
json.dump(out, open('estrutura.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('maior bloco', max(len(b[1]) for p in out for b in p['blocks']))

# lotes para leitura
lim, cur, n, size, idx = 46000, [], 1, 0, []
def flush():
    global cur, n, size
    if cur:
        open(f'fr/{n:02d}.txt', 'w', encoding='utf-8').write(chr(10).join(x for _, x in cur)); idx.append((n, cur[0][0], cur[-1][0], size)); n += 1; cur = []; size = 0
for p in out:
    if p['pdf'] > 370: continue
    t = [f"@{p['pdf']}" + (f" [CAP {p['chap']} | {p['title']}]" if p['chap'] else '')]
    t += [({'c': 'c> ', 'x': 'x> '}.get(k, '')) + x for k, x in p['blocks']]
    t = chr(10).join(t)
    if size > lim or (p['chap'] and size > lim * .82): flush()
    cur.append((p['pdf'], t)); size += len(t)
flush(); print(idx)
